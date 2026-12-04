#!/bin/bash
# CONFIRMACIÓN · control previo nº 2 (reproducción): los scripts parcheados y los datos reprocesados reproducen trabajos de Berlín ya evaluados
cd ~/CelLIA_Meteo; export PYTHONIOENCODING=utf8 PYTHONPATH=data_p2; PY=.venv/bin/python; O=resultados_conf/control; mkdir -p $O
CG=data_p2/protocolo_p2_congelado.json
# A congelado (registrado): eval_A sobre ev_berlin
d=$O/A_ev_berlin_congelado; mkdir -p $d
( CELLIA_INI=2019-01-01 CELLIA_SUBMAX=300000 OMP_NUM_THREADS=4 CELLIA_CONJUNTO=ev_berlin CELLIA_CORTE=2022-01-01 CELLIA_FIN=2026-01-01 $PY -W ignore data_p2/eval_A.py /home/coder/CelLIA_Meteo $d > $d/salida.txt 2>&1 ) &
# B congelado: versión de las mejoras, todas las familias, por evento (debe reproducir el B registrado y el B de E4)
d=$O/B_berlin_congelado; mkdir -p $d
( CELLIA_B_CONG_EXTRA=data_p2/mej_cong_B.json CELLIA_B_POREVENTO=1 CELLIA_B_REGION=berlin CELLIA_B_INI=2019-01-01 CELLIA_B_CORTE=2022-01-01 CELLIA_B_FIN=2026-01-01 CELLIA_B_SEMILLA=4000 \
  CELLIA_B_CONGELADO=$CG OMP_NUM_THREADS=3 $PY -W ignore data_p2/bloque_B_mej_conf.py /home/coder/CelLIA_Meteo $d 1 > $d/salida.txt 2>&1 ) &
# R resolución 8 congelado: versión de las mejoras (E1–E7)
d=$O/R_berlin_res8_congelado; mkdir -p $d
( CELLIA_R_REGION=berlin CELLIA_R_INI=2019-01-01 CELLIA_R_CORTE=2022-01-01 CELLIA_R_FIN=2026-01-01 CELLIA_R_CONGELADO=$CG OMP_NUM_THREADS=2 \
  $PY -W ignore data_p2/bloque_R_mej_conf.py /home/coder/CelLIA_Meteo data_p2/rasters_berlin.npz $d 1 8 > $d/salida.txt 2>&1 ) &
wait
$PY - > $O/control_reproduccion.txt 2>&1 <<'EOF'
import pandas as pd, numpy as np
R = "resultados_p2"; C = "resultados_conf/control"; ok = True
a = pd.read_csv(f"{R}/eval_A/ev_berlin_congelado/eval_A.csv"); b = pd.read_csv(f"{C}/A_ev_berlin_congelado/eval_A.csv")
k = ["organo", "conj", "modelo", "pliegue"]; m = a.merge(b, on=k, suffixes=("_v", "_n")); d = float((m.mae_v - m.mae_n).abs().max())
print("A congelado Berlín: filas", len(a), len(b), "emparejadas", len(m), "máx |Δ MAE|", d); ok &= len(m) == len(a) == len(b) and d < 1e-9
v = pd.read_csv(f"{R}/eval_B/berlin_congelado/B_busqueda.csv"); n = pd.read_csv(f"{C}/B_berlin_congelado/B_busqueda.csv")
m = v.merge(n, on="familia", suffixes=("_v", "_n")); d = float((m.recall_5_v - m.recall_5_n).abs().max())
print("B congelado Berlín (familias registradas):", len(v), "en", len(m), "máx |Δ recall_5|", d); ok &= len(m) == len(v) and d < 1e-12
e = pd.read_csv(f"{R}/mej_eval/B/berlin_congelado/B_busqueda.csv"); m = e.merge(n, on="familia", suffixes=("_v", "_n")); d = float((m.recall_5_v - m.recall_5_n).abs().max())
print("B congelado Berlín (familias de E4):", len(e), "en", len(m), "máx |Δ recall_5|", d); ok &= len(m) == len(e) and d < 1e-12
print("B eventos idénticos a la evaluación registrada:", pd.read_csv(f"{R}/eval_B/berlin_congelado/eventos.csv").equals(pd.read_csv(f"{C}/B_berlin_congelado/eventos.csv")))
v = pd.read_csv(f"{R}/mej_eval/R/berlin_res8_congelado/R_busqueda.csv"); n = pd.read_csv(f"{C}/R_berlin_res8_congelado/R_busqueda.csv")
m = v.merge(n, on=["estimador", "config"], suffixes=("_v", "_n")); d = float((m.mae_pseudo_v - m.mae_pseudo_n).abs().max())
print("R res. 8 congelado Berlín:", len(v), "en", len(m), "máx |Δ MAE pseudo|", d); ok &= len(m) == len(v) and d < 1e-9
print("CONTROL REPRODUCCIÓN:", "SUPERADO" if ok else "FALLIDO")
EOF
echo FIN > $O/TODO_FIN
