"""EXPLORATORIO (posterior al registro). Ablación de las sinapsis en el bloque A federado: CelLIA frente a CelLIA con alfa = 0
(mismos órganos, sin mezcla entre órganos). Media de 3 semillas por estación, enmienda 2; régimen anual agregado sobre 4 años.
También: reproducibilidad de CelLIA frente a la evaluación registrada y CelLIA sin sinapsis frente a FedProx/FedAvg/jerárquico."""
import glob, os, numpy as np, pandas as pd
from scipy.stats import wilcoxon
nf = pd.read_csv("prueba2_evaluacion/A/filas_por_pliegue.csv"); filas = []
def W(base, t):
    b = pd.read_csv(f"{base}/{t}/fl_eval.csv"); ok = set(nf[(nf.trabajo == t) & (nf.filas_eval >= 336)].pliegue)
    return b.groupby(["estrategia", "modelo"])[[c for c in b.columns if c.startswith("pl_") and c[3:] in ok]].mean()
for reg in ("stuttgart", "berlin"):
    for regimen, ts in (("congelado", [f"ev_{reg}_congelado"]), ("anual", [f"ev_{reg}_anual{a}" for a in range(2022, 2026)])):
        for mod in ("lineal", "mlp"):
            for a_, b_ in (("cellia", "cellia_sin_sinapsis"), ("cellia_reg", "cellia_nuevo"), ("cellia_sin_sinapsis", "fedprox"), ("cellia_sin_sinapsis", "fedavg"), ("cellia_sin_sinapsis", "jerarquico")):
                D = []
                for t in ts:
                    E, Rg = W("prueba2_exploratorio/sinapsis", t), W("prueba2_evaluacion/A_fl", t)
                    g = lambda k: Rg.loc[("cellia", mod)] if k == "cellia_reg" else (E.loc[("cellia", mod)] if k == "cellia_nuevo" else (E.loc[(k, mod)] if (k, mod) in E.index else Rg.loc[(k, mod)]))
                    D.append((g(a_) - g(b_)).rename(t))
                d = pd.concat(D, axis=1).mean(1).dropna().values; rng = np.random.default_rng(3000); bs = [d[rng.integers(len(d), size=len(d))].mean() for _ in range(5000)]
                filas.append(dict(region=reg, regimen=regimen, modelo=mod, comparacion=f"{a_} − {b_}", n=len(d), dif=d.mean(), ic_lo=np.percentile(bs, 2.5), ic_hi=np.percentile(bs, 97.5),
                                  mejor_en=int((d < 0).sum()), p=wilcoxon(d).pvalue if np.any(d != 0) else 1.0))
R = pd.DataFrame(filas); pd.set_option("display.width", 220); print(R.round(4).to_string(index=False)); os.makedirs("prueba2_exploratorio", exist_ok=True); R.to_csv("prueba2_exploratorio/sinapsis/analisis_sinapsis.csv", index=False)
