"""Pares sensor PM válido – estación UBA con PM2.5, por región y año: distancia y horas coincidentes."""
import sys, numpy as np, pandas as pd
from pathlib import Path
PRO = Path(sys.argv[1]).expanduser() / "data_p2" / "processed"; filas = []; pares = []
for reg in ("stuttgart", "berlin", "frankfurt"):
    u = pd.read_parquet(PRO / reg / "uba_horario.parquet"); u = u[u.pm25.notna()]
    est = u.groupby("codigo").agg(lat=("lat", "first"), lon=("lon", "first"), tipo=("tipo", "first"), entorno=("entorno", "first")).reset_index()
    for a in range(2017, 2027):
        if not (PRO / reg / "horario_pm" / f"{a}.parquet").exists(): continue
        H = pd.read_parquet(PRO / reg / "horario_pm" / f"{a}.parquet", columns=["dev", "hora", "pm25", "excluido", "lat_pm", "lon_pm"])
        H = H[~H.excluido & H.pm25.notna()]; n = H.groupby("dev").agg(lat=("lat_pm", "first"), lon=("lon_pm", "first"))
        ua = u[u.hora.dt.year == a]
        for e in est.itertuples():
            d = np.hypot((n.lat - e.lat) * 111.32, (n.lon - e.lon) * 111.32 * np.cos(np.radians(e.lat)))
            for dev, dk in d[d < 3].items():
                hs = H[H.dev == dev][["hora"]].merge(ua[ua.codigo == e.codigo][["hora"]], on="hora")
                pares.append(dict(region=reg, año=a, estacion=e.codigo, tipo=e.tipo, entorno=e.entorno, dev=dev, dist_km=round(float(dk), 3), horas=len(hs)))
P = pd.DataFrame(pares); P = P[P.horas >= 24 * 14]; P.to_csv(PRO / "pares_uba_conf.csv", index=False)
for c, lim in (("300m", .3), ("1km", 1), ("3km", 3)):
    q = P[P.dist_km < lim]
    print(c, q.groupby(["region", "año"]).agg(estaciones=("estacion", "nunique"), sensores=("dev", "nunique"), horas=("horas", "sum")).unstack(0).to_string(), "\n")
print(P.groupby(["region", "tipo", "entorno"]).estacion.nunique())
