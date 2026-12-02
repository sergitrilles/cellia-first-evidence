"""Figura 1 del vision paper: la organización de CelLIA vista sobre la malla hexagonal.

Es un esquema, no usa datos. El lenguaje visual (panal de celdas, órganos con contorno
discontinuo, vecindad de tejido, celda anómala) sigue el de las figuras 2 a 5 de la memoria
del proyecto. Uso:  python paper/figuras/fig1_organizacion.py
Salida: paper/figuras/fig1_organizacion.pdf y .png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, RegularPolygon

SAL = Path(__file__).resolve().parent
MARINO, CELDA, ROSA, FOCO = "#1f2d6e", "#96a3d3", "#e6bfd0", "#a8607c"
ORGANO, ANOMALA, ROJO, GRIS = "#6e3b3b", "#e3b23c", "#c0221f", "#666666"

S = 0.5                                   # radio del hexágono
NC, NF = 9, 6                             # columnas y filas de la malla


def centro(c, f):
    return np.sqrt(3) * S * (c + 0.5 * (f % 2)), 1.5 * S * f


def vecinas(c, f):
    d = [(-1, 0), (1, 0), (0, -1), (0, 1)] + ([(1, -1), (1, 1)] if f % 2 else [(-1, -1), (-1, 1)])
    return [(c + a, f + b) for a, b in d]


ORG_A = {(2, 3), (1, 3), (3, 3), (2, 2), (3, 2), (2, 4), (3, 4)}
ORG_B = {(6, 2), (7, 2), (5, 1), (6, 1), (6, 3)}
CEL_ANOMALA = (3, 4)
LATENTES = {(2, 2), (4, 0), (8, 4), (0, 5)}
FOCO_TEJIDO = (5, 4)
TEJIDO = set(vecinas(*FOCO_TEJIDO))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42})
fig = plt.figure(figsize=(7.1, 3.0))
ax = fig.add_axes([0.0, 0.0, 0.62, 1.0])
ax.set_aspect("equal")
ax.axis("off")
rng = np.random.default_rng(7)


def hexagono(eje, x, y, radio=S * 0.93, **kw):
    eje.add_patch(RegularPolygon((x, y), 6, radius=radio, **kw))


def dispositivos(eje, x, y, n, r=0.17, ms=2.6):
    for k in range(n):
        a = 2 * np.pi * k / n + 0.6
        eje.plot(x + (r if n > 1 else 0) * np.cos(a), y + (r if n > 1 else 0) * np.sin(a), "o", ms=ms,
                 mfc="white", mec=MARINO, mew=0.5, zorder=5)


for f in range(NF):
    for c in range(NC):
        x, y = centro(c, f)
        cel = (c, f)
        if cel in LATENTES:
            borde = ORGANO if cel in ORG_A | ORG_B else MARINO
            hexagono(ax, x, y, radio=S * 0.88, facecolor="white", edgecolor=borde, lw=1.0, ls=(0, (2.5, 1.8)), zorder=2)
            continue
        color = (ANOMALA if cel == CEL_ANOMALA else ORGANO if cel in ORG_A | ORG_B
                 else FOCO if cel == FOCO_TEJIDO else ROSA if cel in TEJIDO else CELDA)
        hexagono(ax, x, y, facecolor=color, edgecolor=ROJO if cel == CEL_ANOMALA else "none",
                 lw=1.4 if cel == CEL_ANOMALA else 0, zorder=3 if cel == CEL_ANOMALA else 2)
        dispositivos(ax, x, y, int(rng.integers(1, 4)))

# tejido: sinapsis anatómicas entre la celda foco y sus vecinas
x0, y0 = centro(*FOCO_TEJIDO)
for c, f in TEJIDO:
    x1, y1 = centro(c, f)
    ax.plot([x0 + 0.30 * (x1 - x0), x0 + 0.70 * (x1 - x0)], [y0 + 0.30 * (y1 - y0), y0 + 0.70 * (y1 - y0)],
            color=MARINO, lw=1.6, solid_capstyle="round", zorder=4)


def contorno(eje, celdas):
    """Dibuja con trazo discontinuo las aristas exteriores de un grupo de celdas."""
    for c, f in celdas:
        x, y = centro(c, f)
        v = [(x + S * np.cos(np.pi / 6 + k * np.pi / 3), y + S * np.sin(np.pi / 6 + k * np.pi / 3)) for k in range(6)]
        for k in range(6):
            (xa, ya), (xb, yb) = v[k], v[(k + 1) % 6]
            xm, ym = (xa + xb) / 2, (ya + yb) / 2
            fuera = True
            for cv, fv in vecinas(c, f):
                xv, yv = centro(cv, fv)
                if (cv, fv) in celdas and abs((x + xv) / 2 - xm) < 1e-6 and abs((y + yv) / 2 - ym) < 1e-6:
                    fuera = False
            if fuera:
                eje.plot([xa, xb], [ya, yb], color=MARINO, lw=1.5, ls=(0, (3, 2)), zorder=6)


contorno(ax, ORG_A)
contorno(ax, ORG_B)


def etiqueta(eje, x, y, texto):
    eje.text(x, y, texto, fontsize=8, fontweight="bold", color=MARINO, ha="center", va="center", zorder=8,
             bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor=MARINO, lw=0.8))


etiqueta(ax, *centro(2, 3), "Organ A")
etiqueta(ax, *centro(6, 2), "Organ B")

# sinapsis funcional entre los dos órganos
p0, p1 = centro(3, 2), centro(5, 1)
ax.add_patch(FancyArrowPatch((p0[0] + 0.3, p0[1] - 0.1), (p1[0] - 0.3, p1[1] + 0.05), arrowstyle="<|-|>",
                             mutation_scale=9, color=MARINO, lw=1.6, ls=(0, (2.2, 1.4)),
                             connectionstyle="arc3,rad=0.25", zorder=7))

ax.set_xlim(-S - 0.05, centro(NC - 1, 1)[0] + S + 0.05)
ax.set_ylim(-S - 0.1, centro(0, NF - 1)[1] + S + 0.1)

# ---------------------------------------------------------------- leyenda
lg = fig.add_axes([0.63, 0.0, 0.37, 1.0])
lg.set_xlim(0, 10)
lg.set_ylim(0, 10)
lg.set_aspect("auto")
lg.axis("off")
R = 0.52                                   # tamaño de las muestras, en unidades del eje x
ESC = (10 / (7.1 * 0.37)) / (10 / 3.0)     # corrige la relación de aspecto del eje de la leyenda


def muestra(y, **kw):
    v = [(1.0 + R * np.cos(np.pi / 6 + k * np.pi / 3), y + R / ESC * np.sin(np.pi / 6 + k * np.pi / 3)) for k in range(6)]
    lg.add_patch(plt.Polygon(v, closed=True, **kw))


FILAS = [
    ("Molecule", "device (mist)", "dispositivo"),
    ("Cell", "Local Knowledge Cell (edge)", "celda"),
    ("Latent cell", "a place without devices", "latente"),
    ("Tissue", "links between near, similar cells", "tejido"),
    ("Organ", "community of interest (fog)", "organo"),
    ("Functional synapse", "exchange between organs", "sinapsis"),
    ("Immune-like control", "cell isolated by its organ", "anomala"),
]
for i, (nombre, desc, tipo) in enumerate(FILAS):
    y = 9.1 - i * 1.27
    if tipo == "dispositivo":
        lg.plot(1.0, y, "o", ms=4.5, mfc="white", mec=MARINO, mew=0.9)
    elif tipo == "celda":
        muestra(y, facecolor=CELDA, edgecolor="none")
    elif tipo == "latente":
        muestra(y, facecolor="white", edgecolor=MARINO, lw=1.0, ls=(0, (2.5, 1.8)))
    elif tipo == "tejido":
        muestra(y, facecolor=ROSA, edgecolor="none")
        lg.plot([0.7, 1.3], [y, y], color=MARINO, lw=1.6, solid_capstyle="round")
    elif tipo == "organo":
        muestra(y, facecolor=ORGANO, edgecolor=MARINO, lw=1.3, ls=(0, (3, 2)))
    elif tipo == "sinapsis":
        lg.add_patch(FancyArrowPatch((0.35, y), (1.65, y), arrowstyle="<|-|>", mutation_scale=8, color=MARINO,
                                     lw=1.5, ls=(0, (2.2, 1.4))))
    elif tipo == "anomala":
        muestra(y, facecolor=ANOMALA, edgecolor=ROJO, lw=1.3)
    lg.text(2.1, y + 0.24, nombre, fontsize=8, fontweight="bold", color=MARINO, va="center")
    lg.text(2.1, y - 0.3, desc, fontsize=7, color=GRIS, va="center")

fig.savefig(SAL / "fig1_organizacion.pdf")
fig.savefig(SAL / "fig1_organizacion.png", dpi=300)
