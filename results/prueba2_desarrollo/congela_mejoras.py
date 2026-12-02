"""EXPLORATORIO · congela las mejoras con las MISMAS reglas que genera_protocolo.py (solo datos de selección de Stuttgart).
A y C: regla anidada (la que más veces gana dejando un pliegue/grupo fuera). B: máxima exhaustividad al 5 %. R: mínimo MAE en celdas pseudo-vacías.
Uso: python congela_mejoras.py CARPETA_SELECCION SALIDA_JSON"""
import sys, json, glob, os, hashlib, numpy as np, pandas as pd
S, OUT = sys.argv[1], sys.argv[2]; P = {}
def anid_idx(g, cols):
    M = g[cols].values; ganadoras = [np.argmin(np.delete(M, j, 1).mean(1)) for j in range(len(cols))]
    v, cnt = np.unique(ganadoras, return_counts=True); return g.iloc[v[np.argmax(cnt)]]
BLQ = sys.argv[3].split(",") if len(sys.argv) > 3 else ["A", "B", "C", "R"]
if os.path.exists(OUT): P = {k: v for k, v in json.load(open(OUT, encoding="utf8")).items() if k not in BLQ}   # conserva los bloques ya congelados
if "A" in BLQ:
  a = pd.concat([pd.read_csv(f) for f in (f"{S}/A/arb_busqueda.csv", f"{S}/A2/arb_busqueda.csv") if os.path.exists(f)]); pl = sorted(c for c in a.columns if c.startswith("pl_")); a[pl] = a[pl].fillna(1e3)
  base = json.load(open(os.path.join(os.path.dirname(__file__), "..", "prueba2_exploratorio", "arboles", "arboles_congelados.json"), encoding="utf8"))
  P["A"] = {"arbol_global_res": json.loads(anid_idx(a, pl).config), "arbol_global": base["arbol_global"]}
  print("A:", len(a), "configuraciones; MAE selección (media de pliegues) de la elegida:", round(float(anid_idx(a, pl).mae), 4), "mejor:", round(float(a.mae.min()), 4))
b = pd.concat([pd.read_csv(f) for f in (f"{S}/B/B_busqueda.csv", f"{S}/B2/B_busqueda.csv", f"{S}/B3/B_busqueda.csv") if os.path.exists(f)]).drop_duplicates(["familia", "config"]); P["B"] = {f: json.loads(g.loc[g.recall_5.idxmax(), "config"]) for f, g in b.groupby("familia")}   # 03_cusum también, re-seleccionado con la rejilla ampliada de k (para comparar en igualdad)
print("B:", b.groupby("familia").recall_5.agg(["size", "max"]).round(4).to_dict("index"))
G5 = [f"g{q}" for q in range(5)]; c = pd.read_csv(f"{S}/C/flC24_busqueda.csv"); c[G5] = c[G5].fillna(1e3).clip(upper=1e3)
P["C"] = {f"{cj}|{e}|{m}": json.loads(anid_idx(g, G5).config) for (cj, e, m), g in c.groupby(["conj", "estrategia", "modelo"])}
print("C:", c.groupby(["conj", "estrategia", "modelo"]).mae.agg(["size", "min"]).round(4).to_dict("index"))
r = pd.concat([pd.read_csv(f) for f in glob.glob(f"{S}/R/res*/R_busqueda.csv")]); r7 = r[r.estimador.str.startswith("E7")]
P["R"] = {f"res{res}|{e}": json.loads(g.loc[g.mae_pseudo.idxmin(), "config"]) for (res, e), g in r7.groupby(["res", "estimador"])}
print("R (selección, MAE pseudo):"); print(r.pivot_table(index="res", columns=["estimador", "config"], values="mae_pseudo").T.round(4).to_string())
txt = json.dumps(P, indent=1, sort_keys=True, ensure_ascii=False); open(OUT, "w", encoding="utf8").write(txt)
print(json.dumps(P, ensure_ascii=False)); print("sha256:", hashlib.sha256(txt.encode()).hexdigest())
