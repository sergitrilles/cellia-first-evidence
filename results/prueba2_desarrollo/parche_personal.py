"""Añade a fl_C.py y fl_C24.py: Ditto, FedRep (en el motor), y la corrección local de la LKC (agrupamiento parcial) sobre CelLIA y sobre FedAvg."""
import sys
for f in ("fl_C.py", "fl_C24.py"):
    t = open(f, encoding="utf8").read()
    def rep(a, b):
        global t
        assert a in t, (f, a[:70]); t = t.replace(a, b, 1)
    # ---- motor: Ditto y FedRep ----
    rep('''    g_par = init_par(mod, d, 1, g)
    if est in ("fedavg", "fedprox"):''', '''    g_par = init_par(mod, d, 1, g)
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
    if est in ("fedavg", "fedprox"):''')
    # ---- espacio de búsqueda ----
    rep('''       "cellia": dict(organos=["lugar8", "entorno8", "lugar_entorno8"], alfa=[0.1, 0.3, 0.5, 0.7, 0.9, 0.97], tau=[0.25, 0.5, 1.0, 2.0], mu=[0.0, 0.01])}''',
        '''       "cellia": dict(organos=["lugar8", "entorno8", "lugar_entorno8"], alfa=[0.1, 0.3, 0.5, 0.7, 0.9, 0.97], tau=[0.25, 0.5, 1.0, 2.0], mu=[0.0, 0.01]),
       "cellia_lkc": dict(organos=["lugar8", "entorno8", "lugar_entorno8"], alfa=[0.1, 0.3, 0.5, 0.7, 0.9, 0.97], tau=[0.25, 0.5, 1.0, 2.0], mu=[0.0, 0.01],
                          lam=[1.0, 10.0, 100.0, 1000.0, 10000.0], correccion=["sesgo", "sesgo_pendiente"]),
       "fedavg_lkc": dict(lam=[1.0, 10.0, 100.0, 1000.0, 10000.0], correccion=["sesgo", "sesgo_pendiente"]),
       "ditto": dict(mu_d=[0.001, 0.01, 0.1, 1.0, 3.0]), "fedrep": {}}
import os as _os
if _os.environ.get("CELLIA_SOLO_NUEVAS"): ESP = {k: v for k, v in ESP.items() if k in ("cellia_lkc", "fedavg_lkc", "ditto", "fedrep")}''')
    # ---- evalua: base de las *_lkc y corrección local por agrupamiento parcial ----
    rep('''    if est == "cellia":
        lb, cen = ORGC[c["organos"]]''', '''    base = {"cellia_lkc": "cellia", "fedavg_lkc": "fedavg"}.get(est, est)
    if base == "cellia":
        lb, cen = ORGC[c["organos"]]''')
    rep('''    e_ = "local_vecino" if est == "local" else est''', '''    e_ = "local_vecino" if est == "local" else base''')
    rep('''    pred_f, byt = entrena(e_, cc, mod, Xt, yt, clt, None, None, g)''', '''    pred_f, byt = entrena(e_, cc, mod, Xt, yt, clt, None, None, g)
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
        byt += 8 * Kc * 0   # la corrección se queda en el cliente: no se comunica''')
    rep('''        a = [k] if est == "local" else (int(cc["_grupo_cli"][k]) if est in ("jerarquico", "cellia") else None)
        with torch.no_grad(): pr = pred_f(torch.tensor(Xn[m], device=DEV), a).cpu().numpy() * ys_ + ym''', '''        with torch.no_grad(): p_ = pred_f(torch.tensor(Xn[m], device=DEV), grupo_de(k)).cpu().numpy()
        if k in CORR: a0, b0 = CORR[k]; p_ = p_ + a0 + b0 * p_
        pr = p_ * ys_ + ym''')
    open(f, "w", encoding="utf8").write(t); print(f, "parcheado")
