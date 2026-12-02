#!/bin/bash
# Prueba 2 · bloque A · búsqueda en el periodo de selección aprobado (Stuttgart, entrena 2019–2020, valida 2021)
cd ~/CelLIA_Meteo
mkdir -p data/processed resultados_p2/A_sel
[ -e data/processed/sel_stuttgart ] || ln -s ../../data_p2/processed/sel_stuttgart data/processed/sel_stuttgart
export CELLIA_CONJUNTO=sel_stuttgart CELLIA_INI=2019-01-01 CELLIA_FIN=2022-01-01 CELLIA_CORTE=2021-01-01 CELLIA_SUBMAX=300000 OMP_NUM_THREADS=4 PYTHONIOENCODING=utf8
for grupo in "arboles_hgb" "extra_trees" "lineal_huber,kohler,idw_referencias,knn_contexto,red_mlp"; do
  d=resultados_p2/A_sel/$(echo $grupo | cut -d, -f1); mkdir -p $d
  FAMILIAS=$grupo setsid nohup .venv/bin/python -W ignore data_p2/busca_calib.py /home/coder/CelLIA_Meteo $d 40 > $d/salida.txt 2>&1 < /dev/null &
done
echo lanzado
