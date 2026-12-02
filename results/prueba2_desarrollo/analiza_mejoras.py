"""EXPLORATORIO · análisis de las cuatro mejoras propuestas tras la prueba 2 (congeladas con la selección de Stuttgart; evaluadas como el protocolo).
Mismos estadísticos que los análisis registrados y exploratorios previos; sin corrección de Holm. Ejecutar desde results/.
  A  arbol_global_res frente al árbol global, CelLIA árbol, jerárquico y el FL registrado (por estación, enmienda 2, 3 semillas).
  B  19_cusum_residuo frente a CUSUM, z MAD, CelLIA por órgano, votación y HGB: por evento (bootstrap por sensor) y métricas agregadas.
  R  E7 (w congelada) frente a IDW, kriging y la LKC: llegadas reales emparejadas por sensor; celdas pseudo-vacías.
  C  cellia_rep frente a FedRep, Ditto, local, central y CelLIA (+24 h con ICON): por grupo de clientes, media de 3 semillas."""
import glob, json, os, numpy as np, pandas as pd
from scipy.stats import wilcoxon
pd.set_option("display.width", 250); M_ = "prueba2_exploratorio/mejoras"; CJ = json.load(open(f"{M_}/mejoras_congeladas.json", encoding="utf8"))
def boot(d, n=5000):
    rng = np.random.default_rng(3000); return np.percentile([d[rng.integers(len(d), size=len(d))].mean() for _ in range(n)], [2.5, 97.5])
def pw(d):
    try: return wilcoxon(d).pvalue
    except ValueError: return np.nan
# ================= A =================
fa, ma = [], []; MA = pd.DataFrame(columns=["estrategia"])
if os.path.isdir(f"{M_}/A"):
    nf = pd.read_csv("prueba2_evaluacion/A/filas_por_pliegue.csv"); fa, ma = [], []
    def W(f, t):
        b = pd.read_csv(f); ok = set(nf[(nf.trabajo == t) & (nf.filas_eval >= 336)].pliegue)
        return b.groupby(["estrategia", "modelo"])[[c for c in b.columns if c.startswith("pl_") and c[3:] in ok]].mean()
    COMP = [("arbol_global_res|hgb", r) for r in ("arbol_global|hgb", "arbol_cellia|hgb", "arbol_jerarquico|hgb", "fedprox|lineal", "cellia|lineal", "fedprox|mlp", "cellia|mlp")]
    for reg in ("stuttgart", "berlin"):
        for regimen, ts in (("congelado", [f"ev_{reg}_congelado"]), ("anual", [f"ev_{reg}_anual{a}" for a in range(2022, 2026)])):
            M = {}
            for t in ts:
                nuevo = W(f"{M_}/A/{t}/arb_eval.csv", t); viejo = W(f"prueba2_exploratorio/arboles/{t}/arb_eval.csv", t)
                rep = float((nuevo.loc[("arbol_global", "hgb")] - viejo.loc[("arbol_global", "hgb")]).abs().max())   # control: el árbol global debe reproducirse
                M[t] = pd.concat([nuevo.drop(index=("arbol_global", "hgb")), viejo, W(f"prueba2_evaluacion/A_fl/{t}/fl_eval.csv", t)]); ma.append(dict(region=reg, regimen=regimen, trabajo=t, estrategia="control_reproduccion_global", mae=rep))
            g = lambda k, t: M[t].loc[tuple(k.split("|"))]
            for k in sorted({x for c in COMP for x in c}):
                ma.append(dict(region=reg, regimen=regimen, estrategia=k, mae=pd.concat([g(k, t).rename(t) for t in ts], axis=1).mean(1).mean()))
            for a_, b_ in COMP:
                d = pd.concat([(g(a_, t) - g(b_, t)).rename(t) for t in ts], axis=1).mean(1).dropna().values; lo, hi = boot(d)
                fa.append(dict(bloque="A", region=reg, regimen=regimen, comparacion=f"{a_} − {b_}", n=len(d), dif=d.mean(), ic_lo=lo, ic_hi=hi, mejor_en=int((d < 0).sum()), p=pw(d)))
    MA = pd.DataFrame(ma); print("A · MAE (µg/m³)"); print(MA[MA.estrategia != "control_reproduccion_global"].pivot_table(index="estrategia", columns=["region", "regimen"], values="mae").round(3).to_string())
    print("A · control de reproducción del árbol global (máx. |Δ| por pliegue):", MA[MA.estrategia == "control_reproduccion_global"].mae.max())
# ================= B =================
fb = []
for reg in ("stuttgart", "berlin"):
    e_n = pd.read_csv(f"{M_}/B/{reg}_congelado/eventos.csv"); e_v = pd.read_csv(f"prueba2_exploratorio/B/{reg}_congelado/eventos.csv"); assert e_n.equals(e_v), "eventos distintos"
    d = pd.concat([pd.read_csv(f) for f in glob.glob(f"prueba2_exploratorio/B/{reg}_congelado/porevento_*.csv")] + [pd.read_csv(f"{M_}/B/{reg}_congelado/porevento_19_cusum_residuo.csv"),
                   pd.read_csv(f"{M_}/B/{reg}_congelado/porevento_03_cusum.csv").assign(familia="03_cusum_ampliado")])
    d = d[d.tipo != "huecos"]; P = d.pivot_table(index=["clase", "tipo", "k", "d0"], columns="familia", values="detectado").reset_index()
    if CJ["B"]["03_cusum"] == {"k": 2.0, "win": 30}: print(f"B · {reg}: control de reproducción de CUSUM (eventos con distinta detección):", int((P["03_cusum"] != P["03_cusum_ampliado"]).sum()))
    for clase in ("fallo", "real"):
        for tipo in [None] + (sorted(d[d.clase == "fallo"].tipo.unique()) if clase == "fallo" else []):
            S = P[(P.clase == clase) & ((P.tipo == tipo) if tipo else True)]
            for r in ("03_cusum_ampliado", "03_cusum", "02_z_mad_propio", "17_cellia_organo", "15_votacion_2de3", "18_hgb_sup"):
                x = S.assign(x=S["19_cusum_residuo"] - S[r]).dropna(subset=["x"]); g = x.groupby("k").x.agg(["sum", "count"]); s, c = g["sum"].values, g["count"].values
                rng = np.random.default_rng(3000); bs = []
                for _ in range(5000): i = rng.integers(len(s), size=len(s)); bs.append(s[i].sum() / c[i].sum())
                fb.append(dict(bloque="B", region=reg, regimen="congelado", comparacion=f"19_cusum_residuo − {r}", clase=clase, tipo=tipo or "todos", n=len(x), sensores=len(s),
                               tasa_A=x["19_cusum_residuo"].mean(), tasa_B=x[r].mean(), dif=x.x.mean(), ic_lo=np.percentile(bs, 2.5), ic_hi=np.percentile(bs, 97.5)))
ag = []
for f in glob.glob(f"{M_}/B/*/B_busqueda.csv"):
    t = os.path.basename(os.path.dirname(f)); nuevo = pd.read_csv(f); viejo = pd.read_csv(f"prueba2_evaluacion/B/{t}/B_busqueda.csv")
    for x in pd.concat([nuevo.replace({"familia": {"03_cusum": "03_cusum_ampliado"}}), viejo]).itertuples(): ag.append(dict(trabajo=t, region=t.split("_")[0], regimen="congelado" if "congelado" in t else "anual", familia=x.familia,
                                                                                                         recall_5=x.recall_5, real_marcado_5=x.real_marcado_5, auc_fallo_vs_real=x.auc_fallo_vs_real))
AG = pd.DataFrame(ag).groupby(["region", "regimen", "familia"])[["recall_5", "real_marcado_5", "auc_fallo_vs_real"]].mean()
print("B · métricas agregadas (anual = media de 2022–2025)"); print(AG.unstack(["region", "regimen"]).round(3).to_string())
# ================= R =================
fr, pr = [], []
for f in glob.glob(f"{M_}/R/*/R_busqueda.csv"):
    t = os.path.basename(os.path.dirname(f)); reg, res, rg = t.split("_"); b = pd.read_csv(f)
    for x in b.itertuples():
        nom = x.estimador
        if nom.startswith("E7"):
            if json.loads(x.config) != CJ["R"][f"{res}|{nom}"]: continue   # solo la w congelada
        pr.append(dict(region=reg, res=res, regimen="anual" if rg.startswith("anual") else rg, estimador=nom, mae_pseudo=x.mae_pseudo))
        for dev, e in (json.loads(x.por_llegada) if isinstance(x.por_llegada, str) else {}).items():
            fr.append(dict(region=reg, res=res, regimen="anual" if rg.startswith("anual") else rg, estimador=nom, dev=dev, e=e))
PR = pd.DataFrame(pr); print("R · celdas pseudo-vacías (MAE log)"); print(PR.groupby(["region", "res", "regimen", "estimador"]).mae_pseudo.mean().unstack("estimador").round(4).to_string())
for (reg, res, rg), g in pd.DataFrame(fr).groupby(["region", "res", "regimen"]):
    Wd = g.pivot_table(index="dev", columns="estimador", values="e")
    for a_ in ("E7_E6_mas_idw", "E7_E5_mas_idw"):
        for b_ in ("E1_idw", "E2_kriging", "E5_lkc_cellia", "E6_lkc_sin_organo"):
            if a_[3:5] == b_[:2]: pass
            d = (Wd[a_] - Wd[b_]).dropna().values
            if len(d) < 5: continue
            lo, hi = boot(d, 3000); fr_ = dict(bloque="R", region=reg, regimen=rg, comparacion=f"{res} {a_} − {b_}", n=len(d), dif=d.mean(), ic_lo=lo, ic_hi=hi, mejor_en=int((d < 0).sum()), p=pw(d))
            fb.append(fr_)
# ================= C =================
G5 = [f"g{q}" for q in range(5)]
for reg in ("stuttgart", "berlin"):
    n_ = pd.read_csv(f"{M_}/C/c24_{reg}/eval_C.csv"); v_ = pd.read_csv(f"prueba2_evaluacion/C/c24_{reg}/eval_C.csv")
    Mc = pd.concat([n_, v_]).groupby(["conj", "estrategia", "modelo"])[G5 + ["mae"]].mean()
    print(f"C +24 h · {reg} (MAE °C, media de 3 semillas)"); print(Mc["mae"].unstack("estrategia").round(3).to_string())
    for (cj, mo) in sorted({(a, c) for a, _, c in Mc.index}):
        if (cj, "cellia_rep", mo) not in Mc.index: continue
        for r in ("fedrep", "ditto", "local", "central", "cellia", "cellia_lkc", "fedavg"):
            for mo_r in ("lineal", "mlp"):
                if (cj, r, mo_r) not in Mc.index: continue
                d = (Mc.loc[(cj, "cellia_rep", mo), G5] - Mc.loc[(cj, r, mo_r), G5]).values.astype(float)
                fb.append(dict(bloque="C", region=reg, regimen="2025", comparacion=f"{cj} cellia_rep|{mo} − {r}|{mo_r}", n=5, dif=d.mean(), ic_lo=d.min(), ic_hi=d.max(), mejor_en=int((d < 0).sum()), p=np.nan))
R = pd.concat([pd.DataFrame(fa), pd.DataFrame(fb)], ignore_index=True); R.to_csv(f"{M_}/analisis_mejoras.csv", index=False); MA.to_csv(f"{M_}/mae_A.csv", index=False)
for b_, g in R.groupby("bloque"): print(f"\n===== {b_} ====="); print(g.dropna(axis=1, how="all").round(4).to_string(index=False))
