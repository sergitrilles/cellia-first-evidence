#!/bin/bash
# Evaluación del bloque A: 2 regiones × (congelado + 4 años con reentrenamiento anual). 4 trabajos a la vez.
cd ~/CelLIA_Meteo; mkdir -p resultados_p2/eval_A
export CELLIA_INI=2019-01-01 CELLIA_SUBMAX=300000 OMP_NUM_THREADS=3 PYTHONIOENCODING=utf8 PYTHONPATH=data_p2
trabajos=()
for reg in ev_stuttgart ev_berlin; do
  trabajos+=("$reg congelado 2022-01-01 2026-01-01")
  for y in 2022 2023 2024 2025; do trabajos+=("$reg anual$y $y-01-01 $((y+1))-01-01"); done
done
for t in "${trabajos[@]}"; do
  set -- $t; d=resultados_p2/eval_A/$1_$2; mkdir -p $d
  while [ $(pgrep -f "eval_A.py" | wc -l) -ge 4 ]; do sleep 30; done
  CELLIA_CONJUNTO=$1 CELLIA_CORTE=$3 CELLIA_FIN=$4 setsid nohup .venv/bin/python -W ignore data_p2/eval_A.py /home/coder/CelLIA_Meteo $d > $d/salida.txt 2>&1 < /dev/null &
  sleep 5
done
wait; echo TODO > resultados_p2/eval_A/TODO_FIN
