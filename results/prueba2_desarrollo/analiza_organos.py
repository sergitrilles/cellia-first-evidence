"""Análisis de busqueda_organos.csv: mejor por método, distribución y estimación anidada (selección con 6 pliegues, medida en el 7.º)."""
import sys, json, numpy as np, pandas as pd
b = pd.read_csv(sys.argv[1]); b = b[b.mae.notna()].copy()
pl = sorted({c.split("_pl_")[1] for c in b.columns if "_pl_" in c})
for p in pl: b[f"pl_{p}"] = (b[f"et_pl_{p}"] + b[f"hgb_pl_{p}"]) / 2
M = b[[f"pl_{p}" for p in pl]].values
filas = []
for met, g in b.groupby("metodo"):
    Mg = g[[f"pl_{p}" for p in pl]].values
    # anidado: para cada pliegue fuera, elige la mejor config con los otros 6 y mide en él
    an = [Mg[np.argmin(np.delete(Mg, j, 1).mean(1)), j] for j in range(len(pl))]
    best = g.loc[g.mae.idxmin()]
    filas.append(dict(metodo=met, n=len(g), mejor=g.mae.min(), mediana=g.mae.median(), p25=g.mae.quantile(.25), anidado=np.mean(an),
                      **{f"an_{p}": v for p, v in zip(pl, an)}, mejor_et=best.mae_et, mejor_hgb=best.mae_hgb, n_org=best.n_org, frac_max=best.frac_max, config=best.config))
R = pd.DataFrame(filas).sort_values("anidado")
ref = R.set_index("metodo")
# diferencia anidada frente a los controles, por pliegue (emparejada); bootstrap de pliegues
rng = np.random.default_rng(3000)
for ctrl in ("control_aleatorio", "control_uno"):
    d = R[[f"an_{p}" for p in pl]].values - ref.loc[ctrl, [f"an_{p}" for p in pl]].values.astype(float)
    bs = np.array([d[:, rng.integers(len(pl), size=len(pl))].mean(1) for _ in range(5000)])
    R[f"dif_vs_{ctrl}"] = d.mean(1); R[f"ic95_{ctrl}"] = [f"[{a:+.3f}, {c:+.3f}]" for a, c in zip(np.percentile(bs, 2.5, 0), np.percentile(bs, 97.5, 0))]
pd.set_option("display.width", 250)
print(R[["metodo", "n", "mejor", "p25", "mediana", "anidado", "dif_vs_control_aleatorio", "ic95_control_aleatorio", "dif_vs_control_uno", "ic95_control_uno", "n_org", "frac_max"]].round(3).to_string(index=False))
print("\nmejor configuración por método:")
for _, r in R.iterrows(): print(f"  {r.metodo:20s} {r.mejor:.3f}  {r.config}")
# efecto de cada factor (todas las configs de métodos no control)
nc = b[~b.metodo.str.startswith("control")].copy(); cf = nc.config.apply(json.loads)
for k in ("feat", "k", "fusion", "w_lugar"):
    nc[k] = cf.apply(lambda c: c.get(k)); print(f"\nMAE mediano por {k}:"); print(nc.groupby(k).mae.agg(["count", "median", "min"]).round(3).to_string())
print("\nMAE por nº de órganos efectivo:"); nc["n_org_b"] = pd.cut(nc.n_org, [0, 1, 2, 4, 8, 16, 40]); print(nc.groupby("n_org_b").mae.agg(["count", "median", "min"]).round(3).to_string())
R.to_csv(sys.argv[1].replace(".csv", "_resumen.csv"), index=False)
