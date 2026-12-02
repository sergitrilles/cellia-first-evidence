"""Bloque A · ¿qué método de agrupamiento forma los mejores órganos?
Mismo presupuesto de configuraciones por método; el modelo de calibración se fija (los dos mejores de la búsqueda previa:
extra_trees y arboles_hgb) para que la diferencia venga solo del órgano. Entrena oct–ene, valida feb–mar en la estación
(o grupo) dejada fuera. Abril–septiembre no se lee.
Uso: python busca_organos.py PROYECTO SALIDA [N_CONF=30] [TRABAJADORES=8]"""
import sys, os, json, time, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
import os as _os
CJ = _os.environ.get("CELLIA_CONJUNTO", "minimo_v2"); INI = _os.environ.get("CELLIA_INI", "2018-10-01"); FIN = _os.environ.get("CELLIA_FIN", "2019-04-01")
CORTE = _os.environ.get("CELLIA_CORTE", "2019-02-01"); SUBMAX = int(_os.environ.get("CELLIA_SUBMAX", "0"))   # entrenamiento: entrena < CORTE, valida >= CORTE
SEM = 3000

# ---------------------------------------------------------------- preparación (una vez) ----------
def prepara(P, OUT):
    f = f"{OUT}/cache_organos.npz"
    if os.path.exists(f): return f
    H = f"{P}/data/processed/{CJ}/horario.parquet"
    h = pd.read_parquet(H, columns=["dev", "red", "hora", "pm25", "pm10", "hum", "temp"])
    h = h[(h.hora >= INI) & (h.hora < FIN)]
    assert h.hora.max() < pd.Timestamp(FIN)
    ref = h[(h.red == "UBA") & h.pm25.notna()][["dev", "hora", "pm25"]].rename(columns={"dev": "ref", "pm25": "y"})
    s = h[(h.red == "SC") & h.pm25.notna() & h.hum.notna()].drop(columns="red"); del h
    s = s[(s.pm25 > 0) & (s.pm25 < 999) & (s.pm10 > 0) & s.hum.between(1, 100)]
    au = pd.read_parquet(f"{P}/data/processed/{CJ}/auditoria_dispositivos.parquet")   # auditoría de la prueba 1 (sin referencias de PM)
    validos = set(au.dev[~au.excluido.astype(bool)]); n0 = s.dev.nunique()
    s = s[s.dev.isin(validos)].reset_index(drop=True); print("sensores PM excluidos por la auditoría:", n0 - s.dev.nunique(), flush=True)
    s["lpm"] = np.log1p(s.pm25); s["hh"] = (s.hum / 100).clip(0, 0.98); s["gh"] = s.hh ** 2 / (1 - s.hh)
    s["ratio"] = s.pm25 / s.pm10; s["hs"] = np.sin(2 * np.pi * s.hora.dt.hour / 24); s["hc"] = np.cos(2 * np.pi * s.hora.dt.hour / 24)
    d = pd.read_parquet(f"{P}/data/processed/{CJ}/dispositivos.parquet").set_index("dev")
    nodes = np.array(sorted(s.dev.unique()))
    pos = pd.read_parquet(H, columns=["dev", "lat", "lon"]).drop_duplicates("dev").set_index("dev").loc[nodes]
    dn = d.loc[nodes].copy(); dn["lat"], dn["lon"] = pos.lat.values, pos.lon.values
    la_m, lo_m = float(dn.lat.median()), float(dn.lon.median()); xy = np.c_[(dn.lon - lo_m) * 111.32 * np.cos(np.radians(la_m)), (dn.lat - la_m) * 111.32]   # enmienda 1: escala de la propia región
    ENV3 = ["uso_urbano", "uso_arbolado", "elev"]; ENV8 = ENV3 + ["pendiente", "tpi", "uso_herbaceo", "uso_cultivo", "uso_agua"]
    def est(cols): e = dn[cols].astype(float); e = e.fillna(e.median()); return ((e - e.mean()) / e.std().replace(0, 1)).values
    pr = pd.read_parquet(f"{P}/data/processed/{CJ}/pm_pares.parquet").sort_values("dist_km").drop_duplicates("sc")
    lab = s.reset_index().merge(pr[["sc", "ref"]], left_on="dev", right_on="sc").merge(ref, on=["ref", "hora"])
    lab = lab[lab.y.notna()]
    grupo = {"UBA-DEBW099": "centro", "UBA-DEBW118": "centro"}; lab["pliegue"] = lab.ref.map(lambda r: grupo.get(r, r))
    gr = s.groupby("hora")
    for c in ("pm25", "pm10", "hum"): lab[f"reg_{c}"] = gr[c].transform("median").loc[lab["index"]].values
    # vecinos (no dependen del órgano): 8 y 16
    D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1]); np.fill_diagonal(D, np.inf)
    piv = s.pivot_table(index="hora", columns="dev", values="lpm").reindex(columns=nodes)
    for kv in (8, 16):
        med = pd.DataFrame({n: piv[nodes[np.argsort(D[i])[:kv]]].median(1) for i, n in enumerate(nodes)})
        v = med.stack().reindex(pd.MultiIndex.from_frame(lab[["hora", "dev"]])).values
        lab[f"vec_lpm_{kv}"] = v; lab[f"desv_vec_{kv}"] = lab.lpm.values - v
    # «firma» temporal de cada nodo: correlación de log PM2.5 horario oct–ene (entrenamiento) → MDS clásico a 4 dimensiones
    VA = _os.environ.get("CELLIA_VAL_ANTES")   # prueba hacia atrás: se evalúa ANTES de esta fecha y se entrena después
    pe = piv[piv.index >= VA] if VA else piv[piv.index < CORTE]; C = pe.corr(min_periods=200).values; C = np.nan_to_num(C, nan=0.0); np.fill_diagonal(C, 1)
    Dc = 1 - C; J = np.eye(len(nodes)) - 1 / len(nodes); B = -0.5 * J @ (Dc ** 2) @ J; w, V = np.linalg.eigh(B)
    ser = V[:, -4:] * np.sqrt(np.maximum(w[-4:], 0)); ser = (ser - ser.mean(0)) / ser.std(0)
    con = pe.notna().sum(0).values >= 200   # enmienda 1: sin firma en el entrenamiento → la del nodo más cercano que la tiene
    if (~con).any() and con.any():
        Dn = np.hypot(xy[:, None, 0] - xy[None, con, 0], xy[:, None, 1] - xy[None, con, 1]); ser[~con] = ser[con][np.argmin(Dn[~con], 1)]
    import h3
    h3c = {r: pd.factorize([h3.latlng_to_cell(a, b, r) for a, b in zip(dn.lat, dn.lon)])[0] for r in (4, 5, 6, 7)}
    sdev = pd.Series(np.arange(len(nodes)), index=nodes)
    np.savez_compressed(f, nodes=nodes, xy=xy, env3=est(ENV3), env8=est(ENV8), ser=ser, dcorr=Dc,
        s_node=sdev.loc[s.dev].values.astype(np.int32), s_hora=s.hora.values.astype("datetime64[h]").astype(np.int64),
        s_val=s[["pm25", "pm10", "hum"]].values.astype(np.float32), lab_row=lab["index"].values,
        lab_node=sdev.loc[lab.dev].values.astype(np.int32), lab_feat=lab[LABCOLS].values.astype(np.float32),
        lab_y=lab.y.values.astype(np.float32), lab_pl=lab.pliegue.values.astype(str), lab_val=((lab.hora < VA) if VA else (lab.hora >= CORTE)).values,
        **{f"h3_{r}": v for r, v in h3c.items()})
    return f
PROPIAS = ["pm25", "pm10", "ratio", "hh", "gh", "temp", "hs", "hc", "lpm"]
LABCOLS = PROPIAS + ["reg_pm25", "reg_pm10", "reg_hum", "vec_lpm_8", "desv_vec_8", "vec_lpm_16", "desv_vec_16"]

# ---------------------------------------------------------------- métodos de agrupamiento ----------
FEATS = ["lugar", "entorno", "lugar_entorno", "lugar_entorno8", "firma", "lugar_firma", "lugar_entorno_firma"]
K = [2, 3, 4, 5, 6, 8, 10, 12, 16, 24, 32]
FUS = ["ninguna", "5pct", "min10", "min20"]
COMUN = dict(feat=FEATS, w_lugar=[0.5, 1, 2, 4], k=K, fusion=FUS)
ESP = {
    "kmeans": dict(),
    "ward": dict(),
    "ward_contiguo": dict(vec_grafo=[6, 10, 16]),
    "promedio_contiguo": dict(vec_grafo=[6, 10, 16]),
    "gmm": dict(cov=["full", "diag", "spherical"]),
    "espectral": dict(vec_afin=[8, 15, 30]),
    "birch": dict(umbral=[0.3, 0.6, 1.0]),
    "hdbscan": dict(k=[None], min_tam=[5, 10, 20, 40, 80], min_muestras=[2, 5, 10]),
    "correlacion_series": dict(feat=["dcorr"], enlace=["average", "complete"], w_geo=[0.0, 0.25, 0.5, 1.0, 2.0]),
    # controles
    "control_aleatorio": dict(feat=["-"], w_lugar=[1]),
    "control_rejilla": dict(feat=["-"], w_lugar=[1]),
    "control_h3": dict(feat=["-"], w_lugar=[1], k=[None], res=[4, 5, 6, 7]),
    "control_uno": dict(feat=["-"], w_lugar=[1], k=[1], fusion=["ninguna"]),
}
def Z_de(c, A):
    xy = A["xy"] / 10; partes = []
    f = c["feat"]
    if "lugar" in f: partes.append(xy * c["w_lugar"])
    if "entorno8" in f: partes.append(A["env8"])
    elif "entorno" in f: partes.append(A["env3"])
    if "firma" in f: partes.append(A["ser"])
    return np.hstack(partes)
def fusiona(lb, Z, regla, n):
    lb = pd.factorize(lb)[0]
    lim = {"ninguna": 0, "5pct": 0.05 * n, "min10": 10, "min20": 20}[regla]
    while True:
        tam = np.bincount(lb); peq = [j for j in range(len(tam)) if 0 < tam[j] < lim]
        if not peq or (tam > 0).sum() <= 1: break
        j = min(peq, key=lambda q: tam[q]); cen = np.array([Z[lb == i].mean(0) if tam[i] else np.full(Z.shape[1], np.inf) for i in range(len(tam))])
        otros = [i for i in range(len(tam)) if i != j and tam[i] > 0]
        lb[lb == j] = min(otros, key=lambda i: np.linalg.norm(cen[i] - cen[j])); lb = pd.factorize(lb)[0]
    return lb
def agrupa(met, c, A, seed):
    from sklearn.cluster import KMeans, AgglomerativeClustering, SpectralClustering, Birch, HDBSCAN
    from sklearn.mixture import GaussianMixture
    from sklearn.neighbors import kneighbors_graph
    n = len(A["nodes"]); k = c.get("k"); xy = A["xy"]
    if met == "control_uno": return np.zeros(n, int)
    if met == "control_aleatorio": return fusiona(np.random.default_rng(seed).integers(k, size=n), xy, c["fusion"], n)
    if met == "control_rejilla":
        lado = max(np.ptp(xy[:, 0]), np.ptp(xy[:, 1])) / np.sqrt(k)
        lb = pd.factorize(list(zip(np.floor(xy[:, 0] / lado), np.floor(xy[:, 1] / lado))))[0]; return fusiona(lb, xy, c["fusion"], n)
    if met == "control_h3": return fusiona(A[f"h3_{c['res']}"], xy, c["fusion"], n)
    if met == "correlacion_series":
        Dg = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1]); Dm = A["dcorr"] / A["dcorr"].mean() + c["w_geo"] * Dg / Dg.mean()
        lb = AgglomerativeClustering(n_clusters=k, metric="precomputed", linkage=c["enlace"]).fit_predict(Dm)
        return fusiona(lb, np.c_[xy / 10, A["ser"]], c["fusion"], n)
    Z = Z_de(c, A)
    if met == "kmeans": lb = KMeans(k, n_init=10, random_state=seed).fit_predict(Z)
    elif met == "ward": lb = AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(Z)
    elif met in ("ward_contiguo", "promedio_contiguo"):
        G = kneighbors_graph(xy, c["vec_grafo"], include_self=False)
        lb = AgglomerativeClustering(n_clusters=k, linkage="ward" if met == "ward_contiguo" else "average", connectivity=G).fit_predict(Z)
    elif met == "gmm": lb = GaussianMixture(k, covariance_type=c["cov"], n_init=3, random_state=seed, reg_covar=1e-3).fit(Z).predict(Z)
    elif met == "espectral": lb = SpectralClustering(k, affinity="nearest_neighbors", n_neighbors=c["vec_afin"], random_state=seed, assign_labels="cluster_qr").fit_predict(Z)
    elif met == "birch": lb = Birch(n_clusters=k, threshold=c["umbral"]).fit_predict(Z)
    elif met == "hdbscan":
        lb = HDBSCAN(min_cluster_size=c["min_tam"], min_samples=c["min_muestras"]).fit_predict(Z)
        if (lb >= 0).sum() == 0: lb = np.zeros(n, int)
        elif (lb < 0).any():   # ruido → órgano del vecino etiquetado más cercano
            ok = np.flatnonzero(lb >= 0); malo = np.flatnonzero(lb < 0)
            dd = ((Z[malo, None, :] - Z[None, ok, :]) ** 2).sum(-1); lb[malo] = lb[ok[dd.argmin(1)]]
    return fusiona(lb, Z, c["fusion"], n)

# ---------------------------------------------------------------- evaluación ----------
MODELOS = {   # los dos mejores de busqueda_calibracion.csv (selección en el mismo periodo: se anota como sesgo del ganador)
    "et": dict(conj="solo_organo", vec=16, objetivo="log"),
    "hgb": dict(conj="propias+organo", vec=8, objetivo="bruto"),
}
def construye(nombre):
    from sklearn.ensemble import HistGradientBoostingRegressor, ExtraTreesRegressor
    if nombre == "et": return ExtraTreesRegressor(n_estimators=150, max_depth=16, min_samples_leaf=20, max_features=0.6, n_jobs=2, random_state=SEM)
    return HistGradientBoostingRegressor(learning_rate=0.05, max_leaf_nodes=31, max_iter=200, min_samples_leaf=20, l2_regularization=0.0, loss="absolute_error", random_state=SEM)
A = None
def init(f):
    global A; z = np.load(f, allow_pickle=False); A = {k: z[k] for k in z.files}
def evalua(arg):
    met, c, i = arg; t = time.time()
    try:
        lb = agrupa(met, c, A, SEM + i)
    except Exception as ex: return dict(metodo=met, config=json.dumps(c, default=str), error=repr(ex)[:200])
    nodo_org = lb; org = nodo_org[A["s_node"]]
    # mediana por órgano y hora de PM2.5, PM10 y HR (incluye al propio sensor, como en la búsqueda previa)
    df = pd.DataFrame(A["s_val"], columns=["pm25", "pm10", "hum"]); df["o"] = org; df["h"] = A["s_hora"]
    excl = excluidos(c.get("inmune"), A)
    if excl.any():   # control inmunitario: los sensores excluidos no aportan a la mediana del órgano (pero se siguen calibrando)
        limpio = df[~excl[A["s_node"]]]; mt = limpio.groupby(["o", "h"])[["pm25", "pm10", "hum"]].median()
        med = mt.reindex(pd.MultiIndex.from_arrays([df.o.values[A["lab_row"]], df.h.values[A["lab_row"]]])).values
        mr = limpio.groupby("h")[["pm25", "pm10", "hum"]].median().reindex(df.h.values[A["lab_row"]]).values
        med = np.where(np.isnan(med), mr, med)   # órgano sin sensores limpios a esa hora → mediana regional limpia
    else: med = df.groupby(["o", "h"]).transform("median").values[A["lab_row"]]
    F = pd.DataFrame(A["lab_feat"], columns=LABCOLS)
    F["org_pm25"], F["org_pm10"], F["org_hum"] = med[:, 0], med[:, 1], med[:, 2]; F["desv_org"] = F.lpm - np.log1p(F.org_pm25)
    y = A["lab_y"].astype(float); pl = A["lab_pl"]; val = A["lab_val"]; nodo = A["lab_node"]
    tam = np.bincount(lb); fila = dict(metodo=met, config=json.dumps(c, sort_keys=True, default=str), n_org=int((tam > 0).sum()),
        frac_max=float(tam.max() / len(lb)), min_nodos=int(tam[tam > 0].min()), org_con_etiqueta=int(len(np.unique(lb[np.unique(nodo)]))))
    for mn, m in MODELOS.items():
        v = m["vec"]; cols = {"solo_organo": ["org_pm25", "org_pm10", "org_hum", f"vec_lpm_{v}", "hs", "hc"],
            "propias+organo": PROPIAS[:-1] + ["org_pm25", "org_pm10", "org_hum", "desv_org", f"vec_lpm_{v}", f"desv_vec_{v}"]}[m["conj"]]
        X = F[cols]; X = X.fillna(X.median()).values; yt = np.log1p(y) if m["objetivo"] == "log" else y; res = []
        for p in sorted(np.unique(pl)):
            tr = (pl != p) & ~val; te = (pl == p) & val
            k = np.flatnonzero(tr)
            lim = min([v for v in ((60000 if mn == "et" else 0), SUBMAX) if v] or [0])
            if lim and len(k) > lim: k = np.sort(np.random.default_rng(SEM).choice(k, lim, replace=False))
            pr = construye(mn).fit(X[k], yt[k]).predict(X[te]); pr = np.expm1(pr) if m["objetivo"] == "log" else pr
            e = pd.Series(np.abs(pr - y[te])).groupby(nodo[te]).mean().mean(); fila[f"{mn}_pl_{p}"] = float(e); res.append(e)
        fila[f"mae_{mn}"] = float(np.mean(res))
    fila["mae"] = (fila["mae_et"] + fila["mae_hgb"]) / 2; fila["seg"] = time.time() - t
    return fila

_DIS = {}
def excluidos(regla, A):
    """Sensores que el control inmunitario aparta del contexto. Solo usa oct–ene (entrenamiento) y ninguna referencia:
    discrepancia = mediana de |log(1+pm) − log(1+mediana regional horaria)|; poca cobertura = menos de 300 h."""
    n = len(A["nodes"])
    if not regla: return np.zeros(n, bool)
    if "dis" not in _DIS:
        tr = A["s_hora"] < np.datetime64(CORTE, "h").astype(np.int64)
        d = pd.DataFrame({"n": A["s_node"][tr], "h": A["s_hora"][tr], "l": np.log1p(A["s_val"][tr, 0])})
        d["r"] = d.l - d.groupby("h").l.transform("median")
        g = d.groupby("n").agg(dis=("r", lambda x: x.abs().median()), ses=("r", "median"), horas=("r", "size")).reindex(range(n))
        _DIS["dis"] = g
    g = _DIS["dis"]; tipo, u = regla.split(":"); u = float(u)
    if tipo == "dis": m = g.dis > u
    elif tipo == "q": m = g.dis > g.dis.quantile(1 - u)
    elif tipo == "ses": m = g.ses.abs() > u
    elif tipo == "horas": m = g.horas < u
    return m.fillna(True).values   # sin datos de entrenamiento → fuera del contexto
def muestrea(met, rng):
    sp = {**COMUN, **ESP[met]}; c = {k: v[rng.integers(len(v))] for k, v in sp.items()}
    if not any(x in str(c["feat"]) for x in ("lugar",)) and met not in ("correlacion_series",): c["w_lugar"] = 1   # el peso no actúa
    if met in ("correlacion_series",): c["w_lugar"] = 1
    return c
if __name__ == "__main__":
    P, OUT = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 30; NT = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    os.makedirs(OUT, exist_ok=True); t0 = time.time(); f = prepara(P, OUT)
    log = open(f"{OUT}/organos_progreso.log", "a", encoding="utf8")
    def L(*a): print(f"{time.time()-t0:7.0f}s", *a, file=log, flush=True)
    rng = np.random.default_rng(SEM); tareas = []
    for met in ESP:
        vistos = set()
        for _ in range(N * 50):
            if len(vistos) >= (1 if met == "control_uno" else N): break
            c = muestrea(met, rng); cl = json.dumps(c, sort_keys=True, default=str)
            if cl not in vistos: vistos.add(cl); tareas.append((met, c, len(tareas)))
    L("tareas", len(tareas), pd.Series([t[0] for t in tareas]).value_counts().to_dict())
    from concurrent.futures import ProcessPoolExecutor
    filas = []
    with ProcessPoolExecutor(NT, initializer=init, initargs=(f,)) as ex:
        for r in ex.map(evalua, tareas, chunksize=1):
            filas.append(r); L(r["metodo"], f"mae={r.get('mae', float('nan')):.3f}", f"n_org={r.get('n_org')}", r.get("error", ""), r["config"])
            if len(filas) % 10 == 0: pd.DataFrame(filas).to_csv(f"{OUT}/busqueda_organos.csv", index=False)
    pd.DataFrame(filas).to_csv(f"{OUT}/busqueda_organos.csv", index=False); L("FIN")
