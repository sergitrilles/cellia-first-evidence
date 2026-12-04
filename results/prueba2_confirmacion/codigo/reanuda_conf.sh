#!/bin/bash
# CONFIRMACIÓN · espera a que archive.sensor.community vuelva a aceptar conexiones desde elcano y reanuda la descarga (8 conexiones) y la cadena
cd ~/CelLIA_Meteo
until [ "$(timeout 25 curl -s -o /dev/null -w '%{http_code}' https://archive.sensor.community/)" = "200" ]; do sleep 1200; done
echo "$(date -u +%H:%M:%S) REANUDACIÓN: el archivo vuelve a responder; descarga SC con 8 conexiones" >> descarga_conf.log
setsid nohup .venv/bin/python data_p2/descarga_conf.py /home/coder/CelLIA_Meteo > descarga_conf.out 2>&1 < /dev/null &
sleep 5
setsid nohup bash data_p2/corre_conf_todo.sh > resultados_conf_todo.out 2>&1 < /dev/null &
