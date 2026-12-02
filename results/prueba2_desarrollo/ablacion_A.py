"""Ablación del bloque A en selección: qué pieza de contexto aporta (órgano, vecinos=tejido, celda H3=LKC, región), siempre con sensor propio + IDW."""
import sys, json, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
import busca_organos as bo, busca_organos2 as b2
from concurrent.futures import ProcessPoolExecutor
P0 = b2.PROPIAS[:-1]
CONJ = {"S1 sensor+IDW": [], "S2 +región": ["reg_pm25", "reg_pm10", "reg_hum"], "S3 +vecinos": ["V", "DV"],
        "S4 +órgano": ["org_pm25", "org_pm10", "org_hum", "desv_org"], "S5 +vecinos+órgano": ["V", "DV", "org_pm25", "org_pm10", "org_hum", "desv_org"],
        "S6 +vecinos+región": ["V", "DV", "reg_pm25", "reg_pm10", "reg_hum"], "S7 +vecinos+celda": ["V", "DV", "cel_pm25"],
        "S8 +vecinos+órgano+celda": ["V", "DV", "org_pm25", "org_pm10", "org_hum", "desv_org", "cel_pm25"], "S9 +celda": ["cel_pm25"],
        "S0 solo IDW+hora+HR": None}
def ev(arg):
    nombre, met, c, seed = arg; A = b2.A
    lb = b2.agrupa2(met, c, A, seed)
    df = pd.DataFrame(A["s_val"], columns=["pm25", "pm10", "hum"]); df["o"] = lb[A["s_node"]]; df["h"] = A["s_hora"]
    med = df.groupby(["o", "h"]).transform("median").values[A["lab_row"]]
    F = pd.DataFrame(A["lab_feat"], columns=b2.LABCOLS); F["org_pm25"], F["org_pm10"], F["org_hum"] = med[:, 0], med[:, 1], med[:, 2]; F["desv_org"] = F.lpm - np.log1p(F.org_pm25)
    df["c"] = A["u_h3_7"][A["s_node"]]; F["cel_pm25"] = df.groupby(["c", "h"]).pm25.transform("median").values[A["lab_row"]]
    y = A["lab_y"].astype(float); pl = A["lab_pl"]; val = A["lab_val"]; nodo = A["lab_node"]; out = []
    for cj, extra in CONJ.items():
        for mn, m in b2.MOD.items():
            v = m["vec"]; G = F.rename(columns={f"vec_lpm_{v}": "V", f"desv_vec_{v}": "DV"})
            cols = (P0 + extra) if extra is not None else ["hh", "gh", "hs", "hc"]
            yt = np.log1p(y) if m["objetivo"] == "log" else y
            for j, p in enumerate(A["pls"]):
                X0 = G[cols].copy(); X0["idw"] = A["idw"][j]; X = X0.fillna(X0.median()).values
                tr = (pl != p) & ~val; te = (pl == p) & val; k = np.flatnonzero(tr)
                lim = 60000 if mn == "et" else bo.SUBMAX
                if lim and len(k) > lim: k = np.sort(np.random.default_rng(3000).choice(k, lim, replace=False))
                pr = b2.construye(mn).fit(X[k], yt[k]).predict(X[te]); pr = np.expm1(pr) if m["objetivo"] == "log" else pr
                out.append(dict(organo=nombre, conj=cj, modelo=mn, pliegue=p, mae=float(pd.Series(np.abs(pr - y[te])).groupby(nodo[te]).mean().mean())))
    return out
if __name__ == "__main__":
    f, OUT = sys.argv[1], sys.argv[2]
    T = [("kmeans_firma_k16", "kmeans", dict(feat="firma", fusion="ninguna", k=16, w_lugar=1, unidad="nodo"), 3000),
         ("aleatorio_k16", "control_aleatorio", dict(feat="-", fusion="ninguna", k=16, w_lugar=1, unidad="nodo"), 3001),
         ("uno", "control_uno", dict(feat="-", fusion="ninguna", k=1, w_lugar=1, unidad="nodo"), 3002)]
    with ProcessPoolExecutor(3, initializer=b2.init, initargs=(f,)) as ex: R = [r for x in ex.map(ev, T) for r in x]
    pd.DataFrame(R).to_csv(f"{OUT}/ablacion_A.csv", index=False)
