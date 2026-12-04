"""CONFIRMACIÓN (copia parcheada de procesa_p2.py) · Prueba 2 · brutos 2017–2025 → tablas horarias (en elcano). Mismas reglas que la prueba 1 (`_utilidades.ipynb`: sc_procesar_zip, dwd_leer, uba_leer;
config.yaml → R.limpieza). Los originales no se tocan. Reanudable.
Uso: python procesa_p2.py RAIZ [TRABAJADORES=10]"""
import sys, re, gzip, json, zipfile, time, numpy as np, pandas as pd
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
RAIZ = Path(sys.argv[1]).expanduser(); NT = int(sys.argv[2]) if len(sys.argv) > 2 else 10
RAW = RAIZ / "data_p2" / "raw"; PRO = RAIZ / "data_p2" / "processed"; PRO.mkdir(parents=True, exist_ok=True)
LIM = dict(temp_min_c=-35.0, temp_max_c=50.0, hum_min=0.0, hum_max=100.0, pm_max=1000.0, min_lecturas_hora_sc=6, min_lecturas_hora_dwd=4)
REG = {"stuttgart": (48.50, 49.05, 8.80, 9.70), "berlin": (52.25, 52.80, 12.95, 13.85), "frankfurt": (49.835, 50.385, 8.25, 9.11)}
LOG = open(RAIZ / "procesa_conf.log", "a", encoding="utf8"); T0 = time.time()
def L(*a): print(time.strftime("%H:%M:%S"), f"{(time.time()-T0)/60:6.1f}min", *a, file=LOG, flush=True)

def _sc_parse(contenido, tipo):   # copia literal de la prueba 1
    Ls = gzip.decompress(contenido).decode("utf8", "ignore").splitlines()
    if len(Ls) < 2: return None
    cab = Ls[0].split(";"); pos = {c: i for i, c in enumerate(cab)}
    cols = ["temperature", "humidity", "pressure"] if tipo != "sds011" else ["P1", "P2"]
    cols = [c for c in cols if c in pos]; n = len(Ls) - 1
    ts = np.empty(n, dtype="datetime64[s]"); V = np.full((n, len(cols)), np.nan, dtype=np.float32); meta = None; ok = np.zeros(n, bool)
    for i, l in enumerate(Ls[1:]):
        p = l.split(";")
        if len(p) < len(cab): continue
        try: ts[i] = np.datetime64(p[5][:19])
        except Exception: continue
        ok[i] = True
        if meta is None: meta = (p[2], p[3], p[4])
        for j, c in enumerate(cols):
            x = p[pos[c]]
            if x not in ("", "nan", "NaN"):
                try: V[i, j] = float(x)
                except Exception: pass
    if meta is None: return None
    return meta, ts[ok], V[ok], cols

def sc_zip(arg):
    reg, tipo, fz = arg; mes = fz.stem; od = PRO / reg / "sc" / tipo; od.mkdir(parents=True, exist_ok=True)
    fo, fa = od / f"{mes}.parquet", od / f"{mes}_auditoria.parquet"
    if fo.exists() and fa.exists(): return (reg, tipo, mes, -1, -1)
    R = LIM; hor = []; aud = []
    with zipfile.ZipFile(fz) as z:
        for nom in z.namelist():
            fecha = nom[:10]; sid = int(re.search(r"sensor_(\d+)", nom).group(1)); r = _sc_parse(z.read(nom), tipo)
            if r is None: aud.append((sid, tipo, fecha, 0, 0, 0, 0, np.nan, np.nan, "", "", "")); continue
            (loc, lat, lon), ts, V, cols = r; n = len(ts)
            dup = int(n - len(np.unique(ts))); dts = np.diff(np.sort(ts).astype("int64")); med = float(np.median(dts)) if len(dts) else np.nan
            imp = 0; Vc = V.copy()
            for j, c in enumerate(cols):
                lo, hi = {"temperature": (R["temp_min_c"], R["temp_max_c"]), "humidity": (R["hum_min"], R["hum_max"]), "pressure": (30000, 120000), "P1": (0, R["pm_max"]), "P2": (0, R["pm_max"])}[c]
                malo = (Vc[:, j] < lo) | (Vc[:, j] > hi); imp += int(malo.sum()); Vc[malo, j] = np.nan
            salto = float(np.nanmax(np.abs(np.diff(Vc[:, 0])))) if n > 1 and np.isfinite(Vc[:, 0]).sum() > 1 else np.nan
            aud.append((sid, tipo, fecha, n, dup, imp, int(np.isfinite(Vc[:, 0]).sum()), med, salto, loc, lat, lon))
            h = ts.astype("datetime64[h]"); df = pd.DataFrame(Vc, columns=cols); df["hora"] = h
            g = df.groupby("hora"); m = g.mean(); m["n"] = g[cols[0]].count(); m = m[m.n >= R["min_lecturas_hora_sc"]].reset_index()
            try: la, lo_ = float(lat), float(lon)
            except Exception: la, lo_ = np.nan, np.nan
            m["sensor_id"] = sid; m["location"] = loc; m["lat"] = la; m["lon"] = lo_; hor.append(m)
    hor = pd.concat(hor, ignore_index=True) if hor else pd.DataFrame()
    aud = pd.DataFrame(aud, columns=["sensor_id", "tipo", "fecha", "n", "duplicados", "imposibles", "n_validos", "intervalo_mediano_s", "salto_max", "location", "lat_txt", "lon_txt"])
    if not hor.empty:
        hor = hor.rename(columns={"P1": "pm10", "P2": "pm25", "temperature": "temp", "humidity": "hum", "pressure": "presion"})
        for c in hor.columns:
            if hor[c].dtype == "float64" and c not in ("lat", "lon"): hor[c] = hor[c].astype("float32")
        hor["location"] = hor.location.astype(str)
    hor.to_parquet(fo, index=False); aud.to_parquet(fa, index=False)
    return (reg, tipo, mes, len(hor), hor.sensor_id.nunique() if len(hor) else 0)

def dwd():
    d = RAW / "dwd"; est = pd.read_csv(d / "estaciones_conf.csv", dtype={"estacion": str}); R = LIM; out = []
    for f in sorted(d.glob("10minutenwerte_TU_*_hist.zip")) + sorted(d.glob("10minutenwerte_TU_*_akt.zip")):   # históricos primero: en solapes se conserva el histórico
        with zipfile.ZipFile(f) as z: df = pd.read_csv(z.open(z.namelist()[0]), sep=";", skipinitialspace=True)
        df.columns = [c.strip() for c in df.columns]
        df["t"] = pd.to_datetime(df.MESS_DATUM.astype(str), format="%Y%m%d%H%M"); df = df[(df.t >= "2017-01-01") & (df.t < "2026-12-01")]
        if df.empty: continue
        for c in ["PP_10", "TT_10", "TM5_10", "RF_10", "TD_10"]: df[c] = pd.to_numeric(df[c], errors="coerce").where(lambda s: s > -990)
        df["hora"] = df.t.dt.floor("h"); g = df.groupby("hora")
        m = g[["TT_10", "TM5_10", "RF_10", "TD_10", "PP_10"]].mean(); m["n"] = g.TT_10.count(); m = m[m.n >= R["min_lecturas_hora_dwd"]].reset_index()
        m["estacion"] = f"{int(df.STATIONS_ID.iloc[0]):05d}"; m["qn_min"] = g.QN.min().reindex(m.hora).values; out.append(m)
    o = pd.concat(out, ignore_index=True).rename(columns={"TT_10": "temp", "TM5_10": "temp5cm", "RF_10": "hum", "TD_10": "rocio", "PP_10": "presion"})
    o = o.drop_duplicates(["estacion", "hora"]).merge(est[["estacion", "region", "nombre", "lat", "lon"]].drop_duplicates("estacion"), on="estacion")
    for reg, g in o.groupby("region"): (PRO / reg).mkdir(exist_ok=True); g.to_parquet(PRO / reg / "dwd_horario.parquet", index=False)
    L("DWD", o.estacion.nunique(), "estaciones", len(o), "horas-estación", o.groupby("region").estacion.nunique().to_dict())

def uba():
    d = RAW / "uba"; est = pd.read_csv(d / "estaciones_conf.csv"); out = []
    for e in est.itertuples():
        for comp in ("PM2", "PM10", "NO2", "O3"):
            for a in range(2017, 2027):
                f = d / f"medidas_{e.codigo}_{comp}_{a}.json"
                try: dat = json.load(open(f, encoding="utf8")).get("data", {}); dat = dat.get(str(e.id), {}) if isinstance(dat, dict) else {}
                except Exception: dat = {}
                if not dat: continue
                s = pd.DataFrame([(k, v[2]) for k, v in dat.items()], columns=["t", "valor"])
                s["hora"] = pd.to_datetime(s.t) - pd.Timedelta(hours=1)      # inicio del intervalo en CET -> UTC (como la prueba 1)
                s["codigo"] = e.codigo; s["comp"] = comp; out.append(s[["codigo", "comp", "hora", "valor"]])
    o = pd.concat(out).dropna(subset=["valor"]); o["valor"] = pd.to_numeric(o.valor, errors="coerce")
    o = o.pivot_table(index=["codigo", "hora"], columns="comp", values="valor").reset_index().rename(columns={"PM2": "pm25", "PM10": "pm10", "NO2": "no2", "O3": "o3"})
    o = o.merge(est[["codigo", "region", "nombre", "lat", "lon", "tipo", "entorno"]], on="codigo")
    for reg, g in o.groupby("region"): (PRO / reg).mkdir(exist_ok=True); g.to_parquet(PRO / reg / "uba_horario.parquet", index=False)
    L("UBA", o.codigo.nunique(), "estaciones;", {r: int(g.pm25.notna().groupby(g.codigo).any().sum()) for r, g in o.groupby("region")}, "con PM2.5")

if __name__ == "__main__":
    L("=== inicio procesado", NT, "trabajadores")
    for paso in (dwd, uba):
        try: paso()
        except Exception as ex: L("ERROR en", paso.__name__, repr(ex)[:300])
    tareas = [(reg, f.parent.name, f) for reg in REG for f in sorted((RAW / reg / "sensor_community").glob("*/*.zip"))]
    tareas.sort(key=lambda t: -t[2].stat().st_size)   # los grandes primero
    L("SC", len(tareas), "zips")
    n = 0
    with ProcessPoolExecutor(NT) as ex:
        for r in ex.map(sc_zip, tareas, chunksize=1):
            n += 1
            if n % 20 == 0 or r[3] >= 0: L("SC", n, "/", len(tareas), *r)
    L("FIN")
