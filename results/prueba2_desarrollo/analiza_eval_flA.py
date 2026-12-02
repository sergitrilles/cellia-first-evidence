"""Análisis de H-A3 (CelLIA federado frente a la mejor federada estándar) en la evaluación. Media de las 3 semillas por estación;
enmienda 2 aplicada (estaciones con ≥336 filas de evaluación en el año). Wilcoxon por estación con Holm; IC por bootstrap de estaciones."""
import sys, glob, numpy as np, pandas as pd
from scipy.stats import wilcoxon
D = sys.argv[1]; nf = pd.read_csv(sys.argv[2]); filas = []
for f in sorted(glob.glob(f"{D}/*/fl_eval.csv")):
    t = f.replace("\\", "/").split("/")[-2]; b = pd.read_csv(f); pl = [c for c in b.columns if c.startswith("pl_")]
    ok = set(nf[(nf.trabajo == t) & (nf.filas_eval >= 336)].pliegue); pl = [c for c in pl if c[3:] in ok]
    W = b.groupby(["estrategia", "modelo"])[pl].mean()
    for mod in ("lineal", "mlp"):
        for r in ("fedavg", "fedprox", "jerarquico", "central", "local_vecino"):
            d = (W.loc[("cellia", mod)] - W.loc[(r, mod)]).dropna().values; rng = np.random.default_rng(3000); bs = np.array([d[rng.integers(len(d), size=len(d))].mean() for _ in range(5000)])
            filas.append(dict(trabajo=t, modelo=mod, frente_a=r, n=len(d), mae_cellia=W.loc[("cellia", mod)].mean(), mae_otro=W.loc[(r, mod)].mean(), dif=d.mean(), ic_lo=np.percentile(bs, 2.5), ic_hi=np.percentile(bs, 97.5), mejora_en=int((d < 0).sum()), p=wilcoxon(d).pvalue if len(d) >= 5 else np.nan))
R = pd.DataFrame(filas)
def holm(p):
    o = np.argsort(p); adj = np.empty(len(p)); r = 0
    for i, j in enumerate(o): r = max(r, (len(p) - i) * p[j]); adj[j] = min(1, r)
    return adj
R["p_holm"] = np.nan
for k, g in R.groupby(["trabajo"]): R.loc[g.index, "p_holm"] = holm(g.p.fillna(1).values)
pd.set_option("display.width", 220); print(R.round(4).to_string(index=False)); R.to_csv(f"{D}/analisis_eval_flA.csv", index=False)
M = pd.concat([pd.read_csv(f).assign(trabajo=f.replace("\\", "/").split("/")[-2]) for f in glob.glob(f"{D}/*/fl_eval.csv")])
print(M.groupby(["trabajo", "modelo", "estrategia"]).mae.mean().unstack("estrategia").round(3).to_string())
