"""EXPLORATORIO (posterior al registro). Árboles federados en el bloque A: CelLIA con árboles frente al árbol global, al jerárquico y a sí mismo sin
sinapsis (α = 0), y frente al FL registrado (FedProx y CelLIA, lineal y MLP). Media de 3 semillas por estación, enmienda 2 (≥ 336 filas);
régimen anual agregado por estación sobre 2022–2025. IC 95 % por bootstrap de estaciones (semilla 3000) y Wilcoxon, sin Holm."""
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
nf = pd.read_csv("prueba2_evaluacion/A/filas_por_pliegue.csv"); filas = []; mae = []
def W(f, t):
    b = pd.read_csv(f); ok = set(nf[(nf.trabajo == t) & (nf.filas_eval >= 336)].pliegue)
    return b.groupby(["estrategia", "modelo"])[[c for c in b.columns if c.startswith("pl_") and c[3:] in ok]].mean()
COMP = [("arbol_cellia|hgb", r) for r in ("arbol_global|hgb", "arbol_jerarquico|hgb", "arbol_cellia_sin_sinapsis|hgb", "fedprox|lineal", "fedprox|mlp", "cellia|lineal", "cellia|mlp")] + \
       [("arbol_global|hgb", r) for r in ("fedprox|lineal", "fedprox|mlp", "central|mlp")]
for reg in ("stuttgart", "berlin"):
    for regimen, ts in (("congelado", [f"ev_{reg}_congelado"]), ("anual", [f"ev_{reg}_anual{a}" for a in range(2022, 2026)])):
        M = {t: pd.concat([W(f"prueba2_exploratorio/arboles/{t}/arb_eval.csv", t), W(f"prueba2_evaluacion/A_fl/{t}/fl_eval.csv", t)]) for t in ts}
        g = lambda k, t: M[t].loc[tuple(k.split("|"))]
        for k in ("arbol_cellia|hgb", "arbol_cellia_sin_sinapsis|hgb", "arbol_global|hgb", "arbol_jerarquico|hgb", "fedprox|lineal", "fedprox|mlp", "cellia|lineal", "cellia|mlp", "central|mlp"):
            mae.append(dict(region=reg, regimen=regimen, estrategia=k, mae=pd.concat([g(k, t).rename(t) for t in ts], axis=1).mean(1).mean()))
        for a_, b_ in COMP:
            d = pd.concat([(g(a_, t) - g(b_, t)).rename(t) for t in ts], axis=1).mean(1).dropna().values
            rng = np.random.default_rng(3000); bs = [d[rng.integers(len(d), size=len(d))].mean() for _ in range(5000)]
            filas.append(dict(region=reg, regimen=regimen, comparacion=f"{a_} − {b_}", n=len(d), dif=d.mean(), ic_lo=np.percentile(bs, 2.5), ic_hi=np.percentile(bs, 97.5), mejor_en=int((d < 0).sum()), p=wilcoxon(d).pvalue))
R = pd.DataFrame(filas); pd.set_option("display.width", 220); print(R.round(3).to_string(index=False)); R.to_csv("prueba2_exploratorio/arboles/analisis_arboles.csv", index=False)
print(pd.DataFrame(mae).pivot_table(index="estrategia", columns=["region", "regimen"], values="mae").round(3).to_string())
