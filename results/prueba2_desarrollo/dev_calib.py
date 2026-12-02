"""Desarrollo del bloque A (calibración de PM2.5) SOLO en el periodo de selección (oct 2018 – mar 2019).
Entrena con oct–ene y evalúa feb–mar en los sensores de la(s) estación(es) dejadas fuera. Abril–septiembre no se toca."""
import sys, numpy as np, pandas as pd, warnings
from sklearn.cluster import KMeans
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import HuberRegressor, LinearRegression
warnings.filterwarnings("ignore")
P = sys.argv[1]; OUT = sys.argv[2]
rng = np.random.default_rng(3000)
h = pd.read_parquet(f"{P}/data/processed/minimo_v2/horario.parquet", columns=["dev", "red", "hora", "pm25", "pm10", "hum", "temp"])
h = h[(h.hora >= "2018-10-01") & (h.hora < "2019-04-01")]
ref = h[(h.red == "UBA") & h.pm25.notna()][["dev", "hora", "pm25"]].rename(columns={"dev": "ref", "pm25": "y"})
s = h[(h.red == "SC") & h.pm25.notna() & h.hum.notna()].drop(columns="red")
s = s[(s.pm25 > 0) & (s.pm25 < 999) & (s.pm10 > 0) & (s.hum.between(1, 100))]
_au = pd.read_parquet(f"{P}/data/processed/minimo_v2/auditoria_dispositivos.parquet"); s = s[s.dev.isin(set(_au.dev[~_au.excluido.astype(bool)]))]   # auditoría de la prueba 1
d = pd.read_parquet(f"{P}/data/processed/minimo_v2/dispositivos.parquet").set_index("dev")
pos = h[h.red == "SC"].groupby("dev")[["lat", "lon"]].first() if "lat" in h else None
pos = pd.read_parquet(f"{P}/data/processed/minimo_v2/horario.parquet", columns=["dev", "lat", "lon"]).drop_duplicates("dev").set_index("dev")
nodes = np.array(sorted(s.dev.unique())); xy = np.c_[(pos.loc[nodes, "lon"] - 9.18) * 73.3, (pos.loc[nodes, "lat"] - 48.78) * 111.3]
# órganos de desarrollo: k-medias sobre lugar y entorno (equivalente a las comunidades estáticas)
env = d.reindex(nodes)[["uso_urbano", "uso_arbolado", "elev"]].fillna(d[["uso_urbano", "uso_arbolado", "elev"]].median())
Z = np.c_[xy / 10, (env.values - env.values.mean(0)) / env.values.std(0)]
km = KMeans(5, n_init=10, random_state=3000).fit(Z); lb = km.labels_.copy()
for k in np.unique(lb):   # fusión de órganos con menos del 5 % de los nodos en el centroide más cercano
    if (lb == k).mean() < 0.05:
        c = km.cluster_centers_; otros = [j for j in np.unique(lb) if j != k and (lb == j).mean() >= 0.05]
        lb[lb == k] = min(otros, key=lambda j: np.linalg.norm(c[j] - c[k]))
org = pd.Series(pd.factorize(lb)[0], index=nodes)
print("órganos:", org.value_counts().sort_index().tolist())
s["org"] = s.dev.map(org)
# variables del mismo órgano y del vecindario, en la misma hora (no usan referencia)
s["lpm"] = np.log1p(s.pm25)
g = s.groupby(["org", "hora"])
for c in ("pm25", "pm10", "hum"): s[f"org_{c}"] = g[c].transform("median")
s["org_n"] = g.pm25.transform("size")
gr = s.groupby("hora")
for c in ("pm25", "pm10", "hum"): s[f"reg_{c}"] = gr[c].transform("median")
s["desv_org"] = s.lpm - np.log1p(s.org_pm25)
# vecindario: 8 nodos más cercanos (cualquier órgano)
D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1]); np.fill_diagonal(D, np.inf)
vec = {n: nodes[np.argsort(D[i])[:8]] for i, n in enumerate(nodes)}
piv = s.pivot_table(index="hora", columns="dev", values="lpm")
med = pd.DataFrame({n: piv[vec[n]].median(1) for n in nodes if n in piv})
s["vec_lpm"] = med.stack().reindex(pd.MultiIndex.from_frame(s[["hora", "dev"]])).values
s["vec_lpm"] = s.vec_lpm.fillna(np.log1p(s.org_pm25)); s["desv_vec"] = s.lpm - s.vec_lpm
# firma higroscópica sin referencia (solo oct–ene): pendiente de la desviación frente al vecindario con g(h)
s["hh"] = (s.hum / 100).clip(0, 0.98); s["gh"] = s.hh ** 2 / (1 - s.hh)
tr_t = s.hora < "2019-02-01"
def firma(x):
    x = x.dropna(subset=["desv_vec"])
    if len(x) < 200: return pd.Series({"f_pend": np.nan, "f_int": np.nan})
    A = np.c_[np.ones(len(x)), x.gh]; b = np.linalg.lstsq(A, x.desv_vec, rcond=None)[0]; return pd.Series({"f_pend": b[1], "f_int": b[0]})
F = s[tr_t].groupby("dev").apply(firma); s = s.join(F, on="dev")
for c in ("f_pend", "f_int"): s[c] = s[c].fillna(F[c].median())
s["hs"] = np.sin(2 * np.pi * s.hora.dt.hour / 24); s["hc"] = np.cos(2 * np.pi * s.hora.dt.hour / 24); s["ratio"] = s.pm25 / s.pm10
# pares etiquetados: cada sensor a su estación más cercana
pr = pd.read_parquet(f"{P}/data/processed/minimo_v2/pm_pares.parquet").sort_values("dist_km").drop_duplicates("sc")
lab = s.merge(pr[["sc", "ref", "dist_km"]], left_on="dev", right_on="sc").merge(ref, on=["ref", "hora"])
lab = lab[lab.y.notna()]
grupo = {"UBA-DEBW099": "centro", "UBA-DEBW118": "centro"}; lab["pliegue"] = lab.ref.map(lambda r: grupo.get(r, r))
print("sensores etiquetados con humedad:", lab.dev.nunique(), "pliegues:", lab.pliegue.nunique())

PROPIAS = ["pm25", "pm10", "ratio", "hh", "gh", "temp", "hs", "hc"]
ORGANO = ["org_pm25", "org_pm10", "org_hum", "desv_org", "vec_lpm", "desv_vec"]
FIRMA = ["f_pend", "f_int"]
def X_m2(x): return np.c_[x.pm25, x.pm25 * x.gh, x.pm10, x.temp, x.hh]
def ajusta_lin(tr, cols_fn):
    m = HuberRegressor(max_iter=500, epsilon=1.5).fit(cols_fn(tr), tr.y); return lambda x: m.predict(cols_fn(x))
def kohler(tr):
    best = None
    for k in np.linspace(0, 1.5, 31):
        z = tr.pm25 / (1 + k * tr.hh / (1 - tr.hh)); a = (z * tr.y).sum() / (z * z).sum(); e = np.abs(a * z - tr.y).mean()
        if best is None or e < best[0]: best = (e, k, a)
    _, k, a = best; return lambda x: a * x.pm25 / (1 + k * x.hh / (1 - x.hh))
def hgb(tr, cols):
    m = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, loss="absolute_error", random_state=3000).fit(tr[cols], tr.y)
    return lambda x: m.predict(x[cols])
def mas_idw(base_fn, tr):
    # base global + desplazamiento por sensor estimado en entrenamiento e interpolado (IDW) a los sensores sin referencia
    tr = tr.assign(r=tr.y - base_fn(tr)); off = tr.groupby("dev").r.median(); P_ = pos.loc[off.index]
    def f(x):
        p = pos.loc[x.dev]; dd = np.hypot((p.lon.values[:, None] - P_.lon.values[None]) * 73.3, (p.lat.values[:, None] - P_.lat.values[None]) * 111.3)
        w = 1 / (dd + 0.5) ** 2; return base_fn(x) + (w @ off.values) / w.sum(1)
    return f
def por_organo(tr, fn):
    ms = {o: fn(t) for o, t in tr.groupby("org") if len(t) > 500}; glob = fn(tr)
    def f(x):
        out = np.empty(len(x))
        for o in x.org.unique():
            k = (x.org == o).values; out[k] = (ms.get(o, glob))(x[k])
        return out
    return f
def tejido_pp(base_fn, tr, lam=200.0):
    # corrección local por agrupamiento parcial: desplazamiento de las células con referencia, prestado a las demás por distancia y entorno
    tr = tr.assign(r=tr.y - base_fn(tr)); S = tr.groupby("dev").r.agg(["sum", "size"]); propio = S["sum"] / S["size"]
    Pz = pd.DataFrame(Z, index=nodes)
    def f(x):
        z = Pz.loc[x.dev].values; zz = Pz.loc[propio.index].values
        dd = np.sqrt(((z[:, None] - zz[None]) ** 2).sum(-1)); w = np.exp(-dd ** 2 / 0.5); w = w * (S["size"].values / (S["size"].values + lam))
        return base_fn(x) + (w @ propio.values) / (w.sum(1) + 1e-9) * (w.sum(1) / (w.sum(1) + 0.2))
    return f

ESTR = {
 "S0 sin calibrar": lambda tr: (lambda x: x.pm25.values),
 "S1 factor global": lambda tr: (lambda x, a=(tr.y.sum() / tr.pm25.sum()): a * x.pm25.values),
 "S2 kappa-Köhler global": kohler,
 "S3 lineal M2 global (~FedAvg)": lambda tr: ajusta_lin(tr, X_m2),
 "S4 árboles, variables propias (central)": lambda tr: hgb(tr, PROPIAS),
 "S5 M2 + IDW del desplazamiento": lambda tr: mas_idw(ajusta_lin(tr, X_m2), tr),
 "S6 M2 por órgano (comunidades)": lambda tr: por_organo(tr, lambda t: ajusta_lin(t, X_m2)),
 "S7 M2 por órgano + tejido (CelLIA v2)": lambda tr: tejido_pp(por_organo(tr, lambda t: ajusta_lin(t, X_m2)), tr),
 "A1 lineal + variables del órgano": lambda tr: ajusta_lin(tr, lambda x: np.c_[X_m2(x), x.org_pm25, x.org_pm25 * x.gh, x.desv_vec, x.desv_vec * x.gh]),
 "A2 árboles + variables del órgano": lambda tr: hgb(tr, PROPIAS + ORGANO),
 "A3 árboles + órgano + firma": lambda tr: hgb(tr, PROPIAS + ORGANO + FIRMA),
 "A4 A1 + tejido": lambda tr: tejido_pp(ajusta_lin(tr, lambda x: np.c_[X_m2(x), x.org_pm25, x.org_pm25 * x.gh, x.desv_vec, x.desv_vec * x.gh]), tr),
}
REG = ["reg_pm25", "reg_pm10", "reg_hum"]
ESTR.update({
 "C1 solo mediana del órgano (sin el propio sensor)": lambda tr: hgb(tr, ["org_pm25", "org_pm10", "org_hum", "hs", "hc"]),
 "C2 solo mediana de 8 vecinos": lambda tr: hgb(tr, ["vec_lpm", "org_hum", "hs", "hc"]),
 "C3 solo mediana regional": lambda tr: hgb(tr, REG + ["hs", "hc"]),
 "C4 árboles + mediana regional (sin órgano)": lambda tr: hgb(tr, PROPIAS + REG),
 "C5 árboles + regional + órgano": lambda tr: hgb(tr, PROPIAS + REG + ORGANO),
 "A5 árboles + órgano, un modelo por órgano": lambda tr: por_organo(tr, lambda t: hgb(t, PROPIAS + ORGANO)),
})
filas = []
for pl in sorted(lab.pliegue.unique()):
    tr = lab[(lab.pliegue != pl) & (lab.hora < "2019-02-01")]; te = lab[(lab.pliegue == pl) & (lab.hora >= "2019-02-01")]
    if te.empty: continue
    for nom, fn in ESTR.items():
        pred = fn(tr)(te); e = te.assign(err=np.abs(pred - te.y), ses=pred - te.y, hum80=te.hum > 80)
        for dev_, x in e.groupby("dev"):
            filas.append(dict(estrategia=nom, pliegue=pl, dev=dev_, mae=x.err.mean(), sesgo=x.ses.mean(), mae_hum80=x[x.hum80].err.mean(), n=len(x)))
R = pd.DataFrame(filas); R.to_csv(f"{OUT}/dev_calibracion_por_sensor.csv", index=False)
T = R.groupby(["estrategia", "pliegue"]).mae.mean().unstack()
res = pd.DataFrame({"mae_medio_pliegues": T.mean(1), "mae_sensores": R.groupby("estrategia").mae.mean(), "sesgo": R.groupby("estrategia").sesgo.mean(), "mae_hum80": R.groupby("estrategia").mae_hum80.mean()})
base = res.loc["S3 lineal M2 global (~FedAvg)", "mae_medio_pliegues"]; res["mejora_vs_S3_%"] = 100 * (1 - res.mae_medio_pliegues / base)
# IC por bootstrap sobre pliegues de la mejora frente a S3
for e in res.index:
    dlt = (T.loc["S3 lineal M2 global (~FedAvg)"] - T.loc[e]) / T.loc["S3 lineal M2 global (~FedAvg)"]
    b = [rng.choice(dlt.values, len(dlt)).mean() for _ in range(2000)]; res.loc[e, "ic"] = f"[{100*np.percentile(b,2.5):+.1f}, {100*np.percentile(b,97.5):+.1f}]"
res = res.sort_values("mae_medio_pliegues"); res.to_csv(f"{OUT}/dev_calibracion_resumen.csv")
pd.set_option("display.width", 200); print(res.round(3).to_string()); print(T.round(2).to_string())
