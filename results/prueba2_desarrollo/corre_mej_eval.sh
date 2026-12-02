#!/bin/bash
# EXPLORATORIO · evaluación de las mejoras congeladas (data_p2/mejoras_congeladas.json): mismas regiones, regímenes y semillas que la evaluación registrada
cd ~/CelLIA_Meteo; O=resultados_p2/mej_eval; mkdir -p $O; export PYTHONIOENCODING=utf8 PYTHONPATH=data_p2
J=data_p2/mejoras_congeladas.json; BLQ=${1:-ABCR}   # bloques a evaluar
.venv/bin/python -c "import json; d=json.load(open('$J')); [json.dump(d[k], open(f'data_p2/mej_cong_{k}.json','w'), indent=1) for k in d]"
espera() { while [ $(pgrep -f "$1" | wc -l) -ge $2 ]; do sleep 20; done; }
# C (GPU 0, secuencial, en segundo plano)
[[ $BLQ == *C* ]] && ( for reg in stuttgart berlin; do d=$O/C/c24_$reg; mkdir -p $d
    CELLIA_C_CONGELADO=data_p2/protocolo_p2_congelado.json CELLIA_C_CONG_EXTRA=data_p2/mej_cong_C.json CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=2 \
    CELLIA_C_REGION=$reg CELLIA_C_INI=2024-01-19 CELLIA_C_CORTE=2025-01-01 CELLIA_C_FIN="2025-12-31 23:00" .venv/bin/python -W ignore data_p2/fl_C24_mej.py /home/coder/CelLIA_Meteo $d 1 > $d/salida.txt 2>&1
  done; echo FIN > $O/C/TODO_FIN ) &
# B (semilla 4000, como la evaluación registrada; por evento)
[[ $BLQ == *B* ]] && for reg in stuttgart berlin; do
  for t in "congelado 2022-01-01 2026-01-01" "anual2022 2022-01-01 2023-01-01" "anual2023 2023-01-01 2024-01-01" "anual2024 2024-01-01 2025-01-01" "anual2025 2025-01-01 2026-01-01"; do
    set -- $t; d=$O/B/${reg}_$1; mkdir -p $d; espera "bloque_B_mej.py" 3
    CELLIA_B_FAMILIAS=03_cusum,19_cusum_residuo CELLIA_B_CONG_EXTRA=data_p2/mej_cong_B.json CELLIA_B_POREVENTO=1 \
    CELLIA_B_REGION=$reg CELLIA_B_INI=2019-01-01 CELLIA_B_CORTE=$2 CELLIA_B_FIN=$3 CELLIA_B_SEMILLA=4000 CELLIA_B_CONGELADO=data_p2/protocolo_p2_congelado.json OMP_NUM_THREADS=2 \
      setsid nohup .venv/bin/python -W ignore data_p2/bloque_B_mej.py /home/coder/CelLIA_Meteo $d 1 > $d/salida.txt 2>&1 < /dev/null &
    sleep 3
  done
done
# R (todas las w; el análisis usa la w congelada)
[[ $BLQ == *R* ]] && for reg in stuttgart berlin; do
  ras=data_p2/rasters_region.npz; [ $reg = berlin ] && ras=data_p2/rasters_berlin.npz
  for r in 9 8 7 6; do
    for t in "congelado 2022-01-01 2026-01-01" "anual2022 2022-01-01 2023-01-01" "anual2023 2023-01-01 2024-01-01" "anual2024 2024-01-01 2025-01-01" "anual2025 2025-01-01 2026-01-01"; do
      set -- $t; d=$O/R/${reg}_res${r}_$1; mkdir -p $d; espera "bloque_R_mej.py" 4
      CELLIA_R_REGION=$reg CELLIA_R_INI=2019-01-01 CELLIA_R_CORTE=$2 CELLIA_R_FIN=$3 CELLIA_R_CONGELADO=data_p2/protocolo_p2_congelado.json OMP_NUM_THREADS=1 \
        setsid nohup .venv/bin/python -W ignore data_p2/bloque_R_mej.py /home/coder/CelLIA_Meteo $ras $d 1 $r > $d/salida.txt 2>&1 < /dev/null &
      sleep 3
    done
  done
done
# A (árboles: 2 a la vez)
[[ $BLQ == *A* ]] && for d in resultados_p2/eval_A/ev_*; do o=$O/A/$(basename $d); mkdir -p $o; espera "fl_arboles_res.py" 2
  CELLIA_ARB_CONG=data_p2/mej_cong_A.json CELLIA_ARB_BASE=data_p2/mej_cong_A.json OMP_NUM_THREADS=4 \
    setsid nohup .venv/bin/python -W ignore data_p2/fl_arboles_res.py $d/cache_organos2.npz $o 0 > $o/salida.txt 2>&1 < /dev/null &
  sleep 3
done
wait; espera "bloque_B_mej.py|bloque_R_mej.py|fl_arboles_res.py" 1; echo TODO > $O/TODO_FIN_$BLQ
