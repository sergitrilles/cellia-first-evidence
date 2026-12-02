"""Ruido de semilla y vecindario de las mejores configuraciones de órganos."""
import sys, json, numpy as np, pandas as pd, os
from concurrent.futures import ProcessPoolExecutor
import busca_organos as bo
if __name__ == "__main__":
    f = sys.argv[1]; OUT = sys.argv[2]; tareas = []; i = 10000
    g = dict(cov="full", feat="entorno", fusion="min10", k=10, w_lugar=1)
    for s in range(10): tareas.append(("gmm", {**g, "rep": s}, i + s * 7919))
    for k in (6, 8, 12, 16):
        for s in range(3): tareas.append(("gmm", {**g, "k": k, "rep": s}, i + 500 + k * 31 + s * 7919))
    for fe in ("entorno8", "lugar_entorno", "firma"):
        for s in range(3): tareas.append(("gmm", {**g, "feat": fe, "rep": s}, i + 900 + len(fe) + s * 7919))
    for cov in ("diag",):
        for s in range(3): tareas.append(("gmm", {**g, "cov": cov, "rep": s}, i + 1300 + s * 7919))
    for s in range(10): tareas.append(("kmeans", dict(feat="entorno", fusion="min10", k=10, w_lugar=1, rep=s), i + 2000 + s * 7919))
    for s in range(20): tareas.append(("control_aleatorio", dict(feat="-", fusion="min10", k=10, w_lugar=1, rep=s), i + 3000 + s * 7919))
    tareas.append(("ward", dict(feat="firma", fusion="5pct", k=10, w_lugar=1), i + 4000))
    tareas.append(("control_h3", dict(feat="-", fusion="5pct", k=None, res=5, w_lugar=1), i + 4001))
    tareas.append(("control_uno", dict(feat="-", fusion="ninguna", k=1, w_lugar=1), i + 4002))
    with ProcessPoolExecutor(9, initializer=bo.init, initargs=(f,)) as ex: filas = list(ex.map(bo.evalua, tareas))
    pd.DataFrame(filas).to_csv(f"{OUT}/estabilidad_organos.csv", index=False)
