"""Bloque A federado (selección: entrena 2019–2020, valida 2021, pliegues por estación). GPU.
Clientes = sensores etiquetados (cerca de una estación) fuera del pliegue evaluado. Cada cliente entrena con sus propias filas; solo se comparten
parámetros (y, en todas las estrategias por igual, las medianas de contexto y la normalización: mismo conjunto de variables S8 de §18 para todas).
Estrategias (mismo modelo, mismo presupuesto de búsqueda):
  central        — techo: el mismo modelo con todos los datos juntos
  local_vecino   — suelo: cada cliente solo; el sensor sin referencia usa la media de sus k clientes más cercanos
  fedavg         — un modelo global
  fedprox        — global con término proximal μ
  jerarquico     — FL jerárquico estándar: grupos por posición (k-medias), media dentro del grupo + mezcla β con el global
  cellia         — un modelo por órgano (k-medias de CelLIA: firma / entorno / lugar) + sinapsis: mezcla α con los órganos parecidos
                   (pesos softmax(−d/τ) entre centroides); los órganos sin clientes reciben solo la mezcla
Modelos: lineal y MLP (32-16), Huber sobre el objetivo estandarizado.
Uso: python fl_A.py CACHE SALIDA N_CONF [estrategias,separadas]"""
import sys, os, json, time, numpy as np, pandas as pd, torch, warnings
warnings.filterwarnings("ignore")
import busca_organos as bo, busca_organos2 as b2
DEV = torch.device("cuda:0" if torch.cuda.is_available() else "cpu"); SEM = 3000
f, OUT, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(OUT, exist_ok=True)
EST = sys.argv[4].split(",") if len(sys.argv) > 4 else ["central", "local_vecino", "fedavg", "fedprox", "jerarquico", "cellia"]
b2.init(f); A = b2.A; t0 = time.time(); LOG = open(f"{OUT}/fl_progreso.log", "a", encoding="utf8")
def L(*a): print(f"{time.time()-t0:7.0f}s", *a, file=LOG, flush=True)
# ---------- variables S8 (sensor + vecinos(8) + órgano/región + celda H3-7 + IDW): iguales para todas las estrategias ----------
def mediana_por(lb):
    df = pd.DataFrame(A["s_val"], columns=["pm25", "pm10", "hum"]); df["o"] = lb[A["s_node"]]; df["h"] = A["s_hora"]
    return df.groupby(["o", "h"]).transform("median").values[A["lab_row"]]
F = pd.DataFrame(A["lab_feat"], columns=b2.LABCOLS)
reg = mediana_por(np.zeros(len(A["nodes"]), int)); F["reg_pm25"], F["reg_pm10"], F["reg_hum"] = reg[:, 0], reg[:, 1], reg[:, 2]
F["cel_pm25"] = mediana_por(A["u_h3_7"])[:, 0]
COLS = b2.PROPIAS[:-1] + ["vec_lpm_8", "desv_vec_8", "reg_pm25", "reg_pm10", "reg_hum", "cel_pm25"]
y_all = A["lab_y"].astype(np.float32); pl_all = A["lab_pl"]; val = A["lab_val"]; nodo = A["lab_node"]; xy = A["xy"]
# órganos de CelLIA (para todos los nodos, también los sin referencia)
ORG = {}
for nom, c in {"firma16": dict(feat="firma", fusion="ninguna", k=16, w_lugar=1), "entorno8": dict(feat="entorno", fusion="ninguna", k=8, w_lugar=1),
               "lugar8": dict(feat="lugar", fusion="ninguna", k=8, w_lugar=1)}.items():
    lb = bo.agrupa("kmeans", c, A, SEM); Z = bo.Z_de(c, A); cen = np.array([Z[lb == o].mean(0) for o in range(lb.max() + 1)]); ORG[nom] = (lb, cen)
# ---------- motor ----------
def init_par(mod, d, C, g):
    if mod == "lineal": return {"w": torch.zeros(C, d, 1, device=DEV), "b": torch.zeros(C, 1, 1, device=DEV)}
    s = lambda a, b_: (torch.randn(a, b_, generator=g, device=DEV) * (2 / a) ** 0.5)
    p = {"W1": s(d, 32), "b1": torch.zeros(1, 32, device=DEV), "W2": s(32, 16), "b2": torch.zeros(1, 16, device=DEV), "W3": s(16, 1) * 0.1, "b3": torch.zeros(1, 1, device=DEV)}
    return {k: v[None].repeat(C, 1, 1) for k, v in p.items()}
def fwd(mod, p, X):   # X [C,B,d]
    if mod == "lineal": return (torch.bmm(X, p["w"]) + p["b"])[..., 0]
    h = torch.relu(torch.bmm(X, p["W1"]) + p["b1"]); h = torch.relu(torch.bmm(h, p["W2"]) + p["b2"]); return (torch.bmm(h, p["W3"]) + p["b3"])[..., 0]
def nbytes(p): return sum(v[0].numel() for v in p.values()) * 4
def entrena(est, c, mod, Xtr, ytr, cli, Xte, nte_cli, g):
    """Xtr [n,d], ytr [n], cli [n] índice de cliente 0..C-1. Devuelve función de predicción y bytes comunicados."""
    C = int(cli.max()) + 1; d = Xtr.shape[1]; orden = torch.argsort(cli); Xs, ys, cs = Xtr[orden], ytr[orden], cli[orden]
    cnt = torch.bincount(cs, minlength=C); ini = torch.cumsum(cnt, 0) - cnt; w_cli = cnt.float() / cnt.sum()
    R, E, B, lr = c["rondas"], c["pasos"], c["lote"], c["lr"]; byt = 0
    def pasos_locales(p, ancla=None, mu=0.0, n_pasos=E, quien=None):
        p = {k: v.clone().requires_grad_(True) for k, v in p.items()}
        q = torch.arange(C, device=DEV) if quien is None else quien
        for _ in range(n_pasos):
            u = torch.rand(len(q), B, generator=g, device=DEV); idx = ini[q, None] + (u * cnt[q, None]).long().clamp(max=(cnt[q, None] - 1))
            out = fwd(mod, p, Xs[idx]); l = torch.nn.functional.huber_loss(out, ys[idx], delta=1.0, reduction="none").mean(1).sum()
            if ancla is not None and mu > 0: l = l + 0.5 * mu * sum(((p[k] - ancla[k]) ** 2).flatten(1).sum(1) for k in p).sum()
            gr = torch.autograd.grad(l, list(p.values()))
            with torch.no_grad():
                for (k, v), gk in zip(p.items(), gr): v -= lr * gk.clamp(-5, 5)
        return {k: v.detach() for k, v in p.items()}
    media = lambda p, w: {k: (v * w.view(-1, *[1] * (v.dim() - 1))).sum(0, keepdim=True) for k, v in p.items()}
    if est == "central":
        p = init_par(mod, d, 1, g); p = {k: v.clone().requires_grad_(True) for k, v in p.items()}; n = len(ys)
        for _ in range(R * E):
            i = torch.randint(0, n, (1, B * 16), generator=g, device=DEV); out = fwd(mod, p, Xs[i]); l = torch.nn.functional.huber_loss(out, ys[i], delta=1.0)
            gr = torch.autograd.grad(l, list(p.values()))
            with torch.no_grad():
                for (k, v), gk in zip(p.items(), gr): v -= lr * gk.clamp(-5, 5)
        P = {k: v.detach() for k, v in p.items()}; return (lambda Xt, a: fwd(mod, P, Xt[None])[0]), 0
    if est == "local_vecino":
        p = pasos_locales(init_par(mod, d, C, g), n_pasos=R * E)
        def pred(Xt, a):   # a = (clientes vecinos [kv]) para el sensor
            return torch.stack([fwd(mod, {k: v[j:j + 1] for k, v in p.items()}, Xt[None])[0] for j in a]).mean(0)
        return pred, 0
    g_par = init_par(mod, d, 1, g)
    if est in ("fedavg", "fedprox"):
        for r in range(R):
            pl_ = pasos_locales({k: v.repeat(C, *[1] * (v.dim() - 1)) for k, v in g_par.items()}, ancla={k: v.repeat(C, *[1] * (v.dim() - 1)) for k, v in g_par.items()}, mu=c.get("mu", 0.0) if est == "fedprox" else 0.0)
            g_par = media(pl_, w_cli); byt += 2 * C * nbytes(g_par)
        return (lambda Xt, a: fwd(mod, g_par, Xt[None])[0]), byt
    # jerárquico estándar o CelLIA: modelos por grupo
    grp = c["_grupo_cli"]; G = c["_ngrupos"]; S = c.get("_sinapsis")   # grp [C] (grupo de cada cliente); S [G,G] pesos de sinapsis (filas suman 1) o None
    gp = {k: v.repeat(G, *[1] * (v.dim() - 1)) for k, v in g_par.items()}
    for r in range(R):
        pl_ = pasos_locales({k: v[grp] for k, v in gp.items()}, ancla={k: v[grp] for k, v in gp.items()}, mu=c.get("mu", 0.0))
        nuevo = {}
        for k, v in pl_.items():
            acc = torch.zeros_like(gp[k]); ww = torch.zeros(G, device=DEV)
            acc.index_add_(0, grp, v * cnt.float().view(-1, *[1] * (v.dim() - 1))); ww.index_add_(0, grp, cnt.float())
            con = ww > 0; nv = gp[k].clone(); nv[con] = acc[con] / ww[con].view(-1, *[1] * (v.dim() - 1)); nuevo[k] = nv
        if est == "jerarquico":
            glob = {k: (v * (torch.bincount(grp, weights=cnt.float(), minlength=G) / cnt.sum()).view(-1, *[1] * (v.dim() - 1))).sum(0, keepdim=True) for k, v in nuevo.items()}
            gp = {k: (1 - c["beta"]) * v + c["beta"] * glob[k] for k, v in nuevo.items()}
        else:   # CelLIA: sinapsis entre órganos (los órganos sin clientes toman solo la mezcla)
            con = torch.bincount(grp, minlength=G) > 0
            mix = {k: torch.einsum("ij,j...->i...", S, v) for k, v in nuevo.items()}
            gp = {k: torch.where(con.view(-1, *[1] * (v.dim() - 1)), (1 - c["alfa"]) * v + c["alfa"] * mix[k], mix[k]) for k, v in nuevo.items()}
        byt += 2 * C * nbytes(g_par) + (G * G * nbytes(g_par) if est == "cellia" else G * nbytes(g_par))
    return (lambda Xt, a: fwd(mod, {k: v[a:a + 1] for k, v in gp.items()}, Xt[None])[0]), byt
# ---------- espacio de búsqueda (mismo esquema y mismo presupuesto por estrategia) ----------
COMUN = dict(lr=[0.003, 0.01, 0.03, 0.1], pasos=[5, 10, 20], rondas=[30, 60, 120], lote=[64, 256])
ESP = {"central": {}, "local_vecino": dict(kv=[1, 3, 5]), "fedavg": {}, "fedprox": dict(mu=[0.001, 0.01, 0.1, 1.0]),
       "jerarquico": dict(kg=[2, 4, 8], beta=[0.0, 0.1, 0.3], mu=[0.0, 0.01]),
       "cellia": dict(organos=["firma16", "entorno8", "lugar8"], alfa=[0.1, 0.3, 0.5], tau=[0.5, 1.0, 2.0], mu=[0.0, 0.01])}
def evalua(est, mod, c, seed):
    g = torch.Generator(device=DEV).manual_seed(seed); res = {}; byt = []
    for j, p in enumerate(A["pls"]):
        tr = (pl_all != p) & ~val; te = (pl_all == p) & val
        X0 = F[COLS].copy(); X0["idw"] = A["idw"][j]; X = X0.values.astype(np.float32)
        mu_, sd_ = np.nanmean(X[tr], 0), np.nanstd(X[tr], 0) + 1e-6; X = np.nan_to_num((X - mu_) / sd_)   # normalización común (agregable)
        ym, ys_ = float(y_all[tr].mean()), float(y_all[tr].std())
        ntr = nodo[tr]; clientes = np.unique(ntr); ci = pd.Series(np.arange(len(clientes)), index=clientes)
        cc = dict(c)
        if est == "jerarquico":
            from sklearn.cluster import KMeans
            km = KMeans(min(c["kg"], len(clientes)), n_init=10, random_state=SEM).fit(xy[clientes]); cc["_grupo_cli"] = torch.tensor(km.labels_, device=DEV); cc["_ngrupos"] = km.n_clusters
            grupo_te = lambda n: int(km.predict(xy[[n]])[0])
        if est == "cellia":
            lb, cen = ORG[c["organos"]]; G = lb.max() + 1; cc["_grupo_cli"] = torch.tensor(lb[clientes], device=DEV); cc["_ngrupos"] = G
            D = np.linalg.norm(cen[:, None] - cen[None], axis=-1); D = D / D[D > 0].mean(); W = np.exp(-D / c["tau"]); np.fill_diagonal(W, 0); W = W / W.sum(1, keepdims=True)
            cc["_sinapsis"] = torch.tensor(W, dtype=torch.float32, device=DEV); grupo_te = lambda n: int(lb[n])
        Xt = torch.tensor(X[tr], device=DEV); yt = torch.tensor((y_all[tr] - ym) / ys_, device=DEV); clt = torch.tensor(ci.loc[ntr].values, device=DEV)
        pred_f, b_ = entrena(est, cc, mod, Xt, yt, clt, None, None, g); byt.append(b_)
        errs = []
        for n in np.unique(nodo[te]):
            m = te & (nodo == n); Xn = torch.tensor(X[m], device=DEV)
            if est == "local_vecino": a = np.argsort(np.linalg.norm(xy[clientes] - xy[n], axis=1))[: c["kv"]]
            elif est in ("jerarquico", "cellia"): a = grupo_te(n)
            else: a = None
            with torch.no_grad(): pr = pred_f(Xn, a).cpu().numpy() * ys_ + ym
            errs.append(np.abs(pr - y_all[m]).mean())
        res[p] = float(np.mean(errs))
    return res, float(np.mean(byt))
if os.environ.get("CELLIA_CONGELADO"):   # EVALUACIÓN: solo las configuraciones congeladas (config/protocolo_p2_congelado.json), 3 semillas cada una
    PZ = json.load(open(os.environ["CELLIA_CONGELADO"], encoding="utf8"))["A_federado"]; filas = []
    if os.environ.get("CELLIA_ABL_SINAPSIS"):   # exploratorio, posterior al registro: CelLIA congelado frente al mismo sin sinapsis (α = 0)
        PZ = {**{k: v for k, v in PZ.items() if k.startswith("cellia|")}, **{k.replace("cellia|", "cellia_sin_sinapsis|"): {**v, "alfa": 0.0} for k, v in PZ.items() if k.startswith("cellia|")}}
    for clave, c in sorted(PZ.items()):
        est, mod = clave.split("|"); est = "cellia" if est == "cellia_sin_sinapsis" else est; et_ = clave.split("|")[0]
        for s in range(3):
            t = time.time(); r, byt = evalua(est, mod, c, SEM + 100 * s)
            filas.append(dict(estrategia=et_, modelo=mod, semilla=s, config=json.dumps(c, sort_keys=True), mae=float(np.mean(list(r.values()))), bytes_por_pliegue=byt, seg=time.time() - t, **{f"pl_{k}": v for k, v in r.items()}))
            L("congelado", est, mod, s, f"mae={filas[-1]['mae']:.3f}"); pd.DataFrame(filas).to_csv(f"{OUT}/fl_eval.csv", index=False)
    L("FIN"); sys.exit(0)
if os.environ.get("CELLIA_AMPLIADA"):   # segunda ronda: rejilla ampliada en los bordes donde quedaron los ganadores (para TODAS las estrategias)
    COMUN.update(lr=[0.01, 0.03, 0.1, 0.3], rondas=[60, 120, 240])
    ESP["cellia"].update(alfa=[0.3, 0.5, 0.7, 0.9], tau=[0.25, 0.5, 1.0]); ESP["jerarquico"].update(beta=[0.1, 0.3, 0.5, 0.7]); ESP["fedprox"].update(mu=[0.001, 0.01, 0.1, 1.0, 3.0])
    if os.environ.get("CELLIA_RONDA") == "3":   # tercera ronda: los ganadores de la segunda siguen en el borde de lr y rondas
        COMUN.update(lr=[0.1, 0.3, 1.0], rondas=[120, 240, 480]); ESP["cellia"].update(alfa=[0.5, 0.7, 0.9, 0.97]); ESP["jerarquico"].update(beta=[0.3, 0.5, 0.7, 0.9])
    previas = set(pd.concat([pd.read_csv(x) for x in os.environ["CELLIA_AMPLIADA"].split(",")]).apply(lambda r: r.estrategia + r.modelo + r.config, axis=1))
else: previas = set()
rng = np.random.default_rng(SEM + (int(os.environ.get("CELLIA_RONDA", "2")) - 1 if previas else 0)); filas = []
for mod in ("lineal", "mlp"):
    for est in EST:
        vistos = set()
        for _ in range(N * 50):
            if len(vistos) >= N: break
            sp = {**COMUN, **ESP[est]}; c = {k: v[rng.integers(len(v))] for k, v in sp.items()}; cl = json.dumps(c, sort_keys=True)
            if cl in vistos or (est + mod + cl) in previas: continue
            vistos.add(cl); t = time.time()
            try: r, byt = evalua(est, mod, c, SEM + len(filas))
            except Exception as ex: L("ERROR", est, mod, cl, repr(ex)[:300]); continue
            filas.append(dict(estrategia=est, modelo=mod, config=cl, mae=float(np.mean(list(r.values()))), bytes_por_pliegue=byt, seg=time.time() - t, **{f"pl_{k}": v for k, v in r.items()}))
            L(est, mod, len(vistos), f"mae={filas[-1]['mae']:.3f}", f"{time.time()-t:.0f}s", cl)
            pd.DataFrame(filas).to_csv(f"{OUT}/fl_busqueda.csv", index=False)
L("FIN")
