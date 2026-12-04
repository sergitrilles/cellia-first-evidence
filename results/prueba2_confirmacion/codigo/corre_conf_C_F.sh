#!/bin/bash
# CONFIRMACIÓN · unidad F · repetición del bloque C tras la corrección técnica de fl_C*_conf.py (3 dic 2026): mismo bloque que corre_conf_evalF.sh, copiado sin cambios
cd ~/CelLIA_Meteo; export PYTHONIOENCODING=utf8 PYTHONPATH=data_p2; PY=.venv/bin/python; O=resultados_conf/eval; mkdir -p $O
CG=data_p2/protocolo_p2_congelado.json; R=/home/coder/CelLIA_Meteo
# ---------- C (GPU 0, secuencial, en segundo plano) ----------
( c24() { # $1 nombre $2 región $3 ini $4 corte $5 fin $6 conjunto
    d=$O/C/c24_$1; mkdir -p $d
    CELLIA_CJ=$6 CELLIA_ICON_DIR=icon_confF CELLIA_C_CONGELADO=$CG CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=3 CELLIA_C_REGION=$2 CELLIA_C_INI=$3 CELLIA_C_CORTE=$4 CELLIA_C_FIN="$5" \
      $PY -W ignore data_p2/fl_C24_conf.py $R $d 1 > $d/salida.txt 2>&1
    d=$O/C/c24mej_$1; mkdir -p $d
    CELLIA_CJ=$6 CELLIA_ICON_DIR=icon_confF CELLIA_C_CONGELADO=$CG CELLIA_C_CONG_EXTRA=data_p2/mej_cong_C.json CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=2 CELLIA_C_REGION=$2 CELLIA_C_INI=$3 CELLIA_C_CORTE=$4 CELLIA_C_FIN="$5" \
      $PY -W ignore data_p2/fl_C24_mej_conf.py $R $d 1 > $d/salida.txt 2>&1; }
  c1() { d=$O/C/c1_$1; mkdir -p $d
    CELLIA_CJ=$5 CELLIA_C_CONGELADO=$CG CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=3 CELLIA_C_REGION=$2 CELLIA_C_INI=2019-01-01 CELLIA_C_CORTE=$3 CELLIA_C_FIN="$4" \
      $PY -W ignore data_p2/fl_C_conf.py $R $d 1 > $d/salida.txt 2>&1; }
  c24 frankfurt frankfurt 2024-01-19 2025-01-01 "2025-12-31 23:00" ev_frankfurt
  c1 frankfurt_congelado frankfurt 2022-01-01 "2025-12-31 23:00" ev_frankfurt
  for y in 2022 2023 2024 2025; do c1 frankfurt_anual$y frankfurt $y-01-01 "$y-12-31 23:00" ev_frankfurt; done
  echo FIN > $O/C/TODO_FIN ) &
wait
