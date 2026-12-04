"""CONFIRMACIÓN · genera copias parcheadas de los scripts de la prueba 2 (los originales no se tocan). Cada cambio se comprueba (assert).
Cambios permitidos por el registro (docs/registro_confirmacion.md §2): tabla de regiones (+ Fráncfort), años (+ 2026), API v4 de UBA,
ficheros de 2026 del archivo de Sensor.Community (sin comprimir en la raíz) y carpeta «recent» de DWD.
Uso: python parchea_conf.py CARPETA_ORIGINALES CARPETA_SALIDA"""
import sys, os
SRC, DST = sys.argv[1], sys.argv[2]; os.makedirs(DST, exist_ok=True)
FR = '"frankfurt": (49.835, 50.385, 8.25, 9.11)'
def parchea(nombre, nuevo, cambios):
    t = open(os.path.join(SRC, nombre), encoding="utf8").read()
    for a, b in cambios:
        assert t.count(a) >= 1, f"{nombre}: no encuentro {a[:80]!r}"
        t = t.replace(a, b)
    open(os.path.join(DST, nuevo), "w", encoding="utf8").write(t); print("ok", nuevo)
REGV = '"berlin": (52.25, 52.80, 12.95, 13.85)}'
# ---------------- descarga ----------------
parchea("descarga_p2.py", "descarga_conf.py", [
    ('"""Prueba 2 · descarga', '"""CONFIRMACIÓN (copia parcheada de descarga_p2.py) · Prueba 2 · descarga'),
    (REGV, REGV[:-1] + ", " + FR + "}"),
    ('INI, FIN = "2017-01-01", "2025-12-31"', 'INI, FIN = "2017-01-01", "2026-11-30"\nANIOS = {"frankfurt": range(2017, 2027), "stuttgart": range(2026, 2027), "berlin": range(2026, 2027)}   # UBA: años que faltan por región'),
    ('UBA = "https://luftdaten.umweltbundesamt.de/api/air-data/v3"', 'UBA = "https://luftdaten.umweltbundesamt.de/api/air-data/v4"'),
    ('LOG = open(RAIZ / ("descarga_p2_prueba.log" if PRUEBA else "descarga_p2.log"), "a", encoding="utf8")', 'LOG = open(RAIZ / ("descarga_conf_prueba.log" if PRUEBA else "descarga_conf.log"), "a", encoding="utf8")'),
    ('est.to_csv(d / "estaciones_p2.csv", index=False)\n    nombres', 'est.to_csv(d / "estaciones_conf.csv", index=False)\n    nombres'),
    ('    L("DWD", len(est), "estaciones;", n, "ficheros nuevos")',
     '    for sid in est[est.hasta >= "20260101"].estacion.unique()[: 1 if PRUEBA else None]:   # 2026: carpeta «recent» (últimos ~500 días)\n'
     '        f = d / f"10minutenwerte_TU_{sid}_akt.zip"\n'
     '        if not f.exists():\n'
     '            r = get(DWD.replace("/historical/", "/recent/") + f.name)\n'
     '            if r is not None and r.status_code == 200: f.write_bytes(r.content); n += 1\n'
     '    L("DWD", len(est), "estaciones;", n, "ficheros nuevos")'),
    ('est = pd.DataFrame(filas, columns=["region", "id", "codigo", "nombre", "lat", "lon", "tipo", "entorno", "desde", "hasta"]); est.to_csv(d / "estaciones_p2.csv", index=False)',
     'est = pd.DataFrame(filas, columns=["region", "id", "codigo", "nombre", "lat", "lon", "tipo", "entorno", "desde", "hasta"]); est.to_csv(d / "estaciones_conf.csv", index=False)'),
    ('            for a in range(2017, 2026): tareas.append((e.id, e.codigo, comp, cid, a))', '            for a in ANIOS[e.region]: tareas.append((e.id, e.codigo, comp, cid, a))'),
    ('lista = pd.read_csv(RAIZ / "data_p2" / "lista_descarga_p2.csv.gz")', 'lista = pd.read_csv(RAIZ / "data_p2" / "lista_descarga_conf.csv.gz")'),
    ('else f"{SC}/{fecha}/{fecha}_{tipo}_sensor_{sid}.csv.gz"', 'else f"{SC}/{fecha}/{fecha}_{tipo}_sensor_{sid}.csv"   # 2026: sin comprimir en la raíz; se guarda gzip (mismo contenido)'),
    ('if r.status_code == 200: return (fecha, sid, 200, r.content)', 'if r.status_code == 200: return (fecha, sid, 200, r.content if u.endswith(".gz") else __import__("gzip").compress(r.content, mtime=0))'),
])
# ---------------- procesado horario ----------------
parchea("procesa_p2.py", "procesa_conf.py", [
    ('"""Prueba 2 · brutos', '"""CONFIRMACIÓN (copia parcheada de procesa_p2.py) · Prueba 2 · brutos'),
    (REGV, REGV[:-1] + ", " + FR + "}"),
    ('LOG = open(RAIZ / "procesa_p2.log", "a", encoding="utf8")', 'LOG = open(RAIZ / "procesa_conf.log", "a", encoding="utf8")'),
    ('est = pd.read_csv(d / "estaciones_p2.csv", dtype={"estacion": str})', 'est = pd.read_csv(d / "estaciones_conf.csv", dtype={"estacion": str})'),
    ('for f in sorted(d.glob("10minutenwerte_TU_*_hist.zip")):', 'for f in sorted(d.glob("10minutenwerte_TU_*_hist.zip")) + sorted(d.glob("10minutenwerte_TU_*_akt.zip")):   # históricos primero: en solapes se conserva el histórico'),
    ('df = df[(df.t >= "2017-01-01") & (df.t < "2026-01-01")]', 'df = df[(df.t >= "2017-01-01") & (df.t < "2026-12-01")]'),
    ('d = RAW / "uba"; est = pd.read_csv(d / "estaciones_p2.csv"); out = []', 'd = RAW / "uba"; est = pd.read_csv(d / "estaciones_conf.csv"); out = []'),
    ('            for a in range(2017, 2026):\n                f = d / f"medidas_', '            for a in range(2017, 2027):\n                f = d / f"medidas_'),
])
# ---------------- auditoría anual ----------------
parchea("audita_p2.py", "audita_conf.py", [
    ('"""Prueba 2 · auditoría', '"""CONFIRMACIÓN (copia parcheada de audita_p2.py; Fráncfort 2017–2026, Stuttgart y Berlín solo 2026, que se AÑADE a su auditoría) · Prueba 2 · auditoría'),
    (REGV, REGV[:-1] + ", " + FR + "}\nANIOS = {\"frankfurt\": range(2017, 2027), \"stuttgart\": range(2026, 2027), \"berlin\": range(2026, 2027)}"),
    ('LOG = open(RAIZ / "audita_p2.log", "a", encoding="utf8")', 'LOG = open(RAIZ / "audita_conf.log", "a", encoding="utf8")'),
    ('    for a in range(2017, 2026):\n        horas', '    for a in ANIOS[reg]:\n        horas'),
    ('    pd.concat(auds, ignore_index=True).to_parquet(PRO / reg / "auditoria_anual.parquet", index=False)',
     '    nueva = pd.concat(auds, ignore_index=True); fa = PRO / reg / "auditoria_anual.parquet"\n'
     '    if fa.exists(): vieja = pd.read_parquet(fa); nueva = pd.concat([vieja[~vieja["año"].isin(list(ANIOS[reg]))], nueva], ignore_index=True)\n'
     '    nueva.to_parquet(fa, index=False)'),
    ('pd.DataFrame(resumen).to_csv(PRO / "auditoria_resumen.csv", index=False)', 'pd.DataFrame(resumen).to_csv(PRO / "auditoria_resumen_conf.csv", index=False)'),
])
# ---------------- pares sensor–estación ----------------
parchea("pares_p2.py", "pares_conf.py", [
    ('for reg in ("stuttgart", "berlin"):', 'for reg in ("stuttgart", "berlin", "frankfurt"):'),
    ('    for a in range(2017, 2026):', '    for a in range(2017, 2027):\n        if not (PRO / reg / "horario_pm" / f"{a}.parquet").exists(): continue'),
    ('P.to_csv(PRO / "pares_uba.csv", index=False)', 'P.to_csv(PRO / "pares_uba_conf.csv", index=False)'),
])
# ---------------- bloques B, R, C ----------------
# corrección 3 dic 2026: en fl_C*, el texto nuevo de CJD ya no termina en «# CONFIRMACIÓN», que comentaba «disp = …» en la misma línea
CJB = 'CJ = {"stuttgart": "sel_stuttgart" if not CONG else "ev_stuttgart", "berlin": "ev_berlin"}[RG]'
AN_B = 'for a in range(int(INI[:4]), int(FIN[:4]))])'
for f in ("bloque_B.py", "bloque_B_mej.py"):
    parchea(f, f.replace(".py", "_conf.py"), [
        (CJB, 'CJ = os.environ.get("CELLIA_CJ") or {"stuttgart": "sel_stuttgart" if not CONG else "ev_stuttgart", "berlin": "ev_berlin", "frankfurt": "ev_frankfurt"}[RG]   # CONFIRMACIÓN'),
        (AN_B, 'for a in range(int(INI[:4]), int(FIN[:4]) + (0 if FIN[5:10] == "01-01" else 1))])   # CONFIRMACIÓN: incluye el año de FIN si FIN no es 1 de enero'),
    ])
REGR = '"berlin": ((52.25, 52.80, 12.95, 13.85), (52.52, 13.405))}[RG]'
for f in ("bloque_R.py", "bloque_R_mej.py"):
    parchea(f, f.replace(".py", "_conf.py"), [(REGR, '"berlin": ((52.25, 52.80, 12.95, 13.85), (52.52, 13.405)), "frankfurt": ((49.835, 50.385, 8.25, 9.11), (50.11, 8.68))}[RG]   # CONFIRMACIÓN')])
for f in ("fl_C24.py", "fl_C24_mej.py"):
    parchea(f, f.replace(".py", "_conf.py"), [
        ('CJD = "sel_stuttgart" if not CONG else "ev_" + RG;', 'CJD = "sel_stuttgart" if not CONG else (os.environ.get("CELLIA_CJ") or "ev_" + RG);'),
        ('f = f"{RAIZ}/data_p2/raw/icon/{RG}_celda_', 'f = f"{RAIZ}/data_p2/raw/{os.environ.get(\'CELLIA_ICON_DIR\', \'icon\')}/{RG}_celda_'),
    ])
parchea("fl_C.py", "fl_C_conf.py", [('CJD = "sel_stuttgart" if not CONG else "ev_" + RG;', 'CJD = "sel_stuttgart" if not CONG else (os.environ.get("CELLIA_CJ") or "ev_" + RG);')])
# ---------------- ICON (Open-Meteo, previous runs) ----------------
parchea("descarga_icon.py", "descarga_icon_conf.py", [
    ('"""Pronósticos ICON', '"""CONFIRMACIÓN (copia parcheada de descarga_icon.py; carpeta raw/icon_conf; Fráncfort 2024-01-19 → 2026-11-30, Stuttgart y Berlín 2025-01-01 → 2026-11-30) · Pronósticos ICON'),
    ('D = f"{R}/data_p2/raw/icon"', 'D = f"{R}/data_p2/raw/icon_conf"'),
    ('LOG = open(f"{R}/descarga_icon.log", "a", encoding="utf8")', 'LOG = open(f"{R}/descarga_icon_conf.log", "a", encoding="utf8")\nTRAMOS = {"frankfurt": (("2024-01-19", "2024-12-31"), ("2025-01-01", "2025-12-31"), ("2026-01-01", "2026-11-30")), "stuttgart": (("2025-01-01", "2025-12-31"), ("2026-01-01", "2026-11-30")), "berlin": (("2025-01-01", "2025-12-31"), ("2026-01-01", "2026-11-30"))}\nANIOS_C = {"frankfurt": (2024, 2025, 2026), "stuttgart": (2025, 2026), "berlin": (2025, 2026)}'),
    ('for reg in ("stuttgart", "berlin"):\n    c = set()\n    for a in (2024, 2025):', 'for reg in ("stuttgart", "berlin", "frankfurt"):\n    c = set()\n    for a in ANIOS_C[reg]:'),
    ('    for ini, fin in (("2024-01-19", "2024-12-31"), ("2025-01-01", "2025-12-31")):', '    for ini, fin in TRAMOS[reg]:'),
    ('    if len(partes) == 2:', '    if len(partes) == len(TRAMOS[reg]):'),
])
