"""Bloque A · métodos de agrupamiento × resolución H3 en el periodo de selección aprobado (plan §16–§17).
Reutiliza busca_organos.py (métodos, controles, fusión) y añade:
  · unidad de agrupamiento: nodo, o celda H3 de resolución 6, 7, 8, 9 o adaptativa (se agrupan las celdas y cada nodo hereda el órgano de su celda);
  · contexto de celda (mediana horaria de PM2.5 de los nodos de la misma celda) cuando la unidad es una celda;
  · IDW de las estaciones de referencia como entrada (sin fuga: excluye el pliegue evaluado y el de la propia fila);
  · modelos fijos = los mejores de §17 con IDW (arboles_hgb y extra_trees, conjunto propias+organo+idw).
Uso: python busca_organos2.py PROYECTO SALIDA N_CONF TRABAJADORES   (variables CELLIA_* como en busca_calib)"""
import sys, os, json, time, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
import busca_organos as bo
SEM = 3000; UNIDADES = ["nodo", "h3_6", "h3_7", "h3_8", "h3_9", "adaptativa"]
GR = {"UBA-DEBW099": "centro", "UBA-DEBW118": "centro"}

def prepara2(P, OUT):
    f2 = f"{OUT}/cache_organos2.npz"
    if os.path.exists(f2): return f2
    z = dict(np.load(bo.prepara(P, OUT))); nodes = z["nodes"]
    H = f"{P}/data/processed/{bo.CJ}/horario.parquet"
    d = pd.read_parquet(f"{P}/data/processed/{bo.CJ}/dispositivos.parquet").set_index("dev").loc[nodes]
    import h3
    cel = {r: np.array([h3.latlng_to_cell(a, b, r) for a, b in zip(d.lat, d.lon)]) for r in (6, 7, 8, 9)}
    n8 = pd.Series(cel[8]).map(pd.Series(cel[8]).value_counts()).values; ad = np.where(n8 >= 4, cel[9], cel[8])   # adaptativa: res 9 donde la celda de res 8 tiene ≥4 nodos
    for r in (6, 7, 8, 9): z[f"u_h3_{r}"] = pd.factorize(cel[r])[0]
    z["u_adaptativa"] = pd.factorize(ad)[0]; z["u_nodo"] = np.arange(len(nodes))
    # IDW por pliegue evaluado
    u = pd.read_parquet(H, columns=["dev", "red", "hora", "pm25", "lat", "lon"]); u = u[(u.red == "UBA") & u.pm25.notna() & (u.hora >= bo.INI) & (u.hora < bo.FIN)]
    refp = u.pivot_table(index="hora", columns="dev", values="pm25"); est = u.drop_duplicates("dev").set_index("dev")
    hs = pd.to_datetime(z["s_hora"][z["lab_row"]].astype("datetime64[h]")); pls = sorted(np.unique(z["lab_pl"])); lat, lon = d.lat.values, d.lon.values
    IDW = np.full((len(pls), len(hs)), np.nan, np.float32); IDW05 = IDW.copy()
    for i, pl in enumerate(pls):
        for q in pls:
            filas = np.flatnonzero(z["lab_pl"] == q); e = [r for r in refp.columns if GR.get(r, r) not in (pl, q)]
            nd = z["lab_node"][filas]; Dk = np.hypot((lat[nd, None] - est.loc[e, "lat"].values[None]) * 111.32, (lon[nd, None] - est.loc[e, "lon"].values[None]) * 111.32 * np.cos(np.radians(float(np.median(lat)))))
            V = refp.reindex(hs[filas])[e].values; m = np.isfinite(V)
            for arr, pw in ((IDW, 1.0), (IDW05, 0.5)):
                W = 1 / np.maximum(Dk, 0.05) ** pw; num = np.where(m, V * W, 0).sum(1); den = np.where(m, W, 0).sum(1); arr[i, filas] = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
    z["idw"] = IDW; z["idw05"] = IDW05; z["pls"] = np.array(pls)
    np.savez_compressed(f2, **z); return f2

def agrupa2(met, c, A, seed):
    """Agrupa nodos (unidad «nodo») o celdas H3 (los nodos heredan el órgano de su celda)."""
    un = c.get("unidad", "nodo")
    if un == "nodo" or met in ("control_uno", "control_h3"): return bo.agrupa(met, c, A, seed)
    ci = A[f"u_{un}"]; nc = ci.max() + 1; cnt = np.bincount(ci, minlength=nc)
    M = np.zeros((nc, len(ci))); M[ci, np.arange(len(ci))] = 1 / cnt[ci]   # media por celda
    Ac = dict(A); Ac["nodes"] = np.arange(nc)
    for k in ("xy", "env3", "env8", "ser"): Ac[k] = M @ A[k]
    Ac["dcorr"] = M @ A["dcorr"] @ M.T
    cc = dict(c)
    if cc.get("k") and cc["k"] >= nc: cc["k"] = max(1, nc - 1)
    lbc = bo.agrupa(met, cc, Ac, seed); return lbc[ci]

PROPIAS = bo.PROPIAS; LABCOLS = bo.LABCOLS
def construye(nombre):
    from sklearn.ensemble import HistGradientBoostingRegressor, ExtraTreesRegressor
    if nombre == "et": return ExtraTreesRegressor(n_estimators=150, max_depth=None, min_samples_leaf=5, max_features=0.6, n_jobs=2, random_state=SEM)
    return HistGradientBoostingRegressor(learning_rate=0.1, max_leaf_nodes=15, max_iter=800, min_samples_leaf=20, l2_regularization=0.0, loss="absolute_error", random_state=SEM)
MOD = {"hgb": dict(vec=8, objetivo="bruto"), "et": dict(vec=16, objetivo="log")}
A = None
def init(f):
    global A; z = np.load(f, allow_pickle=False); A = {k: z[k] for k in z.files}; bo.A = A
def evalua2(arg):
    met, c, i = arg; t = time.time()
    try: lb = agrupa2(met, c, A, SEM + i)
    except Exception as ex: return dict(metodo=met, config=json.dumps(c, default=str), error=repr(ex)[:200])
    df = pd.DataFrame(A["s_val"], columns=["pm25", "pm10", "hum"]); df["o"] = lb[A["s_node"]]; df["h"] = A["s_hora"]
    med = df.groupby(["o", "h"]).transform("median").values[A["lab_row"]]
    F = pd.DataFrame(A["lab_feat"], columns=LABCOLS); F["org_pm25"], F["org_pm10"], F["org_hum"] = med[:, 0], med[:, 1], med[:, 2]; F["desv_org"] = F.lpm - np.log1p(F.org_pm25)
    un = c.get("unidad", "nodo"); extra = []
    if un != "nodo":   # contexto de la LKC: mediana de los nodos de la misma celda
        df["c"] = A[f"u_{un}"][A["s_node"]]; F["cel_pm25"] = df.groupby(["c", "h"]).pm25.transform("median").values[A["lab_row"]]; extra = ["cel_pm25"]
    y = A["lab_y"].astype(float); pl = A["lab_pl"]; val = A["lab_val"]; nodo = A["lab_node"]
    tam = np.bincount(lb); fila = dict(metodo=met, unidad=un, config=json.dumps(c, sort_keys=True, default=str), n_org=int((tam > 0).sum()), frac_max=float(tam.max() / len(lb)), min_nodos=int(tam[tam > 0].min()))
    for mn, m in MOD.items():
        v = m["vec"]; cols = PROPIAS[:-1] + ["org_pm25", "org_pm10", "org_hum", "desv_org", f"vec_lpm_{v}", f"desv_vec_{v}"] + extra
        X0 = F[cols].copy(); yt = np.log1p(y) if m["objetivo"] == "log" else y; res = []
        for j, p in enumerate(A["pls"]):
            X0["idw"] = A["idw"][j]; X = X0.fillna(X0.median()).values
            tr = (pl != p) & ~val; te = (pl == p) & val; k = np.flatnonzero(tr)
            lim = min([w for w in ((60000 if mn == "et" else 0), bo.SUBMAX) if w] or [0])
            if lim and len(k) > lim: k = np.sort(np.random.default_rng(SEM).choice(k, lim, replace=False))
            pr = construye(mn).fit(X[k], yt[k]).predict(X[te]); pr = np.expm1(pr) if m["objetivo"] == "log" else pr
            e = pd.Series(np.abs(pr - y[te])).groupby(nodo[te]).mean().mean(); fila[f"{mn}_pl_{p}"] = float(e); res.append(e)
        fila[f"mae_{mn}"] = float(np.mean(res))
    fila["mae"] = (fila["mae_hgb"] + fila["mae_et"]) / 2; fila["seg"] = time.time() - t; return fila

def muestrea2(met, rng):
    c = bo.muestrea(met, rng); c["unidad"] = UNIDADES[rng.integers(len(UNIDADES))] if met not in ("control_uno", "control_h3") else "nodo"; return c
if __name__ == "__main__":
    P, OUT = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]); NT = int(sys.argv[4]); os.makedirs(OUT, exist_ok=True); t0 = time.time()
    f = prepara2(P, OUT); log = open(f"{OUT}/organos2_progreso.log", "a", encoding="utf8")
    def L(*a): print(f"{time.time()-t0:7.0f}s", *a, file=log, flush=True)
    rng = np.random.default_rng(SEM); tareas = []
    for met in bo.ESP:
        vistos = set()
        for _ in range(N * 50):
            if len(vistos) >= (1 if met == "control_uno" else N): break
            c = muestrea2(met, rng); cl = json.dumps(c, sort_keys=True, default=str)
            if cl not in vistos: vistos.add(cl); tareas.append((met, c, len(tareas)))
    if os.environ.get("CELLIA_SOLO"): tareas = tareas[:: max(1, len(tareas) // int(os.environ["CELLIA_SOLO"]))]
    L("tareas", len(tareas), pd.Series([t[0] for t in tareas]).value_counts().to_dict())
    from concurrent.futures import ProcessPoolExecutor
    filas = []
    with ProcessPoolExecutor(NT, initializer=init, initargs=(f,)) as ex:
        for r in ex.map(evalua2, tareas, chunksize=1):
            filas.append(r); L(r["metodo"], r.get("unidad"), f"mae={r.get('mae', float('nan')):.3f}", f"n_org={r.get('n_org')}", f"{r.get('seg', 0):.0f}s", r.get("error", ""), r["config"])
            if len(filas) % 5 == 0: pd.DataFrame(filas).to_csv(f"{OUT}/busqueda_organos2.csv", index=False)
    pd.DataFrame(filas).to_csv(f"{OUT}/busqueda_organos2.csv", index=False); L("FIN")
