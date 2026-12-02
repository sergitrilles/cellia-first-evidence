"""Análisis de la evaluación del bloque R (H-R1, H-R2, H-R3). Llegadas: emparejado por sensor llegado (bootstrap, Wilcoxon, Holm por región).
Régimen anual: se juntan las llegadas de 2022–2025 (cada llegada aparece en su año). Celdas pseudo-vacías: media de 2022–2025."""
import sys, glob, json, os, numpy as np, pandas as pd
from scipy.stats import wilcoxon
D = sys.argv[1]; filas = []; ps = []
for f in glob.glob(f"{D}/*/R_busqueda.csv"):
    t = os.path.basename(os.path.dirname(f)); reg, res, rg = t.split("_"); b = pd.read_csv(f)
    for _, r in b.iterrows():
        ps.append(dict(region=reg, res=res, regimen=rg, estimador=r.estimador, mae_pseudo=r.mae_pseudo, anom_pseudo=r.anom_pseudo))
        pl = json.loads(r.por_llegada) if isinstance(r.por_llegada, str) else {}
        for dev, e in pl.items(): filas.append(dict(region=reg, res=res, regimen="anual" if rg.startswith("anual") else rg, estimador=r.estimador, dev=dev, e=e))
L = pd.DataFrame(filas); P = pd.DataFrame(ps); P["regimen"] = np.where(P.regimen.str.startswith("anual"), "anual", P.regimen)
print("celdas pseudo-vacías (MAE log, media 2022–2025):"); print(P.groupby(["region", "res", "regimen", "estimador"]).mae_pseudo.mean().unstack("estimador").round(4).to_string())
out = []
for (reg, res, rg), g in L.groupby(["region", "res", "regimen"]):
    W = g.pivot_table(index="dev", columns="estimador", values="e")
    for h, a, b_ in (("H-R1/2 kriging", "E5_lkc_cellia", "E2_kriging"), ("H-R1 IDW", "E5_lkc_cellia", "E1_idw"), ("H-R3 órgano", "E5_lkc_cellia", "E6_lkc_sin_organo"), ("órgano solo vs región", "E4_organo", "E0_region")):
        d = (W[a] - W[b_]).dropna().values
        if len(d) < 5: continue
        rng = np.random.default_rng(3000); bs = np.array([d[rng.integers(len(d), size=len(d))].mean() for _ in range(3000)])
        out.append(dict(region=reg, res=res, regimen=rg, prueba=h, llegadas=len(d), mae_A=W[a].mean(), mae_B=W[b_].mean(), dif=d.mean(), ic_lo=np.percentile(bs, 2.5), ic_hi=np.percentile(bs, 97.5), mejora_en=int((d < 0).sum()), p=wilcoxon(d).pvalue))
O = pd.DataFrame(out)
for k, g in O.groupby("region"):
    o = np.argsort(g.p.values); adj = np.empty(len(g)); m = 0
    for i, j in enumerate(o): m = max(m, (len(g) - i) * g.p.values[j]); adj[j] = min(1, m)
    O.loc[g.index, "p_holm"] = adj
pd.set_option("display.width", 220); print("\nllegadas reales 2022–2025 (emparejado por sensor):"); print(O.round(4).to_string(index=False)); O.to_csv(f"{D}/analisis_eval_R.csv", index=False)
