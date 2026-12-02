"""Análisis de la evaluación del bloque A según el protocolo congelado (docs/protocolo_prueba2.md §2):
H-A0 (mejor estrategia frente a IDW de referencias, umbral 10 %), H-A1 (S5 frente a S6), H-A2 (S8 y S3 frente a S1).
Unidad = estación (pliegue). Wilcoxon emparejado con Holm dentro del bloque; IC 95 % por bootstrap de estaciones (semilla 3000).
Uso: python analiza_eval_A.py CARPETA_CON_eval_A_csv"""
import sys, glob, numpy as np, pandas as pd
from scipy.stats import wilcoxon
fs = glob.glob(f"{sys.argv[1]}/*/eval_A.csv"); a = pd.concat([pd.read_csv(f).assign(trabajo=f.replace("\\", "/").split("/")[-2]) for f in fs], ignore_index=True)
a["region"] = a.trabajo.str.split("_").str[1]; a["regimen"] = a.trabajo.str.split("_").str[2]
MINF = int(sys.argv[2]) if len(sys.argv) > 2 else 0   # enmienda 2: filas mínimas de evaluación por pliegue y año (0 = sin la regla)
if MINF:
    nf = pd.read_csv(f"{sys.argv[1]}/filas_por_pliegue.csv"); a = a.merge(nf, on=["trabajo", "pliegue"], how="left"); a = a[a.filas_eval >= MINF]
m = a.groupby(["region", "regimen", "conj", "pliegue"]).mae.mean().reset_index()   # media de HGB y ET, como en la selección
def holm(p):
    o = np.argsort(p); adj = np.empty(len(p)); r = 0
    for i, j in enumerate(o): r = max(r, (len(p) - i) * p[j]); adj[j] = min(1, r)
    return adj
filas = []
for (reg, rg), g in m.groupby(["region", "regimen"]):
    W = g.pivot_table(index="pliegue", columns="conj", values="mae")
    mejor = "S8 +vecinos+órgano+celda"   # la mejor de la SELECCIÓN (plan §18), fijada antes de evaluar: no se elige con la evaluación
    for h, x, y in (("H-A0", mejor, "IDW_referencias"), ("H-A1", "S5 +vecinos+órgano", "S6 +vecinos+región"), ("H-A2", "S8 +vecinos+órgano+celda", "S1 sensor+IDW"), ("H-A2b", "S3 +vecinos", "S1 sensor+IDW")):
        d = (W[x] - W[y]).dropna().values; rng = np.random.default_rng(3000); bs = np.array([d[rng.integers(len(d), size=len(d))].mean() for _ in range(5000)])
        p = wilcoxon(d).pvalue if len(d) >= 5 and np.any(d != 0) else np.nan
        filas.append(dict(region=reg, regimen=rg, hipotesis=h, A=x, B=y, n=len(d), mae_A=W[x].mean(), mae_B=W[y].mean(), dif=d.mean(), dif_pct=100 * d.mean() / W[y].mean(),
                          ic_lo=np.percentile(bs, 2.5), ic_hi=np.percentile(bs, 97.5), mejora_en=int((d < 0).sum()), p=p))
R = pd.DataFrame(filas)
R["p_holm"] = np.nan
for k, g in R.groupby(["region", "regimen"]): R.loc[g.index, "p_holm"] = holm(g.p.fillna(1).values)
pd.set_option("display.width", 250); print(R.round(4).to_string(index=False))
# anual: media de los 4 años por estación
an = m[m.regimen.str.startswith("anual")].groupby(["region", "conj", "pliegue"]).mae.mean().unstack("conj").round(4)
print("\nanual (media de 2022–2025) por región:\n", an.groupby("region").mean().T.round(4).to_string())
R.to_csv(f"{sys.argv[1]}/analisis_eval_A_min{MINF}.csv", index=False)
