#!/bin/bash
# CONFIRMACIÓN · unidad F (enmienda 3): copia de seguridad → procesado → auditoría de Fráncfort 2017–2025 → pares → control de datos → ev_frankfurt → ICON
cd ~/CelLIA_Meteo; export PYTHONIOENCODING=utf8 PYTHONPATH=data_p2; PY=.venv/bin/python; P=data_p2/processed; O=resultados_conf/datos; mkdir -p $O
set -e
for reg in stuttgart berlin; do mkdir -p $P/_backup_conf/$reg; for f in dwd_horario.parquet uba_horario.parquet auditoria_anual.parquet; do [ -f $P/_backup_conf/$reg/$f ] || cp -p $P/$reg/$f $P/_backup_conf/$reg/$f; done; done
cp -n $P/auditoria_resumen.csv $P/_backup_conf/ 2>/dev/null || true
$PY data_p2/procesa_conf.py /home/coder/CelLIA_Meteo 10 > $O/procesa.out 2>&1
$PY -W ignore data_p2/audita_confF.py /home/coder/CelLIA_Meteo > $O/audita.out 2>&1
$PY data_p2/pares_conf.py /home/coder/CelLIA_Meteo > $O/pares.txt 2>&1
$PY data_p2/control_datos_conf.py /home/coder/CelLIA_Meteo > $O/control_datos.txt 2>&1
grep -q "CONTROL DATOS: SUPERADO" $O/control_datos.txt || { echo "CONTROL DE DATOS FALLIDO: se para" > $O/PARADA; exit 1; }
# conjuntos de trabajo (mismo constructor que Berlín)
$PY data_p2/construye_conjunto.py /home/coder/CelLIA_Meteo frankfurt 2019 2025 ev_frankfurt data_p2/rasters_frankfurt.npz > $O/conj_ev_frankfurt.txt 2>&1
mkdir -p data/processed; for c in ev_frankfurt; do [ -e data/processed/$c ] || ln -s ../../data_p2/processed/$c data/processed/$c; done
$PY data_p2/descarga_icon_confF.py /home/coder/CelLIA_Meteo > $O/icon.out 2>&1
echo FIN > $O/TODO_FIN
