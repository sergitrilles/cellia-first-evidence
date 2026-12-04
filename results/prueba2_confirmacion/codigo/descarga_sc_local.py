"""CONFIRMACIÓN · descarga en el portátil del IP de los meses de Sensor.Community que faltan en elcano (decisión del IP, 2 dic 2026,
tras el bloqueo del archivo a la IP de elcano). Ejecuta solo la función sc() de gen/descarga_conf.py, sin cambiar nada,
saltando los grupos (región, tipo, mes) ya completos en elcano (hechos_sc.csv).
Uso: python descarga_sc_local.py RAIZ_LOCAL RUTA_descarga_conf.py"""
import sys, pathlib, pandas as pd
raiz, src = sys.argv[1], pathlib.Path(sys.argv[2]).read_text(encoding="utf8")
viejo = "for paso in (dwd, uba, sc):"
assert src.count(viejo) == 1
hechos = pd.read_csv(pathlib.Path(raiz) / "hechos_sc.csv", header=None, names=["region", "tipo", "mes"])
l = pd.read_csv(pathlib.Path(raiz) / "data_p2" / "lista_descarga_conf.csv.gz")
k = l.merge(hechos.drop_duplicates(), on=["region", "tipo", "mes"], how="left", indicator=True)
l2 = l[(k["_merge"] == "left_only").values]
l2.to_csv(pathlib.Path(raiz) / "data_p2" / "lista_descarga_conf.csv.gz", index=False)
print("grupos en la lista:", l.groupby(["mes", "region", "tipo"]).ngroups, "· pendientes:", l2.groupby(["mes", "region", "tipo"]).ngroups, flush=True)
sys.argv = ["descarga_conf.py", raiz]
exec(compile(src.replace(viejo, "for paso in (sc,):"), "descarga_conf.py", "exec"))
