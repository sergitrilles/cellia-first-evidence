"""Ejecuta el bucle de descarga de descarga_icon_confF.py (sin cambios) con los puntos de puntos.csv generados en elcano."""
import sys, re
src = open(sys.argv[1], encoding="utf8").read()
cab, bucle = src.split("pts = []", 1)[0], "fallos = 0" + src.split("fallos = 0", 1)[1]
cab = re.sub(r'R = sys.argv\[1\]; D = f"\{R\}/data_p2/raw/icon_confF"', 'R = sys.argv[2]; D = R', cab).replace('f"{R}/descarga_icon_confF.log"', 'f"{R}/descarga_icon_confF_local.log"')
pre = 'pts = [tuple(x) for x in pd.read_csv(f"{D}/puntos.csv").itertuples(index=False)]\n'
exec(compile(cab + pre + bucle, "descarga_icon_confF(local)", "exec"))
