#!/bin/bash
# Evaluación del bloque R con el protocolo congelado: 2 regiones × 4 resoluciones × (congelado + 4 años anuales), 6 a la vez
cd ~/CelLIA_Meteo; mkdir -p resultados_p2/eval_R
for reg in stuttgart berlin; do
  ras=data_p2/rasters_region.npz; [ $reg = berlin ] && ras=data_p2/rasters_berlin.npz
  for r in 9 8 7 6; do
    for t in "congelado 2022-01-01 2026-01-01" "anual2022 2022-01-01 2023-01-01" "anual2023 2023-01-01 2024-01-01" "anual2024 2024-01-01 2025-01-01" "anual2025 2025-01-01 2026-01-01"; do
      set -- $t; d=resultados_p2/eval_R/${reg}_res${r}_$1; mkdir -p $d
      while [ $(pgrep -f "bloque_R.py" | wc -l) -ge 6 ]; do sleep 30; done
      CELLIA_R_REGION=$reg CELLIA_R_INI=2019-01-01 CELLIA_R_CORTE=$2 CELLIA_R_FIN=$3 CELLIA_R_CONGELADO=data_p2/protocolo_p2_congelado.json OMP_NUM_THREADS=2 PYTHONIOENCODING=utf8 \
        setsid nohup .venv/bin/python -W ignore data_p2/bloque_R.py /home/coder/CelLIA_Meteo $ras $d 1 $r > $d/salida.txt 2>&1 < /dev/null &
      sleep 3
    done
  done
done
wait; echo TODO > resultados_p2/eval_R/TODO_FIN
