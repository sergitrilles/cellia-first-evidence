"""EXPLORATORIO (posterior al registro). Bloque B por evento, régimen congelado, umbral del 5 % de falsos.
Unidad = evento inyectado (sensor k, inicio d0; fallos sin huecos) o cambio real; 'detectado' = el evento recibe al menos una marca.
IC 95 % por bootstrap pareado por conglomerados de sensor (los eventos de un mismo sensor salen juntos; semilla 3000, 5000 réplicas).
CelLIA por órgano (17) frente a z MAD (02), CUSUM (03), votación (15) y HGB supervisado (18)."""
import glob, numpy as np, pandas as pd
filas = []
for reg in ("stuttgart", "berlin"):
    d = pd.concat([pd.read_csv(f) for f in glob.glob(f"prueba2_exploratorio/B/{reg}_congelado/porevento_*.csv")])
    d = d[d.tipo != "huecos"]; P = d.pivot_table(index=["clase", "tipo", "k", "d0"], columns="familia", values="detectado").reset_index()
    for clase in ("fallo", "real"):
        for tipo in [None] + (sorted(d[d.clase == "fallo"].tipo.unique()) if clase == "fallo" else []):
            S = P[(P.clase == clase) & ((P.tipo == tipo) if tipo else True)]
            for r in ("02_z_mad_propio", "03_cusum", "15_votacion_2de3", "18_hgb_sup"):
                x = S.assign(x=S["17_cellia_organo"] - S[r]).dropna(subset=["x"]); g = x.groupby("k").x.agg(["sum", "count"]); s, c = g["sum"].values, g["count"].values
                rng = np.random.default_rng(3000); bs = []
                for _ in range(5000): i = rng.integers(len(s), size=len(s)); bs.append(s[i].sum() / c[i].sum())
                filas.append(dict(region=reg, clase=clase, tipo=tipo or "todos", frente_a=r, eventos=len(x), sensores=len(s), tasa_cellia=x["17_cellia_organo"].mean(), tasa_otro=x[r].mean(),
                                  dif=x.x.mean(), ic_lo=np.percentile(bs, 2.5), ic_hi=np.percentile(bs, 97.5)))
R = pd.DataFrame(filas); pd.set_option("display.width", 220); print(R.round(3).to_string(index=False)); R.to_csv("prueba2_exploratorio/B/analisis_B_porevento.csv", index=False)
