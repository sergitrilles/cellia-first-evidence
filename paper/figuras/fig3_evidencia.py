"""Figura 3 del vision paper: evidencia por mecanismo y ciudad.

Lee las tablas de resultados de la prueba 2 y dibuja, para cada contraste,
la diferencia (mecanismo de CelLIA - comparador) con su IC del 95 %.
Todo es del régimen congelado (entrenamiento 2019-2021, evaluación 2022-2025).
Un valor negativo favorece a CelLIA en los cuatro paneles.

Uso:  python paper/figuras/fig3_evidencia.py      (desde la raíz del proyecto)
Salida: paper/figuras/fig3_evidencia.pdf, .png y fig3_evidencia_datos.csv
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

RAIZ = Path(__file__).resolve().parents[2]
RES = RAIZ / "results"
SAL = Path(__file__).resolve().parent

AZUL, NARANJA = "#2a78d6", "#d9730d"   # validados con dataviz/validate_palette.js
TINTA, GRIS = "#191919", "#666666"
CIUDADES = [("stuttgart", "Stuttgart (selection region)"), ("berlin", "Berlin (external, untuned)")]

filas = []  # panel, fila, serie, ciudad, dif, lo, hi, exploratorio, fuente


def anota(panel, fila, serie, ciudad, r, explor, fuente, signo=1):
    lo, hi = sorted([signo * r.ic_lo, signo * r.ic_hi])
    filas.append(dict(panel=panel, fila=fila, serie=serie, ciudad=ciudad,
                      dif=signo * r.dif, lo=lo, hi=hi, exploratorio=explor, fuente=fuente))


# (a) Calibración federada: CelLIA frente a las federadas estándar (H-A3)
f = "prueba2_evaluacion/A_fl/analisis_eval_flA.csv"
fl = pd.read_csv(RES / f)
for rival, nombre in [("fedprox", "vs. FedProx"), ("fedavg", "vs. FedAvg"),
                      ("jerarquico", "vs. hierarchical FL")]:
    for c, _ in CIUDADES:
        for m, serie in [("lineal", "Linear"), ("mlp", "MLP")]:
            r = fl[(fl.trabajo == f"ev_{c}_congelado") & (fl.modelo == m) & (fl.frente_a == rival)]
            assert len(r) == 1, (c, m, rival, len(r))
            anota("a", nombre, serie, c, r.iloc[0], False, f)

# (a) Ablación de las sinapsis (exploratorio, E1)
f = "prueba2_exploratorio/sinapsis/analisis_sinapsis.csv"
si = pd.read_csv(RES / f)
for c, _ in CIUDADES:
    for m, serie in [("lineal", "Linear"), ("mlp", "MLP")]:
        r = si[(si.region == c) & (si.regimen == "congelado") & (si.modelo == m)
               & (si.comparacion == "cellia − cellia_sin_sinapsis")]
        assert len(r) == 1
        anota("a", "With vs. without synapses*", serie, c, r.iloc[0], True, f)

# (b) Contexto en la calibración (H-A2 y H-A1), con la enmienda 2
f = "prueba2_evaluacion/A/analisis_eval_A_min336.csv"
ca = pd.read_csv(RES / f)
for h, nombre in [("H-A2", "Cell context vs. sensor alone"), ("H-A1", "Organ vs. region as context")]:
    for c, _ in CIUDADES:
        r = ca[(ca.region == c) & (ca.regimen == "congelado") & (ca.hipotesis == h)]
        assert len(r) == 1
        anota("b", nombre, "único", c, r.iloc[0], False, f)

# (c) Celdas sin sensores (H-R1, H-R2, H-R3)
f = "prueba2_evaluacion/R/analisis_eval_R.csv"
rr = pd.read_csv(RES / f)
for p, nombre in [("H-R1/2 kriging", "Latent cell vs. kriging"), ("H-R1 IDW", "Latent cell vs. IDW"),
                  ("H-R3 órgano", "With vs. without organ")]:
    for c, _ in CIUDADES:
        for res, serie in [("res8", "H3 res. 8"), ("res9", "H3 res. 9")]:
            r = rr[(rr.region == c) & (rr.regimen == "congelado") & (rr.res == res) & (rr.prueba == p)]
            assert len(r) == 1
            anota("c", nombre, serie, c, r.iloc[0], False, f)

# (d) Detección de fallos por evento (exploratorio, E2). La tabla da la diferencia de
# fallos detectados; se cambia el signo para que sea la de fallos NO detectados.
f = "prueba2_exploratorio/B/analisis_B_porevento.csv"
bb = pd.read_csv(RES / f)
for rival, nombre in [("02_z_mad_propio", "vs. own-history z-score*"), ("03_cusum", "vs. CUSUM*")]:
    for c, _ in CIUDADES:
        r = bb[(bb.region == c) & (bb.clase == "fallo") & (bb.tipo == "todos") & (bb.frente_a == rival)]
        assert len(r) == 1
        anota("d", nombre, "único", c, r.iloc[0], True, f, signo=-1)

datos = pd.DataFrame(filas)
datos.to_csv(SAL / "fig3_evidencia_datos.csv", index=False, encoding="utf-8")

# Dos versiones: la completa (--completa), con todos los contrastes, y la del artículo,
# que se limita a los mecanismos que el artículo presenta como evidencia. Dentro de cada
# mecanismo mostrado se conservan todos sus comparadores y las dos ciudades.
import sys
COMPLETA = "--completa" in sys.argv
NOMBRE = "fig3_evidencia" if COMPLETA else "fig_evidencia_articulo"
if not COMPLETA:
    datos = datos[(datos.panel != "d")
                  & ~datos.fila.isin(["Organ vs. region as context", "With vs. without organ"])]
    datos.to_csv(SAL / f"{NOMBRE}_datos.csv", index=False, encoding="utf-8")

# ---------------------------------------------------------------- dibujo
PANELES = [
    ("a", "(a) Federated calibration", "Difference in MAE (µg/m³)"),
    ("b", "(b) Context for calibration", "Difference in MAE (µg/m³)"),
    ("c", "(c) Cells without sensors", "Difference in MAE of log(1 + PM2.5)"),
    ("d", "(d) Fault detection", "Difference in missed-fault rate"),
]
PANELES = [p for p in PANELES if p[0] in set(datos.panel)]
ESTILO = {"Linear": (AZUL, "o", +0.17), "MLP": (NARANJA, "s", -0.17),
          "H3 res. 8": (AZUL, "o", +0.17), "H3 res. 9": (NARANJA, "s", -0.17),
          "único": (TINTA, "D", 0.0)}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": GRIS,
                     "axes.labelcolor": TINTA, "xtick.color": GRIS, "ytick.color": TINTA,
                     "pdf.fonttype": 42})
nfilas = [datos[datos.panel == p].fila.nunique() for p, _, _ in PANELES]
ALTO = 0.45 * sum(n + 0.9 for n in nfilas) + 0.3
fig, ejes = plt.subplots(len(PANELES), 2, figsize=(7.1, ALTO), sharex="row",
                         gridspec_kw=dict(height_ratios=[n + 0.9 for n in nfilas], hspace=0.75, wspace=0.06))

for i, (p, titulo, etiqueta) in enumerate(PANELES):
    d = datos[datos.panel == p]
    orden = list(dict.fromkeys(d.fila))
    for j, (c, nombre_c) in enumerate(CIUDADES):
        ax = ejes[i, j]
        ax.axvline(0, color=GRIS, lw=0.8, zorder=1)
        for k, fila in enumerate(orden):
            y0 = len(orden) - 1 - k
            for _, r in d[(d.fila == fila) & (d.ciudad == c)].iterrows():
                color, marca, dy = ESTILO[r.serie]
                hueco = bool(r.exploratorio)
                ax.plot([r.lo, r.hi], [y0 + dy] * 2, color=color, lw=1.4, solid_capstyle="round", zorder=2)
                ax.plot(r.dif, y0 + dy, marca, ms=5, color=color, zorder=3,
                        mfc="white" if hueco else color, mew=1.3)
        ax.set_ylim(-0.6, len(orden) - 0.4)
        ax.set_yticks(range(len(orden)))
        ax.set_yticklabels(orden[::-1] if j == 0 else [])
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", labelsize=7)
        ax.grid(axis="x", color="#e6e6e6", lw=0.6, zorder=0)
        ax.set_axisbelow(True)
        for lado in ("top", "right", "left"):
            ax.spines[lado].set_visible(False)
        if i == 0:
            ax.set_title(nombre_c, fontsize=8.5, color=TINTA, pad=16, fontweight="bold")
        if j == 0:
            ax.text(0, 1.04, titulo, transform=ax.transAxes, fontsize=8.5, color=TINTA,
                    fontweight="bold", ha="left", va="bottom")
        ax.set_xlabel(etiqueta if j == 0 else "", fontsize=7.5, loc="left")

# flecha de lectura y leyendas
ejes[0, 1].annotate("← favors CelLIA", xy=(0.0, 1.04), xycoords="axes fraction", fontsize=7.5,
                    color=GRIS, ha="left", va="bottom")


def leyenda(ax, a, b):
    h = [Line2D([], [], color=AZUL, marker="o", ms=5, lw=1.4, label=a),
         Line2D([], [], color=NARANJA, marker="s", ms=5, lw=1.4, label=b)]
    ax.legend(handles=h, loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, frameon=False,
              fontsize=7, handlelength=1.6, columnspacing=1.0, borderaxespad=0.1)


leyenda(ejes[0, 1], "Linear", "MLP")
leyenda(ejes[[p[0] for p in PANELES].index("c"), 1], "H3 res. 8", "H3 res. 9")
fig.text(0.01, 0.04 / ALTO, "Points are paired differences with 95% bootstrap intervals; frozen regime (trained on 2019–2021, "
         "evaluated on 2022–2025).\n* Hollow markers: exploratory analyses run after the protocol was frozen.",
         fontsize=6.8, color=GRIS, ha="left", va="bottom")
fig.subplots_adjust(left=0.27, right=0.985, top=1 - 0.46 / ALTO, bottom=0.78 / ALTO)
fig.savefig(SAL / f"{NOMBRE}.pdf")
fig.savefig(SAL / f"{NOMBRE}.png", dpi=300)
print(datos.round(3).to_string())
