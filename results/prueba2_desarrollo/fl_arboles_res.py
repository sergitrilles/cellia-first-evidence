"""EXPLORATORIO (posterior al registro del protocolo de la prueba 2). Árboles federados en el bloque A (calibración de PM2,5).
FL horizontal de histogramas (tipo SecureBoost/FedTree horizontal): los bins son globales (cuantiles comunes, como la normalización común de fl_A)
y, en cada nodo de cada árbol, cada cliente envía sus histogramas de gradiente y hessiano; el servidor los suma y elige la división.
Con los mismos bins esto es EXACTAMENTE el HGB entrenado con los datos juntos y la ponderación correspondiente, así que se simula con
HistGradientBoostingRegressor + sample_weight (la ponderación de un cliente = escalar sus histogramas). Mismas variables S8 que fl_A.
Estrategias (mismo presupuesto de búsqueda):
  arbol_global      — un ensemble común (≡ HGB central)
  arbol_jerarquico  — un ensemble por grupo de posición (k-medias): objetivo (1−β)·L_grupo/N_grupo + β·L_todos/N
  arbol_cellia      — un ensemble por órgano de CelLIA (firma16/entorno8/lugar8) con sinapsis como mezcla de objetivos:
                      (1−α)·L_o/N_o + α·Σ_j S[o,j]·L_j/N_j, S = softmax(−d/τ) entre centroides (sin la diagonal); órgano sin clientes: solo la mezcla
  arbol_cellia_sin_sinapsis — solo en evaluación: la configuración elegida de arbol_cellia con α = 0
Solo se ajustan los ensembles de los grupos/órganos que contienen sensores evaluados (el resultado es el mismo).
MEJORA (exploratoria): arbol_global_res = árbol global congelado (CELLIA_ARB_BASE, json) + corrección del residuo por órgano con sinapsis,
encogida ν y con respaldo por validación interna de clientes (25 % de los clientes de entrenamiento, semilla fija). CELLIA_ARB_SOLO restringe las estrategias.
Uso: python fl_arboles_res.py CACHE SALIDA N_CONF   (selección)   ·   CELLIA_ARB_CONG=json python fl_arboles.py CACHE SALIDA 0   (evaluación)"""
import sys, os, json, time, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.cluster import KMeans
import busca_organos as bo, busca_organos2 as b2
SEM = 3000; SUB = 200000
f, OUT, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(OUT, exist_ok=True)
b2.init(f); A = b2.A; t0 = time.time(); LOG = open(f"{OUT}/arb_progreso.log", "a", encoding="utf8")
def L(*a): print(f"{time.time()-t0:7.0f}s", *a, file=LOG, flush=True)
def mediana_por(lb):
    df = pd.DataFrame(A["s_val"], columns=["pm25", "pm10", "hum"]); df["o"] = lb[A["s_node"]]; df["h"] = A["s_hora"]
    return df.groupby(["o", "h"]).transform("median").values[A["lab_row"]]
F = pd.DataFrame(A["lab_feat"], columns=b2.LABCOLS)
reg = mediana_por(np.zeros(len(A["nodes"]), int)); F["reg_pm25"], F["reg_pm10"], F["reg_hum"] = reg[:, 0], reg[:, 1], reg[:, 2]
F["cel_pm25"] = mediana_por(A["u_h3_7"])[:, 0]
COLS = b2.PROPIAS[:-1] + ["vec_lpm_8", "desv_vec_8", "reg_pm25", "reg_pm10", "reg_hum", "cel_pm25"]
y_all = A["lab_y"].astype(float); pl_all = A["lab_pl"]; val = A["lab_val"]; nodo = A["lab_node"]; xy = A["xy"]
ORG = {}
for nom, c in {"firma16": dict(feat="firma", fusion="ninguna", k=16, w_lugar=1), "entorno8": dict(feat="entorno", fusion="ninguna", k=8, w_lugar=1),
               "lugar8": dict(feat="lugar", fusion="ninguna", k=8, w_lugar=1)}.items():
    lb = bo.agrupa("kmeans", c, A, SEM); Z = bo.Z_de(c, A); cen = np.array([Z[lb == o].mean(0) for o in range(lb.max() + 1)]); ORG[nom] = (lb, cen)
COMUN = dict(learning_rate=[0.03, 0.1, 0.3], max_iter=[100, 200, 400, 800], max_leaf_nodes=[15, 31, 63], min_samples_leaf=[20, 100, 400], l2_regularization=[0.0, 1.0, 10.0])
ESP = {"arbol_global": {}, "arbol_jerarquico": dict(kg=[2, 4, 8], beta=[0.1, 0.3, 0.5, 0.7, 0.9]),
       "arbol_cellia": dict(organos=["firma16", "entorno8", "lugar8"], alfa=[0.1, 0.3, 0.5, 0.7, 0.9], tau=[0.25, 0.5, 1.0, 2.0])}
if os.environ.get("CELLIA_ARB_AMPLIADA"):   # 2.ª ronda: ganadores en el borde (α, β = 0,9; 800 iteraciones; hoja 400) → rejilla ampliada para TODAS las estrategias
    COMUN.update(learning_rate=[0.03, 0.1], max_iter=[400, 800, 1600], min_samples_leaf=[20, 100, 400, 1000])
    ESP["arbol_jerarquico"].update(beta=[0.7, 0.9, 0.95, 0.99]); ESP["arbol_cellia"].update(alfa=[0.7, 0.9, 0.95, 0.99])
ESP["arbol_global_res"] = dict(organos=["firma16", "entorno8", "lugar8"], alfa=[0.5, 0.7, 0.9, 0.99], tau=[0.5, 1.0, 2.0], nu=[0.5, 1.0],
    r_learning_rate=[0.03, 0.1], r_max_iter=[50, 100, 200, 400], r_max_leaf_nodes=[7, 15, 31], r_min_samples_leaf=[100, 400, 1000], r_l2_regularization=[1.0, 10.0])
if os.environ.get("CELLIA_ARB_RES_R2"):   # 2.ª ronda: ganador en el borde (τ = 2, lr 0,1, hoja 1 000, ν = 1) → rejilla ampliada
    ESP["arbol_global_res"].update(tau=[1.0, 2.0, 4.0, 8.0], r_learning_rate=[0.1, 0.3], r_min_samples_leaf=[400, 1000, 3000], nu=[1.0, 1.5])
BASE_CONF = json.load(open(os.environ["CELLIA_ARB_BASE"], encoding="utf8"))["arbol_global"] if os.environ.get("CELLIA_ARB_BASE") else None
if os.environ.get("CELLIA_ARB_SOLO"): ESP = {k: v for k, v in ESP.items() if k in os.environ["CELLIA_ARB_SOLO"].split(",")}
BASE = {}
HP = ("learning_rate", "max_iter", "max_leaf_nodes", "min_samples_leaf", "l2_regularization")
def ajusta(c, X, y, w, seed):
    k = np.arange(len(y))
    if len(k) > SUB: k = np.sort(np.random.default_rng(seed).choice(k, SUB, replace=False))
    m = HistGradientBoostingRegressor(loss="absolute_error", random_state=seed, **{h: c[h] for h in HP})
    return m.fit(X[k], y[k], sample_weight=None if w is None else w[k] / w[k].mean())
def evalua(est, c, seed):
    res = {}; byt = []
    for j, p in enumerate(A["pls"]):
        tr = (pl_all != p) & ~val; te = (pl_all == p) & val
        if not te.any() or not tr.any(): continue
        X0 = F[COLS].copy(); X0["idw"] = A["idw"][j]; X = X0.fillna(X0[tr].median()).values
        Xtr, ytr, ntr = X[tr], y_all[tr], nodo[tr]; clientes = np.unique(ntr); C = len(clientes); d = X.shape[1]
        nte = np.unique(nodo[te]); pred = {}
        h_arbol = 2 * (c.get("max_leaf_nodes") or BASE_CONF["max_leaf_nodes"]) * d * 256 * 2 * 4   # bytes de histogramas por cliente y árbol (≈ nodos abiertos × variables × bins × {g,h} × float32)
        if est == "arbol_global_res":
            if (j, seed) not in BASE: mb = ajusta(BASE_CONF, Xtr, ytr, None, seed); BASE[(j, seed)] = mb.predict(X)
            pb = BASE[(j, seed)]; rtr = ytr - pb[tr]
            lb, cen = ORG[c["organos"]]; G = lb.max() + 1
            D = np.linalg.norm(cen[:, None] - cen[None], axis=-1); D = D / D[D > 0].mean(); S = np.exp(-D / c["tau"]); np.fill_diagonal(S, 0); S = S / S.sum(1, keepdims=True)
            gs = lb[ntr]; Ng = np.bincount(gs, minlength=G).astype(float); g_te = {n: int(lb[n]) for n in nte}; a = c["alfa"]
            hold = np.isin(ntr, np.random.default_rng(SEM + j).choice(clientes, max(1, C // 4), replace=False))   # clientes de validación interna
            cr = {h[2:]: c[h] for h in c if h.startswith("r_")}
            byt.append(C * (BASE_CONF["max_iter"] + c["r_max_iter"] * len(set(g_te.values()))) * h_arbol)
            for o in sorted(set(g_te.values())):
                aa = a if Ng[o] > 0 else 1.0; w = aa * S[o, gs] / np.maximum(Ng[gs], 1) + np.where(gs == o, (1 - aa) / max(Ng[o], 1), 0.0)
                k_ = (w > 0) & ~hold; m = ajusta(cr, Xtr[k_], rtr[k_], w[k_], seed)
                hv = hold & (gs == o); nu = 0.0
                if hv.any():   # respaldo: la corrección solo se aplica si mejora en los clientes de validación interna del órgano
                    e0 = np.abs(rtr[hv]).mean(); e1 = np.abs(rtr[hv] - c["nu"] * m.predict(Xtr[hv])).mean(); nu = c["nu"] if e1 < e0 else 0.0
                for n in nte:
                    if g_te[n] == o: mt = te & (nodo == n); pred[n] = pb[mt] + nu * m.predict(X[mt])
        elif est == "arbol_global":
            m = ajusta(c, Xtr, ytr, None, seed); byt.append(C * c["max_iter"] * h_arbol)
            for n in nte: pred[n] = m.predict(X[te & (nodo == n)])
        else:
            if est == "arbol_jerarquico":
                km = KMeans(min(c["kg"], C), n_init=10, random_state=SEM).fit(xy[clientes]); g_cli = pd.Series(km.labels_, index=clientes); G = km.n_clusters
                g_te = {n: int(km.predict(xy[[n]])[0]) for n in nte}; gs = g_cli.loc[ntr].values; Ng = np.bincount(gs, minlength=G).astype(float)
                def pesos(o): return np.where(gs == o, (1 - c["beta"]) / max(Ng[o], 1), 0.0) + c["beta"] / len(gs)
                byt.append(C * c["max_iter"] * h_arbol * len(set(g_te.values())))
            else:
                lb, cen = ORG[c["organos"]]; G = lb.max() + 1
                D = np.linalg.norm(cen[:, None] - cen[None], axis=-1); D = D / D[D > 0].mean(); S = np.exp(-D / c["tau"]); np.fill_diagonal(S, 0); S = S / S.sum(1, keepdims=True)
                gs = lb[ntr]; Ng = np.bincount(gs, minlength=G).astype(float); g_te = {n: int(lb[n]) for n in nte}; a = c["alfa"]
                def pesos(o):
                    aa = a if Ng[o] > 0 else 1.0; w = aa * S[o, gs] / np.maximum(Ng[gs], 1)
                    return w + np.where(gs == o, (1 - aa) / max(Ng[o], 1), 0.0)
                byt.append(C * c["max_iter"] * h_arbol * len(set(g_te.values())))
            for o in sorted(set(g_te.values())):
                w = pesos(o); m = ajusta(c, Xtr[w > 0], ytr[w > 0], w[w > 0], seed)
                for n in nte:
                    if g_te[n] == o: pred[n] = m.predict(X[te & (nodo == n)])
        res[p] = float(np.mean([np.abs(pred[n] - y_all[te & (nodo == n)]).mean() for n in nte]))
    return res, float(np.mean(byt))
if os.environ.get("CELLIA_ARB_CONG"):   # evaluación de las configuraciones elegidas en la selección, 3 semillas
    PZ = json.load(open(os.environ["CELLIA_ARB_CONG"], encoding="utf8")); filas = []
    if "arbol_cellia" in PZ: PZ["arbol_cellia_sin_sinapsis"] = {**PZ["arbol_cellia"], "alfa": 0.0}
    for et, c in PZ.items():
        est = "arbol_cellia" if et == "arbol_cellia_sin_sinapsis" else et
        for s in range(3):
            t = time.time(); r, byt = evalua(est, c, SEM + 100 * s)
            filas.append(dict(estrategia=et, modelo="hgb", semilla=s, config=json.dumps(c, sort_keys=True), mae=float(np.mean(list(r.values()))), bytes_por_pliegue=byt, seg=time.time() - t, **{f"pl_{k}": v for k, v in r.items()}))
            L("eval", et, s, f"mae={filas[-1]['mae']:.3f}", f"{time.time()-t:.0f}s"); pd.DataFrame(filas).to_csv(f"{OUT}/arb_eval.csv", index=False)
    L("FIN"); sys.exit(0)
rng = np.random.default_rng(SEM + int(os.environ.get("CELLIA_ARB_RONDA", "0"))); filas = []
previas = set(pd.concat([pd.read_csv(x) for x in os.environ["CELLIA_ARB_PREVIAS"].split(",")]).apply(lambda r: r.estrategia + r.config, axis=1)) if os.environ.get("CELLIA_ARB_PREVIAS") else set()
for est in ESP:
    vistos = set()
    for _ in range(N * 50):
        if len(vistos) >= N: break
        sp = ESP[est] if est == "arbol_global_res" else {**COMUN, **ESP[est]}; c = {k: v[rng.integers(len(v))] for k, v in sp.items()}; cl = json.dumps(c, sort_keys=True)
        if cl in vistos or (est + cl) in previas: continue
        vistos.add(cl); t = time.time()
        try: r, byt = evalua(est, c, SEM)
        except Exception as ex: L("ERROR", est, cl, repr(ex)[:300]); continue
        filas.append(dict(estrategia=est, modelo="hgb", config=cl, mae=float(np.mean(list(r.values()))), bytes_por_pliegue=byt, seg=time.time() - t, **{f"pl_{k}": v for k, v in r.items()}))
        L(est, len(vistos), f"mae={filas[-1]['mae']:.3f}", f"{time.time()-t:.0f}s", cl); pd.DataFrame(filas).to_csv(f"{OUT}/arb_busqueda.csv", index=False)
L("FIN")
