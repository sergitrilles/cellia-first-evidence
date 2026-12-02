"""PRUEBA HACIA ATRÁS (§15, CELLIA_VAL_ANTES) — basada en la evaluación del bloque A (protocolo congelado, H-A0, H-A1, H-A2): ablación S0–S9 con los modelos fijos de §18 e IDW de referencias (p = 0,5).
Antigua cabecera: Ablación del bloque A en selección: qué pieza de contexto aporta (órgano, vecinos=tejido, celda H3=LKC, región), siempre con sensor propio + IDW."""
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
import os
DIARIO = os.environ.get("CELLIA_DIARIO") == "1"
def error(pr, te):
    A = b2.A; y = A["lab_y"].astype(float); nodo = A["lab_node"]
    if not DIARIO: return dict(mae=float(pd.Series(np.abs(pr - y[te])).groupby(nodo[te]).mean().mean()), filas=int(te.sum()))
    # escala diaria: media de la predicción por sensor y día civil CET (≥18 h) frente al valor diario de la estación
    h = pd.to_datetime(A["s_hora"][A["lab_row"]][te].astype("datetime64[h]")); dia = (h + pd.Timedelta(hours=1)).floor("D")
    df = pd.DataFrame(dict(n=nodo[te], d=dia, p=pr, y=y[te])); g = df.groupby(["n", "d"]).agg(p=("p", "mean"), y=("y", "first"), k=("p", "size")); g = g[g.k >= 18]
    return dict(mae=float((g.p - g.y).abs().groupby(level=0).mean().mean()) if len(g) else np.nan, filas=int(len(g)))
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
                if not te.any() or len(k) == 0: continue   # estación sin sensores emparejados con datos en ese año: el pliegue no existe
                lim = 60000 if mn == "et" else bo.SUBMAX
                if lim and len(k) > lim: k = np.sort(np.random.default_rng(3000).choice(k, lim, replace=False))
                pr = b2.construye(mn).fit(X[k], yt[k]).predict(X[te]); pr = np.expm1(pr) if m["objetivo"] == "log" else pr
                out.append(dict(organo=nombre, conj=cj, modelo=mn, pliegue=p, **error(pr, te)))
    for j, p in enumerate(A["pls"]):   # H-A0: IDW de las estaciones de referencia (configuración congelada: potencia 0,5, sin límite)
        te = (pl == p) & val
        if not te.any(): continue
        pr = A["idw05"][j][te]
        out.append(dict(organo=nombre, conj="IDW_referencias", modelo="idw", pliegue=p, **error(pr, te)))
    return out
if __name__ == "__main__":
    P_, OUT = sys.argv[1], sys.argv[2]; import os; os.makedirs(OUT, exist_ok=True); f = b2.prepara2(P_, OUT)
    T = [("kmeans_firma_k16", "kmeans", dict(feat="firma", fusion="ninguna", k=16, w_lugar=1, unidad="nodo"), 3000)]
    b2.init(f); R = ev(T[0])
    import os; pd.DataFrame(R).assign(region=os.environ["CELLIA_CONJUNTO"], corte=b2.bo.CORTE, fin=b2.bo.FIN).to_csv(f"{OUT}/eval_atras.csv", index=False)
