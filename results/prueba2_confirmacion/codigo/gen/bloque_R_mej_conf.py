"""Bloque R · estimación de celdas vacías (H-R2) y llegada de sensores a celdas vacías (experimento natural). Selección: 2019–2021, Stuttgart.
Verdad: log(1+PM2.5) medio de la celda (sensores no excluidos). Todos los estimadores usan SOLO otras celdas a la misma hora.
  E0 región · E1 IDW de celdas · E2 kriging ordinario (variograma exponencial ajustado en 2019–2020) · E3 tejido (anillos 1–3)
  E4 órgano (k-medias de lugar+entorno sobre el teselado COMPLETO: las celdas vacías también tienen órgano)
  E5 LKC latente aprendida de CelLIA (HGB con órgano, anillos, región, IDW, kriging, entorno, hora) · E6 = E5 sin órgano
E5/E6 se entrenan con validación cruzada POR CELDAS (3 grupos): la celda evaluada nunca está en el entrenamiento.
Evaluación: (a) celdas pobladas ocultadas en 2021; (b) llegadas reales 2020–2021 a celdas vacías ≥12 meses: su propio sensor, semanas 1–8.
MEJORA (exploratoria): E7 = w·LKC + (1−w)·IDW, w ∈ {0, 0,25, 0,5, 0,75, 1}, sobre E5 y E6 (configuraciones congeladas).
Uso: python bloque_R_mej.py RAIZ RASTERS SALIDA N_CONF [resoluciones]"""
import sys, os, json, time, math, numpy as np, pandas as pd, h3, warnings
from scipy.ndimage import uniform_filter
from scipy import sparse
warnings.filterwarnings("ignore")
RAIZ, FR, OUT, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); RES = [int(x) for x in (sys.argv[5] if len(sys.argv) > 5 else "7,8,9").split(",")]
os.makedirs(OUT, exist_ok=True); SEM = 3000; PRO = f"{RAIZ}/data_p2/processed"; T0 = time.time(); LOG = open(f"{OUT}/R_progreso.log", "a", encoding="utf8")
def L(*a): print(f"{time.time()-T0:7.0f}s", *a, file=LOG, flush=True)
RG = os.environ.get("CELLIA_R_REGION", "stuttgart"); INI = os.environ.get("CELLIA_R_INI", "2019-01-01"); CORTE = os.environ.get("CELLIA_R_CORTE", "2021-01-01"); FIN = os.environ.get("CELLIA_R_FIN", "2022-01-01")
CONG = json.load(open(os.environ["CELLIA_R_CONGELADO"], encoding="utf8"))["R"] if os.environ.get("CELLIA_R_CONGELADO") else None
REG, C0 = {"stuttgart": ((48.50, 49.05, 8.80, 9.70), (48.78, 9.18)), "berlin": ((52.25, 52.80, 12.95, 13.85), (52.52, 13.405)), "frankfurt": ((49.835, 50.385, 8.25, 9.11), (50.11, 8.68))}[RG]   # CONFIRMACIÓN
A0, A1 = int(INI[:4]) - 1, int(FIN[:4]) - (1 if FIN[5:] == "01-01" else 0)
H = pd.concat([pd.read_parquet(f"{PRO}/{RG}/horario_pm/{a}.parquet", columns=["dev", "hora", "pm25", "excluido", "lat_pm", "lon_pm"]).query("~excluido and pm25 == pm25") for a in range(max(2017, A0), A1 + 1)])
H = H[(H.pm25 > 0) & (H.pm25 < 999)]; H["hora"] = H.hora.astype("datetime64[ns]"); H["l"] = np.log1p(H.pm25).astype(np.float32)
nod = H.groupby("dev").agg(ini=("hora", "min"), fin=("hora", "max"), lat=("lat_pm", "median"), lon=("lon_pm", "median"), nh=("l", "size")).reset_index()
H = H[(H.hora >= INI) & (H.hora < FIN)].reset_index(drop=True); horas = pd.date_range(INI, pd.Timestamp(FIN) - pd.Timedelta(hours=1), freq="h"); nH = len(horas)
H["ih"] = ((H.hora - horas[0]) / pd.Timedelta(hours=1)).astype(int)
tr_h = np.asarray(horas < pd.Timestamp(CORTE)); va_h = ~tr_h
Rr = dict(np.load(FR))
def entorno(lat, lon, radio_m):
    dem, cob = Rr["dem"], Rr["cob"]; la0, la1, lo0, lo1 = Rr["ext"]; coslat = math.cos(math.radians((la0 + la1) / 2)); ny, nx = dem.shape; py = 111320 / 3600
    demf = np.nan_to_num(dem, nan=float(np.nanmean(dem))); kr = max(1, int(round(radio_m / py))); sua = lambda a: uniform_filter(a, size=(2 * kr + 1, max(1, int((2 * kr + 1) / coslat))))
    iy = np.clip(((la1 - lat) * 3600).astype(int), 0, ny - 1); ix = np.clip(((lon - lo0) * 3600).astype(int), 0, nx - 1); out = dict(elev=sua(demf)[iy, ix])
    my, mx = cob.shape; kc = max(1, int(round(radio_m / (111320 / 3000)))); jy = np.clip(((la1 - lat) * 3000).astype(int), 0, my - 1); jx = np.clip(((lon - lo0) * 3000).astype(int), 0, mx - 1)
    for nombre, cods in dict(urbano=[50], arbolado=[10], cultivo=[40], agua=[80]).items():
        out["uso_" + nombre] = uniform_filter(np.isin(cob, cods).astype(np.float32), size=(2 * kc + 1, max(1, int((2 * kc + 1) / coslat))))[jy, jx]
    return pd.DataFrame(out)
from sklearn.cluster import KMeans
from sklearn.ensemble import HistGradientBoostingRegressor
filas = []
def guarda(): pd.DataFrame(filas).to_csv(f"{OUT}/R_busqueda.csv", index=False)
for res in RES:
    poly = h3.LatLngPoly([(REG[0], REG[2]), (REG[0], REG[3]), (REG[1], REG[3]), (REG[1], REG[2])]); todas = sorted(h3.polygon_to_cells(poly, res)); ci = {c: i for i, c in enumerate(todas)}
    cen = np.array([h3.cell_to_latlng(c) for c in todas]); xy_all = np.c_[(cen[:, 1] - C0[1]) * 111.32 * np.cos(np.radians(C0[0])), (cen[:, 0] - C0[0]) * 111.3]   # enmienda 1: escala de la región
    env_all = entorno(cen[:, 0], cen[:, 1], {6: 2500, 7: 1000, 8: 400, 9: 150}[res]); E_all = ((env_all - env_all.mean()) / env_all.std().replace(0, 1)).values
    nod["c"] = [ci.get(h3.latlng_to_cell(a, b, res), -1) for a, b in zip(nod.lat, nod.lon)]
    c_of = H.dev.map(nod.set_index("dev").c).values; ok = c_of >= 0
    pobl = np.unique(c_of[ok]); P = len(pobl); pi = {c: i for i, c in enumerate(pobl)}; cp = np.array([pi.get(c, -1) for c in c_of])   # índice compacto de celda poblada
    S = np.zeros((P, nH), np.float32); Nn = np.zeros((P, nH), np.float32); np.add.at(S, (cp[ok], H.ih.values[ok]), H.l.values[ok]); np.add.at(Nn, (cp[ok], H.ih.values[ok]), 1)
    V = np.where(Nn > 0, S / np.maximum(Nn, 1), np.nan).astype(np.float32); xy = xy_all[pobl]; env = env_all.iloc[pobl].reset_index(drop=True)
    L("res", res, "celdas del teselado", len(todas), "pobladas 2019–2021", P)
    cum = {}
    for k in ((1, 2, 3, 4, 5, 6) if (os.environ.get("CELLIA_R2") or CONG) else (1, 2, 3)):
        r_, c_ = [], []
        for i, c in enumerate(pobl):
            for d in h3.grid_disk(todas[c], k):
                j = pi.get(ci.get(d, -2), -1)
                if j >= 0 and j != i: r_.append(i); c_.append(j)
        cum[k] = sparse.csr_matrix((np.ones(len(r_), np.float32), (r_, c_)), shape=(P, P))
    Ssum, Nsum = S.sum(0), Nn.sum(0)
    def region(idx): return (Ssum[None] - S[idx]) / np.maximum(Nsum[None] - Nn[idx], 1)
    def anillo(k, idx):
        a = cum[k][idx] @ S; b = cum[k][idx] @ Nn; return np.where(b > 0, a / np.maximum(b, 1), np.nan)
    D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1]); np.fill_diagonal(D, np.inf)
    Vz = np.nan_to_num(V); Mk = (Nn > 0).astype(np.float32)
    def idw(idx, p, kmax):
        Di = D[idx]; o = np.argsort(Di, 1)[:, :kmax]; W = np.zeros_like(Di); np.put_along_axis(W, o, 1 / np.maximum(np.take_along_axis(Di, o, 1), 0.1) ** p, 1)
        num = W @ Vz; den = W @ Mk; return np.where(den > 0, num / np.maximum(den, 1e-12), np.nan)
    rng = np.random.default_rng(SEM); pr = rng.choice(P, (6000, 2)); pr = pr[pr[:, 0] != pr[:, 1]]; dd = D[pr[:, 0], pr[:, 1]]
    hs_ = rng.choice(np.flatnonzero(tr_h), 500, replace=False); g = 0.5 * np.nanmean((V[pr[:, 0]][:, hs_] - V[pr[:, 1]][:, hs_]) ** 2, 1)
    okg = np.isfinite(g) & np.isfinite(dd); dd, g = dd[okg], g[okg]; bins = np.quantile(dd, np.linspace(0, 1, 16)); db = 0.5 * (bins[1:] + bins[:-1])
    gb = np.array([np.nanmean(g[(dd >= bins[i]) & (dd < bins[i + 1])]) for i in range(15)]); best = None
    for nug in np.linspace(0, np.nanmin(gb), 6):
        for sill in np.linspace(np.nanmax(gb) * 0.8, np.nanmax(gb) * 1.5, 8):
            for ran in np.linspace(0.3, 20, 50):
                e = np.nansum((nug + (sill - nug) * (1 - np.exp(-db / ran)) - gb) ** 2)
                if best is None or e < best[0]: best = (e, nug, sill, ran)
    _, nug, sill, ran = best; gam = lambda d: np.where(d > 0, nug + (sill - nug) * (1 - np.exp(-d / ran)), 0.0)
    L("variograma", dict(nugget=round(float(nug), 4), sill=round(float(sill), 4), rango_km=round(float(ran), 2)))
    KR = {}
    def kriging(idx, kmax):
        out = np.full((len(idx), nH), np.nan, np.float32)
        for j, c in enumerate(idx):
            if (c, kmax) not in KR:
                vec = np.argsort(D[c])[:kmax]; Pp = xy[vec]; Gm = gam(np.hypot(Pp[:, None, 0] - Pp[None, :, 0], Pp[:, None, 1] - Pp[None, :, 1])); n = len(vec)
                A = np.ones((n + 1, n + 1)); A[:n, :n] = Gm; A[n, n] = 0; b = np.ones(n + 1); b[:n] = gam(D[c, vec]); KR[(c, kmax)] = (vec, np.linalg.lstsq(A, b, rcond=None)[0][:n])
            vec, w = KR[(c, kmax)]; num = (w[:, None] * Vz[vec] * Mk[vec]).sum(0); den = (w[:, None] * Mk[vec]).sum(0)
            out[j] = np.where(np.abs(den) > 0.2, num / np.where(np.abs(den) > 0.2, den, 1), np.nan)
        return out
    KS, WLS = ((2, 3, 4, 8), (2.0, 4.0, 8.0)) if os.environ.get("CELLIA_R2") else ((4, 8, 16), (0.5, 2.0))
    if CONG:
        CR = {k.split("|")[1]: v for k, v in CONG.items() if k.split("|")[0] == f"res{res}"}
        claves = {(CR["E4_organo"]["k"], CR["E4_organo"]["wl"]), (CR["E5_lkc_cellia"]["org_k"], CR["E5_lkc_cellia"]["org_wl"])}
    else: claves = {(k, wl) for k in KS for wl in WLS}
    ORG = {(k, wl): KMeans(k, n_init=10, random_state=SEM).fit_predict(np.c_[xy_all / 10 * wl, E_all])[pobl] for k, wl in claves}
    def organo(idx, key):
        lb = ORG[key]; So = np.zeros((lb.max() + 1, nH), np.float32); No = So.copy(); np.add.at(So, lb, S); np.add.at(No, lb, Nn)
        a = So[lb[idx]] - S[idx]; b = No[lb[idx]] - Nn[idx]; return np.where(b > 0, a / np.maximum(b, 1), np.nan)
    fill = lambda a, idx: np.where(np.isnan(a), region(idx), a)
    # objetivos
    obj = np.flatnonzero((Nn[:, va_h] > 0).sum(1) >= 24 * 14)
    lleg = []
    for _, x in nod[(nod.ini >= (CORTE if CONG else "2020-01-01")) & (nod.ini < FIN) & (nod.nh >= 24 * 14) & (nod.c >= 0)].iterrows():
        if x.c not in pi: continue
        otros = nod[(nod.c == x.c) & (nod.dev != x.dev) & (nod.fin >= x.ini - pd.Timedelta(days=365)) & (nod.ini < x.ini)]
        if otros.empty: lleg.append((x.dev, pi[x.c], x.ini))
    lleg = pd.DataFrame(lleg, columns=["dev", "c", "ini"]); L("res", res, "pseudo-vacías (≥14 d en 2021):", len(obj), "llegadas 2020–21:", len(lleg))
    Hl = H[H.dev.isin(set(lleg.dev))]
    ANOM = {}
    def eval_todo(pred_obj, pred_lleg):
        errs = []
        d_ = pred_obj[:, va_h] - V[obj][:, va_h]; e = np.abs(d_); ps = float(np.nanmean(np.nanmean(e, 1)))
        ps_an = float(np.nanmean(np.nanmean(np.abs(d_ - np.nanmean(d_, 1, keepdims=True)), 1)))   # sin el sesgo constante de la celda: solo la dinámica temporal
        ANOM["pseudo"] = ps_an; err = []
        for j, x in enumerate(lleg.itertuples()):
            h0 = int((x.ini - horas[0]) / pd.Timedelta(hours=1)); s = Hl[Hl.dev == x.dev]; m = (s.ih >= h0) & (s.ih < h0 + 24 * 56)
            dl = pred_lleg[j][s.ih[m].values] - s.l[m].values
            err.append(pd.DataFrame({"dev": x.dev, "sem": (s.ih[m].values - h0) // 168, "e": np.abs(dl)})); errs.append(pd.DataFrame({"dev": x.dev, "e_s": dl}))
        if not err: ANOM["llegadas"] = np.nan; return ps, np.nan, {}, {}   # sin llegadas en esa resolución y año
        el = pd.concat(err).dropna()
        ANOM["llegadas"] = float(np.mean([np.abs(gd.e_s - gd.e_s.mean()).mean() for _, gd in pd.concat(errs).dropna().groupby("dev")]))
        return ps, float(el.groupby("dev").e.mean().mean()), el.groupby(["sem", "dev"]).e.mean().groupby("sem").mean().to_dict(), el.groupby("dev").e.mean().to_dict()
    def anota(nom, c, ps, ll, sem, porll):
        filas.append(dict(res=res, estimador=nom, config=json.dumps(c, sort_keys=True), mae_pseudo=ps, mae_llegadas=ll, anom_pseudo=ANOM["pseudo"], anom_llegadas=ANOM["llegadas"], **{f"sem{int(k)+1}": v for k, v in sem.items()}, por_llegada=json.dumps(porll)))
        L(res, nom, json.dumps(c), f"pseudo={ps:.4f}", f"llegadas={ll:.4f}", f"dinámica: pseudo={ANOM['pseudo']:.4f} llegadas={ANOM['llegadas']:.4f}"); guarda()
    li = lleg.c.values.astype(int)
    if os.environ.get("CELLIA_R2"):   # segunda ronda: rejilla ampliada en los bordes de los ganadores, para todos
        SIMPLES = [("E1_idw", dict(p=p, k=k), (lambda p, k: lambda idx: fill(idw(idx, p, k), idx))(p, k)) for p in (0.5, 1) for k in (64, 128, P - 1)] + \
            [("E2_kriging", dict(k=k), (lambda k: lambda idx: fill(kriging(idx, k), idx))(k)) for k in (48, 64, 96)] + \
            [("E3_tejido", dict(anillo=k), (lambda k: lambda idx: fill(anillo(k, idx), idx))(k)) for k in (4, 5, 6)] + \
            [("E4_organo", dict(k=k, wl=wl), (lambda k, wl: lambda idx: fill(organo(idx, (k, wl)), idx))(k, wl)) for k in KS for wl in WLS]
    else: SIMPLES = [("E0_region", {}, lambda idx: region(idx))] + \
        [("E1_idw", dict(p=p, k=k), (lambda p, k: lambda idx: fill(idw(idx, p, k), idx))(p, k)) for p in (1, 2, 3) for k in (4, 8, 16, 32)] + \
        [("E2_kriging", dict(k=k), (lambda k: lambda idx: fill(kriging(idx, k), idx))(k)) for k in (8, 16, 32)] + \
        [("E3_tejido", dict(anillo=k), (lambda k: lambda idx: fill(anillo(k, idx), idx))(k)) for k in (1, 2, 3)] + \
        [("E4_organo", dict(k=k, wl=wl), (lambda k, wl: lambda idx: fill(organo(idx, (k, wl)), idx))(k, wl)) for k in (4, 8, 16) for wl in (0.5, 2.0)]
    if CONG:   # solo las configuraciones congeladas
        FN = {"E0_region": lambda c: (lambda idx: region(idx)), "E1_idw": lambda c: (lambda idx: fill(idw(idx, c["p"], min(c["k"], P - 1)), idx)),
              "E2_kriging": lambda c: (lambda idx: fill(kriging(idx, min(c["k"], P - 1)), idx)), "E3_tejido": lambda c: (lambda idx: fill(anillo(c["anillo"], idx), idx)),
              "E4_organo": lambda c: (lambda idx: fill(organo(idx, (c["k"], c["wl"])), idx))}
        SIMPLES = [(n, CR[n], FN[n](CR[n])) for n in FN]
    PRED = {}
    for nom, c, f_ in SIMPLES: po_, pl_ = f_(obj), f_(li); PRED[nom] = (po_, pl_); anota(nom, c, *eval_todo(po_, pl_))
    # E5/E6 con validación cruzada por celdas
    grupo = np.random.default_rng(SEM).integers(3, size=P); h_tr = np.flatnonzero(tr_h)[::4]
    def variables(idx, key, con_org, hsel):
        Xs = [region(idx), anillo(1, idx), anillo(2, idx), anillo(3, idx), idw(idx, 2, 16), kriging(idx, 16)]
        if con_org: Xs.append(organo(idx, key))
        Xs = [x[:, hsel] for x in Xs]; hr = horas.hour.values[hsel]
        Xs += [np.tile(np.sin(2 * np.pi * hr / 24), (len(idx), 1)), np.tile(np.cos(2 * np.pi * hr / 24), (len(idx), 1))] + [np.repeat(env[c].values[idx, None], len(hsel), 1) for c in env.columns]
        return np.stack(Xs, -1).astype(np.float32)
    rngc = np.random.default_rng(SEM + res + (100 if os.environ.get("CELLIA_R2") else 0))
    for con_org in (True, False):
        nom = "E5_lkc_cellia" if con_org else "E6_lkc_sin_organo"; vistos = set()
        for it_ in range(N * 10):
            if len(vistos) >= (1 if CONG else N): break
            if os.environ.get("CELLIA_R2"):
                c = dict(lr=float(rngc.choice([0.005, 0.01, 0.03])), hojas=int(rngc.choice([7, 15, 31])), iter=int(rngc.choice([25, 50, 100])), min_hoja=int(rngc.choice([20, 100, 500])))
                if con_org: c.update(org_k=int(rngc.choice(KS)), org_wl=float(rngc.choice(WLS)))
            else:
                c = dict(lr=float(rngc.choice([0.03, 0.1])), hojas=int(rngc.choice([15, 31, 63])), iter=int(rngc.choice([100, 200, 400])), min_hoja=int(rngc.choice([20, 100, 500])))
                if con_org: c.update(org_k=int(rngc.choice([4, 8, 16])), org_wl=float(rngc.choice([0.5, 2.0])))
            if CONG: c = dict(CR[nom])
            cl = json.dumps(c, sort_keys=True)
            if cl in vistos: continue
            vistos.add(cl); key = (c["org_k"], c["org_wl"]) if con_org else next(iter(ORG)); pob = np.full((len(obj), nH), np.nan, np.float32); pll = np.full((len(li), nH), np.nan, np.float32)
            for gq in range(3):
                trc = np.flatnonzero(grupo != gq); X = variables(trc, key, con_org, h_tr); X = X.reshape(-1, X.shape[-1]); y = V[trc][:, h_tr].reshape(-1); k_ = np.flatnonzero(np.isfinite(y))
                k_ = np.random.default_rng(SEM).choice(k_, min(200000, len(k_)), replace=False)
                m = HistGradientBoostingRegressor(learning_rate=c["lr"], max_leaf_nodes=c["hojas"], max_iter=c["iter"], min_samples_leaf=c["min_hoja"], loss="absolute_error", random_state=SEM).fit(X[k_], y[k_])
                allh = np.arange(nH)
                for sel, dest, idxs in ((grupo[obj] == gq, pob, obj), (grupo[li] == gq, pll, li)):
                    if sel.any():
                        Xe = variables(idxs[sel], key, con_org, allh); dest[sel] = m.predict(Xe.reshape(-1, Xe.shape[-1])).reshape(sel.sum(), nH)
            anota(nom, c, *eval_todo(pob, pll)); PRED[nom] = (pob, pll)
    for b_ in ("E5_lkc_cellia", "E6_lkc_sin_organo"):   # MEJORA: combinación con el IDW congelado
        if b_ not in PRED or "E1_idw" not in PRED: continue
        for w in (0.0, 0.25, 0.5, 0.75, 1.0):
            anota(f"E7_{b_[:2]}_mas_idw", dict(w=w), *eval_todo(w * PRED[b_][0] + (1 - w) * PRED["E1_idw"][0], w * PRED[b_][1] + (1 - w) * PRED["E1_idw"][1]))
L("FIN")
