#!/bin/bash
# CONFIRMACIÓN · evaluación de un solo disparo (docs/registro_confirmacion.md). Configuraciones congeladas sin tocar.
#   F: Fráncfort, congelado (2019–2021 → 2022–2025) y anual 2022–2025; C con ICON 2024 → 2025.
#   T: 2026 en Stuttgart, Berlín y Fráncfort: anual2026 (2019–2025 → 2026) en todo; congelado2026 (2019–2021 → 2026) solo en A (enmienda 1).
cd ~/CelLIA_Meteo; export PYTHONIOENCODING=utf8 PYTHONPATH=data_p2; PY=.venv/bin/python; O=resultados_conf/eval; mkdir -p $O
CG=data_p2/protocolo_p2_congelado.json; R=/home/coder/CelLIA_Meteo
espera() { while [ $(pgrep -f "$1" | wc -l) -ge $2 ]; do sleep 20; done; }
F26="2026-12-01"
# ---------- trabajos: nombre | conjunto | corte | fin ----------
A_TRAB=("ev_frankfurt_congelado ev_frankfurt 2022-01-01 2026-01-01")
for y in 2022 2023 2024 2025; do A_TRAB+=("ev_frankfurt_anual$y ev_frankfurt $y-01-01 $((y+1))-01-01"); done
for reg in stuttgart berlin frankfurt; do A_TRAB+=("ev26_${reg}_anual2026 ev26_$reg 2026-01-01 $F26" "ev26c_${reg}_congelado2026 ev26c_$reg 2022-01-01 $F26"); done
# ---------- C (GPU 0, secuencial, en segundo plano) ----------
( c24() { # $1 nombre $2 región $3 ini $4 corte $5 fin $6 conjunto
    d=$O/C/c24_$1; mkdir -p $d
    CELLIA_CJ=$6 CELLIA_ICON_DIR=icon_conf CELLIA_C_CONGELADO=$CG CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=3 CELLIA_C_REGION=$2 CELLIA_C_INI=$3 CELLIA_C_CORTE=$4 CELLIA_C_FIN="$5" \
      $PY -W ignore data_p2/fl_C24_conf.py $R $d 1 > $d/salida.txt 2>&1
    d=$O/C/c24mej_$1; mkdir -p $d
    CELLIA_CJ=$6 CELLIA_ICON_DIR=icon_conf CELLIA_C_CONGELADO=$CG CELLIA_C_CONG_EXTRA=data_p2/mej_cong_C.json CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=2 CELLIA_C_REGION=$2 CELLIA_C_INI=$3 CELLIA_C_CORTE=$4 CELLIA_C_FIN="$5" \
      $PY -W ignore data_p2/fl_C24_mej_conf.py $R $d 1 > $d/salida.txt 2>&1; }
  c1() { d=$O/C/c1_$1; mkdir -p $d
    CELLIA_CJ=$5 CELLIA_C_CONGELADO=$CG CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=3 CELLIA_C_REGION=$2 CELLIA_C_INI=2019-01-01 CELLIA_C_CORTE=$3 CELLIA_C_FIN="$4" \
      $PY -W ignore data_p2/fl_C_conf.py $R $d 1 > $d/salida.txt 2>&1; }
  c24 frankfurt frankfurt 2024-01-19 2025-01-01 "2025-12-31 23:00" ev_frankfurt
  for reg in stuttgart berlin frankfurt; do c24 ${reg}_2026 $reg 2025-01-01 2026-01-01 "2026-11-30 23:00" ev26_$reg; done
  c1 frankfurt_congelado frankfurt 2022-01-01 "2025-12-31 23:00" ev_frankfurt
  for y in 2022 2023 2024 2025; do c1 frankfurt_anual$y frankfurt $y-01-01 "$y-12-31 23:00" ev_frankfurt; done
  for reg in stuttgart berlin frankfurt; do c1 ${reg}_anual2026 $reg 2026-01-01 "2026-11-30 23:00" ev26_$reg; done
  echo FIN > $O/C/TODO_FIN ) &
# ---------- A: eval_A (4 a la vez); luego FL, sin sinapsis, árboles y mejora A sobre su caché ----------
for t in "${A_TRAB[@]}"; do set -- $t; d=$O/A/$1; mkdir -p $d; espera "data_p2/eval_A.py" 4
  CELLIA_INI=2019-01-01 CELLIA_SUBMAX=300000 OMP_NUM_THREADS=3 CELLIA_CONJUNTO=$2 CELLIA_CORTE=$3 CELLIA_FIN=$4 setsid nohup $PY -W ignore data_p2/eval_A.py $R $d > $d/salida.txt 2>&1 < /dev/null &
  sleep 5
done
# ---------- B (semilla 4000, todas las familias + 19, por evento) ----------
B_TRAB=("frankfurt_congelado frankfurt 2022-01-01 2026-01-01 ev_frankfurt")
for y in 2022 2023 2024 2025; do B_TRAB+=("frankfurt_anual$y frankfurt $y-01-01 $((y+1))-01-01 ev_frankfurt"); done
for reg in stuttgart berlin frankfurt; do B_TRAB+=("${reg}_anual2026 $reg 2026-01-01 $F26 ev26_$reg"); done
for t in "${B_TRAB[@]}"; do set -- $t; d=$O/B/$1; mkdir -p $d; espera "bloque_B_mej_conf.py" 3
  CELLIA_CJ=$5 CELLIA_B_CONG_EXTRA=data_p2/mej_cong_B.json CELLIA_B_POREVENTO=1 CELLIA_B_REGION=$2 CELLIA_B_INI=2019-01-01 CELLIA_B_CORTE=$3 CELLIA_B_FIN=$4 CELLIA_B_SEMILLA=4000 CELLIA_B_CONGELADO=$CG OMP_NUM_THREADS=2 \
    setsid nohup $PY -W ignore data_p2/bloque_B_mej_conf.py $R $d 1 > $d/salida.txt 2>&1 < /dev/null &
  sleep 3
done
# ---------- R (E1–E7, todas las w; el análisis usa la w congelada) ----------
R_TRAB=("frankfurt congelado 2022-01-01 2026-01-01")
for y in 2022 2023 2024 2025; do R_TRAB+=("frankfurt anual$y $y-01-01 $((y+1))-01-01"); done
for reg in stuttgart berlin frankfurt; do R_TRAB+=("$reg anual2026 2026-01-01 $F26"); done
for t in "${R_TRAB[@]}"; do set -- $t; ras=data_p2/rasters_$1.npz; [ $1 = stuttgart ] && ras=data_p2/rasters_region.npz
  for r in 9 8 7 6; do d=$O/R/${1}_res${r}_$2; mkdir -p $d; espera "bloque_R_mej_conf.py" 4
    CELLIA_R_REGION=$1 CELLIA_R_INI=2019-01-01 CELLIA_R_CORTE=$3 CELLIA_R_FIN=$4 CELLIA_R_CONGELADO=$CG OMP_NUM_THREADS=1 \
      setsid nohup $PY -W ignore data_p2/bloque_R_mej_conf.py $R $ras $d 1 $r > $d/salida.txt 2>&1 < /dev/null &
    sleep 3
  done
done
# ---------- A federado (GPU 0 tras C) y árboles (CPU) sobre las cachés ----------
espera "data_p2/eval_A.py" 1
for t in "${A_TRAB[@]}"; do set -- $t; d=$O/A/$1
  [ -f $d/cache_organos2.npz ] || { echo "sin caché $1" >> $O/A/FALTAN; continue; }
  o=$O/A_arb/$1; mkdir -p $o; espera "data_p2/fl_arboles" 2
  CELLIA_ARB_CONG=data_p2/arboles_congelados.json OMP_NUM_THREADS=4 setsid nohup $PY -W ignore data_p2/fl_arboles.py $d/cache_organos2.npz $o 0 > $o/salida.txt 2>&1 < /dev/null &
  sleep 3; o=$O/A_res/$1; mkdir -p $o; espera "data_p2/fl_arboles" 2
  CELLIA_ARB_CONG=data_p2/mej_cong_A.json CELLIA_ARB_BASE=data_p2/mej_cong_A.json OMP_NUM_THREADS=4 setsid nohup $PY -W ignore data_p2/fl_arboles_res.py $d/cache_organos2.npz $o 0 > $o/salida.txt 2>&1 < /dev/null &
  sleep 3
done
until [ -f $O/C/TODO_FIN ]; do sleep 60; done
for t in "${A_TRAB[@]}"; do set -- $t; d=$O/A/$1; [ -f $d/cache_organos2.npz ] || continue
  o=$O/A_fl/$1; mkdir -p $o
  CELLIA_CONGELADO=$CG CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=3 $PY -W ignore data_p2/fl_A.py $d/cache_organos2.npz $o 1 > $o/salida.txt 2>&1
  o=$O/A_sin/$1; mkdir -p $o
  CELLIA_ABL_SINAPSIS=1 CELLIA_CONGELADO=$CG CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=3 $PY -W ignore data_p2/fl_A.py $d/cache_organos2.npz $o 1 > $o/salida.txt 2>&1
done
wait; espera "bloque_B_mej_conf.py|bloque_R_mej_conf.py|fl_arboles" 1; echo TODO > $O/TODO_FIN
