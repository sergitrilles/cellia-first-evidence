#!/bin/bash
# CONFIRMACIÓN · cadena de datos tras la descarga: copia de seguridad → procesado → auditoría → pares → control de datos → conjuntos → ICON
cd ~/CelLIA_Meteo; export PYTHONIOENCODING=utf8 PYTHONPATH=data_p2; PY=.venv/bin/python; P=data_p2/processed; O=resultados_conf/datos; mkdir -p $O
set -e
for reg in stuttgart berlin; do mkdir -p $P/_backup_conf/$reg; for f in dwd_horario.parquet uba_horario.parquet auditoria_anual.parquet; do [ -f $P/_backup_conf/$reg/$f ] || cp -p $P/$reg/$f $P/_backup_conf/$reg/$f; done; done
cp -n $P/auditoria_resumen.csv $P/_backup_conf/ 2>/dev/null || true
$PY data_p2/procesa_conf.py /home/coder/CelLIA_Meteo 10 > $O/procesa.out 2>&1
$PY -W ignore data_p2/audita_conf.py /home/coder/CelLIA_Meteo > $O/audita.out 2>&1
$PY data_p2/pares_conf.py /home/coder/CelLIA_Meteo > $O/pares.txt 2>&1
$PY data_p2/control_datos_conf.py /home/coder/CelLIA_Meteo > $O/control_datos.txt 2>&1
grep -q "CONTROL DATOS: SUPERADO" $O/control_datos.txt || { echo "CONTROL DE DATOS FALLIDO: se para" > $O/PARADA; exit 1; }
# conjuntos de trabajo (mismo constructor que Berlín)
$PY data_p2/construye_conjunto.py /home/coder/CelLIA_Meteo frankfurt 2019 2025 ev_frankfurt data_p2/rasters_frankfurt.npz > $O/conj_ev_frankfurt.txt 2>&1
for reg in stuttgart berlin frankfurt; do
  ras=data_p2/rasters_$reg.npz; [ $reg = stuttgart ] && ras=data_p2/rasters_region.npz
  $PY data_p2/construye_conjunto.py /home/coder/CelLIA_Meteo $reg 2019 2026 ev26_$reg $ras > $O/conj_ev26_$reg.txt 2>&1
  # ev26c: mismo conjunto sin 2022–2025 (enmienda 1: congelado2026 del bloque A)
  mkdir -p $P/ev26c_$reg; cp -p $P/ev26_$reg/{dispositivos,auditoria_dispositivos,pm_pares}.parquet $P/ev26c_$reg/
  $PY -c "import pandas as pd; h=pd.read_parquet('$P/ev26_$reg/horario.parquet'); y=h.hora.dt.year; h[(y<=2021)|(y==2026)].to_parquet('$P/ev26c_$reg/horario.parquet', index=False); print('ev26c_$reg', len(h), '->', int(((y<=2021)|(y==2026)).sum()))" >> $O/conj_ev26c.txt 2>&1
done
mkdir -p data/processed; for c in ev_frankfurt ev26_stuttgart ev26_berlin ev26_frankfurt ev26c_stuttgart ev26c_berlin ev26c_frankfurt; do [ -e data/processed/$c ] || ln -s ../../data_p2/processed/$c data/processed/$c; done
$PY data_p2/descarga_icon_conf.py /home/coder/CelLIA_Meteo > $O/icon.out 2>&1
echo FIN > $O/TODO_FIN
