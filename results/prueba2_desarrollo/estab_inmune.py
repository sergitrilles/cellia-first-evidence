"""Estabilidad con semillas (k-medias, aleatorio) y control inmunitario (exclusión de sensores discrepantes del contexto), datos limpios."""
import sys, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
import busca_organos as bo
if __name__ == "__main__":
    f, OUT = sys.argv[1], sys.argv[2]; T = []; i = 20000
    km = dict(feat="firma", fusion="ninguna", k=16, w_lugar=1)
    for s in range(10): T.append(("kmeans", {**km, "rep": s}, i + s * 7919))
    for k in (8, 12, 24, 32):
        for s in range(3): T.append(("kmeans", {**km, "k": k, "rep": s}, i + 100 + k + s * 7919))
    al = dict(feat="-", fusion="ninguna", k=16, w_lugar=1)
    for s in range(20): T.append(("control_aleatorio", {**al, "rep": s}, i + 300 + s * 7919))
    uno = dict(feat="-", fusion="ninguna", k=1, w_lugar=1); h3 = dict(feat="-", fusion="5pct", k=None, res=5, w_lugar=1)
    T += [("control_uno", uno, i + 400), ("control_h3", h3, i + 401)]
    REGLAS = ["dis:0.3", "dis:0.4", "dis:0.5", "q:0.03", "q:0.05", "q:0.1", "ses:0.3", "ses:0.5", "horas:300", "horas:1000"]
    for r in REGLAS:
        T += [("kmeans", {**km, "inmune": r}, i + 1000), ("control_uno", {**uno, "inmune": r}, i + 1001), ("control_h3", {**h3, "inmune": r}, i + 1002)]
        for s in range(5): T.append(("control_aleatorio", {**al, "inmune": r, "rep": s}, i + 300 + s * 7919))
    with ProcessPoolExecutor(9, initializer=bo.init, initargs=(f,)) as ex: filas = list(ex.map(bo.evalua, T))
    pd.DataFrame(filas).to_csv(f"{OUT}/estab_inmune.csv", index=False)
