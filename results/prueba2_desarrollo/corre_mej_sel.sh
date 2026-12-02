#!/bin/bash
# EXPLORATORIO · selección de las mejoras (solo Stuttgart, periodo de selección; mismo presupuesto que las estrategias registradas)
cd ~/CelLIA_Meteo; O=resultados_p2/mej_sel; mkdir -p $O/A $O/B $O/C $O/R
export PYTHONIOENCODING=utf8 PYTHONPATH=data_p2
# A: 60 configuraciones (= 40 + 20 de las otras estrategias de árbol)
CELLIA_ARB_BASE=data_p2/arboles_congelados.json CELLIA_ARB_SOLO=arbol_global_res OMP_NUM_THREADS=4 \
  setsid nohup .venv/bin/python -W ignore data_p2/fl_arboles_res.py resultados_p2/org_sel/cache_organos2.npz $O/A 60 > $O/A/salida.txt 2>&1 < /dev/null &
# B: 20 configuraciones (como las familias con rejilla grande); 03_cusum como control de reproducción
CELLIA_B_FAMILIAS=03_cusum,19_cusum_residuo OMP_NUM_THREADS=3 \
  setsid nohup .venv/bin/python -W ignore data_p2/bloque_B_mej.py /home/coder/CelLIA_Meteo $O/B 20 > $O/B/salida.txt 2>&1 < /dev/null &
# C: 40 configuraciones por conjunto y modelo (GPU 0)
CELLIA_C_SOLO=cellia_rep CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=2 \
  setsid nohup .venv/bin/python -W ignore data_p2/fl_C24_mej.py /home/coder/CelLIA_Meteo $O/C 40 > $O/C/salida.txt 2>&1 < /dev/null &
# R: configuraciones congeladas en el periodo de selección + rejilla de w
for r in 9 8 7 6; do d=$O/R/res$r; mkdir -p $d
  CELLIA_R_CONGELADO=data_p2/protocolo_p2_congelado.json OMP_NUM_THREADS=1 \
    setsid nohup .venv/bin/python -W ignore data_p2/bloque_R_mej.py /home/coder/CelLIA_Meteo data_p2/rasters_region.npz $d 1 $r > $d/salida.txt 2>&1 < /dev/null &
done
sleep 2; pgrep -af "_mej.py|_res.py" | wc -l
