#!/bin/bash
# Evaluación del bloque B (semilla 4000): espera a que acabe R; 2 regiones × (congelado + 4 años anuales), 4 a la vez
cd ~/CelLIA_Meteo; mkdir -p resultados_p2/eval_B
until [ -f resultados_p2/eval_R/TODO_FIN ]; do sleep 60; done
for reg in stuttgart berlin; do
  for t in "congelado 2022-01-01 2026-01-01" "anual2022 2022-01-01 2023-01-01" "anual2023 2023-01-01 2024-01-01" "anual2024 2024-01-01 2025-01-01" "anual2025 2025-01-01 2026-01-01"; do
    set -- $t; d=resultados_p2/eval_B/${reg}_$1; mkdir -p $d
    while [ $(pgrep -f "bloque_B.py" | wc -l) -ge 4 ]; do sleep 30; done
    CELLIA_B_REGION=$reg CELLIA_B_INI=2019-01-01 CELLIA_B_CORTE=$2 CELLIA_B_FIN=$3 CELLIA_B_SEMILLA=4000 CELLIA_B_CONGELADO=data_p2/protocolo_p2_congelado.json OMP_NUM_THREADS=3 PYTHONIOENCODING=utf8 \
      setsid nohup .venv/bin/python -W ignore data_p2/bloque_B.py /home/coder/CelLIA_Meteo $d 1 > $d/salida.txt 2>&1 < /dev/null &
    sleep 3
  done
done
wait; echo TODO > resultados_p2/eval_B/TODO_FIN
