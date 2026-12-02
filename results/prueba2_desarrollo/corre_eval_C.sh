#!/bin/bash
# Evaluación del bloque C con las configuraciones congeladas (GPU 0, secuencial)
cd ~/CelLIA_Meteo; mkdir -p resultados_p2/eval_C
export CELLIA_C_CONGELADO=data_p2/protocolo_p2_congelado.json CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=3 PYTHONIOENCODING=utf8 PYTHONPATH=data_p2
for reg in stuttgart berlin; do
  d=resultados_p2/eval_C/c24_${reg}; mkdir -p $d
  CELLIA_C_REGION=$reg CELLIA_C_INI=2024-01-19 CELLIA_C_CORTE=2025-01-01 CELLIA_C_FIN="2025-12-31 23:00" .venv/bin/python -W ignore data_p2/fl_C24.py /home/coder/CelLIA_Meteo $d 1 > $d/salida.txt 2>&1
  for t in "congelado 2022-01-01 2025" "anual2022 2022-01-01 2022" "anual2023 2023-01-01 2023" "anual2024 2024-01-01 2024" "anual2025 2025-01-01 2025"; do
    set -- $t; d=resultados_p2/eval_C/c1_${reg}_$1; mkdir -p $d
    CELLIA_C_REGION=$reg CELLIA_C_INI=2019-01-01 CELLIA_C_CORTE=$2 CELLIA_C_FIN="$3-12-31 23:00" .venv/bin/python -W ignore data_p2/fl_C.py /home/coder/CelLIA_Meteo $d 1 > $d/salida.txt 2>&1
  done
done
echo TODO > resultados_p2/eval_C/TODO_FIN
