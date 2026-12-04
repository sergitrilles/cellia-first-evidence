"""CONFIRMACIÓN · control previo nº 2 (datos): el reprocesado con los scripts parcheados NO cambia nada de 2017–2025 en Stuttgart y Berlín
(enmienda 4: en UBA se admiten, y se cuentan aparte, las filas nuevas de la hora 2025-12-31 23:00 UTC que faltaban en la copia antigua).
Compara las copias de seguridad (processed/_backup_conf) con los ficheros nuevos: DWD horario, UBA horario y auditoría anual.
Uso: python control_datos_conf.py RAIZ"""
import sys, pandas as pd
from pathlib import Path
PRO = Path(sys.argv[1]) / "data_p2" / "processed"; B = PRO / "_backup_conf"; ok = True
for reg in ("stuttgart", "berlin"):
    for f, clave, t in (("dwd_horario.parquet", ["estacion", "hora"], "hora"), ("uba_horario.parquet", ["codigo", "hora"], "hora"), ("auditoria_anual.parquet", ["dev", "año"], None)):
        v = pd.read_parquet(B / reg / f); n = pd.read_parquet(PRO / reg / f)
        if t: n_ = n[n[t] < "2026-01-01"]
        else: n_ = n[n["año"] < 2026]
        frontera = 0
        if f == "uba_horario.parquet":   # enmienda 4: la hora 2025-12-31 23:00 UTC (00–01 CET del 1 de enero) llega con el fichero de 2026; se admite solo si falta en la copia antigua
            k = n_.merge(v[clave], on=clave, how="left", indicator=True)["_merge"].eq("left_only").values & (n_.hora == pd.Timestamp("2025-12-31 23:00")).values
            frontera = int(k.sum()); n_ = n_[~k]
        v = v.sort_values(clave).reset_index(drop=True)[sorted(v.columns)]; n_ = n_.sort_values(clave).reset_index(drop=True)[sorted(v.columns)]
        igual = v.shape == n_.shape and v.equals(n_)
        if not igual:
            cols = [c for c in v.columns if c in n_.columns]
            m = v.merge(n_, on=clave, how="outer", suffixes=("_v", "_n"), indicator=True)
            print(reg, f, "DISTINTO", v.shape, n_.shape, m._merge.value_counts().to_dict())
        nuevo = len(n) - len(n_) - frontera
        print(f"{reg:10s} {f:26s} 2017–2025 idéntico: {igual}   filas nuevas (2026): {nuevo}   hora frontera añadida (enmienda 4): {frontera}"); ok &= igual
print("CONTROL DATOS:", "SUPERADO" if ok else "FALLIDO")
