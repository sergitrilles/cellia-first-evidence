"""Borrador del protocolo congelado de la prueba 2: ganadoras de la selección (anidadas) por bloque, estrategia y modelo, y efecto mínimo detectable."""
import pandas as pd, numpy as np, json, glob, hashlib, sys
R = sys.argv[1]; S = f"{R}/results/prueba2_seleccion"; P = {}
def anid_idx(g, cols):   # configuración elegida con la regla anidada: la que más veces gana dejando un pliegue fuera (desempate: media)
    M = g[cols].values; ganadoras = [np.argmin(np.delete(M, j, 1).mean(1)) for j in range(len(cols))]
    v, cnt = np.unique(ganadoras, return_counts=True); return g.iloc[v[np.argmax(cnt)]]
def mde(a, b):   # 80 % de potencia, α = 0,05 bilateral, sobre las diferencias por pliegue
    d = np.asarray(a) - np.asarray(b); return float(2.8 * d.std(ddof=1) / np.sqrt(len(d)))
# ---- A centralizado (familias) ----
b = pd.concat([pd.read_csv(f) for f in glob.glob(f"{S}/A/busqueda_*.csv") if "organos" not in f]); pl = sorted(c for c in b.columns if c.startswith("pl_"))
P["A_centralizado"] = {f: json.loads(anid_idx(g, pl).config) for f, g in b.groupby("familia")}
# ---- A federado ----
fl = pd.concat([pd.read_csv(f"{S}/A/{f}") for f in ("fl_busqueda.csv", "fl_busqueda_ronda2.csv", "fl_busqueda_ronda3.csv")], ignore_index=True); fl[pl] = fl[pl].fillna(1e3).clip(upper=1e3)
P["A_federado"] = {f"{e}|{m}": json.loads(anid_idx(g, pl).config) for (e, m), g in fl.groupby(["estrategia", "modelo"])}
W = {(e, m): g[pl].values[np.argmin(g[pl].values.mean(1))] for (e, m), g in fl.groupby(["estrategia", "modelo"])}
P["MDE_A_federado_C"] = {f"cellia_vs_{r}|{m}": round(mde(W[("cellia", m)], W[(r, m)]), 4) for m in ("lineal", "mlp") for r in ("fedavg", "fedprox", "jerarquico")}
# ---- R ----
r = pd.concat([pd.read_csv(f) for f in glob.glob(f"{S}/R/R*_res*.csv")], ignore_index=True)
P["R"] = {f"res{res}|{e}": json.loads(g.loc[g.mae_pseudo.idxmin(), "config"]) for (res, e), g in r.groupby(["res", "estimador"])}
# ---- B ----
bb = pd.read_csv(f"{S}/B/B_busqueda.csv"); P["B_deteccion"] = {f: json.loads(g.loc[g.recall_5.idxmax(), "config"]) for f, g in bb.groupby("familia")}
P["B_respuesta_por_defecto"] = "e_mediana_geometrica"
# ---- C ----
G5 = [f"g{q}" for q in range(5)]
for h, fs in {"C_1h": ("flC_busqueda.csv", "flC_personal.csv"), "C_24h_icon": ("flC24_busqueda.csv", "flC24_personal.csv")}.items():
    c = pd.concat([pd.read_csv(f"{S}/C/{f}") for f in fs], ignore_index=True); c[G5] = c[G5].fillna(1e3).clip(upper=1e3)
    P[h] = {f"{cj}|{e}|{m}": json.loads(anid_idx(g, G5).config) for (cj, e, m), g in c.groupby(["conj", "estrategia", "modelo"])}
txt = json.dumps(P, indent=1, sort_keys=True, ensure_ascii=False); open(f"{R}/config/protocolo_p2_borrador.json", "w", encoding="utf8").write(txt)
print("configuraciones:", {k: len(v) if isinstance(v, dict) else 1 for k, v in P.items()}); print("MDE A federado:", P["MDE_A_federado_C"]); print("sha256:", hashlib.sha256(txt.encode()).hexdigest())
