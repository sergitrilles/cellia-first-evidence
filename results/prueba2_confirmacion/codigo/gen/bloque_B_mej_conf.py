"""Bloque B · detección de fallos en sensores de temperatura/HR y distinción fallo / cambio real (selección: Stuttgart 2019–2021).
Plan §2bis y tabla de estrategias de detección (1–16) + CelLIA por órgano (17) + HGB supervisado (18).
Inyección (semilla 3000): fallos por nodo — desplazamiento (1, 2, 3 o 6 °C), deriva (hasta 1–6 °C en la duración), atascado, huecos;
cambios reales — desplazamiento coherente (1–4 °C) de todos los nodos a < 1 km de un centro (no deben marcarse como fallo).
Entrenamiento de los detectores aprendidos: días de 2019–2020; selección (exhaustividad con 5 % de aislamiento falso): días de 2021.
MEJORA (exploratoria): familia 19_cusum_residuo. CELLIA_B_FAMILIAS (lista) restringe las familias; CELLIA_B_CONG_EXTRA (json) añade configuraciones congeladas.
Uso: python bloque_B_mej.py RAIZ SALIDA N_CONF"""
import sys, os, json, time, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
RAIZ, OUT, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(OUT, exist_ok=True)
RG = os.environ.get("CELLIA_B_REGION", "stuttgart"); INI = os.environ.get("CELLIA_B_INI", "2019-01-01"); CORTE = os.environ.get("CELLIA_B_CORTE", "2021-01-01"); FIN = os.environ.get("CELLIA_B_FIN", "2022-01-01")
SEM = int(os.environ.get("CELLIA_B_SEMILLA", "3000")); CONG = json.load(open(os.environ["CELLIA_B_CONGELADO"], encoding="utf8"))["B_deteccion"] if os.environ.get("CELLIA_B_CONGELADO") else None
if CONG and os.environ.get("CELLIA_B_CONG_EXTRA"): CONG.update(json.load(open(os.environ["CELLIA_B_CONG_EXTRA"], encoding="utf8")))
CJ = os.environ.get("CELLIA_CJ") or {"stuttgart": "sel_stuttgart" if not CONG else "ev_stuttgart", "berlin": "ev_berlin", "frankfurt": "ev_frankfurt"}[RG]   # CONFIRMACIÓN
PRO = f"{RAIZ}/data_p2/processed"; T0 = time.time(); LOG = open(f"{OUT}/B_progreso.log", "a", encoding="utf8")
def L(*a): print(f"{time.time()-T0:7.0f}s", *a, file=LOG, flush=True)
horas = pd.date_range(INI, pd.Timestamp(FIN) - pd.Timedelta(hours=1), freq="h"); nH = len(horas); nD = nH // 24
H = pd.concat([pd.read_parquet(f"{PRO}/{RG}/horario_pm/{a}.parquet", columns=["dev", "hora", "temp", "hum", "excluido", "lat_pm", "lon_pm"]).query("~excluido and temp == temp") for a in range(int(INI[:4]), int(FIN[:4]) + (0 if FIN[5:10] == "01-01" else 1))])   # CONFIRMACIÓN: incluye el año de FIN si FIN no es 1 de enero
H["hora"] = H.hora.astype("datetime64[ns]"); pos = H.groupby("dev").agg(lat=("lat_pm", "median"), lon=("lon_pm", "median"), n=("temp", "size")); pos = pos[pos.n >= 24 * 60]
devs = pos.index.values; K = len(devs); ix = pd.Series(np.arange(K), index=devs); H = H[H.dev.isin(devs)]
T = np.full((K, nH), np.nan, np.float32); RH = T.copy(); ih = ((H.hora - horas[0]) / pd.Timedelta(hours=1)).astype(int).values; ik = ix.loc[H.dev].values
T[ik, ih] = H.temp.values; RH[ik, ih] = H.hum.values; del H
la_m, lo_m = float(np.median(pos.lat)), float(np.median(pos.lon)); xy = np.c_[(pos.lon.values - lo_m) * 111.32 * np.cos(np.radians(la_m)), (pos.lat.values - la_m) * 111.3]; D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1]); np.fill_diagonal(D, np.inf)
dw = pd.read_parquet(f"{PRO}/{RG}/dwd_horario.parquet"); dw = dw[(dw.hora >= horas[0]) & (dw.hora <= horas[-1])]
dpos = dw.groupby("estacion")[["lat", "lon"]].first(); TDd = dw.pivot_table(index="hora", columns="estacion", values="rocio").reindex(horas)
cerca = dpos.index.values[np.argmin(np.hypot((pos.lat.values[:, None] - dpos.lat.values[None]) * 111.3, (pos.lon.values[:, None] - dpos.lon.values[None]) * 111.32 * np.cos(np.radians(la_m))), 1)]
TD_ref = TDd[cerca].values.T.astype(np.float32)   # [K, nH] punto de rocío de la DWD más cercana
L("nodos", K, "horas", nH, "DWD", dpos.shape[0])
# ---------------- inyección ----------------
rng = np.random.default_rng(SEM); Tf = T.copy(); RHf = RH.copy(); etiq = np.zeros((K, nD), np.int8); tipo = np.full((K, nD), "", object); mag = np.zeros((K, nD), np.float32)
eventos = []
for k in range(K):
    dias_ok = np.flatnonzero(np.isfinite(T[k].reshape(nD, 24)).sum(1) >= 18)
    if len(dias_ok) < 30: continue
    nf = rng.poisson(len(dias_ok) / 120)
    for _ in range(nf):
        d0 = int(rng.choice(dias_ok)); dur = int(rng.choice([2, 3, 4, 7, 14])); d1 = min(nD, d0 + dur); h0, h1 = 24 * d0, 24 * d1
        if etiq[k, d0:d1].any(): continue
        t_ = rng.choice(["desplazamiento", "deriva", "atascado", "huecos"], p=[0.4, 0.25, 0.2, 0.15]); m = float(rng.choice([1, 2, 3, 6])) * rng.choice([-1, 1])
        if t_ == "desplazamiento": Tf[k, h0:h1] += m
        elif t_ == "deriva": Tf[k, h0:h1] += m * np.linspace(0, 1, h1 - h0)
        elif t_ == "atascado":
            v = Tf[k, h0]; v = v if np.isfinite(v) else np.nanmedian(Tf[k, max(0, h0 - 48):h0]); Tf[k, h0:h1] = v; RHf[k, h0:h1] = RHf[k, h0]; m = 0
        else: Tf[k, h0:h1] = np.nan; RHf[k, h0:h1] = np.nan; m = 0
        etiq[k, d0:d1] = 1; tipo[k, d0:d1] = t_; mag[k, d0:d1] = abs(m); eventos.append((k, d0, d1, t_, abs(m), "fallo"))
for _ in range(int(nD * 0.4)):   # cambios reales: centro aleatorio, todos los nodos a < 1 km
    c = int(rng.integers(K)); grupo = np.flatnonzero((D[c] < 1.0) | (np.arange(K) == c)); d0 = int(rng.integers(nD - 5)); dur = int(rng.choice([1, 2, 3, 5])); d1 = d0 + dur
    if etiq[grupo, d0:d1].any() or len(grupo) < 3: continue
    m = float(rng.choice([1, 2, 3, 4])) * rng.choice([-1, 1]); Tf[grupo, 24 * d0:24 * d1] += m; etiq[grupo, d0:d1] = 2; tipo[grupo, d0:d1] = "cambio_real"; mag[grupo, d0:d1] = abs(m)
    for g_ in grupo: eventos.append((int(g_), d0, d1, "cambio_real", abs(m), "real"))
EV = pd.DataFrame(eventos, columns=["k", "d0", "d1", "tipo", "mag", "clase"]); EV.to_csv(f"{OUT}/eventos.csv", index=False)
L("eventos", EV.groupby("tipo").size().to_dict(), "fracción días con fallo", round(float((etiq == 1).mean()), 4), "cambio real", round(float((etiq == 2).mean()), 4))
# ---------------- señales diarias ----------------
def dia(M, f=np.nanmean): return f(M[:, : nD * 24].reshape(M.shape[0], nD, 24), 2)
def vecinos_med(M, R=None, k=None):
    out = np.full_like(M, np.nan)
    for i in range(K):
        v = np.flatnonzero(D[i] < R) if R else np.argsort(D[i])[:k]
        if len(v): out[i] = np.nanmedian(M[v], 0)
    return out
with np.errstate(all="ignore"):
    reg = np.nanmedian(Tf, 0); res_reg = Tf - reg
    V = {}
    for nom, kw in {"r1": dict(R=1.0), "r3": dict(R=3.0), "k8": dict(k=8), "k16": dict(k=16)}.items(): V[nom] = dia(Tf - vecinos_med(Tf, **kw))
    W = 1 / np.maximum(D, 0.05) ** 2; W[D > 3] = 0; Tz = np.nan_to_num(Tf); Mk = np.isfinite(Tf).astype(np.float32)
    tej = (W @ Tz) / np.maximum(W @ Mk, 1e-9); V["tej"] = dia(Tf - np.where((W @ Mk) > 0, tej, np.nan))
    a, b = 17.27, 237.7; gam = a * Tf / (b + Tf) + np.log(np.clip(RHf, 1, 100) / 100); TDs = b * gam / (a - gam); V["rocio"] = dia(TDs - TD_ref)
    S = dict(fijo=np.abs(dia(res_reg)), sd_intra=dia(Tf, np.nanstd), huecos=1 - np.isfinite(Tf[:, : nD * 24].reshape(K, nD, 24)).mean(2))
    rr = dia(res_reg); z = (rr - np.nanmean(rr, 0)) / np.nanstd(rr, 0); kn = np.argsort(D, 1)[:, :8]
    S["moran"] = z * np.nanmean(z[kn], 1); S["getis"] = (z + np.nansum(z[kn], 1)) / 9; S["z"] = np.abs(z)
L("señales calculadas")
def hist_z(x, win):   # z robusto frente a la propia historia (días anteriores; sin mirar el futuro)
    out = np.full_like(x, np.nan)
    for d in range(10, nD):
        h = x[:, max(0, d - win):d]; med = np.nanmedian(h, 1); mad = np.nanmedian(np.abs(h - med[:, None]), 1) * 1.4826 + 0.1; out[:, d] = np.abs(x[:, d] - med) / mad
    return out
def conforme(x, win):
    out = np.full_like(x, np.nan)
    for d in range(10, nD):
        h = np.abs(x[:, max(0, d - win):d]); out[:, d] = (h < np.abs(x[:, [d]])).mean(1)
    return out
def cusum(x, k_, win):
    zz = hist_z(x, win) * np.sign(np.nan_to_num(x)); s = np.zeros(K); out = np.full_like(x, np.nan)
    for d in range(nD):
        s = np.maximum(0, s + np.nan_to_num(np.abs(zz[:, d])) - k_); out[:, d] = s
    return out
CACHE = {}
def c_(nom, fn):
    if nom not in CACHE: CACHE[nom] = fn()
    return CACHE[nom]
dias = pd.date_range(INI, periods=nD); tr_d = np.asarray(dias < CORTE); va_d = ~tr_d
# organos CelLIA (k-medias de lugar+entorno de la prueba 2)
disp = pd.read_parquet(f"{PRO}/{CJ}/dispositivos.parquet").set_index("dev").reindex(devs)
envc = disp[["elev", "uso_urbano", "uso_arbolado"]].fillna(disp[["elev", "uso_urbano", "uso_arbolado"]].median()); E = ((envc - envc.mean()) / envc.std()).values
from sklearn.cluster import KMeans
def organo_res(korg, wl):
    lb = KMeans(korg, n_init=10, random_state=SEM).fit_predict(np.c_[xy / 10 * wl, E]); out = np.full((K, nH), np.nan, np.float32)
    for o in np.unique(lb):
        g = lb == o; out[g] = Tf[g] - np.nanmedian(Tf[g], 0)
    return dia(out), lb
def persist(s, n):
    if n <= 1: return s
    out = s.copy()
    for j in range(1, n): out[:, j:] = np.fmin(out[:, j:], s[:, :-j]); out[:, :j] = np.nan
    return out
POREV = []
def metricas(score):
    s = score[:, va_d]; e = etiq[:, va_d]; sano = (e == 0) & np.isfinite(s); fallo = (e == 1); real = e == 2
    if sano.sum() < 100: return None
    piso = np.nanmin(np.where(np.isfinite(s), s, np.nan)) - 1.0; s = np.where(np.isfinite(s), s, piso)   # sin señal: valor mínimo (no se marca; los huecos los detecta su propia señal)
    r = {}
    for fp in (0.01, 0.05):
        thr = np.quantile(s[sano], 1 - fp); r[f"recall_{int(fp*100)}"] = float((s[fallo] > thr).mean()); r[f"real_marcado_{int(fp*100)}"] = float((s[real] > thr).mean())
        lat = []
        for ev in EV[(EV.clase == "fallo") & (EV.d0 >= np.flatnonzero(va_d)[0])].itertuples():
            fl = np.flatnonzero(np.nan_to_num(score[ev.k, ev.d0:ev.d1], nan=-1e9) > thr); lat.append(fl[0] if len(fl) else np.nan)
        if fp == 0.05 and os.environ.get("CELLIA_B_POREVENTO"):   # exploratorio: fracción de días marcados en cada evento (fallo o cambio real)
            pe = []
            for ev in EV[EV.d0 >= np.flatnonzero(va_d)[0]].itertuples():
                sc_ = np.nan_to_num(score[ev.k, ev.d0:ev.d1], nan=-1e9); pe.append((ev.k, ev.d0, ev.tipo, ev.clase, ev.mag, float((sc_ > thr).mean()), int((sc_ > thr).any())))
            POREV.append(pd.DataFrame(pe, columns=["k", "d0", "tipo", "clase", "mag", "frac_marcada", "detectado"]))
        r[f"latencia_{int(fp*100)}"] = float(np.nanmean(lat)) if np.isfinite(lat).any() else np.nan; r[f"eventos_detectados_{int(fp*100)}"] = float(np.isfinite(lat).mean())
    from sklearn.metrics import roc_auc_score
    a_, b_ = s[fallo], s[real]; a_, b_ = a_[np.isfinite(a_)], b_[np.isfinite(b_)]
    r["auc_fallo_vs_real"] = float(roc_auc_score(np.r_[np.ones(len(a_)), np.zeros(len(b_))], np.r_[a_, b_])) if len(a_) and len(b_) else np.nan
    a_ = s[fallo]; b_ = s[sano]; r["auc_fallo_vs_sano"] = float(roc_auc_score(np.r_[np.ones(len(a_)), np.zeros(len(b_))], np.r_[a_, b_]))
    for t_ in ("desplazamiento", "deriva", "atascado", "huecos"):
        m_ = (tipo[:, va_d] == t_); thr = np.quantile(s[sano], 0.95); r[f"recall5_{t_}"] = float((s[m_] > thr).mean()) if m_.any() else np.nan
    for mg in (1, 2, 3, 6):
        m_ = fallo & (mag[:, va_d] == mg); thr = np.quantile(s[sano], 0.95); r[f"recall5_mag{mg}"] = float((s[m_] > thr).mean()) if m_.any() else np.nan
    return r
def vec_sig(nom): return np.abs(V[nom])
def matriz_senales(cfg):
    cols = {"vec": np.abs(V[cfg["vec"]]), "vec_z": c_(f"vz{cfg['vec']}{cfg['win']}", lambda: hist_z(V[cfg["vec"]], cfg["win"])), "rocio": np.abs(V["rocio"]),
            "rocio_z": c_(f"rz{cfg['win']}", lambda: hist_z(V["rocio"], cfg["win"])), "moran": S["moran"], "getis": S["getis"], "z": S["z"], "sd_intra": S["sd_intra"],
            "huecos": S["huecos"], "tej": np.abs(V["tej"]), "fijo": S["fijo"]}
    return np.stack(list(cols.values()), -1), list(cols)
ESP = {
 "01_umbral_fijo": dict(n=[1, 2, 3]),
 "02_z_mad_propio": dict(win=[14, 30, 60], n=[1, 2, 3]),
 "03_cusum": dict(k=[0.5, 1.0, 2.0], win=[14, 30, 60]),
 "04_conforme_sensor": dict(win=[30, 60, 120], n=[1, 2, 3]),
 "05_dif_vecinos": dict(vec=["r1", "r3", "k8", "k16"], n=[1, 2, 3]),
 "06_dif_tejido": dict(n=[1, 2, 3]),
 "07_moran_local": dict(lam=[0.5, 1.0, 2.0], n=[1, 2, 3]),
 "08_getis_ord": dict(lam=[0.5, 1.0, 2.0], n=[1, 2, 3]),
 "09_entre_variables": dict(win=[14, 30, 60], n=[1, 2, 3]),
 "10_isolation_forest": dict(vec=["k8", "k16"], win=[30], arboles=[100, 300], max_muestras=[256, 1024, 4096], n=[1, 2]),
 "11_autocodificador": dict(vec=["k8", "k16"], win=[30], ocultas=[(4,), (8, 4, 8), (16, 4, 16)], alpha=[1e-4, 1e-2], n=[1, 2]),
 "12_logistica_sup": dict(vec=["k8", "k16"], win=[30], C=[0.01, 0.1, 1.0, 10.0], n=[1, 2]),
 "13_una_senal_persistente": dict(vec=["r3", "k8", "k16"], win=[14, 30, 60], n=[2, 3, 5]),
 "14_dos_senales": dict(vec=["r3", "k8", "k16"], win=[14, 30, 60], n=[1, 2, 3]),
 "15_votacion_2de3": dict(vec=["r3", "k8", "k16"], win=[14, 30, 60], n=[1, 2, 3]),
 "16_moran_y_entre_variables": dict(lam=[0.5, 1.0, 2.0], win=[14, 30, 60], n=[1, 2, 3]),
 "17_cellia_organo": dict(korg=[4, 8, 16], wl=[0.5, 2.0], win=[14, 30, 60], cruz=[0.0, 0.5, 1.0], n=[1, 2, 3]),
 "18_hgb_sup": dict(vec=["k8", "k16"], win=[30], hojas=[15, 31], iter=[100, 300], n=[1, 2]),
 "19_cusum_residuo": dict(vec=["r1", "r3", "k8", "k16", "tej"], k=[0.5, 1.0, 2.0], win=[14, 30, 60], cruz=[0.0, 1.0]),
}
if os.environ.get("CELLIA_B_K_AMPLIADA"):   # 2.ª ronda: ganadores de CUSUM (03 y 19) en el borde k = 2 → k ampliado para las dos familias
    ESP["03_cusum"]["k"] = [2.0, 3.0, 4.0, 6.0]; ESP["19_cusum_residuo"]["k"] = [2.0, 3.0, 4.0, 6.0]
if os.environ.get("CELLIA_B_WIN_AMPLIADA"):   # 3.ª ronda: ganador de 19 en el borde de la ventana (60 d) → ventana ampliada para las dos familias
    ESP["03_cusum"].update(k=[2.0, 3.0, 4.0], win=[30, 60, 90, 120]); ESP["19_cusum_residuo"].update(k=[2.0, 3.0, 4.0], win=[30, 60, 90, 120])
if os.environ.get("CELLIA_B_FAMILIAS"): ESP = {k: v for k, v in ESP.items() if k in os.environ["CELLIA_B_FAMILIAS"].split(",")}
def puntua(fam, c):
    if fam == "01_umbral_fijo": s = S["fijo"]
    elif fam == "02_z_mad_propio": s = c_(f"zf{c['win']}", lambda: hist_z(dia(res_reg), c["win"]))
    elif fam == "03_cusum": s = c_(f"cu{c['k']}{c['win']}", lambda: cusum(dia(res_reg), c["k"], c["win"]))
    elif fam == "04_conforme_sensor": s = c_(f"co{c['win']}", lambda: conforme(V["k8"], c["win"]))
    elif fam == "05_dif_vecinos": s = np.abs(V[c["vec"]])
    elif fam == "06_dif_tejido": s = np.abs(V["tej"])
    elif fam == "07_moran_local": s = S["z"] - c["lam"] * np.maximum(S["moran"], 0)       # desviado y NO acompañado por sus vecinos
    elif fam == "08_getis_ord": s = S["z"] - c["lam"] * np.maximum(S["getis"] * np.sign(np.nan_to_num(S["z"])), 0)
    elif fam == "09_entre_variables": s = c_(f"rz{c['win']}", lambda: hist_z(V["rocio"], c["win"]))
    elif fam in ("13_una_senal_persistente",): s = c_(f"vz{c['vec']}{c['win']}", lambda: hist_z(V[c["vec"]], c["win"]))
    elif fam == "14_dos_senales":
        a = c_(f"vz{c['vec']}{c['win']}", lambda: hist_z(V[c["vec"]], c["win"])); b = c_(f"rz{c['win']}", lambda: hist_z(V["rocio"], c["win"])); s = np.fmin(a, b)
    elif fam == "15_votacion_2de3":
        a = c_(f"vz{c['vec']}{c['win']}", lambda: hist_z(V[c["vec"]], c["win"])); b = c_(f"rz{c['win']}", lambda: hist_z(V["rocio"], c["win"])); d = c_(f"zf{c['win']}", lambda: hist_z(dia(res_reg), c["win"]))
        s = np.sort(np.stack([a, b, d], -1), -1)[..., 1]   # segunda mayor = las dos más altas coinciden
    elif fam == "16_moran_y_entre_variables":
        b = c_(f"rz{c['win']}", lambda: hist_z(V["rocio"], c["win"])); s = np.fmin(S["z"] - c["lam"] * np.maximum(S["moran"], 0), b)
    elif fam == "19_cusum_residuo":   # CUSUM del residuo respecto al contexto espacial: un cambio real compartido por los vecinos se cancela
        a = c_(f"cr{c['vec']}{c['k']}{c['win']}", lambda: cusum(V[c["vec"]], c["k"], c["win"]))
        b = c_(f"crr{c['k']}{c['win']}", lambda: cusum(V["rocio"], c["k"], c["win"])); s = a - c["cruz"] * np.maximum(a - b, 0)   # cruz=1: mín(T, rocío)
    elif fam == "17_cellia_organo":
        r_o, _ = c_(f"or{c['korg']}{c['wl']}", lambda: organo_res(c["korg"], c["wl"])); a = c_(f"oz{c['korg']}{c['wl']}{c['win']}", lambda: hist_z(r_o, c["win"]))
        b = c_(f"rz{c['win']}", lambda: hist_z(V["rocio"], c["win"])); s = a - c["cruz"] * np.maximum(a - b, 0)   # cruz=1: exige la confirmación entre variables (v2)
    else:   # aprendidos sobre el vector de señales
        X, _ = matriz_senales(c); Xf = X.reshape(-1, X.shape[-1]); ok = np.isfinite(Xf).all(1); trm = np.repeat(tr_d[None], K, 0).reshape(-1) & ok
        y = (etiq.reshape(-1) == 1); s = np.full(Xf.shape[0], np.nan)
        from sklearn.preprocessing import StandardScaler
        sc = StandardScaler().fit(Xf[trm]); Z = np.where(ok[:, None], sc.transform(np.nan_to_num(Xf, nan=0.0, posinf=0.0, neginf=0.0)), 0)
        r_ = np.random.default_rng(SEM); sub = r_.choice(np.flatnonzero(trm), min(200000, trm.sum()), replace=False)
        if fam == "10_isolation_forest":
            from sklearn.ensemble import IsolationForest
            m = IsolationForest(n_estimators=c["arboles"], max_samples=c["max_muestras"], random_state=SEM, n_jobs=4).fit(Z[sub]); s[ok] = -m.score_samples(Z[ok])
        elif fam == "11_autocodificador":
            from sklearn.neural_network import MLPRegressor
            m = MLPRegressor(hidden_layer_sizes=c["ocultas"], alpha=c["alpha"], max_iter=60, random_state=SEM).fit(Z[sub], Z[sub]); s[ok] = ((m.predict(Z[ok]) - Z[ok]) ** 2).mean(1)
        elif fam == "12_logistica_sup":
            from sklearn.linear_model import LogisticRegression
            m = LogisticRegression(C=c["C"], max_iter=500, class_weight="balanced").fit(Z[sub], y[sub]); s[ok] = m.decision_function(Z[ok])
        else:
            from sklearn.ensemble import HistGradientBoostingClassifier
            m = HistGradientBoostingClassifier(max_leaf_nodes=c["hojas"], max_iter=c["iter"], random_state=SEM).fit(Z[sub], y[sub]); s[ok] = m.predict_proba(Z[ok])[:, 1]
        s = s.reshape(K, nD)
    s = np.where(np.isfinite(s), s, np.nan); return persist(s, c.get("n", 1))
filas = []; rngc = np.random.default_rng(SEM)
for fam, sp in ESP.items():
    combos = [dict(zip(sp, v)) for v in __import__("itertools").product(*sp.values())]; rngc.shuffle(combos)
    if CONG: combos = [{k: (tuple(v) if isinstance(v, list) else v) for k, v in CONG[fam].items()}]   # solo la configuración congelada
    for c in combos[:N]:
        t = time.time()
        try: r = metricas(puntua(fam, c))
        except Exception as ex: L("ERROR", fam, c, repr(ex)[:200]); continue
        if r is None: continue
        if POREV: POREV[-1].assign(familia=fam).to_csv(f"{OUT}/porevento_{fam}.csv", index=False); POREV.clear()
        filas.append(dict(familia=fam, config=json.dumps(c, default=str), seg=time.time() - t, **r)); L(fam, json.dumps(c, default=str), f"recall5={r['recall_5']:.3f} recall1={r['recall_1']:.3f} auc_fr={r['auc_fallo_vs_real']:.3f}")
        pd.DataFrame(filas).to_csv(f"{OUT}/B_busqueda.csv", index=False)
L("FIN")
