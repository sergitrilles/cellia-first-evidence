"""CONFIRMACIÓN (copia parcheada de descarga_icon.py; carpeta raw/icon_conf; Fráncfort 2024-01-19 → 2026-11-30, Stuttgart y Berlín 2025-01-01 → 2026-11-30) · Pronósticos ICON (icon_seamless de Open-Meteo, «previous runs»: el valor emitido al menos 1 día antes, sin fuga) para cada celda H3 de res. 7
con sensores en 2024–2025 y para cada estación DWD. Disponible desde 2024-01-19. Reanudable; una petición cada 1,5 s.
Uso: python descarga_icon.py RAIZ"""
import sys, os, time, json, requests, pandas as pd, h3
R = sys.argv[1]; D = f"{R}/data_p2/raw/icon_conf"; os.makedirs(D, exist_ok=True); LOG = open(f"{R}/descarga_icon_conf.log", "a", encoding="utf8")
TRAMOS = {"frankfurt": (("2024-01-19", "2024-12-31"), ("2025-01-01", "2025-12-31"), ("2026-01-01", "2026-11-30")), "stuttgart": (("2025-01-01", "2025-12-31"), ("2026-01-01", "2026-11-30")), "berlin": (("2025-01-01", "2025-12-31"), ("2026-01-01", "2026-11-30"))}
ANIOS_C = {"frankfurt": (2024, 2025, 2026), "stuttgart": (2025, 2026), "berlin": (2025, 2026)}
H = {"User-Agent": "research-notebook-client/0.1"}; VAR = ["temperature_2m", "relative_humidity_2m", "dew_point_2m", "wind_speed_10m", "cloud_cover", "shortwave_radiation"]
HV = ",".join(f"{v}_previous_day1" for v in VAR)
pts = []
for reg in ("stuttgart", "berlin", "frankfurt"):
    c = set()
    for a in ANIOS_C[reg]:
        h = pd.read_parquet(f"{R}/data_p2/processed/{reg}/horario_pm/{a}.parquet", columns=["dev", "excluido", "lat_pm", "lon_pm"]).query("~excluido").drop_duplicates("dev")
        c |= {h3.latlng_to_cell(x, y, 7) for x, y in zip(h.lat_pm, h.lon_pm)}
    for cel in sorted(c): la, lo = h3.cell_to_latlng(cel); pts.append((reg, "celda", cel, la, lo))
    e = pd.read_parquet(f"{R}/data_p2/processed/{reg}/dwd_horario.parquet", columns=["estacion", "lat", "lon"]).drop_duplicates("estacion")
    for x in e.itertuples(): pts.append((reg, "dwd", x.estacion, x.lat, x.lon))
pd.DataFrame(pts, columns=["region", "tipo", "id", "lat", "lon"]).to_csv(f"{D}/puntos.csv", index=False)
fallos = 0
for reg, tipo, id_, la, lo in pts:
    f = f"{D}/{reg}_{tipo}_{id_}.parquet"
    if os.path.exists(f): continue
    partes = []
    for ini, fin in TRAMOS[reg]:
        for intento in range(5):
            try:
                r = requests.get("https://previous-runs-api.open-meteo.com/v1/forecast", params=dict(latitude=round(la, 4), longitude=round(lo, 4), hourly=HV, models="icon_seamless", start_date=ini, end_date=fin, timezone="UTC"), headers=H, timeout=120)
                if r.status_code == 200: j = r.json()["hourly"]; partes.append(pd.DataFrame(j)); break
                time.sleep(10 * (intento + 1))
            except Exception: time.sleep(10 * (intento + 1))
        time.sleep(1.5)
    if len(partes) == len(TRAMOS[reg]):
        d = pd.concat(partes); d["time"] = pd.to_datetime(d.time); d.to_parquet(f, index=False)
    else: fallos += 1; print(time.strftime("%H:%M:%S"), "FALLO", reg, tipo, id_, file=LOG, flush=True)
print(time.strftime("%H:%M:%S"), "FIN", len(pts), "puntos", fallos, "fallos", file=LOG, flush=True)
