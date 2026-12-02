"""Recalcula el entorno de TODOS los nodos PM con la misma función de rásteres (antes 26 nodos sin entorno se rellenaban con la mediana)."""
import sys, numpy as np, pandas as pd
sys.argv = [sys.argv[0], sys.argv[1]] + sys.argv[2:]
P, CIN, COUT = sys.argv[1], sys.argv[2], sys.argv[3]
import importlib.util; spec = importlib.util.spec_from_file_location("ot", "organos_territoriales.py")
src = open("organos_territoriales.py", encoding="utf8").read().split("def sensores")[0]
ns = {}; exec(src.replace("R = Path(sys.argv[1])", "R = Path(r'%s')" % P), ns)
z = dict(np.load(CIN)); nodes = z["nodes"]
pos = pd.read_parquet(f"{P}/data/processed/minimo_v2/horario.parquet", columns=["dev", "lat", "lon"]).drop_duplicates("dev").set_index("dev").loc[nodes]
Rr = ns["rasters"]("stuttgart"); d = pd.read_parquet(f"{P}/data/processed/minimo_v2/dispositivos.parquet").set_index("dev").reindex(nodes)
for rad in (150, 300, 500, 1000):
    e = ns["entorno"](Rr, pos.lat.values, pos.lon.values, rad); ok = d.elev.notna().values
    print(rad, {c: round(float(np.corrcoef(e[c][ok], d[c][ok])[0, 1]), 3) for c in ("elev", "uso_urbano", "uso_arbolado", "tpi")})
RAD = int(sys.argv[4]); e = ns["entorno"](Rr, pos.lat.values, pos.lon.values, RAD)
est = lambda a: ((a - a.mean(0)) / a.std(0)).values
z["env3"] = est(e[["uso_urbano", "uso_arbolado", "elev"]]); z["env8"] = est(e[["uso_urbano", "uso_arbolado", "elev", "tpi", "uso_herbaceo", "uso_cultivo", "uso_agua"]])
print("dup filas env3:", pd.DataFrame(z["env3"]).round(6).duplicated().sum())
np.savez_compressed(COUT, **z)
