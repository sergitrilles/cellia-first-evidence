"""H-A3 agregado por estación: media de la diferencia CelLIA − rival sobre los 4 años del régimen anual (enmienda 2), Wilcoxon por estación."""
import pandas as pd, numpy as np, glob, os
from scipy.stats import wilcoxon
nf = pd.read_csv("prueba2_evaluacion/A/filas_por_pliegue.csv"); filas = []
for reg in ("berlin", "stuttgart"):
    for mod in ("lineal", "mlp"):
        for r in ("fedprox", "fedavg", "jerarquico", "central"):
            D = []
            for f in glob.glob(f"prueba2_evaluacion/A_fl/ev_{reg}_anual*/fl_eval.csv"):
                t = os.path.basename(os.path.dirname(f)); b = pd.read_csv(f); ok = set(nf[(nf.trabajo == t) & (nf.filas_eval >= 336)].pliegue)
                pl = [c for c in b.columns if c.startswith("pl_") and c[3:] in ok]; W = b.groupby(["estrategia", "modelo"])[pl].mean()
                D.append((W.loc[("cellia", mod)] - W.loc[(r, mod)]).rename(t))
            d = pd.concat(D, axis=1).mean(1).dropna().values; rng = np.random.default_rng(3000); bs = [d[rng.integers(len(d), size=len(d))].mean() for _ in range(5000)]
            filas.append(dict(region=reg, modelo=mod, frente_a=r, estaciones=len(d), dif=d.mean(), ic_lo=np.percentile(bs, 2.5), ic_hi=np.percentile(bs, 97.5), mejora_en=int((d < 0).sum()), p=wilcoxon(d).pvalue))
R = pd.DataFrame(filas); o = np.argsort(R.p.values); adj = np.empty(len(R)); m = 0
for i, j in enumerate(o): m = max(m, (len(R) - i) * R.p.values[j]); adj[j] = min(1, m)
R["p_holm"] = adj; print(R.round(4).to_string(index=False)); R.to_csv("prueba2_evaluacion/A_fl/HA3_agregado_anual.csv", index=False)
