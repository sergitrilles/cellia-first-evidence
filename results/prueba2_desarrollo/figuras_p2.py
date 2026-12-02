"""Figuras de la evaluación de la prueba 2 (figures/prueba2/). CelLIA en azul (serie 1), rivales en gris; referencias en línea discontinua."""
import os, json, glob, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); E = f"{R}/results/prueba2_evaluacion"; F = f"{R}/figures/prueba2"; os.makedirs(F, exist_ok=True)
AZUL, NAR, GRIS, TXT, TX2 = "#2a78d6", "#eb6834", "#9a9893", "#0b0b0b", "#52514e"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#c9c7c0", "axes.labelcolor": TX2, "xtick.color": TX2, "ytick.color": TX2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#ecebe7", "grid.linewidth": 0.8, "axes.axisbelow": True, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb"})
def guarda(fig, n): fig.savefig(f"{F}/{n}.png", dpi=170, bbox_inches="tight"); plt.close(fig); print(n)
# 1 · Bloque A: ablación (media anual 2022–2025, enmienda 2)
a = pd.concat([pd.read_csv(f).assign(t=os.path.basename(os.path.dirname(f))) for f in glob.glob(f"{E}/A/*/eval_A.csv")])
nf = pd.read_csv(f"{E}/A/filas_por_pliegue.csv").rename(columns={"trabajo": "t"}); a = a.merge(nf, on=["t", "pliegue"]); a = a[(a.filas_eval >= 336) & a.t.str.contains("anual")]
a["region"] = a.t.str.split("_").str[1]; m = a.groupby(["region", "conj", "pliegue"]).mae.mean().groupby(["region", "conj"]).mean().unstack(0)
fig, ax = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True)
orden = [c for c in m.index if c != "IDW_referencias"]
for i, reg in enumerate(("stuttgart", "berlin")):
    v = m.loc[orden, reg]; col = [AZUL if ("órgano" in c) else GRIS for c in orden]
    ax[i].barh(range(len(orden)), v.values, color=col, height=0.6); ax[i].axvline(m.loc["IDW_referencias", reg], ls="--", color=NAR, lw=1.5)
    ax[i].text(m.loc["IDW_referencias", reg], len(orden) - 0.3, " IDW de referencias", color=TXT, fontsize=8, va="bottom")
    ax[i].set_xlim(v.min() * 0.94, max(v.max(), m.loc["IDW_referencias", reg]) * 1.02); ax[i].set_title(reg.capitalize(), color=TXT, loc="left"); ax[i].set_xlabel("MAE (µg/m³)")
ax[0].set_yticks(range(len(orden))); ax[0].set_yticklabels(orden)
fig.subplots_adjust(top=0.84); fig.suptitle("Bloque A · calibración PM2,5: ablación del contexto (reentrenamiento anual, 2022–2025). Azul: incluye el órgano", x=0.01, ha="left", color=TXT, fontsize=10); guarda(fig, "A_ablacion")
# 2 · Bloque A federado: CelLIA − rival, IC 95 % por bootstrap de estaciones (anual agregado)
h = pd.read_csv(f"{E}/A_fl/HA3_agregado_anual.csv"); h = h[h.frente_a != "central"]
fig, ax = plt.subplots(figsize=(7.5, 3.6)); y = 0; etq = []
for (reg, mod), g in h.groupby(["region", "modelo"], sort=False):
    for _, r in g.iterrows():
        sig = r.ic_hi < 0; ax.errorbar(r.dif, y, xerr=[[r.dif - r.ic_lo], [r.ic_hi - r.dif]], fmt="o", ms=6, color=AZUL if sig else GRIS, ecolor=AZUL if sig else GRIS, capsize=0, lw=2)
        etq.append(f"{reg.capitalize()} · {mod} · frente a {r.frente_a}"); y += 1
    y += 0.6; etq.append("")
ax.axvline(0, color=TX2, lw=1)
pos = []; yy = 0
for (reg, mod), g in h.groupby(["region", "modelo"], sort=False):
    for _ in range(len(g)): pos.append(yy); yy += 1
    yy += 0.6
ax.set_yticks(pos); ax.set_yticklabels([e for e in etq if e]); ax.invert_yaxis(); ax.set_xlabel("CelLIA − rival (MAE, µg/m³) · negativo = CelLIA mejor")
ax.set_title("Bloque A federado (H-A3): azul = IC 95 % por debajo de 0", loc="left", color=TXT); guarda(fig, "A_federado")
# 3 · Bloque R: E5 − kriging y E5 − IDW por resolución (llegadas reales)
r = pd.read_csv(f"{E}/R/analisis_eval_R.csv"); r = r[r.regimen == "anual"]
fig, ax = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
for i, reg in enumerate(("stuttgart", "berlin")):
    for j, (p, col, lab) in enumerate((("H-R1/2 kriging", AZUL, "LKC − kriging"), ("H-R1 IDW", NAR, "LKC − IDW"))):
        g = r[(r.region == reg) & (r.prueba == p)].sort_values("res"); x = np.arange(len(g)) + (j - 0.5) * 0.25
        ax[i].errorbar(x, g.dif, yerr=[g.dif - g.ic_lo, g.ic_hi - g.dif], fmt="o", ms=6, color=col, lw=2, label=lab)
        ax[i].set_xticks(np.arange(len(g))); ax[i].set_xticklabels([f"res {s[3:]}\n({n} llegadas)" for s, n in zip(g.res, g.llegadas)])
    ax[i].axhline(0, color=TX2, lw=1); ax[i].set_title(reg.capitalize(), loc="left", color=TXT)
ax[0].set_ylabel("diferencia de error (log) · negativo = LKC mejor"); ax[1].legend(frameon=False, fontsize=8)
fig.subplots_adjust(top=0.80); fig.suptitle("Bloque R · celdas vacías: la LKC latente de CelLIA frente al kriging y al IDW (sensores llegados 2022–2025)", x=0.01, ha="left", color=TXT, fontsize=10); guarda(fig, "R_celdas_vacias")
# 4 · Bloque B: exhaustividad frente a confusión con cambios reales (congelado)
b = pd.read_csv(f"{E}/B/resumen_eval_B.csv"); b = b[b.regimen == "congelado"]
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
for i, reg in enumerate(("stuttgart", "berlin")):
    g = b[b.region == reg]
    for _, x in g.iterrows():
        c = AZUL if x.familia.startswith("17") else (NAR if x.familia.startswith("03") else GRIS)
        ax[i].scatter(x.real5, x.rec5, s=60 if c != GRIS else 30, color=c, edgecolor="#fcfcfb", linewidth=1.5, zorder=3)
        if x.familia[:2] in ("17", "03", "07", "02", "18", "13", "01"):
            off = {"02": (4, -10), "01": (4, -10), "17": (4, 4)}.get(x.familia[:2], (4, 2)); ax[i].annotate(x.familia[3:].replace("_", " "), (x.real5, x.rec5), xytext=off, textcoords="offset points", fontsize=7, color=TX2)
    ax[i].set_title(reg.capitalize(), loc="left", color=TXT); ax[i].set_xlabel("cambios reales marcados como fallo")
ax[0].set_ylabel("fallos detectados (5 % de falsos, sin huecos)")
fig.subplots_adjust(top=0.84); fig.suptitle("Bloque B · detección: azul = CelLIA por órgano, naranja = CUSUM (2022–2025, semilla 4000)", x=0.01, ha="left", color=TXT, fontsize=10); guarda(fig, "B_deteccion")
# 5 · Bloque C a +24 h con ICON: MAE por estrategia (2025)
c = pd.read_csv(f"{E}/C/mae_eval_C.csv"); c = c[c.trabajo.str.startswith("c24") & (c.conj == "C4")]
fig, ax = plt.subplots(1, 4, figsize=(13, 3.6), sharey=False); fig.subplots_adjust(wspace=0.55, top=0.82)
for i, ((t, mod), g) in enumerate(c.groupby(["trabajo", "modelo"])):
    g = g.sort_values("mae"); col = [AZUL if e.startswith("cellia") else GRIS for e in g.estrategia]
    ax[i].barh(range(len(g)), g.mae, color=col, height=0.6); ax[i].set_yticks(range(len(g))); ax[i].set_yticklabels(g.estrategia, fontsize=7); ax[i].invert_yaxis()
    ax[i].set_xlim(g.mae.min() * 0.9, g.mae.max() * 1.02); ax[i].set_title(f"{t[4:].capitalize()} · {mod}", loc="left", color=TXT, fontsize=9); ax[i].set_xlabel("MAE (°C)")
fig.suptitle("Bloque C · temperatura a +24 h con ICON (2025): azul = variantes de CelLIA. Persistencia ≈ 2,4 °C", x=0.01, ha="left", color=TXT, fontsize=10); guarda(fig, "C_24h_icon")
