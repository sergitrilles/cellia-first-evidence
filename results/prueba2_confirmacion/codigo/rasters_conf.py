"""CONFIRMACIÓN · rásteres de entorno de Fráncfort con la MISMA función que Berlín (organos_territoriales.py → rasters(): Copernicus DEM GLO-30
a 1″ y ESA WorldCover 2021 v200 a 1/3000°, recorte de la región + 0,03° de margen). Uso: python rasters_conf.py RAIZ"""
import sys, math, numpy as np
from pathlib import Path
R = Path(sys.argv[1]); r = dict(lat_min=49.835, lat_max=50.385, lon_min=8.25, lon_max=9.11)
f = R / "data" / "raw" / "entorno" / "rasters_frankfurt.npz"
import rasterio; from rasterio.windows import from_bounds; from rasterio.enums import Resampling
m = 0.03; la0, la1, lo0, lo1 = r["lat_min"] - m, r["lat_max"] + m, r["lon_min"] - m, r["lon_max"] + m
pe = 1 / 3600; ny, nx = int(round((la1 - la0) / pe)), int(round((lo1 - lo0) / pe)); dem = np.full((ny, nx), np.nan, np.float32)
pc = 1 / 3000; my, mx = int(round((la1 - la0) / pc)), int(round((lo1 - lo0) / pc)); cob = np.zeros((my, mx), np.uint8)
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", AWS_NO_SIGN_REQUEST="YES", GDAL_HTTP_TIMEOUT="120"):
    for la in range(int(math.floor(la0)), int(math.floor(la1)) + 1):
        for lo in range(int(math.floor(lo0)), int(math.floor(lo1)) + 1):
            n = f"Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM"
            with rasterio.open(f"https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif") as ds:
                a0, a1, b0, b1 = max(la0, la), min(la1, la + 1), max(lo0, lo), min(lo1, lo + 1)
                i0, i1 = int(round((la1 - a1) / pe)), int(round((la1 - a0) / pe)); j0, j1 = int(round((b0 - lo0) / pe)), int(round((b1 - lo0) / pe))
                dem[i0:i1, j0:j1] = ds.read(1, window=from_bounds(b0, a0, b1, a1, ds.transform), out_shape=(i1 - i0, j1 - j0), resampling=Resampling.bilinear)
    for lo in sorted({int(math.floor(lo0 / 3) * 3), int(math.floor(lo1 / 3) * 3)}):
        la = int(math.floor(la0 / 3) * 3)
        with rasterio.open(f"https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N{la:02d}E{lo:03d}_Map.tif") as ds:
            b0, b1 = max(lo0, lo), min(lo1, lo + 3)
            if b1 <= b0: continue
            j0, j1 = int(round((b0 - lo0) / pc)), int(round((b1 - lo0) / pc))
            cob[:, j0:j1] = ds.read(1, window=from_bounds(b0, la0, b1, la1, ds.transform), out_shape=(my, j1 - j0), resampling=Resampling.nearest)
np.savez_compressed(f, dem=dem, cob=cob, ext=np.array([la0, la1, lo0, lo1]))
print("DEM", dem.shape, "NaN", float(np.isnan(dem).mean()), "rango", float(np.nanmin(dem)), float(np.nanmax(dem)))
print("cobertura", cob.shape, {int(k): round(float(v), 3) for k, v in zip(*np.unique(cob, return_counts=True)) if v / cob.size > 0.005} if False else {int(k): round(float((cob == k).mean()), 3) for k in np.unique(cob)})
