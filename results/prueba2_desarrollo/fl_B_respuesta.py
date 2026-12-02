"""Bloque B · RESPUESTA (sobre la tarea C a +1 h, entradas C2): fallos inyectados en el entrenamiento de una fracción de clientes.
Antigua cabecera: Bloque C federado a +1 h (selección: entrena 2019–2020, valida 2021). Cada sensor es un cliente con su propia verdad.
Mismo motor que el bloque A (fl_A.py): central, local, FedAvg, FedProx, jerárquico (grupos por posición) y CelLIA (órganos + sinapsis).
Entradas C0 (solo el sensor) y C2 (+ DWD). Modelos lineal y MLP. Rejilla amplia desde el principio.
La selección se hace con 5 grupos de clientes (selección anidada sobre los grupos).
Uso: python fl_C.py RAIZ SALIDA N_CONF"""
import sys, os, json, time, numpy as np, pandas as pd, torch, warnings
warnings.filterwarnings("ignore")
RAIZ, OUT, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(OUT, exist_ok=True); SEM = 3000; PRO = f"{RAIZ}/data_p2/processed"
DEV = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
T0 = time.time(); LOG = open(f"{OUT}/flC_progreso.log", "a", encoding="utf8")
def L(*a): print(f"{time.time()-T0:7.0f}s", *a, file=LOG, flush=True)
horas = pd.date_range("2019-01-01", "2021-12-31 23:00", freq="h"); nH = len(horas)
H = pd.concat([pd.read_parquet(f"{PRO}/stuttgart/horario_pm/{a}.parquet", columns=["dev", "hora", "temp", "hum", "excluido", "lat_pm", "lon_pm"]).query("~excluido and temp == temp") for a in (2019, 2020, 2021)])
H["hora"] = H.hora.astype("datetime64[ns]"); cob = H.groupby("dev").agg(n=("temp", "size"), lat=("lat_pm", "median"), lon=("lon_pm", "median"))
todos = cob.index.values; K0 = len(todos); ixa = pd.Series(np.arange(K0), index=todos)
TA = np.full((K0, nH), np.nan, np.float32); RA = TA.copy(); ih = ((H.hora - horas[0]) / pd.Timedelta(hours=1)).astype(int).values; ik = ixa.loc[H.dev].values; TA[ik, ih] = H.temp.values; RA[ik, ih] = H.hum.values; del H
xyA = np.c_[(cob.lon.values - 9.18) * 73.3, (cob.lat.values - 48.78) * 111.3]
sel = np.random.default_rng(SEM).choice(np.flatnonzero(cob.n.values >= 0.8 * nH), 250, replace=False)   # 250 sensores con ≥80 % de cobertura

# ---------------- fallos en el ENTRENAMIENTO (2019–2020) de una fracción de clientes; 2021 queda limpio ----------------
FR = float(os.environ.get("CELLIA_FRAC", "0.1")); SF = int(os.environ.get("CELLIA_SEMILLA_FALLOS", "4100"))
rf = np.random.default_rng(SF); malos = rf.choice(sel, int(round(FR * len(sel))), replace=False); h21 = int(np.searchsorted(horas, pd.Timestamp("2021-01-01")))
FALLO_H = np.zeros((K0, nH), bool)
if FR > 0:
    for k in malos:
        cubierto = 0
        while cubierto < 0.25 * h21:
            dur = int(rf.choice([7, 14, 30])) * 24; h0 = int(rf.integers(0, h21 - dur)); h1 = h0 + dur; t_ = rf.choice(["desplazamiento", "deriva", "atascado"]); m = float(rf.choice([2, 4, 6])) * rf.choice([-1, 1])
            if t_ == "desplazamiento": TA[k, h0:h1] += m
            elif t_ == "deriva": TA[k, h0:h1] += m * np.linspace(0, 1, h1 - h0)
            else: TA[k, h0:h1] = TA[k, h0] if np.isfinite(TA[k, h0]) else np.nanmedian(TA[k, max(0, h0 - 48):h0])
            FALLO_H[k, h0:h1] = True; cubierto += dur
dw = pd.read_parquet(f"{PRO}/stuttgart/dwd_horario.parquet"); dw = dw[(dw.hora >= horas[0]) & (dw.hora <= horas[-1])]
dpos = dw.groupby("estacion")[["lat", "lon"]].first(); DV = {v: dw.pivot_table(index="hora", columns="estacion", values=v).reindex(index=horas, columns=dpos.index) for v in ("temp", "hum", "rocio", "presion")}
disp = pd.read_parquet(f"{PRO}/sel_stuttgart/dispositivos.parquet").set_index("dev")
LAGS = [0, 1, 2, 3, 6, 12, 23]; HZ = (1, 24)
filas_X = {c: [] for c in ("C0", "C1", "C2", "C3")}; Y = {h: [] for h in HZ}; META = []
DA = np.hypot(xyA[:, None, 0] - xyA[None, :, 0], xyA[:, None, 1] - xyA[None, :, 1]); np.fill_diagonal(DA, np.inf)
rng = np.random.default_rng(SEM)
for k in sel:
    t = TA[k]; r = RA[k]; vec = np.argsort(DA[k])[:8]; tv = np.nanmedian(TA[vec], 0)
    dd = np.hypot((cob.lat.values[k] - dpos.lat.values) * 111.3, (cob.lon.values[k] - dpos.lon.values) * 73.3); e3 = dpos.index.values[np.argsort(dd)[:3]]
    idx = np.arange(48, nH - 24); idx = np.sort(rng.choice(idx, 4000, replace=False))   # 4 000 instantes por sensor
    lag = lambda a: np.stack([a[idx - l] for l in LAGS], 1)
    hh = horas.hour.values[idx]; hs, hc = np.sin(2 * np.pi * hh / 24), np.cos(2 * np.pi * hh / 24)
    clim = np.nanmean(np.stack([t[idx + 1 - 24 * d] for d in range(1, 15) if True], 1), 1)   # misma hora (de t+1) en los 14 días previos
    c0 = np.c_[lag(t), hs, hc]; c1 = np.c_[c0, lag(r)]
    dwf = []
    for v in ("temp", "hum", "rocio"):
        for e in e3: dwf.append(np.stack([DV[v][e].values[idx - l] for l in (0, 1, 3, 23)], 1))
    for e in e3: p_ = DV["presion"][e].values; dwf.append(np.c_[p_[idx] - p_[idx - 3], p_[idx] - p_[idx - 12]])
    c2 = np.c_[c1, np.concatenate(dwf, 1)]; d_ = disp.loc[todos[k]] if todos[k] in disp.index else None
    st = np.array([d_[c] if d_ is not None else np.nan for c in ("elev", "uso_urbano", "uso_arbolado", "tpi", "pendiente")], np.float32)
    c3 = np.c_[c2, np.repeat(st[None], len(idx), 0)]
    for c, m in zip(("C0", "C1", "C2", "C3"), (c0, c1, c2, c3)): filas_X[c].append(m.astype(np.float32))
    for h in HZ: Y[h].append(t[idx + h])
    META.append(pd.DataFrame({"k": k, "i": idx, "pers1": t[idx], "pers24": t[idx + 1 - 1] if False else t[idx - 23], "clim24": np.nanmean(np.stack([t[idx + 24 - 24 * d] for d in range(1, 15)], 1), 1),
                              "clim1": np.nanmean(np.stack([t[idx + 1 - 24 * d] for d in range(1, 15)], 1), 1), "vec_anom1": tv[idx] + (t[idx] - tv[idx]), "vec1": tv[idx], "val": horas[idx] >= pd.Timestamp("2021-01-01")}))
X = {c: np.concatenate(v) for c, v in filas_X.items()}; Y = {h: np.concatenate(v) for h, v in Y.items()}; M = pd.concat(META, ignore_index=True)
val = M.val.values; L("filas", len(M), "validación", int(val.sum()))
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
    def agrega(p, w):   # respuestas sin aislar: media, media recortada, mediana, Krum, mediana geométrica
        a = c.get("agg", "media")
        if a == "media": return media(p, w)
        ks = list(p); V = torch.cat([p[k].flatten(1) for k in ks], 1); n = V.shape[0]
        if a == "recortada":
            q = int(c["recorte"] * n); S, _ = torch.sort(V, 0); v = S[q:n - q].mean(0)
        elif a == "mediana": v = V.median(0).values
        elif a == "krum":
            f_ = int(c["f_krum"] * n); D2 = torch.cdist(V, V) ** 2; s = torch.sort(D2, 1).values[:, 1:max(2, n - f_ - 1)].sum(1); v = V[torch.argmin(s)]
        else:
            v = V.mean(0)
            for _ in range(8): d_ = torch.norm(V - v, dim=1).clamp(min=1e-6); v = (V / d_[:, None]).sum(0) / (1 / d_).sum()
        out, i = {}, 0
        for k in ks: m_ = p[k][0].numel(); out[k] = v[i:i + m_].view(1, *p[k].shape[1:]); i += m_
        return out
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
    rep_ = lambda p: {k: v.repeat(C, *[1] * (v.dim() - 1)) for k, v in p.items()}
    if est == "ditto":   # global FedAvg + modelo personal de cada cliente con ancla proximal al global (Li et al., 2021)
        pc = rep_(g_par)
        for r in range(R):
            pl_ = pasos_locales(rep_(g_par)); g_par = media(pl_, w_cli)
            pc = pasos_locales(pc, ancla=rep_(g_par), mu=c["mu_d"]); byt += 2 * C * nbytes(g_par)
        return (lambda Xt, a: fwd(mod, {k: v[a:a + 1] for k, v in pc.items()}, Xt[None])[0]), byt
    if est == "fedrep":   # cuerpo compartido (media) + cabeza personal que nunca se comparte (Collins et al., 2021)
        cab = {"b"} if mod == "lineal" else {"W3", "b3"}; pc = rep_(g_par)
        for r in range(R):
            ini_p = {k: (pc[k] if k in cab else rep_(g_par)[k]) for k in g_par}; pl_ = pasos_locales(ini_p)
            for k in cab: pc[k] = pl_[k]
            gm = media(pl_, w_cli); g_par = {k: (gm[k] if k not in cab else g_par[k]) for k in g_par}
            byt += 2 * C * sum(v[0].numel() for k, v in g_par.items() if k not in cab) * 4
        return (lambda Xt, a: fwd(mod, {k: (pc[k][a:a + 1] if k in cab else g_par[k]) for k in g_par}, Xt[None])[0]), byt
    if est in ("fedavg", "fedprox"):
        for r in range(R):
            pl_ = pasos_locales({k: v.repeat(C, *[1] * (v.dim() - 1)) for k, v in g_par.items()}, ancla={k: v.repeat(C, *[1] * (v.dim() - 1)) for k, v in g_par.items()}, mu=c.get("mu", 0.0) if est == "fedprox" else 0.0)
            g_par = agrega(pl_, w_cli); byt += 2 * C * nbytes(g_par)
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

Y1 = Y[1]   # X, Y y M ya vienen concatenados de la preparación
y0 = TA[M.k.values, M.i.values]; dif = (Y1 - y0).astype(np.float32); val = M.val.values; cli_all = pd.factorize(M.k.values)[0]
ok = np.isfinite(dif) & np.isfinite(y0); L("filas", len(M), "válidas", int(ok.sum()))
Kc = cli_all.max() + 1; kmap = pd.factorize(M.k.values)[1]; xyc = xyA[kmap]
grupo_cli = np.random.default_rng(SEM).integers(5, size=Kc)
envc = disp.reindex(todos[kmap])[["elev", "uso_urbano", "uso_arbolado"]]; envc = envc.fillna(envc.median()); Ec = ((envc - envc.mean()) / envc.std()).values
from sklearn.cluster import KMeans
ORGC = {}
for nom, Z in {"lugar8": xyc / 10, "entorno8": Ec, "lugar_entorno8": np.c_[xyc / 10, Ec]}.items():
    lb = KMeans(8, n_init=10, random_state=SEM).fit_predict(Z); cen = np.array([Z[lb == o].mean(0) for o in range(8)]); ORGC[nom] = (lb, cen)
COMUN = dict(lr=[0.01, 0.03, 0.1, 0.3, 1.0], pasos=[5, 10, 20], rondas=[60, 120, 240, 480], lote=[64, 256])
ESP = {"central": {}, "local": {}, "fedavg": {}, "fedprox": dict(mu=[0.001, 0.01, 0.1, 1.0, 3.0]),
       "jerarquico": dict(kg=[2, 4, 8, 16], beta=[0.0, 0.1, 0.3, 0.5, 0.7, 0.9], mu=[0.0, 0.01]),
       "cellia": dict(organos=["lugar8", "entorno8", "lugar_entorno8"], alfa=[0.1, 0.3, 0.5, 0.7, 0.9, 0.97], tau=[0.25, 0.5, 1.0, 2.0], mu=[0.0, 0.01]),
       "cellia_lkc": dict(organos=["lugar8", "entorno8", "lugar_entorno8"], alfa=[0.1, 0.3, 0.5, 0.7, 0.9, 0.97], tau=[0.25, 0.5, 1.0, 2.0], mu=[0.0, 0.01],
                          lam=[1.0, 10.0, 100.0, 1000.0, 10000.0], correccion=["sesgo", "sesgo_pendiente"]),
       "fedavg_lkc": dict(lam=[1.0, 10.0, 100.0, 1000.0, 10000.0], correccion=["sesgo", "sesgo_pendiente"]),
       "ditto": dict(mu_d=[0.001, 0.01, 0.1, 1.0, 3.0]), "fedrep": {}}
import os as _os
if _os.environ.get("CELLIA_SOLO_NUEVAS"): ESP = {k: v for k, v in ESP.items() if k in ("cellia_lkc", "fedavg_lkc", "ditto", "fedrep")}
def evalua(est, mod, conj, c, seed):
    g = torch.Generator(device=DEV).manual_seed(seed)
    Xc = X[conj]; tr = ~val & ok; te = val & ok
    mu_, sd_ = np.nanmean(Xc[tr], 0), np.nanstd(Xc[tr], 0) + 1e-6; Xn = np.nan_to_num((Xc - mu_) / sd_).astype(np.float32)
    ym, ys_ = float(dif[tr].mean()), float(dif[tr].std())
    cc = dict(c)
    if est == "jerarquico":
        km = KMeans(c["kg"], n_init=10, random_state=SEM).fit(xyc); cc["_grupo_cli"] = torch.tensor(km.labels_, device=DEV); cc["_ngrupos"] = c["kg"]
    base = {"cellia_lkc": "cellia", "fedavg_lkc": "fedavg"}.get(est, est)
    if base == "cellia":
        lb, cen = ORGC[c["organos"]]; Dd = np.linalg.norm(cen[:, None] - cen[None], axis=-1); Dd = Dd / Dd[Dd > 0].mean(); W = np.exp(-Dd / c["tau"]); np.fill_diagonal(W, 0); W = W / W.sum(1, keepdims=True)
        cc["_grupo_cli"] = torch.tensor(lb, device=DEV); cc["_ngrupos"] = 8; cc["_sinapsis"] = torch.tensor(W, dtype=torch.float32, device=DEV)
    e_ = "local_vecino" if est == "local" else base
    if est == "local": cc["kv"] = 1
    Xt = torch.tensor(Xn[tr], device=DEV); yt = torch.tensor((dif[tr] - ym) / ys_, device=DEV); clt = torch.tensor(cli_all[tr], device=DEV)
    pred_f, byt = entrena(e_, cc, mod, Xt, yt, clt, None, None, g)
    grupo_de = lambda k: [k] if est == "local" else (int(cc["_grupo_cli"][k]) if base in ("jerarquico", "cellia") else (k if est in ("ditto", "fedrep") else None))
    CORR = {}
    if est.endswith("_lkc"):   # LKC: corrección propia de cada célula-cliente, encogida hacia el modelo compartido: (AᵀA+λI)⁻¹Aᵀr
        for k in range(Kc):
            m = tr & (cli_all == k)
            if not m.any(): CORR[k] = (0.0, 0.0); continue
            with torch.no_grad(): p_ = pred_f(torch.tensor(Xn[m], device=DEV), grupo_de(k)).cpu().numpy()
            r_ = (dif[m] - ym) / ys_ - p_
            A = np.c_[np.ones(len(p_)), p_] if c["correccion"] == "sesgo_pendiente" else np.ones((len(p_), 1))
            w_ = np.linalg.solve(A.T @ A + c["lam"] * np.eye(A.shape[1]), A.T @ r_); CORR[k] = (float(w_[0]), float(w_[1]) if len(w_) > 1 else 0.0)
        byt += 8 * Kc * 0   # la corrección se queda en el cliente: no se comunica
    err = np.full(Kc, np.nan); err_malo = []
    for k in range(Kc):
        m = te & (cli_all == k)
        if not m.any(): err[k] = np.nan; continue
        with torch.no_grad(): p_ = pred_f(torch.tensor(Xn[m], device=DEV), grupo_de(k)).cpu().numpy()
        if k in CORR: a0, b0 = CORR[k]; p_ = p_ + a0 + b0 * p_
        pr = p_ * ys_ + ym
        err[k] = np.abs(y0[m] + pr - Y1[m]).mean()
    malo_k = np.isin(kmap, malos)
    return {**{f"g{q}": float(np.nanmean(err[grupo_cli == q])) for q in range(5)}, "mae_sanos": float(np.nanmean(err[~malo_k])), "mae_con_fallos": float(np.nanmean(err[malo_k])) if malo_k.any() else np.nan}, float(np.nanmean(err)), byt

# detección simulada con el punto de trabajo de CelLIA por órgano en la selección del bloque B (exhaustividad 0,539 con 5 % de falsos)
REC, FPR = 0.539, 0.05; dia_i = M.i.values // 24
fd = np.zeros((K0, nH // 24 + 2), bool); rd = np.random.default_rng(SF + 1)
FD = FALLO_H[:, : (nH // 24) * 24].reshape(K0, -1, 24).any(2)
marc = np.where(FD, rd.random(FD.shape) < REC, rd.random(FD.shape) < FPR)
fila_mala = FALLO_H[M.k.values, M.i.values] | FALLO_H[M.k.values, np.minimum(M.i.values + 1, nH - 1)]   # verdad (oráculo)
fila_marc = marc[M.k.values, np.minimum(dia_i, marc.shape[1] - 1)]
cli_malo = np.isin(M.k.values, malos)
BASE = {"lineal": dict(lote=64, lr=0.01, pasos=20, rondas=480), "mlp": dict(lote=256, lr=1.0, pasos=20, rondas=480)}
CEL = {"lineal": dict(alfa=0.5, lote=64, lr=0.03, mu=0.0, organos="entorno8", pasos=20, rondas=480, tau=1.0), "mlp": dict(alfa=0.5, lote=256, lr=0.1, mu=0.01, organos="lugar_entorno8", pasos=20, rondas=480, tau=0.5)}
RESP = [("a_solo_alerta", "fedavg", dict(), "nada"), ("b_media_recortada_10", "fedavg", dict(agg="recortada", recorte=0.1), "nada"), ("b_media_recortada_20", "fedavg", dict(agg="recortada", recorte=0.2), "nada"),
        ("c_mediana", "fedavg", dict(agg="mediana"), "nada"), ("d_krum", "fedavg", dict(agg="krum", f_krum=FR if FR > 0 else 0.1), "nada"), ("e_mediana_geometrica", "fedavg", dict(agg="geomed"), "nada"),
        ("f_aislar_y_organo_cellia", "cellia", dict(), "marcadas"), ("f_aislar_fedavg", "fedavg", dict(), "marcadas"), ("g_desaprender_reentrenar", "fedavg", dict(), "marcadas"),
        ("h_recortada_y_aislar", "fedavg", dict(agg="recortada", recorte=0.1), "marcadas"), ("cellia_sin_respuesta", "cellia", dict(), "nada"), ("oraculo_quitar_fallos", "fedavg", dict(), "verdad")]
filas = []
for mod in ("lineal", "mlp"):
    for nom, est, extra, quitar in RESP:
        c = {**(CEL[mod] if est == "cellia" else BASE[mod]), **extra}; t0 = time.time()
        quita = {"nada": np.zeros(len(M), bool), "marcadas": fila_marc, "verdad": fila_mala}[quitar]
        ok_bak = ok.copy(); ok &= ~(quita & ~val)   # solo se quitan filas del entrenamiento
        try: r, mae_, byt = evalua(est, mod, "C2", c, SEM + 7)
        finally: ok = ok_bak
        filas.append(dict(fraccion=FR, semilla=SF, modelo=mod, respuesta=nom, mae=mae_, filas_quitadas=int((quita & ~val).sum()), seg=time.time() - t0, **r))
        L(FR, SF, mod, nom, f"mae={mae_:.4f}")
        pd.DataFrame(filas).to_csv(f"{OUT}/B_respuesta_{FR}_{SF}.csv", index=False)
L("FIN")
