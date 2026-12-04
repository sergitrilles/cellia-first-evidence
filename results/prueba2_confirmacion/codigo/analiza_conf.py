"""CONFIRMACIÓN · contraste de las predicciones P1–P11 (docs/registro_confirmacion.md, §3 y enmienda 2). Ejecutar desde results/.
Unidades: F = Fráncfort (congelado y anual 2022–2025, agregado por estación/sensor como en Berlín); T = anual2026 en Stuttgart, Berlín y Fráncfort.
Estadísticos idénticos a los de la evaluación y de E1–E4: bootstrap (semilla 3000; 5000 réplicas en A y B, 3000 en R) y Wilcoxon;
A por estación (enmienda 2: ≥ 336 filas de evaluación), B por evento con conglomerados por sensor, R por sensor en llegadas reales, C por grupo.
Holm sobre los p de Wilcoxon de las predicciones direccionales con p (P2, P4, P6, P7, P8), por separado en F y en T."""
import glob, json, os, numpy as np, pandas as pd
from scipy.stats import wilcoxon
UN = os.environ.get("CONF_UNIDADES", "F,T").split(",")   # enmienda 3: unidades que se analizan (por defecto, las dos)
sel = lambda d: {k: v for k, v in d.items() if k in UN}
pd.set_option("display.width", 250); E = "prueba2_confirmacion/eval"; CJ = json.load(open("prueba2_exploratorio/mejoras/mejoras_congeladas.json", encoding="utf8"))
nf = pd.read_csv(f"{E}/A/filas_por_pliegue.csv")
def boot(d, n=5000):
    rng = np.random.default_rng(3000); return np.percentile([d[rng.integers(len(d), size=len(d))].mean() for _ in range(n)], [2.5, 97.5])
def pw(d):
    try: return float(wilcoxon(d).pvalue)
    except ValueError: return np.nan
UNI = {"F": [("frankfurt", "congelado", ["ev_frankfurt_congelado"]), ("frankfurt", "anual", [f"ev_frankfurt_anual{a}" for a in range(2022, 2026)])],
       "T": [(r, "anual2026", [f"ev26_{r}_anual2026"]) for r in ("stuttgart", "berlin", "frankfurt")]}
P = []; DESC = []
def registra(pid, uni, reg, regimen, comp, tipo, d, lo, hi, p=np.nan, margen=None, extra=None):
    m = float(np.mean(d))
    if tipo == "no_inferioridad": v = "cumplida" if hi <= margen else "no cumplida"
    else: v = "cumplida" if hi < 0 else ("no cumplida" if lo > 0 else "indeterminada")   # convención: dirección prevista = diferencia negativa
    P.append(dict(pred=pid, unidad=uni, region=reg, regimen=regimen, comparacion=comp, tipo=tipo, n=len(d), dif=m, ic_lo=lo, ic_hi=hi, margen=margen, p=p, valoracion=v, **(extra or {})))
# ================= A =================
def W(f, t):
    b = pd.read_csv(f); ok = set(nf[(nf.trabajo == t) & (nf.filas_eval >= 336)].pliegue)
    return b.groupby(["estrategia", "modelo"])[[c for c in b.columns if c.startswith("pl_") and c[3:] in ok]].mean()
for uni, L in sel(UNI).items():
    for reg, regimen, ts in L:
        M = {t: pd.concat([W(f"{E}/A_fl/{t}/fl_eval.csv", t), W(f"{E}/A_sin/{t}/fl_eval.csv", t).loc[lambda x: x.index.get_level_values(0) == "cellia_sin_sinapsis"],
                           W(f"{E}/A_arb/{t}/arb_eval.csv", t), W(f"{E}/A_res/{t}/arb_eval.csv", t).loc[lambda x: x.index.get_level_values(0) == "arbol_global_res"]]) for t in ts}
        def dif(a_, b_):
            g = lambda k, t: M[t].loc[tuple(k.split("|"))]
            return pd.concat([(g(a_, t) - g(b_, t)).rename(t) for t in ts], axis=1).mean(1).dropna().values
        for k in sorted(set(i for t in ts for i in M[t].index)):
            DESC.append(dict(bloque="A", unidad=uni, region=reg, regimen=regimen, estrategia="|".join(k), mae=pd.concat([M[t].loc[k].rename(t) for t in ts], axis=1).mean(1).mean()))
        d = dif("cellia|lineal", "fedprox|lineal"); lo, hi = boot(d); registra("P1", uni, reg, regimen, "cellia|lineal − fedprox|lineal", "no_inferioridad", d, lo, hi, pw(d), 0.05)
        for mo in ("lineal", "mlp"):
            d = dif(f"cellia|{mo}", f"cellia_sin_sinapsis|{mo}"); lo, hi = boot(d); registra("P2", uni, reg, regimen, f"cellia|{mo} − cellia_sin_sinapsis|{mo}", "direccional", d, lo, hi, pw(d))
        d = dif("arbol_global|hgb", "fedprox|lineal"); lo, hi = boot(d); registra("P3", uni, reg, regimen, "arbol_global − fedprox|lineal", "no_inferioridad", d, lo, hi, pw(d), 0.05)
        if uni == "F":
            d = -dif("arbol_cellia|hgb", "arbol_global|hgb"); lo, hi = boot(d); registra("P4", uni, reg, regimen, "−(arbol_cellia − arbol_global)", "direccional", d, lo, hi, pw(d))
        d = dif("arbol_global_res|hgb", "arbol_global|hgb"); lo, hi = boot(d); registra("P5", uni, reg, regimen, "arbol_global_res − arbol_global", "no_inferioridad", d, lo, hi, pw(d), 0.03)
# ================= B (por evento, conglomerados por sensor) =================
BT = {"F": [("frankfurt", "congelado", ["frankfurt_congelado"]), ("frankfurt", "anual", [f"frankfurt_anual{a}" for a in range(2022, 2026)])],
      "T": [(r, "anual2026", [f"{r}_anual2026"]) for r in ("stuttgart", "berlin", "frankfurt")]}
def bclus(S, a_, b_):
    x = S.assign(x=S[a_] - S[b_]).dropna(subset=["x"]); g = x.groupby(["trab", "k"]).x.agg(["sum", "count"]); s, c = g["sum"].values, g["count"].values
    rng = np.random.default_rng(3000); bs = []
    for _ in range(5000): i = rng.integers(len(s), size=len(s)); bs.append(s[i].sum() / c[i].sum())
    ps = x.groupby(["trab", "k"]).x.mean().values   # p de Wilcoxon sobre las medias por sensor (unidad del conglomerado)
    return x.x.values, np.percentile(bs, 2.5), np.percentile(bs, 97.5), pw(ps), len(s)
for uni, L in sel(BT).items():
    for reg, regimen, ts in L:
        d = pd.concat([pd.read_csv(f).assign(trab=t) for t in ts for f in glob.glob(f"{E}/B/{t}/porevento_*.csv")]); d = d[d.tipo != "huecos"]
        Pv = d.pivot_table(index=["trab", "clase", "tipo", "k", "d0"], columns="familia", values="detectado").reset_index()
        for fam in Pv.columns[5:]:
            for clase in ("fallo", "real"): DESC.append(dict(bloque="B", unidad=uni, region=reg, regimen=regimen, estrategia=fam, clase=clase, tasa=Pv[Pv.clase == clase][fam].mean()))
        x, lo, hi, p, ns = bclus(Pv[Pv.clase == "fallo"], "17_cellia_organo", "03_cusum"); registra("P6", uni, reg, regimen, "17 − 03 (fallos detectados)", "direccional", x, lo, hi, p, extra=dict(sensores=ns))
        x, lo, hi, p, ns = bclus(Pv[Pv.clase == "real"], "19_cusum_residuo", "03_cusum"); registra("P7", uni, reg, regimen, "19 − 03 (cambios reales marcados)", "direccional", x, lo, hi, p, extra=dict(sensores=ns))
# ================= R (llegadas reales por sensor; w congelada) =================
RT = {"F": [("frankfurt", "congelado", ["congelado"]), ("frankfurt", "anual", [f"anual{a}" for a in range(2022, 2026)])],
      "T": [(r, "anual2026", ["anual2026"]) for r in ("stuttgart", "berlin", "frankfurt")]}
for uni, L in sel(RT).items():
    for reg, regimen, rgs in L:
        for res in ("res8", "res9"):
            fr = []; pr = []
            for rg in rgs:
                b = pd.read_csv(f"{E}/R/{reg}_{res}_{rg}/R_busqueda.csv")
                for x in b.itertuples():
                    if x.estimador.startswith("E7") and json.loads(x.config) != CJ["R"][f"{res}|{x.estimador}"]: continue
                    pr.append(dict(estimador=x.estimador, mae_pseudo=x.mae_pseudo))
                    for dev, e in (json.loads(x.por_llegada) if isinstance(x.por_llegada, str) else {}).items(): fr.append(dict(estimador=x.estimador, dev=dev, e=e))
            Wd = pd.DataFrame(fr).pivot_table(index="dev", columns="estimador", values="e")
            for k, g in pd.DataFrame(pr).groupby("estimador"): DESC.append(dict(bloque="R", unidad=uni, region=reg, regimen=regimen, res=res, estrategia=k, mae_pseudo=g.mae_pseudo.mean(), mae_llegadas=Wd[k].mean() if k in Wd else np.nan, llegadas=int(Wd[k].notna().sum()) if k in Wd else 0))
            d = (Wd["E5_lkc_cellia"] - Wd["E2_kriging"]).dropna().values; lo, hi = boot(d, 3000); registra("P8", uni, reg, regimen, f"{res} E5 − E2", "direccional", d, lo, hi, pw(d))
            mejor = min(("E1_idw", "E6_lkc_sin_organo"), key=lambda c: Wd[c].mean())
            d = (Wd["E7_E6_mas_idw"] - Wd[mejor]).dropna().values; lo, hi = boot(d, 3000); registra("P9", uni, reg, regimen, f"{res} E7_E6 − {mejor}", "no_inferioridad", d, lo, hi, pw(d), 0.005)
# ================= C (+24 h con ICON, C4; 5 grupos, media de 3 semillas) =================
G5 = [f"g{q}" for q in range(5)]
for uni, L in sel({"F": [("frankfurt", "2025", "frankfurt")], "T": [(r, "2026", f"{r}_2026") for r in ("stuttgart", "berlin", "frankfurt")]}).items():
    for reg, regimen, t in L:
        Mc = pd.concat([pd.read_csv(f"{E}/C/c24_{t}/eval_C.csv"), pd.read_csv(f"{E}/C/c24mej_{t}/eval_C.csv")]).query("conj == 'C4'").groupby(["estrategia", "modelo"])[G5 + ["mae"]].mean()
        for (es, mo), r in Mc.iterrows(): DESC.append(dict(bloque="C", unidad=uni, region=reg, regimen=regimen, estrategia=f"{es}|{mo}", mae=r.mae))
        ce = min((("cellia", m) for m in ("lineal", "mlp")), key=lambda k: Mc.loc[k, "mae"])
        pe = min(((s, m) for s in ("fedrep", "ditto", "local") for m in ("lineal", "mlp")), key=lambda k: Mc.loc[k, "mae"])
        d = (Mc.loc[pe, G5] - Mc.loc[ce, G5]).values.astype(float)
        P.append(dict(pred="P10", unidad=uni, region=reg, regimen=regimen, comparacion=f"{'|'.join(pe)} − {'|'.join(ce)}", tipo="direccional (5 de 5)", n=5, dif=d.mean(), ic_lo=d.min(), ic_hi=d.max(), mejor_en=int((d < 0).sum()), valoracion="cumplida" if (d < 0).sum() == 5 else ("no cumplida" if (d > 0).sum() >= 3 else "indeterminada")))
        d = np.mean([(Mc.loc[("cellia_rep", m), G5] - Mc.loc[("cellia", m), G5]).values.astype(float) for m in ("lineal", "mlp")], 0)
        P.append(dict(pred="P11", unidad=uni, region=reg, regimen=regimen, comparacion="cellia_rep − cellia (media de lineal y MLP)", tipo="direccional (≥ 4 de 5)", n=5, dif=d.mean(), ic_lo=d.min(), ic_hi=d.max(), mejor_en=int((d < 0).sum()), valoracion="cumplida" if (d < 0).sum() >= 4 else ("no cumplida" if (d > 0).sum() >= 3 else "indeterminada")))
# ================= Holm (direccionales con p, por unidad) =================
R = pd.DataFrame(P); R["p_holm"] = np.nan
for u, g in R[R.pred.isin(["P2", "P4", "P6", "P7", "P8"]) & R.p.notna()].groupby("unidad"):
    o = np.argsort(g.p.values); adj = np.empty(len(g)); m = 0
    for i, j in enumerate(o): m = max(m, (len(g) - i) * g.p.values[j]); adj[j] = min(1, m)
    R.loc[g.index, "p_holm"] = adj
R["valoracion_holm"] = np.where(R.pred.isin(["P2", "P4", "P6", "P7", "P8"]), np.where((R.valoracion == "cumplida") & (R.p_holm < 0.05), "cumplida", np.where(R.valoracion == "cumplida", "cumplida sin Holm", R.valoracion)), R.valoracion)
os.makedirs("prueba2_confirmacion", exist_ok=True); R.to_csv("prueba2_confirmacion/predicciones.csv", index=False); pd.DataFrame(DESC).to_csv("prueba2_confirmacion/descriptivo.csv", index=False)
print(R.drop(columns=[c for c in ("margen",) if c in R]).round(4).to_string(index=False))
print("\nResumen:"); print(R.groupby(["pred", "unidad"]).valoracion_holm.apply(lambda s: ", ".join(f"{k}:{v}" for k, v in s.value_counts().items())).to_string())
