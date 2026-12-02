"""Bloque A · búsqueda de algoritmos e hiperparámetros con el MISMO presupuesto por familia, solo en el periodo de selección.
Entrena oct–ene, valida feb–mar en la estación (o grupo) dejada fuera. Abril–septiembre no se lee."""
import sys, json, time, numpy as np, pandas as pd, warnings
from sklearn.cluster import KMeans
from sklearn.ensemble import HistGradientBoostingRegressor, ExtraTreesRegressor
from sklearn.linear_model import HuberRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
import os as _os
CJ = _os.environ.get("CELLIA_CONJUNTO", "minimo_v2"); INI = _os.environ.get("CELLIA_INI", "2018-10-01"); FIN = _os.environ.get("CELLIA_FIN", "2019-04-01")
CORTE = _os.environ.get("CELLIA_CORTE", "2019-02-01"); SUBMAX = int(_os.environ.get("CELLIA_SUBMAX", "0"))   # entrenamiento: entrena < CORTE, valida >= CORTE
P, OUT = sys.argv[1], sys.argv[2]; N_CONF = int(sys.argv[3]) if len(sys.argv) > 3 else 40
SEM = 3000; rng = np.random.default_rng(SEM)
t0 = time.time(); log = open(f"{OUT}/busqueda_progreso.log", "w", encoding="utf8")
def L(*a): print(f"{time.time()-t0:7.0f}s", *a, file=log, flush=True)
H = f"{P}/data/processed/{CJ}/horario.parquet"
h = pd.read_parquet(H, columns=["dev", "red", "hora", "pm25", "pm10", "hum", "temp"])
h = h[(h.hora >= INI) & (h.hora < FIN)]
assert h.hora.max() < pd.Timestamp(FIN)
ref = h[(h.red == "UBA") & h.pm25.notna()][["dev", "hora", "pm25"]].rename(columns={"dev": "ref", "pm25": "y"})
s = h[(h.red == "SC") & h.pm25.notna() & h.hum.notna()].drop(columns="red"); del h
s = s[(s.pm25 > 0) & (s.pm25 < 999) & (s.pm10 > 0) & s.hum.between(1, 100)]
_au = pd.read_parquet(f"{P}/data/processed/{CJ}/auditoria_dispositivos.parquet"); s = s[s.dev.isin(set(_au.dev[~_au.excluido.astype(bool)]))].reset_index(drop=True)   # auditoría de la prueba 1
s["lpm"] = np.log1p(s.pm25); s["hh"] = (s.hum / 100).clip(0, 0.98); s["gh"] = s.hh ** 2 / (1 - s.hh)
s["ratio"] = s.pm25 / s.pm10; s["hs"] = np.sin(2 * np.pi * s.hora.dt.hour / 24); s["hc"] = np.cos(2 * np.pi * s.hora.dt.hour / 24)
d = pd.read_parquet(f"{P}/data/processed/{CJ}/dispositivos.parquet").set_index("dev")
pos = pd.read_parquet(H, columns=["dev", "lat", "lon"]).drop_duplicates("dev").set_index("dev")
nodes = np.array(sorted(s.dev.unique())); xy = np.c_[(pos.loc[nodes, "lon"] - 9.18) * 73.3, (pos.loc[nodes, "lat"] - 48.78) * 111.3]
env = d.reindex(nodes)[["uso_urbano", "uso_arbolado", "elev"]]; env = env.fillna(env.median()); E = (env.values - env.values.mean(0)) / env.values.std(0)
# etiquetas
pr = pd.read_parquet(f"{P}/data/processed/{CJ}/pm_pares.parquet").sort_values("dist_km").drop_duplicates("sc")
lab_idx = s.reset_index().merge(pr[["sc", "ref"]], left_on="dev", right_on="sc").merge(ref, on=["ref", "hora"])
lab_idx = lab_idx[lab_idx.y.notna()]
grupo = {"UBA-DEBW099": "centro", "UBA-DEBW118": "centro"}; lab_idx["pliegue"] = lab_idx.ref.map(lambda r: grupo.get(r, r))
lab = lab_idx.set_index("index"); L("etiquetados", lab.dev.nunique(), "filas", len(lab))
# contexto regional (no depende de hiperparámetros)
gr = s.groupby("hora")
for c in ("pm25", "pm10", "hum"): lab[f"reg_{c}"] = gr[c].transform("median").loc[lab.index].values
# contexto del órgano para cada definición de órgano y k, y del vecindario para cada nº de vecinos (cacheado)
def organos(defin, k):
    Z = {"lugar_entorno": np.c_[xy / 10, E], "lugar": xy / 10, "entorno": E}[defin]
    km = KMeans(k, n_init=10, random_state=SEM).fit(Z); lb = km.labels_.copy()
    for j in np.unique(lb):
        if (lb == j).mean() < 0.05:
            otros = [i for i in np.unique(lb) if i != j and (lb == i).mean() >= 0.05]
            lb[lb == j] = min(otros, key=lambda i: np.linalg.norm(km.cluster_centers_[i] - km.cluster_centers_[j]))
    return pd.Series(pd.factorize(lb)[0], index=nodes)
CTX = {}
def ctx_organo(defin, k):
    if (defin, k) not in CTX:
        org = s.dev.map(organos(defin, k)); g = s.groupby([org, s.hora])
        out = pd.DataFrame(index=lab.index)
        for c in ("pm25", "pm10", "hum"): out[f"org_{c}"] = g[c].transform("median").loc[lab.index].values
        out["desv_org"] = lab.lpm - np.log1p(out.org_pm25); out["org"] = org.loc[lab.index].values
        CTX[(defin, k)] = out; L("contexto órgano", defin, k)
    return CTX[(defin, k)]
D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1]); np.fill_diagonal(D, np.inf)
piv = s.pivot_table(index="hora", columns="dev", values="lpm"); VEC = {}
def ctx_vecinos(kv):
    if kv not in VEC:
        med = pd.DataFrame({n: piv[nodes[np.argsort(D[i])[:kv]]].median(1) for i, n in enumerate(nodes) if n in piv})
        v = med.stack().reindex(pd.MultiIndex.from_frame(lab[["hora", "dev"]])).values
        VEC[kv] = pd.DataFrame({"vec_lpm": v, "desv_vec": lab.lpm.values - v}, index=lab.index); L("contexto vecinos", kv)
    return VEC[kv]
PROPIAS = ["pm25", "pm10", "ratio", "hh", "gh", "temp", "hs", "hc"]
CONJ = {"propias": PROPIAS, "propias+region": PROPIAS + ["reg_pm25", "reg_pm10", "reg_hum"],
        "propias+organo": PROPIAS + ["org_pm25", "org_pm10", "org_hum", "desv_org", "vec_lpm", "desv_vec"],
        "propias+organo+region": PROPIAS + ["org_pm25", "org_pm10", "org_hum", "desv_org", "vec_lpm", "desv_vec", "reg_pm25", "reg_pm10", "reg_hum"],
        "solo_organo": ["org_pm25", "org_pm10", "org_hum", "vec_lpm", "hs", "hc"],
        "propias+idw": PROPIAS + ["idw"], "propias+organo+idw": PROPIAS + ["org_pm25", "org_pm10", "org_hum", "desv_org", "vec_lpm", "desv_vec", "idw"],
        "solo_organo+idw": ["org_pm25", "org_pm10", "org_hum", "vec_lpm", "hs", "hc", "idw"], "solo_idw": ["idw", "hh", "gh", "hs", "hc"]}
# espacio de búsqueda: el mismo esquema de muestreo y el mismo nº de configuraciones para cada familia
COMUN = dict(conj=list(CONJ), org_def=["lugar_entorno", "lugar", "entorno"], org_k=[3, 4, 5, 6, 8, 10, 12, 16], vecinos=[4, 8, 16, 32], objetivo=["bruto", "log"], por_organo=[False, True])
ESP = {
 "lineal_huber": dict(epsilon=[1.2, 1.35, 1.5, 2.0], alpha=[1e-5, 1e-4, 1e-3, 1e-2], interacciones=[False, True]),
 "arboles_hgb": dict(lr=[0.02, 0.05, 0.1], hojas=[15, 31, 63, 127], iter=[200, 400, 800], min_hoja=[20, 50, 200], l2=[0.0, 1.0, 10.0], perdida=["absolute_error", "squared_error"]),
 "extra_trees": dict(prof=[8, 12, 16, None], min_hoja=[5, 20, 50], max_feat=[0.3, 0.6, 1.0]),
 "red_mlp": dict(ocultas=[(16,), (16, 16), (32, 16), (64, 32)], alpha=[1e-5, 1e-4, 1e-3], lr=[1e-3, 3e-3]),
 "knn_contexto": dict(),
 "kohler": dict(base=["propio", "organo", "vecinos"], perdida_k=["soft_l1", "linear"]),   # físico: y = a·x/(1+κ·h/(1−h)) + b, con x = PM2.5 propio o del contexto
 "idw_referencias": dict(potencia=[0.5, 1.0, 2.0, 3.0], dmax_km=[5.0, 10.0, 30.0, 1e9]),  # control espacial: interpola las OTRAS estaciones, sin usar el sensor   # control: modelo trivial «media del órgano calibrada linealmente» (sin hiperparámetros propios)
}
def muestrea(fam):
    if fam == "idw_referencias": sp = dict(ESP[fam])   # no usa el sensor ni el órgano: solo sus propios hiperparámetros
    elif fam == "kohler": sp = {**{k: COMUN[k] for k in ("org_def", "org_k", "vecinos")}, **ESP[fam]}
    else: sp = {**COMUN, **ESP[fam]}
    return {k: v[rng.integers(len(v))] for k, v in sp.items()}
def modelo(fam, c):
    if fam == "lineal_huber": return HuberRegressor(epsilon=c["epsilon"], alpha=c["alpha"], max_iter=400)
    if fam == "arboles_hgb": return HistGradientBoostingRegressor(learning_rate=c["lr"], max_leaf_nodes=c["hojas"], max_iter=c["iter"], min_samples_leaf=c["min_hoja"], l2_regularization=c["l2"], loss=c["perdida"], random_state=SEM)
    if fam == "extra_trees": return ExtraTreesRegressor(n_estimators=150, max_depth=c["prof"], min_samples_leaf=c["min_hoja"], max_features=c["max_feat"], n_jobs=4, random_state=SEM)
    if fam == "red_mlp": return MLPRegressor(hidden_layer_sizes=c["ocultas"], alpha=c["alpha"], learning_rate_init=c["lr"], max_iter=60, early_stopping=True, random_state=SEM)
SUB = {"extra_trees": 60000, "red_mlp": 100000}
def matriz(fam, c, X):
    X = X.copy()
    if fam == "lineal_huber" and c.get("interacciones"):
        for col in [x for x in X.columns if x.startswith(("org_pm25", "reg_pm25", "vec_lpm", "pm25"))]: X[col + "_x_gh"] = X[col] * X["gh"] if "gh" in X else X[col]
    return X.fillna(X.median())
from scipy.optimize import least_squares
_uba = pd.read_parquet(H, columns=["dev", "red", "lat", "lon"]).query("red == 'UBA'").drop_duplicates("dev").set_index("dev")
_refp = ref.pivot_table(index="hora", columns="ref", values="y")
def evalua_especial(fam, c, X):
    y = lab.y.values; res = {}
    for pl in sorted(lab.pliegue.unique()):
        tr = ((lab.pliegue != pl) & (lab.hora < CORTE)).values; te = ((lab.pliegue == pl) & (lab.hora >= CORTE)).values
        if fam == "kohler":
            xs = {"propio": lab.pm25.values, "organo": X.org_pm25.values, "vecinos": np.expm1(X.vec_lpm.values)}[c["base"]]; hh = lab.hh.values
            ok = tr & np.isfinite(xs) & np.isfinite(y)
            f = lambda p, x, h: p[0] * x / (1 + p[1] * h / (1 - h)) + p[2]
            k = np.flatnonzero(ok); k = k if len(k) <= 300000 else np.sort(np.random.default_rng(SEM).choice(k, 300000, replace=False))
            p = least_squares(lambda p: f(p, xs[k], hh[k]) - y[k], x0=[0.6, 0.3, 0.0], bounds=([0, 0, -50], [5, 5, 50]), loss=c["perdida_k"], f_scale=3.0).x
            pred = f(p, xs, hh); pred = np.where(np.isfinite(pred), pred, np.nanmedian(y[tr]))
        else:   # IDW de las estaciones de los OTROS pliegues a la misma hora
            otras = [r for r in _refp.columns if {"UBA-DEBW099": "centro", "UBA-DEBW118": "centro"}.get(r, r) != pl]
            lt = lab[te]; la, lo = _uba.loc[otras, "lat"].values, _uba.loc[otras, "lon"].values
            pos = pd.read_parquet(H, columns=["dev", "lat", "lon"]).drop_duplicates("dev").set_index("dev").loc[lt.dev.unique()]
            Dk = np.hypot((pos.lat.values[:, None] - la[None]) * 111.32, (pos.lon.values[:, None] - lo[None]) * 73.3); W = np.where(Dk < c["dmax_km"], 1 / np.maximum(Dk, 0.05) ** c["potencia"], 0)
            Wd = pd.DataFrame(W, index=pos.index, columns=otras); V = _refp.reindex(lt.hora.values)[otras].values; Wl = Wd.loc[lt.dev.values].values
            m = np.isfinite(V); num = np.nansum(np.where(m, V * Wl, 0), 1); den = np.where(m, Wl, 0).sum(1)
            pred = np.full(len(lab), np.nan); pred[te] = np.where(den > 0, num / np.where(den > 0, den, 1), np.nanmedian(y[tr]))
        e = pd.DataFrame({"dev": lab.dev.values[te], "err": np.abs(pred[te] - y[te])}); res[pl] = e.groupby("dev").err.mean().mean()
    return res
_IDW = {}
_GR = {"UBA-DEBW099": "centro", "UBA-DEBW118": "centro"}
def idw_feat(pl):
    """Para cada fila etiquetada: IDW (p=1) de las estaciones que no pertenecen ni al pliegue evaluado `pl` ni al pliegue de la fila
    (así el entrenamiento nunca ve su propia estación y la evaluación tampoco: sin fuga)."""
    if pl in _IDW: return _IDW[pl]
    pos = pd.read_parquet(H, columns=["dev", "lat", "lon"]).drop_duplicates("dev").set_index("dev")
    out = np.full(len(lab), np.nan); hs = lab.hora.values
    for q in lab.pliegue.unique():
        filas = np.flatnonzero(lab.pliegue.values == q); est = [r for r in _refp.columns if _GR.get(r, r) not in (pl, q)]
        la, lo = _uba.loc[est, "lat"].values, _uba.loc[est, "lon"].values; dv = lab.dev.values[filas]; ud = np.unique(dv); p = pos.loc[ud]
        W = 1 / np.maximum(np.hypot((p.lat.values[:, None] - la[None]) * 111.32, (p.lon.values[:, None] - lo[None]) * 73.3), 0.05)
        Wl = pd.DataFrame(W, index=ud).loc[dv].values; V = _refp.reindex(hs[filas])[est].values; m = np.isfinite(V)
        num = np.where(m, V * Wl, 0).sum(1); den = np.where(m, Wl, 0).sum(1); out[filas] = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
    _IDW[pl] = out; return out
def evalua(fam, c):
    if fam == "idw_referencias": return evalua_especial(fam, c, None)
    X = pd.concat([lab[[*PROPIAS, "reg_pm25", "reg_pm10", "reg_hum"]], ctx_organo(c["org_def"], c["org_k"]), ctx_vecinos(c["vecinos"])], axis=1)
    if fam in ("kohler", "idw_referencias"): return evalua_especial(fam, c, X)
    if fam == "knn_contexto": c = {**c, "conj": "solo_organo"}
    cols = CONJ[c["conj"]]; y = lab.y.values; yt = np.log1p(y) if c["objetivo"] == "log" else y
    res = {}
    for pl in sorted(lab.pliegue.unique()):
        tr = ((lab.pliegue != pl) & (lab.hora < CORTE)).values; te = ((lab.pliegue == pl) & (lab.hora >= CORTE)).values
        if "idw" in cols: X["idw"] = idw_feat(pl)
        grupos = [(None, tr, te)] if not c["por_organo"] else [(o, tr & (X.org.values == o), te & (X.org.values == o)) for o in np.unique(X.org.values[te])]
        pred = np.full(len(lab), np.nan)
        for o, trm, tem in grupos:
            if trm.sum() < 2000: trm = tr   # órgano sin bastante entrenamiento: modelo global
            Xtr = matriz(fam, c, X.loc[trm, cols]); Xte = matriz(fam, c, X.loc[tem, cols])
            lim = min([v for v in (SUB.get(fam, 0), SUBMAX) if v] or [0])   # submuestra del entrenamiento: la misma regla para todas las familias
            if lim and trm.sum() > lim:
                k = np.flatnonzero(trm); k = np.sort(np.random.default_rng(SEM).choice(k, lim, replace=False)); Xtr = matriz(fam, c, X.iloc[k][cols]); ytr = yt[k]
            else: ytr = yt[trm]
            if fam in ("lineal_huber", "red_mlp", "knn_contexto"):
                sc = StandardScaler().fit(Xtr); Xtr, Xte = sc.transform(Xtr), sc.transform(Xte)
            m = HuberRegressor(max_iter=400) if fam == "knn_contexto" else modelo(fam, c)
            p = m.fit(Xtr, ytr).predict(Xte); pred[tem] = np.expm1(p) if c["objetivo"] == "log" else p
        e = pd.DataFrame({"dev": lab.dev.values[te], "err": np.abs(pred[te] - y[te])}); res[pl] = e.groupby("dev").err.mean().mean()
    return res
filas = []
import os
FAMS = os.environ.get("FAMILIAS", ",".join(ESP)).split(",")
for fam in FAMS:
    n = N_CONF   # mismo presupuesto para todas las familias, también el control (antes solo evaluaba 3 configuraciones)
    vistos = set()
    for i in range(n * 5):
        if len([f for f in filas if f["familia"] == fam]) >= n: break
        c = muestrea(fam); clave = json.dumps(c, sort_keys=True, default=str)
        if clave in vistos: continue
        vistos.add(clave)
        try: r = evalua(fam, c)
        except Exception as ex: L("ERROR", fam, clave, repr(ex)[:200]); continue
        filas.append(dict(familia=fam, config=clave, mae=np.mean(list(r.values())), **{f"pl_{k}": v for k, v in r.items()}))
        L(fam, len([f for f in filas if f["familia"] == fam]), f"mae={filas[-1]['mae']:.3f}", clave)
        pd.DataFrame(filas).to_csv(f"{OUT}/busqueda_calibracion.csv", index=False)
L("FIN")
