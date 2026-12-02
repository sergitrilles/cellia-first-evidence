"""Figura 1 del vision paper: la organización de CelLIA sobre las capas del continuo IoT.

Es un esquema, no usa datos. Uso:  python paper/figuras/fig1_organizacion.py
Salida: paper/figuras/fig1_organizacion.pdf y .png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, RegularPolygon

SAL = Path(__file__).resolve().parent
AZUL, NARANJA = "#2a78d6", "#d9730d"          # los mismos dos tonos que la figura de evidencia
AZUL_CL, NARANJA_CL = "#dbe9fa", "#fbe6d2"
TINTA, GRIS, GRIS_CL = "#191919", "#666666", "#f3f3f3"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(7.1, 4.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.3)
ax.axis("off")

# ---- bandas de capa
BANDAS = [(0.0, 1.35, "Mist", "Molecules", "devices"),
          (1.35, 3.0, "Edge", "Cells and tissue", "Local Knowledge Cells"),
          (3.0, 5.0, "Fog", "Organs", "communities of interest"),
          (5.0, 6.3, "Cloud", "Organism", "")]
for i, (y0, y1, capa, nivel, sub) in enumerate(BANDAS):
    ax.axhspan(y0, y1, color=GRIS_CL if i % 2 == 0 else "white", zorder=0)
    ym = (y0 + y1) / 2
    ax.text(0.12, ym + 0.2, capa.upper(), fontsize=7, color=GRIS, va="center", fontweight="bold")
    ax.text(0.12, ym - 0.05, nivel, fontsize=8.5, color=TINTA, va="center", fontweight="bold")
    if sub:
        ax.text(0.12, ym - 0.3, sub, fontsize=7, color=GRIS, va="center")

# ---- células (hexágonos) en la capa edge
XS = np.array([2.6, 3.55, 4.5, 5.45, 7.2, 8.15, 9.1])   # hueco entre los dos órganos
Y_CEL, R = 2.15, 0.43
ORGANO = [0, 0, 0, 0, 1, 1, 1]          # a qué órgano pertenece cada célula
LATENTE = 3                              # índice de la célula sin sensores
for i, x in enumerate(XS):
    color, claro = (AZUL, AZUL_CL) if ORGANO[i] == 0 else (NARANJA, NARANJA_CL)
    lat = i == LATENTE
    ax.add_patch(RegularPolygon((x, Y_CEL), 6, radius=R, orientation=np.pi / 6,
                                facecolor="white" if lat else claro, edgecolor=color,
                                lw=1.3, ls=(0, (3, 2)) if lat else "-", zorder=3))
    # tejido: enlace con la célula siguiente
    if i < len(XS) - 1:
        ax.plot([x + R * 0.87, XS[i + 1] - R * 0.87], [Y_CEL, Y_CEL], color=GRIS, lw=1.6, zorder=2)
    # dispositivos (moléculas)
    if not lat:
        for dx in (-0.22, 0.0, 0.22):
            ax.plot([x + dx, x + dx * 0.4], [0.78, Y_CEL - R], color="#bdbdbd", lw=0.7, zorder=1)
            ax.plot(x + dx, 0.72, "o", ms=4.2, color=GRIS, zorder=3)
ax.text(XS[LATENTE], Y_CEL, "latent\ncell", fontsize=6.5, color=TINTA, ha="center", va="center", zorder=4)
ax.text(XS[LATENTE], 0.72, "no devices here", fontsize=6.5, color=GRIS, ha="center", va="center", style="italic")
ax.annotate("tissue: links between\nnear and similar cells", xy=((XS[2] + XS[3]) / 2, Y_CEL - 0.03),
            xytext=(XS[3], 1.42), fontsize=6.5, color=TINTA, ha="center", va="center",
            arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.6))
ax.text(XS[-1] + 0.05, 0.3, "model updates or embeddings go up; raw data stay on the device",
        fontsize=6.5, color=GRIS, ha="right", va="center", style="italic")

# ---- órganos en la capa fog
Y_ORG, ALTO = 3.55, 0.95
organos = [(XS[0] - 0.47, XS[3] + 0.47, AZUL, AZUL_CL, "Organ A"),
           (XS[4] - 0.47, XS[6] + 0.47, NARANJA, NARANJA_CL, "Organ B")]
for x0, x1, color, claro, nombre in organos:
    ax.add_patch(FancyBboxPatch((x0, Y_ORG), x1 - x0, ALTO, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=claro, edgecolor=color, lw=1.3, zorder=3))
    ax.text((x0 + x1) / 2, Y_ORG + ALTO * 0.66, nombre, fontsize=8.5, color=TINTA, ha="center",
            va="center", fontweight="bold", zorder=4)
    ax.text((x0 + x1) / 2, Y_ORG + ALTO * 0.3, "community model\nimmune-like control", fontsize=6.5,
            color=TINTA, ha="center", va="center", zorder=4)
for i, x in enumerate(XS):
    color = AZUL if ORGANO[i] == 0 else NARANJA
    ax.plot([x, x], [Y_CEL + R, Y_ORG], color=color, lw=0.9, zorder=1)

# sinapsis funcional entre órganos
xa, xb = organos[0][1], organos[1][0]
ax.add_patch(FancyArrowPatch((xa + 0.06, Y_ORG + ALTO / 2), (xb - 0.06, Y_ORG + ALTO / 2),
                             arrowstyle="<|-|>", mutation_scale=9, color=TINTA, lw=1.4, zorder=5))
ax.annotate("functional synapse: weighted\nexchange between organs", xy=((xa + xb) / 2, Y_ORG + ALTO / 2 + 0.06),
            xytext=((xa + xb) / 2, 4.78), fontsize=6.5, color=TINTA, ha="center", va="center",
            arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.6))

# ---- organismo en la capa cloud
x0, x1 = XS[0] - 0.47, XS[-1] + 0.47
ax.add_patch(FancyBboxPatch((x0, 5.3), x1 - x0, 0.6, boxstyle="round,pad=0.02,rounding_size=0.12",
                            facecolor="white", edgecolor=GRIS, lw=1.1, zorder=3))
ax.text((x0 + x1) / 2, 5.6, "Templates, policies and health of the deployment; it does not hold the models",
        fontsize=7, color=TINTA, ha="center", va="center", zorder=4)
for xa_, xb_, *_ in organos:
    xm = (xa_ + xb_) / 2
    ax.plot([xm, xm], [Y_ORG + ALTO, 5.3], color="#bdbdbd", lw=0.9, zorder=1)

fig.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.005)
fig.savefig(SAL / "fig1_organizacion.pdf")
fig.savefig(SAL / "fig1_organizacion.png", dpi=300)
