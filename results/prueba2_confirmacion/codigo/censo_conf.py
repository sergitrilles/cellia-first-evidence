"""CONFIRMACIÓN · censo de Sensor.Community (cabecera de cada zip mensual, MISMA función que el censo de la prueba 2) para 2025-12 → 2026-11
y lista de descarga con la MISMA regla (cabecera del mes ∪ del mes siguiente; si la cabecera falla, ∪ del mes anterior):
  Fráncfort 2017-01 → 2026-11;  Stuttgart y Berlín 2026-01 → 2026-11.
Uso: python censo_conf.py RAIZ"""
import sys, time, struct, zlib, pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
RAIZ = Path(sys.argv[1]); D = RAIZ / "data/raw/sensor_community/censo"
URL = "https://archive.sensor.community"; TIPOS = ["sds011", "dht22", "bme280"]
REG = {"stuttgart": (48.50, 49.05, 8.80, 9.70), "berlin": (52.25, 52.80, 12.95, 13.85), "frankfurt": (49.835, 50.385, 8.25, 9.11)}
MESES = {"frankfurt": ("2017-01", "2026-11"), "stuttgart": ("2026-01", "2026-11"), "berlin": ("2026-01", "2026-11")}
ses = requests.Session(); ses.headers.update({"User-Agent": "research-notebook-client/0.1"})
ses.mount("https://", requests.adapters.HTTPAdapter(pool_connections=16, pool_maxsize=16, max_retries=2))
def censo_mes(mt):   # copia literal de la función del censo de la prueba 2
    mes, tipo = mt; f = D / f"censo_{mes}_{tipo}.csv"
    if f.exists(): return pd.read_csv(f)
    u = f"{URL}/csv_per_month/{mes}/{mes}_{tipo}.zip"
    for intento in range(5):
        b = b""
        try:
            with ses.get(u, headers={"Range": "bytes=0-3000000"}, timeout=180, stream=True) as r:
                if r.status_code == 404: pd.DataFrame(columns=["sensor_id", "tipo", "location", "lat", "lon", "visto"]).to_csv(f, index=False); return pd.read_csv(f)
                for t in r.iter_content(65536): b += t
        except Exception: pass
        if len(b) >= 800_000: break
        time.sleep(2 + 2 * intento)
    if len(b) < 800_000: print("FALLO", u, flush=True); return None
    nl, el = struct.unpack("<HH", b[26:30]); txt = zlib.decompressobj(-15).decompress(b[30 + nl + el:]).decode("utf8", "ignore")
    filas = {}
    for l in txt.splitlines()[1:-1]:
        p = l.split(";")
        try: filas[p[0]] = (int(p[0]), tipo, p[2], float(p[3]), float(p[4]), p[5])
        except Exception: pass
    df = pd.DataFrame(list(filas.values()), columns=["sensor_id", "tipo", "location", "lat", "lon", "visto"]); df.to_csv(f, index=False); return df
todos = [str(p) for p in pd.period_range("2017-01", "2026-11", freq="M")]
nuevos = [m for m in todos if m >= "2025-12"]
with ThreadPoolExecutor(6) as ex: list(ex.map(censo_mes, [(m, t) for m in nuevos for t in TIPOS]))
cab = {}
for m in todos:
    for t in TIPOS:
        f = D / f"censo_{m}_{t}.csv"
        if f.exists():
            df = pd.read_csv(f)
            if len(df): cab[(m, t)] = df
filas = []
for i, m in enumerate(todos):
    for t in TIPOS:
        partes = [cab.get((m, t))]
        if i + 1 < len(todos): partes.append(cab.get((todos[i + 1], t)))
        if (m, t) not in cab and i > 0: partes.append(cab.get((todos[i - 1], t)))
        partes = [p for p in partes if p is not None]
        if not partes: continue
        df = pd.concat(partes).drop_duplicates("sensor_id")
        for r, (a, b, c, d) in REG.items():
            if not (MESES[r][0] <= m <= MESES[r][1]): continue
            k = df.lat.between(a, b) & df.lon.between(c, d)
            for s in df[k].itertuples(): filas.append((r, t, m, int(s.sensor_id), s.lat, s.lon, s.location))
L = pd.DataFrame(filas, columns=["region", "tipo", "mes", "sensor_id", "lat", "lon", "location"]); L.to_csv(D / "lista_descarga_conf.csv.gz", index=False)
print(len(L)); print(L.assign(a=L.mes.str[:4]).groupby(["region", "tipo", "a"]).sensor_id.nunique().unstack("a").to_string())
print("cabeceras que fallan:", [(m, t) for m in nuevos for t in TIPOS if (m, t) not in cab])
