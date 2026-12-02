"""Conjuntos para la prueba hacia atrás (§15): 2017–2021. En Stuttgart, el PM2,5 de referencia de 2017–2018 solo existe a escala diaria (EEA):
se añade como serie «pseudo-horaria» (el valor del día civil CET repetido en sus 24 horas UTC) con la marca diario=True, para que los sensores
emparejados tengan filas etiquetadas; la evaluación de Stuttgart se hace después a escala DIARIA. Berlín usa el PM2,5 horario real de UBA."""
import sys, subprocess, numpy as np, pandas as pd
from pathlib import Path
R = Path(sys.argv[1]); PRO = R / "data_p2" / "processed"
for reg, ras in (("stuttgart", "rasters_region.npz"), ("berlin", "rasters_berlin.npz")):
    subprocess.run([sys.executable, str(R / "data_p2/construye_conjunto.py"), str(R), reg, "2017", "2021", f"atras_{reg}", str(R / "data_p2" / ras)], check=True)
h = pd.read_parquet(PRO / "atras_stuttgart/horario.parquet"); h["diario"] = False
d = pd.read_parquet(PRO / "stuttgart/eea_pm25_diario.parquet"); d = d[(d.dia >= "2017-01-01") & (d.dia < "2019-01-01")]
u = pd.read_parquet(PRO / "stuttgart/uba_horario.parquet").drop_duplicates("codigo").set_index("codigo")
filas = []
for x in d.itertuples():
    for hh in range(24):
        filas.append(("UBA-" + x.codigo, "UBA", pd.Timestamp(x.dia) - pd.Timedelta(hours=1) + pd.Timedelta(hours=hh), x.pm25_diario, np.nan, u.loc[x.codigo, "lat"], u.loc[x.codigo, "lon"]))
ps = pd.DataFrame(filas, columns=["dev", "red", "hora", "pm25", "pm10", "lat", "lon"]); ps["diario"] = True
for c in ("pm25", "pm10"): ps[c] = ps[c].astype("float32")
h = pd.concat([h, ps], ignore_index=True); h.to_parquet(PRO / "atras_stuttgart/horario.parquet", index=False)
print("pseudo-horarias añadidas:", len(ps), "estaciones:", ps.dev.unique().tolist())
P = pd.read_parquet(PRO / "atras_stuttgart/pm_pares.parquet"); print("pares Stuttgart:", len(P), P.ref.value_counts().to_dict())
