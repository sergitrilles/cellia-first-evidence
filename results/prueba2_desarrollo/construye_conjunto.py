"""Prueba 2 · conjunto de trabajo con el MISMO formato que data/processed/minimo_v2 (horario, dispositivos, auditoria_dispositivos, pm_pares),
para que las búsquedas lo lean sin cambios. Aplica la auditoría anual: se eliminan las filas de los nodos en los años en que están excluidos.
Pares: cada sensor con su estación de PM2.5 más cercana a < 1,5 km (regla de la prueba 1), por posición mediana del periodo.
Uso: python construye_conjunto.py RAIZ REGION AÑO_INI AÑO_FIN NOMBRE RASTERS.npz"""
import sys, math, numpy as np, pandas as pd, h3
from pathlib import Path
from scipy.ndimage import uniform_filter
RAIZ, REG, A0, A1, NOM, FR = Path(sys.argv[1]).expanduser(), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
PRO = RAIZ / "data_p2" / "processed"; OUT = PRO / NOM; OUT.mkdir(parents=True, exist_ok=True)
H = []
for a in range(A0, A1 + 1):
    x = pd.read_parquet(PRO / REG / "horario_pm" / f"{a}.parquet"); x = x[~x.excluido]
    H.append(x[["dev", "hora", "pm25", "pm10", "temp", "hum", "lat_pm", "lon_pm"]].rename(columns={"lat_pm": "lat", "lon_pm": "lon"}))
H = pd.concat(H, ignore_index=True); H["red"] = "SC"
u = pd.read_parquet(PRO / REG / "uba_horario.parquet"); u = u[(u.hora.dt.year >= A0) & (u.hora.dt.year <= A1)]
U = u.assign(dev="UBA-" + u.codigo, red="UBA")[["dev", "red", "hora", "pm25", "pm10", "lat", "lon"]]
HO = pd.concat([H, U], ignore_index=True)
for c in ("pm25", "pm10", "temp", "hum"): HO[c] = HO[c].astype("float32")
HO.to_parquet(OUT / "horario.parquet", index=False)
# dispositivos: posición mediana del periodo y entorno con la misma función de rásteres (radio 300 m, como la prueba 1)
pos = H.groupby("dev").agg(lat=("lat", "median"), lon=("lon", "median"), horas=("pm25", "size")).reset_index()
Rr = dict(np.load(FR)); dem, cob = Rr["dem"], Rr["cob"]; la0, la1, lo0, lo1 = Rr["ext"]; coslat = math.cos(math.radians((la0 + la1) / 2)); ny, nx = dem.shape; py = 111320 / 3600
demf = np.nan_to_num(dem, nan=float(np.nanmean(dem))); k1 = int(round(1000 / py)) * 2 + 1; tpi = demf - uniform_filter(demf, size=(k1, int(k1 / coslat)))
gy, gx = np.gradient(demf, py, py * coslat); pend = np.degrees(np.arctan(np.hypot(gx, gy)))
kr = max(1, int(round(300 / py))); sua = lambda a_: uniform_filter(a_, size=(2 * kr + 1, max(1, int((2 * kr + 1) / coslat))))
iy = np.clip(((la1 - pos.lat.values) * 3600).astype(int), 0, ny - 1); ix = np.clip(((pos.lon.values - lo0) * 3600).astype(int), 0, nx - 1)
pos["elev"], pos["tpi"], pos["pendiente"] = sua(demf)[iy, ix], sua(tpi)[iy, ix], sua(pend)[iy, ix]
my, mx = cob.shape; kc = max(1, int(round(300 / (111320 / 3000)))); jy = np.clip(((la1 - pos.lat.values) * 3000).astype(int), 0, my - 1); jx = np.clip(((pos.lon.values - lo0) * 3000).astype(int), 0, mx - 1)
for nombre, cods in dict(urbano=[50], arbolado=[10], herbaceo=[20, 30, 90, 100], cultivo=[40], agua=[80]).items():
    pos["uso_" + nombre] = uniform_filter(np.isin(cob, cods).astype(np.float32), size=(2 * kc + 1, max(1, int((2 * kc + 1) / coslat))))[jy, jx]
for r in (6, 7, 8, 9): pos[f"h3_{r}"] = [h3.latlng_to_cell(a_, b_, r) for a_, b_ in zip(pos.lat, pos.lon)]
pos["red"] = "SC"; pos.to_parquet(OUT / "dispositivos.parquet", index=False)
pos.assign(excluido=False, motivo_exclusion="")[["dev", "red", "lat", "lon", "excluido", "motivo_exclusion"]].to_parquet(OUT / "auditoria_dispositivos.parquet", index=False)
# pares con la estación de PM2.5 más cercana a < 1,5 km
ub = U[U.pm25.notna()].groupby("dev").agg(lat=("lat", "first"), lon=("lon", "first")).reset_index(); P = []
for _, e in ub.iterrows():
    d = np.hypot((pos.lat - e.lat) * 111.32, (pos.lon - e.lon) * 111.32 * np.cos(np.radians(e.lat)))
    for j in np.flatnonzero(d.values < 1.5): P.append((e.dev, pos.dev.iloc[j], float(d.iloc[j])))
P = pd.DataFrame(P, columns=["ref", "sc", "dist_km"]); P.to_parquet(OUT / "pm_pares.parquet", index=False)
print(NOM, "filas", len(HO), "nodos", len(pos), "estaciones PM2.5", len(ub), "pares <1,5 km", len(P), "sensores emparejados", P.sc.nunique(), "<300 m", int((P.dist_km < .3).sum()))
