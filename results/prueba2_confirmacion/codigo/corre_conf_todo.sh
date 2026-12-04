#!/bin/bash
# CONFIRMACIÓN · cadena completa: espera a la descarga → datos y control de datos → control de reproducción → evaluación (solo si los dos controles se superan)
cd ~/CelLIA_Meteo; mkdir -p resultados_conf; LOG=resultados_conf/cadena.log
until grep -q "FIN" descarga_conf.log; do pgrep -f descarga_conf.py > /dev/null || { echo "$(date) la descarga terminó sin FIN" >> $LOG; exit 1; }; sleep 120; done
grep -q "ERROR\|PARADA" descarga_conf.log && { echo "$(date) la descarga tiene ERROR o PARADA: se para" >> $LOG; exit 1; }
echo "$(date) descarga terminada; datos" >> $LOG
bash data_p2/corre_conf_datos.sh || { echo "$(date) fallo en la cadena de datos" >> $LOG; exit 1; }
echo "$(date) datos listos; control de reproducción" >> $LOG
bash data_p2/corre_conf_control.sh
grep -q "CONTROL REPRODUCCIÓN: SUPERADO" resultados_conf/control/control_reproduccion.txt || { echo "$(date) CONTROL DE REPRODUCCIÓN FALLIDO: se para" >> $LOG; exit 1; }
echo "$(date) controles superados; evaluación" >> $LOG
bash data_p2/corre_conf_eval.sh
.venv/bin/python - <<'PY'
import numpy as np, pandas as pd, glob
filas = []
for d in sorted(glob.glob("resultados_conf/eval/A/ev*")):
    z = np.load(f"{d}/cache_organos2.npz"); pl = z["lab_pl"]; v = z["lab_val"]; y = z["lab_y"]
    for p, n in pd.Series(pl[v & np.isfinite(y)]).value_counts().items(): filas.append((d.split("/")[-1], p, int(n)))
pd.DataFrame(filas, columns=["trabajo", "pliegue", "filas_eval"]).to_csv("resultados_conf/eval/A/filas_por_pliegue.csv", index=False)
PY
echo "$(date) EVALUACIÓN TERMINADA" >> $LOG
