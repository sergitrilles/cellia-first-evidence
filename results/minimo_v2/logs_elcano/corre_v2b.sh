#!/bin/bash
# Versión 2 exploratoria en elcano: notebooks 02–12 de notebooks_v2 (00 y 01 se ejecutaron en el portátil, que tiene los datos brutos)
cd ~/CelLIA_Meteo/notebooks_v2 && . ../.venv/bin/activate
export CELLIA_ESCALA=minimo_v2 CELLIA_TRABAJOS=4 CELLIA_HILOS=2 CELLIA_CACHE=$HOME/cellia_cache OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 CUDA_VISIBLE_DEVICES=""
echo "--- reanudación desde 10 tras la guarda de HDBSCAN" >> ../cadena_v2.log
for n in 10_ablaciones 11_veredicto 12_comparacion_v1_v2; do
  echo "$(date +%H:%M:%S) >>> empieza $n (v2)" >> ../progreso.log
  t0=$(date +%s); python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 $n.ipynb > ../logs_v2_$n.txt 2>&1; rc=$?
  echo "== $n rc=$rc $(( $(date +%s) - t0 ))s $(date +%H:%M)" >> ../cadena_v2.log; echo "$(date +%H:%M:%S) <<< termina $n rc=$rc (v2)" >> ../progreso.log; [ $rc -ne 0 ] && break
done
echo FIN >> ../cadena_v2.log; echo "$(date +%H:%M:%S) FIN v2" >> ../progreso.log
