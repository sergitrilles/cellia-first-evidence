"""Bloque C a +24 h CON pronósticos ICON (plan §22.2): compuerta y modelos. Entrena 2024-01-19–2024-08-31, valida 2024-09–12.
Basado en bloque_C_compuerta.py; añade el conjunto C4 = C2 + pronóstico ICON (a un día vista) de la celda H3-7 del sensor para la hora objetivo.
Antigua cabecera: Bloque C · compuerta de margen (plan §2bis): ¿supera algún método a la persistencia por más del 10 % a +1 h o +24 h?
Temperatura horaria de los sensores SC (nodos válidos), entrenamiento 2019–2020, validación 2021, Stuttgart.
Conjuntos de entrada C0–C3 (plan §2bis). Modelos: persistencia, climatología horaria (media de la misma hora en los 14 días previos),
media de vecinos (persistencia de la mediana de los 8 más cercanos + anomalía propia), ARX (ridge sobre retardos), HGB centralizado (cota).
Uso: python bloque_C_compuerta.py RAIZ SALIDA"""
import sys, os, json, time, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
RAIZ, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); SEM = 3000; PRO = f"{RAIZ}/data_p2/processed"
T0 = time.time(); LOG = open(f"{OUT}/C_progreso.log", "a", encoding="utf8")
def L(*a): print(f"{time.time()-T0:7.0f}s", *a, file=LOG, flush=True)
horas = pd.date_range("2024-01-19", "2024-12-31 23:00", freq="h"); nH = len(horas)
H = pd.concat([pd.read_parquet(f"{PRO}/stuttgart/horario_pm/{a}.parquet", columns=["dev", "hora", "temp", "hum", "excluido", "lat_pm", "lon_pm"]).query("~excluido and temp == temp") for a in (2024,)])
H["hora"] = H.hora.astype("datetime64[ns]"); cob = H.groupby("dev").agg(n=("temp", "size"), lat=("lat_pm", "median"), lon=("lon_pm", "median"))
todos = cob.index.values; K0 = len(todos); ixa = pd.Series(np.arange(K0), index=todos)
TA = np.full((K0, nH), np.nan, np.float32); RA = TA.copy(); ih = ((H.hora - horas[0]) / pd.Timedelta(hours=1)).astype(int).values; ik = ixa.loc[H.dev].values; TA[ik, ih] = H.temp.values; RA[ik, ih] = H.hum.values; del H
xyA = np.c_[(cob.lon.values - 9.18) * 73.3, (cob.lat.values - 48.78) * 111.3]
sel = np.random.default_rng(SEM).choice(np.flatnonzero(cob.n.values >= 0.8 * nH), 250, replace=False)   # 250 sensores con ≥80 % de cobertura
dw = pd.read_parquet(f"{PRO}/stuttgart/dwd_horario.parquet"); dw = dw[(dw.hora >= horas[0]) & (dw.hora <= horas[-1])]
dpos = dw.groupby("estacion")[["lat", "lon"]].first(); DV = {v: dw.pivot_table(index="hora", columns="estacion", values=v).reindex(index=horas, columns=dpos.index) for v in ("temp", "hum", "rocio", "presion")}
disp = pd.read_parquet(f"{PRO}/sel_stuttgart/dispositivos.parquet").set_index("dev")
LAGS = [0, 1, 2, 3, 6, 12, 23]; HZ = (24,)
import h3
VI = ["temperature_2m", "relative_humidity_2m", "dew_point_2m", "wind_speed_10m", "cloud_cover", "shortwave_radiation"]
def icon_celda(la, lo):
    f = f"{RAIZ}/data_p2/raw/icon/stuttgart_celda_{h3.latlng_to_cell(la, lo, 7)}.parquet"
    if not os.path.exists(f): return None
    d = pd.read_parquet(f).set_index("time").reindex(horas); return d[[v + "_previous_day1" for v in VI]].values.astype(np.float32)
filas_X = {c: [] for c in ("C0", "C1", "C2", "C3", "C4")}; ICONT = []; Y = {h: [] for h in HZ}; META = []
DA = np.hypot(xyA[:, None, 0] - xyA[None, :, 0], xyA[:, None, 1] - xyA[None, :, 1]); np.fill_diagonal(DA, np.inf)
rng = np.random.default_rng(SEM)
for k in sel:
    t = TA[k]; r = RA[k]; vec = np.argsort(DA[k])[:8]; tv = np.nanmedian(TA[vec], 0)
    dd = np.hypot((cob.lat.values[k] - dpos.lat.values) * 111.3, (cob.lon.values[k] - dpos.lon.values) * 73.3); e3 = dpos.index.values[np.argsort(dd)[:3]]
    idx = np.arange(24 * 15, nH - 24); idx = np.sort(rng.choice(idx, 3000, replace=False))   # desde el día 15: la climatología de 14 días no envuelve el índice   # 4 000 instantes por sensor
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
    IC = icon_celda(cob.lat.values[k], cob.lon.values[k])
    if IC is None: IC = np.full((nH, len(VI)), np.nan, np.float32)
    ic = np.c_[IC[idx + 24], IC[idx + 24, 0] - IC[np.maximum(idx, 0), 0]]   # pronóstico para la hora objetivo y su diferencia con el pronóstico de ahora
    c4 = np.c_[c2, ic]; ICONT.append(IC[idx + 24, 0])
    for c, m in zip(("C0", "C1", "C2", "C3", "C4"), (c0, c1, c2, c3, c4)): filas_X[c].append(m.astype(np.float32))
    for h in HZ: Y[h].append(t[idx + h])
    META.append(pd.DataFrame({"k": k, "i": idx, "pers1": t[idx], "pers24": t[idx + 1 - 1] if False else t[idx - 23], "clim24": np.nanmean(np.stack([t[idx + 24 - 24 * d] for d in range(1, 15)], 1), 1),
                              "clim1": np.nanmean(np.stack([t[idx + 1 - 24 * d] for d in range(1, 15)], 1), 1), "vec_anom1": tv[idx] + (t[idx] - tv[idx]), "vec1": tv[idx], "val": horas[idx] >= pd.Timestamp("2024-09-01")}))
X = {c: np.concatenate(v) for c, v in filas_X.items()}; Y = {h: np.concatenate(v) for h, v in Y.items()}; M = pd.concat(META, ignore_index=True)
val = M.val.values; L("filas", len(M), "validación", int(val.sum()))
res = []
def mae(p, y, m): m = m & np.isfinite(p) & np.isfinite(y); return float(np.abs(p[m] - y[m]).mean()), int(m.sum())
for h in HZ:
    y = Y[h]; base_m = val & np.isfinite(y) & np.isfinite(M[f"pers{1 if h == 1 else 24}"].values)   # mismas filas para todos
    pers = M.pers1.values if h == 1 else M.pers24.values   # +1 h: último valor; +24 h: misma hora de hoy (t−23 → t+1? se usa t+h−24)
    if h == 24: pers = M.pers1.values * 0 + TA[M.k.values, M.i.values]   # persistencia diaria: T(t+24) ≈ T(t)
    res.append(dict(h=h, modelo="persistencia", conj="-", mae=mae(pers, y, base_m)[0]))
    res.append(dict(h=h, modelo="climatologia_14d", conj="-", mae=mae(M[f"clim{1 if h == 1 else 24}"].values, y, base_m)[0]))
    res.append(dict(h=h, modelo="vecinos", conj="-", mae=mae(M.vec_anom1.values if h == 1 else TA[M.k.values, M.i.values], y, base_m)[0]))
    from sklearn.linear_model import Ridge
    from sklearn.ensemble import HistGradientBoostingRegressor
    icon_t = np.concatenate(ICONT); res.append(dict(h=h, modelo="ICON_bruto", conj="-", mae=mae(icon_t, y, base_m)[0]))
    for c in ("C0", "C2", "C4"):
        Xc = X[c]; okx = np.isfinite(y); tr = ~val & okx; Xf = np.where(np.isfinite(Xc), Xc, np.nanmedian(Xc[tr], 0))
        sub = np.random.default_rng(SEM).choice(np.flatnonzero(tr), min(400000, tr.sum()), replace=False)
        # objetivo como incremento sobre la temperatura actual (como en la prueba 1)
        y0 = TA[M.k.values, M.i.values]; d = y - y0; okd = np.isfinite(d)
        sub = sub[okd[sub]]
        for alpha in (0.1, 10.0):
            mdl = Ridge(alpha=alpha).fit(Xf[sub], d[sub]); res.append(dict(h=h, modelo=f"ARX_ridge{alpha}", conj=c, mae=mae(y0 + mdl.predict(Xf), y, base_m)[0]))
        for lr, it in ((0.1, 300), (0.05, 800)):
            mdl = HistGradientBoostingRegressor(learning_rate=lr, max_iter=it, max_leaf_nodes=63, random_state=SEM).fit(Xc[sub], d[sub]); res.append(dict(h=h, modelo=f"HGB_lr{lr}_it{it}", conj=c, mae=mae(y0 + mdl.predict(Xc), y, base_m)[0]))
        L(h, c, "hecho")
R = pd.DataFrame(res); R.to_csv(f"{OUT}/C_compuerta.csv", index=False)
for h, g in R.groupby("h"):
    p = g[g.modelo == "persistencia"].mae.iloc[0]; g = g.assign(mejora_pct=100 * (1 - g.mae / p)); L(f"h=+{h}", "\n" + g.sort_values("mae").round(3).to_string(index=False))
L("FIN")
