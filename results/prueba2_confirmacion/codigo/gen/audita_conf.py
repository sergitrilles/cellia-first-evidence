"""CONFIRMACIÓN (copia parcheada de audita_p2.py; Fráncfort 2017–2026, Stuttgart y Berlín solo 2026, que se AÑADE a su auditoría) · Prueba 2 · auditoría de dispositivos AÑO A AÑO (2017–2025, Stuttgart y Berlín) con las reglas de exclusión de la prueba 1
(notebooks_v2/01_datos.ipynb, celda 11; config.yaml → R.limpieza) y tabla horaria PM + T/HR por nodo.
Dispositivo = nodo físico «SC-<location>» (común al SDS011 y al DHT22/BME280). Solo variables meteorológicas: ninguna referencia de PM.
Exclusión (igual que la prueba 1): interior (amplitud diurna mediana < 2,5 °C y media > 14 °C en los días fríos) | menos de 14 días con ≥18 h | posición mediana fuera de la región.
Uso: python audita_p2.py RAIZ"""
import sys, time, warnings, numpy as np, pandas as pd
from pathlib import Path
warnings.filterwarnings("ignore")
RAIZ = Path(sys.argv[1]).expanduser(); PRO = RAIZ / "data_p2" / "processed"
REG = {"stuttgart": (48.50, 49.05, 8.80, 9.70), "berlin": (52.25, 52.80, 12.95, 13.85), "frankfurt": (49.835, 50.385, 8.25, 9.11)}
ANIOS = {"frankfurt": range(2017, 2027), "stuttgart": range(2026, 2027), "berlin": range(2026, 2027)}
LIM = dict(interior_amplitud_c=2.5, interior_media_invierno_c=14.0, salto_c_h=8.0, atascado_h=12, dias_min=14)
LOG = open(RAIZ / "audita_conf.log", "a", encoding="utf8"); T0 = time.time()
def L(*a): print(time.strftime("%H:%M:%S"), f"{(time.time()-T0)/60:6.1f}min", *a, file=LOG, flush=True)
def lee(reg, tipo, a, cols):
    fs = sorted((PRO / reg / "sc" / tipo).glob(f"{a}-[0-9][0-9].parquet"))
    import pyarrow.parquet as pq
    ds = [pd.read_parquet(f, columns=["hora", "sensor_id", "location", "lat", "lon", *cols]) for f in fs if "hora" in pq.read_schema(f).names]   # meses sin datos: fichero vacío
    ds = [d for d in ds if len(d)]
    return pd.concat(ds, ignore_index=True) if ds else pd.DataFrame(columns=["hora", "sensor_id", "location", "lat", "lon", *cols])
def rachas(b):
    d = np.diff(np.concatenate([[0], b.astype(np.int8), [0]])); return np.flatnonzero(d == 1), np.flatnonzero(d == -1)
resumen = []
for reg, (la0, la1, lo0, lo1) in REG.items():
    dwd = pd.read_parquet(PRO / reg / "dwd_horario.parquet")
    auds = []
    for a in ANIOS[reg]:
        horas = pd.date_range(f"{a}-01-01", f"{a}-12-31 23:00", freq="h"); nH = len(horas); nD = nH // 24
        met = pd.concat([lee(reg, t, a, ["temp", "hum"]).assign(tipo=t) for t in ("dht22", "bme280")], ignore_index=True)
        met = met[met.temp.notna()]; met["dev"] = "SC-" + met.location.astype(str)
        # un valor por nodo y hora (si el nodo tiene DHT22 y BME280 a la vez, mediana)
        mh = met.groupby(["dev", "hora"]).agg(temp=("temp", "median"), hum=("hum", "median")).reset_index()
        pos = met.groupby("dev").agg(lat=("lat", "median"), lon=("lon", "median"), lat_min=("lat", "min"), lat_max=("lat", "max"), lon_min=("lon", "min"), lon_max=("lon", "max"), sensores_met=("sensor_id", "nunique")).reset_index()
        devs = pos.copy(); K = len(devs); ix = {d: i for i, d in enumerate(devs.dev)}
        T = np.full((K, nH), np.nan, np.float32)
        ih = ((mh.hora - horas[0]) / pd.Timedelta(hours=1)).astype(int).values; ok = (ih >= 0) & (ih < nH)
        T[mh.dev.map(ix).values[ok], ih[ok]] = mh.temp.values[ok]
        Tr = T[:, :nD * 24].reshape(K, nD, 24); nh = np.isfinite(Tr).sum(2)
        Td = np.nanmean(Tr, 2); Td[nh < 18] = np.nan; amp = np.where(nh >= 18, np.nanmax(Tr, 2) - np.nanmin(Tr, 2), np.nan)
        dw = dwd[(dwd.hora >= horas[0]) & (dwd.hora <= horas[-1])].pivot_table(index="hora", columns="estacion", values="temp").reindex(horas)
        ref_d = np.nanmedian(np.nanmean(dw.values[:nD * 24].reshape(nD, 24, -1), 1), 1); frio = ref_d < np.nanquantile(ref_d, 0.25)
        devs["dias_con_datos"] = (nh >= 18).sum(1); devs["cobertura"] = np.isfinite(T).mean(1); devs["amplitud_mediana"] = np.nanmedian(amp, 1)
        devs["media_dias_frios"] = np.nanmean(np.where(frio[None], Td, np.nan), 1); devs["ref_media_dias_frios"] = float(np.nanmean(ref_d[frio]))
        devs["movido_m"] = np.hypot((devs.lat_max - devs.lat_min) * 111320, (devs.lon_max - devs.lon_min) * 111320 * np.cos(np.radians(devs.lat))).values
        sal, ata = [], []
        for k in range(K):
            x = T[k]; dx = np.abs(np.diff(x)); sal.append(int((dx > LIM["salto_c_h"]).sum()))
            g = np.concatenate([[False], np.diff(x) == 0]); s0, s1 = rachas(g); ata.append(int(((s1 - s0) >= LIM["atascado_h"]).sum()))
        devs["saltos"] = sal; devs["rachas_atascado"] = ata
        devs["interior_sospecha"] = (devs.amplitud_mediana < LIM["interior_amplitud_c"]) & (devs.media_dias_frios > LIM["interior_media_invierno_c"])
        devs["fuera_region"] = ~(devs.lat.between(la0, la1) & devs.lon.between(lo0, lo1))
        devs["excluido"] = devs.interior_sospecha | (devs.dias_con_datos < LIM["dias_min"]) | devs.fuera_region
        devs["motivo_exclusion"] = np.where(devs.interior_sospecha, "interior", np.where(devs.dias_con_datos < LIM["dias_min"], "menos de 14 días", np.where(devs.fuera_region, "posición mediana fuera de la región", "")))
        devs["region"] = reg; devs["año"] = a; auds.append(devs)
        # PM por nodo y hora + T/HR del mismo nodo (solo nodos no excluidos, pero se guarda todo con la marca)
        pm = lee(reg, "sds011", a, ["pm25", "pm10", "n"]); pm["dev"] = "SC-" + pm.location.astype(str)
        pmn = pm.groupby(["dev", "hora"]).agg(pm25=("pm25", "median"), pm10=("pm10", "median"), n=("n", "sum"), sensores_pm=("sensor_id", "nunique")).reset_index()
        pp = pm.groupby("dev").agg(lat_pm=("lat", "median"), lon_pm=("lon", "median")).reset_index()
        H = pmn.merge(mh, on=["dev", "hora"], how="left").merge(pp, on="dev", how="left").merge(devs[["dev", "excluido", "motivo_exclusion"]], on="dev", how="left")
        H["sin_meteo"] = H.excluido.isna(); H["excluido"] = H.excluido.fillna(True).astype(bool)   # sin T/HR en el nodo: no auditable → excluido (como en la prueba 1)
        H["motivo_exclusion"] = np.where(H.sin_meteo, "sin sensor de T/HR en el nodo", H.motivo_exclusion.fillna(""))
        for c in ("pm25", "pm10", "temp", "hum"): H[c] = H[c].astype("float32")
        (PRO / reg / "horario_pm").mkdir(exist_ok=True); H.to_parquet(PRO / reg / "horario_pm" / f"{a}.parquet", index=False)
        nodos_pm = H.groupby("dev").agg(ex=("excluido", "first"), mot=("motivo_exclusion", "first"))
        r = dict(region=reg, año=a, nodos_meteo=K, excl_interior=int(devs.interior_sospecha.sum()), excl_pocos_dias=int(((devs.dias_con_datos < 14) & ~devs.interior_sospecha).sum()),
                 excl_fuera=int((devs.fuera_region & ~devs.interior_sospecha & (devs.dias_con_datos >= 14)).sum()), movidos_200m=int((devs.movido_m > 200).sum()),
                 nodos_pm=len(nodos_pm), nodos_pm_validos=int((~nodos_pm.ex).sum()), nodos_pm_sin_meteo=int((nodos_pm.mot == "sin sensor de T/HR en el nodo").sum()),
                 horas_pm_validas=int((~H.excluido).sum()), cobertura_mediana=round(float(devs.cobertura.median()), 3), dwd_estaciones=int(dw.notna().any().sum()))
        resumen.append(r); L(r)
    nueva = pd.concat(auds, ignore_index=True); fa = PRO / reg / "auditoria_anual.parquet"
    if fa.exists(): vieja = pd.read_parquet(fa); nueva = pd.concat([vieja[~vieja["año"].isin(list(ANIOS[reg]))], nueva], ignore_index=True)
    nueva.to_parquet(fa, index=False)
pd.DataFrame(resumen).to_csv(PRO / "auditoria_resumen_conf.csv", index=False); L("FIN")
