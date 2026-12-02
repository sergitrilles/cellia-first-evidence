"""EXPLORATORIO (mejoras propuestas tras la prueba 2). Genera copias modificadas de los scripts registrados, sin tocarlos:
  fl_arboles_res.py  (A)  arbol_global_res: árbol federado global (configuración congelada) + corrección del residuo por órgano con sinapsis,
                          encogida (ν) y con respaldo: en cada órgano, si la corrección no mejora en clientes de validación interna, se queda el global.
  bloque_B_mej.py    (B)  19_cusum_residuo: CUSUM sobre el residuo respecto a los vecinos / tejido (no respecto a la mediana regional),
                          opcionalmente confirmado por el punto de rocío (cruz). CELLIA_B_FAMILIAS restringe las familias; CELLIA_B_CONG_EXTRA añade congeladas.
  bloque_R_mej.py    (R)  E7: combinación w·LKC + (1−w)·IDW (w de 0 a 1), sobre E5 (con órgano) y E6 (sin órgano).
  fl_C24_mej.py      (C)  cellia_rep: CelLIA (órganos + sinapsis) con cabeza personal de cada cliente (como FedRep) y, opcionalmente, corrección LKC.
Uso: python mejoras_parchea.py   (en la carpeta de los scripts)"""
def parchea(src, dst, reps):
    t = open(src, encoding="utf8").read()
    for a, b in reps:
        assert t.count(a) == 1, (src, t.count(a), a[:90]); t = t.replace(a, b, 1)
    open(dst, "w", encoding="utf8").write(t); print(dst, "generado")

# ============================== A · árboles ==============================
parchea("fl_arboles.py", "fl_arboles_res.py", [
('''Uso: python fl_arboles.py''', '''MEJORA (exploratoria): arbol_global_res = árbol global congelado (CELLIA_ARB_BASE, json) + corrección del residuo por órgano con sinapsis,
encogida ν y con respaldo por validación interna de clientes (25 % de los clientes de entrenamiento, semilla fija). CELLIA_ARB_SOLO restringe las estrategias.
Uso: python fl_arboles_res.py'''),
('''HP = ("learning_rate",''', '''ESP["arbol_global_res"] = dict(organos=["firma16", "entorno8", "lugar8"], alfa=[0.5, 0.7, 0.9, 0.99], tau=[0.5, 1.0, 2.0], nu=[0.5, 1.0],
    r_learning_rate=[0.03, 0.1], r_max_iter=[50, 100, 200, 400], r_max_leaf_nodes=[7, 15, 31], r_min_samples_leaf=[100, 400, 1000], r_l2_regularization=[1.0, 10.0])
if os.environ.get("CELLIA_ARB_RES_R2"):   # 2.ª ronda: ganador en el borde (τ = 2, lr 0,1, hoja 1 000, ν = 1) → rejilla ampliada
    ESP["arbol_global_res"].update(tau=[1.0, 2.0, 4.0, 8.0], r_learning_rate=[0.1, 0.3], r_min_samples_leaf=[400, 1000, 3000], nu=[1.0, 1.5])
BASE_CONF = json.load(open(os.environ["CELLIA_ARB_BASE"], encoding="utf8"))["arbol_global"] if os.environ.get("CELLIA_ARB_BASE") else None
if os.environ.get("CELLIA_ARB_SOLO"): ESP = {k: v for k, v in ESP.items() if k in os.environ["CELLIA_ARB_SOLO"].split(",")}
BASE = {}
HP = ("learning_rate",'''),
('''        if est == "arbol_global":''', '''        if est == "arbol_global_res":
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
        elif est == "arbol_global":'''),
('''    PZ = json.load(open(os.environ["CELLIA_ARB_CONG"], encoding="utf8")); PZ["arbol_cellia_sin_sinapsis"] = {**PZ["arbol_cellia"], "alfa": 0.0}; filas = []''',
 '''    PZ = json.load(open(os.environ["CELLIA_ARB_CONG"], encoding="utf8")); filas = []
    if "arbol_cellia" in PZ: PZ["arbol_cellia_sin_sinapsis"] = {**PZ["arbol_cellia"], "alfa": 0.0}'''),
('''        h_arbol = 2 * c["max_leaf_nodes"] * d''', '''        h_arbol = 2 * (c.get("max_leaf_nodes") or BASE_CONF["max_leaf_nodes"]) * d'''),
('''        sp = {**COMUN, **ESP[est]}; c =''', '''        sp = ESP[est] if est == "arbol_global_res" else {**COMUN, **ESP[est]}; c ='''),
])

# ============================== B · CUSUM sobre el residuo espacial ==============================
parchea("bloque_B.py", "bloque_B_mej.py", [
('''Uso: python bloque_B.py''', '''MEJORA (exploratoria): familia 19_cusum_residuo. CELLIA_B_FAMILIAS (lista) restringe las familias; CELLIA_B_CONG_EXTRA (json) añade configuraciones congeladas.
Uso: python bloque_B_mej.py'''),
('''SEM = int(os.environ.get("CELLIA_B_SEMILLA", "3000")); CONG = json.load(open(os.environ["CELLIA_B_CONGELADO"], encoding="utf8"))["B_deteccion"] if os.environ.get("CELLIA_B_CONGELADO") else None''',
 '''SEM = int(os.environ.get("CELLIA_B_SEMILLA", "3000")); CONG = json.load(open(os.environ["CELLIA_B_CONGELADO"], encoding="utf8"))["B_deteccion"] if os.environ.get("CELLIA_B_CONGELADO") else None
if CONG and os.environ.get("CELLIA_B_CONG_EXTRA"): CONG.update(json.load(open(os.environ["CELLIA_B_CONG_EXTRA"], encoding="utf8")))'''),
(''' "18_hgb_sup": dict(vec=["k8", "k16"], win=[30], hojas=[15, 31], iter=[100, 300], n=[1, 2]),
}''', ''' "18_hgb_sup": dict(vec=["k8", "k16"], win=[30], hojas=[15, 31], iter=[100, 300], n=[1, 2]),
 "19_cusum_residuo": dict(vec=["r1", "r3", "k8", "k16", "tej"], k=[0.5, 1.0, 2.0], win=[14, 30, 60], cruz=[0.0, 1.0]),
}
if os.environ.get("CELLIA_B_K_AMPLIADA"):   # 2.ª ronda: ganadores de CUSUM (03 y 19) en el borde k = 2 → k ampliado para las dos familias
    ESP["03_cusum"]["k"] = [2.0, 3.0, 4.0, 6.0]; ESP["19_cusum_residuo"]["k"] = [2.0, 3.0, 4.0, 6.0]
if os.environ.get("CELLIA_B_WIN_AMPLIADA"):   # 3.ª ronda: ganador de 19 en el borde de la ventana (60 d) → ventana ampliada para las dos familias
    ESP["03_cusum"].update(k=[2.0, 3.0, 4.0], win=[30, 60, 90, 120]); ESP["19_cusum_residuo"].update(k=[2.0, 3.0, 4.0], win=[30, 60, 90, 120])
if os.environ.get("CELLIA_B_FAMILIAS"): ESP = {k: v for k, v in ESP.items() if k in os.environ["CELLIA_B_FAMILIAS"].split(",")}'''),
('''    elif fam == "17_cellia_organo":''', '''    elif fam == "19_cusum_residuo":   # CUSUM del residuo respecto al contexto espacial: un cambio real compartido por los vecinos se cancela
        a = c_(f"cr{c['vec']}{c['k']}{c['win']}", lambda: cusum(V[c["vec"]], c["k"], c["win"]))
        b = c_(f"crr{c['k']}{c['win']}", lambda: cusum(V["rocio"], c["k"], c["win"])); s = a - c["cruz"] * np.maximum(a - b, 0)   # cruz=1: mín(T, rocío)
    elif fam == "17_cellia_organo":'''),
])

# ============================== R · LKC + IDW ==============================
parchea("bloque_R.py", "bloque_R_mej.py", [
('''Uso: python bloque_R.py''', '''MEJORA (exploratoria): E7 = w·LKC + (1−w)·IDW, w ∈ {0, 0,25, 0,5, 0,75, 1}, sobre E5 y E6 (configuraciones congeladas).
Uso: python bloque_R_mej.py'''),
('''    for nom, c, f_ in SIMPLES: anota(nom, c, *eval_todo(f_(obj), f_(li)))''',
 '''    PRED = {}
    for nom, c, f_ in SIMPLES: po_, pl_ = f_(obj), f_(li); PRED[nom] = (po_, pl_); anota(nom, c, *eval_todo(po_, pl_))'''),
('''            anota(nom, c, *eval_todo(pob, pll))''', '''            anota(nom, c, *eval_todo(pob, pll)); PRED[nom] = (pob, pll)'''),
('''L("FIN")''', '''    for b_ in ("E5_lkc_cellia", "E6_lkc_sin_organo"):   # MEJORA: combinación con el IDW congelado
        if b_ not in PRED or "E1_idw" not in PRED: continue
        for w in (0.0, 0.25, 0.5, 0.75, 1.0):
            anota(f"E7_{b_[:2]}_mas_idw", dict(w=w), *eval_todo(w * PRED[b_][0] + (1 - w) * PRED["E1_idw"][0], w * PRED[b_][1] + (1 - w) * PRED["E1_idw"][1]))
L("FIN")'''),
])

# ============================== C · CelLIA personalizado ==============================
parchea("fl_C24.py", "fl_C24_mej.py", [
('''Uso: python fl_C.py''', '''MEJORA (exploratoria): cellia_rep = CelLIA con cabeza personal (FedRep) y corrección LKC opcional. CELLIA_C_SOLO restringe las estrategias;
CELLIA_C_CONG_EXTRA (json) sustituye las configuraciones congeladas.
Uso: python fl_C24_mej.py'''),
('''CONG = json.load(open(os.environ["CELLIA_C_CONGELADO"], encoding="utf8"))["C_24h_icon"] if os.environ.get("CELLIA_C_CONGELADO") else None''',
 '''CONG = json.load(open(os.environ["CELLIA_C_CONGELADO"], encoding="utf8"))["C_24h_icon"] if os.environ.get("CELLIA_C_CONGELADO") else None
if CONG and os.environ.get("CELLIA_C_CONG_EXTRA"): CONG = json.load(open(os.environ["CELLIA_C_CONG_EXTRA"], encoding="utf8"))'''),
('''    gp = {k: v.repeat(G, *[1] * (v.dim() - 1)) for k, v in g_par.items()}
    for r in range(R):
        pl_ = pasos_locales({k: v[grp] for k, v in gp.items()}, ancla={k: v[grp] for k, v in gp.items()}, mu=c.get("mu", 0.0))''',
 '''    gp = {k: v.repeat(G, *[1] * (v.dim() - 1)) for k, v in g_par.items()}
    cab = ({"b"} if mod == "lineal" else {"W3", "b3"}) if est == "cellia_rep" else set(); pc = {k: g_par[k].repeat(C, *[1] * (g_par[k].dim() - 1)) for k in cab}
    for r in range(R):
        ini_p = {k: (pc[k] if k in cab else v[grp]) for k, v in gp.items()}
        pl_ = pasos_locales(ini_p, ancla=ini_p, mu=c.get("mu", 0.0))
        for k in cab: pc[k] = pl_[k]   # la cabeza personal nunca se comparte'''),
('''        byt += 2 * C * nbytes(g_par) + (G * G * nbytes(g_par) if est == "cellia" else G * nbytes(g_par))
    return (lambda Xt, a: fwd(mod, {k: v[a:a + 1] for k, v in gp.items()}, Xt[None])[0]), byt''',
 '''        byt += 2 * C * nbytes(g_par) + (G * G * nbytes(g_par) if est.startswith("cellia") else G * nbytes(g_par))
    if est == "cellia_rep": return (lambda Xt, a: fwd(mod, {k: (pc[k][a[0]:a[0] + 1] if k in cab else v[a[1]:a[1] + 1]) for k, v in gp.items()}, Xt[None])[0]), byt
    return (lambda Xt, a: fwd(mod, {k: v[a:a + 1] for k, v in gp.items()}, Xt[None])[0]), byt'''),
('''       "ditto": dict(mu_d=[0.001, 0.01, 0.1, 1.0, 3.0]), "fedrep": {}}''', '''       "ditto": dict(mu_d=[0.001, 0.01, 0.1, 1.0, 3.0]), "fedrep": {},
       "cellia_rep": dict(organos=["lugar8", "entorno8", "lugar_entorno8"], alfa=[0.1, 0.3, 0.5, 0.7, 0.9, 0.97], tau=[0.25, 0.5, 1.0, 2.0], mu=[0.0, 0.01],
                          lam=[1.0, 10.0, 100.0, 1000.0, 10000.0], correccion=["ninguna", "sesgo", "sesgo_pendiente"])}'''),
('''if _os.environ.get("CELLIA_SOLO_NUEVAS"):''', '''if _os.environ.get("CELLIA_C_SOLO"): ESP = {k: v for k, v in ESP.items() if k in _os.environ["CELLIA_C_SOLO"].split(",")}
if _os.environ.get("CELLIA_SOLO_NUEVAS"):'''),
('''    if base == "cellia":''', '''    if base in ("cellia", "cellia_rep"):'''),
('''    grupo_de = lambda k: [k] if est == "local" else (int(cc["_grupo_cli"][k]) if base in ("jerarquico", "cellia") else (k if est in ("ditto", "fedrep") else None))''',
 '''    grupo_de = lambda k: [k] if est == "local" else ((k, int(cc["_grupo_cli"][k])) if est == "cellia_rep" else (int(cc["_grupo_cli"][k]) if base in ("jerarquico", "cellia") else (k if est in ("ditto", "fedrep") else None)))'''),
('''    if est.endswith("_lkc"):''', '''    if est.endswith("_lkc") or (est == "cellia_rep" and c["correccion"] != "ninguna"):'''),
])
