"""CONFIRMACIÓN (copia parcheada de descarga_p2.py) · Prueba 2 · descarga de datos brutos 2017–2025 para Stuttgart y Berlín (en elcano). Reanudable; registra todo en descarga_p2.log.
Uso: python descarga_p2.py RAIZ [--prueba]   (--prueba: un mes y una estación de cada fuente)"""
import sys, os, re, io, json, time, shutil, zipfile, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
RAIZ = Path(sys.argv[1]).expanduser(); PRUEBA = "--prueba" in sys.argv
D = RAIZ / "data_p2" / "raw"; D.mkdir(parents=True, exist_ok=True)
LOG = open(RAIZ / ("descarga_conf_prueba.log" if PRUEBA else "descarga_conf.log"), "a", encoding="utf8"); T0 = time.time()
def L(*a): print(time.strftime("%H:%M:%S"), f"{(time.time()-T0)/60:6.1f}min", *a, file=LOG, flush=True)
REG = {"stuttgart": (48.50, 49.05, 8.80, 9.70), "berlin": (52.25, 52.80, 12.95, 13.85), "frankfurt": (49.835, 50.385, 8.25, 9.11)}
INI, FIN = "2017-01-01", "2026-11-30"
ANIOS = {"frankfurt": range(2017, 2027), "stuttgart": range(2026, 2027), "berlin": range(2026, 2027)}   # UBA: años que faltan por región
SC = "https://archive.sensor.community"; UBA = "https://luftdaten.umweltbundesamt.de/api/air-data/v4"
DWD = "https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/air_temperature/historical/"
ses = requests.Session(); ses.headers.update({"User-Agent": "research-notebook-client/0.1"})
ses.mount("https://", requests.adapters.HTTPAdapter(pool_connections=48, pool_maxsize=48, max_retries=2))
def libre_gb(): return shutil.disk_usage(str(RAIZ)).free / 1e9
def en(reg, lat, lon): a, b, c, d = REG[reg]; return a <= lat <= b and c <= lon <= d
def get(url, intentos=5, **kw):
    for i in range(intentos):
        try:
            r = ses.get(url, timeout=300, **kw)
            if r.status_code in (200, 404): return r
        except Exception: pass
        time.sleep(3 * (i + 1))
    return None
# ---------- DWD (10 min, temperatura y humedad) ----------
def dwd():
    d = D / "dwd"; d.mkdir(exist_ok=True); fb = d / "zehn_min_tu_Beschreibung_Stationen.txt"
    if not fb.exists(): fb.write_bytes(get(DWD + "zehn_min_tu_Beschreibung_Stationen.txt").content)
    fi = d / "indice_historical.html"
    if not fi.exists(): fi.write_text(get(DWD).text, encoding="utf8")
    est = []
    for l in fb.read_text(encoding="latin1").splitlines()[2:]:
        p = l.split()
        try: sid, de, a, lat, lon = p[0], p[1], p[2], float(p[4]), float(p[5])
        except Exception: continue
        for r in REG:
            if en(r, lat, lon) and de <= FIN.replace("-", "") and a >= INI.replace("-", ""): est.append((r, sid, " ".join(l[61:102].split()), lat, lon, de, a))
    est = pd.DataFrame(est, columns=["region", "estacion", "nombre", "lat", "lon", "desde", "hasta"]); est.to_csv(d / "estaciones_conf.csv", index=False)
    nombres = re.findall(r'href="(10minutenwerte_TU_[^"]+\.zip)"', fi.read_text(encoding="utf8")); n = 0
    for sid in est.estacion.unique()[: 1 if PRUEBA else None]:
        for nm in nombres:
            m = re.match(r"10minutenwerte_TU_(\d+)_(\d{8})_(\d{8})_hist\.zip", nm)
            if m and m.group(1) == sid and m.group(2) <= FIN.replace("-", "") and m.group(3) >= INI.replace("-", ""):
                f = d / nm
                if not f.exists():
                    r = get(DWD + nm)
                    if r is not None and r.status_code == 200: f.write_bytes(r.content); n += 1
    for sid in est[est.hasta >= "20260101"].estacion.unique()[: 1 if PRUEBA else None]:   # 2026: carpeta «recent» (últimos ~500 días)
        f = d / f"10minutenwerte_TU_{sid}_akt.zip"
        if not f.exists():
            r = get(DWD.replace("/historical/", "/recent/") + f.name)
            if r is not None and r.status_code == 200: f.write_bytes(r.content); n += 1
    L("DWD", len(est), "estaciones;", n, "ficheros nuevos")
# ---------- UBA (horario: PM2.5, PM10, NO2, O3) ----------
def uba():
    d = D / "uba"; d.mkdir(exist_ok=True); fe = d / "estaciones.json"
    if not fe.exists():
        r = get(f"{UBA}/stations/json", params=dict(use="airquality", lang="en")); fe.write_bytes(r.content)
    js = json.load(open(fe, encoding="utf8")); idx = js["indices"]; filas = []
    for v in js["data"].values():
        x = dict(zip(idx, v)); lat, lon = float(x["station latitude"]), float(x["station longitude"])
        for r in REG:
            if en(r, lat, lon): filas.append((r, x["station id"], x["station code"], x["station name"], lat, lon, x["station type name"], x["station setting name"], x["station active from"], x["station active to"]))
    est = pd.DataFrame(filas, columns=["region", "id", "codigo", "nombre", "lat", "lon", "tipo", "entorno", "desde", "hasta"]); est.to_csv(d / "estaciones_conf.csv", index=False)
    COMP = {"PM2": 9, "PM10": 1, "NO2": 5, "O3": 3}; tareas = []
    for e in est.itertuples():
        for comp, cid in COMP.items():
            for a in ANIOS[e.region]: tareas.append((e.id, e.codigo, comp, cid, a))
    if PRUEBA: tareas = tareas[:2]
    def baja(t):
        sid, cod, comp, cid, a = t; f = d / f"medidas_{cod}_{comp}_{a}.json"
        if f.exists() and f.stat().st_size > 200: return 0
        r = get(f"{UBA}/measures/json", params=dict(date_from=f"{a}-01-01", time_from=1, date_to=f"{a}-12-31", time_to=24, station=sid, component=cid, scope=2))
        if r is None or r.status_code != 200: return -1
        f.write_bytes(r.content); return 1
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(baja, tareas))
    L("UBA", len(est), "estaciones;", sum(x == 1 for x in res), "ficheros nuevos;", sum(x == -1 for x in res), "fallidos")
# ---------- Sensor.Community (ficheros diarios por sensor) ----------
def sc():
    lista = pd.read_csv(RAIZ / "data_p2" / "lista_descarga_conf.csv.gz")
    grupos = list(lista.groupby(["mes", "region", "tipo"]))
    if PRUEBA: grupos = [g for g in grupos if g[0][0] == "2019-06"][:2]
    for (mes, reg, tipo), g in grupos:
        if libre_gb() < 20: L("PARADA: quedan menos de 20 GB libres"); return
        d = D / reg / "sensor_community" / tipo; d.mkdir(parents=True, exist_ok=True); fz = d / f"{mes}.zip"; fm = d / f"{mes}_manifiesto.csv"
        if fz.exists() and fm.exists(): continue
        dias = [x.strftime("%Y-%m-%d") for x in pd.date_range(mes + "-01", pd.Timestamp(mes + "-01") + pd.offsets.MonthEnd(0))]
        ids = sorted(g.sensor_id.unique())
        def baja(a):
            fecha, sid = a; u = f"{SC}/{fecha[:4]}/{fecha}/{fecha}_{tipo}_sensor_{sid}.csv.gz" if fecha[:4] < "2026" else f"{SC}/{fecha}/{fecha}_{tipo}_sensor_{sid}.csv"   # 2026: sin comprimir en la raíz; se guarda gzip (mismo contenido)
            for i in range(3):
                try:
                    t0 = time.time()
                    with ses.get(u, timeout=(15, 30), stream=True) as r:
                        if r.status_code == 404: return (fecha, sid, 404, b"")
                        if r.status_code == 200:
                            buf = bytearray()
                            for ch in r.iter_content(65536):
                                buf += ch
                                if time.time() - t0 > 120: raise TimeoutError("plazo total")
                            c = bytes(buf)
                            return (fecha, sid, 200, c if u.endswith(".gz") else __import__("gzip").compress(c, mtime=0))
                except Exception: time.sleep(1 + i)
            return (fecha, sid, -1, b"")
        with ThreadPoolExecutor(8) as ex: res = list(ex.map(baja, [(f, s) for f in dias for s in ids]))
        tmp = fz.with_suffix(".tmp")
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED) as z:
            for fecha, sid, st, c in res:
                if st == 200: z.writestr(f"{fecha}_{tipo}_sensor_{sid}.csv.gz", c)
        man = pd.DataFrame([(f, s, st, len(c)) for f, s, st, c in res], columns=["fecha", "sensor_id", "estado", "bytes"]); man.to_csv(fm, index=False); tmp.replace(fz)
        L("SC", mes, reg, tipo, f"{len(ids)} sensores", f"{(man.estado == 200).sum()} ficheros", f"{(man.estado == -1).sum()} fallidos", f"{man.bytes.sum()/1e6:.0f} MB", f"libre {libre_gb():.0f} GB")
L("=== inicio", "PRUEBA" if PRUEBA else "COMPLETA", f"libre {libre_gb():.0f} GB")
for paso in (dwd, uba, sc):
    try: paso()
    except Exception as ex: L("ERROR en", paso.__name__, repr(ex)[:300])
L("FIN")
