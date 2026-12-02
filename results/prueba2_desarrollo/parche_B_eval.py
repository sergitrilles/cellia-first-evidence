"""bloque_B.py → evaluable con el protocolo congelado (variables CELLIA_B_*). Sin ellas, comportamiento de la selección."""
f = "bloque_B.py"; t = open(f, encoding="utf8").read()
def rep(a, b):
    global t
    assert a in t, a[:80]; t = t.replace(a, b, 1)
rep('''RAIZ, OUT, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(OUT, exist_ok=True); SEM = 3000''',
    '''RAIZ, OUT, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(OUT, exist_ok=True)
RG = os.environ.get("CELLIA_B_REGION", "stuttgart"); INI = os.environ.get("CELLIA_B_INI", "2019-01-01"); CORTE = os.environ.get("CELLIA_B_CORTE", "2021-01-01"); FIN = os.environ.get("CELLIA_B_FIN", "2022-01-01")
SEM = int(os.environ.get("CELLIA_B_SEMILLA", "3000")); CONG = json.load(open(os.environ["CELLIA_B_CONGELADO"], encoding="utf8"))["B_deteccion"] if os.environ.get("CELLIA_B_CONGELADO") else None
CJ = {"stuttgart": "sel_stuttgart" if not CONG else "ev_stuttgart", "berlin": "ev_berlin"}[RG]''')
rep('''horas = pd.date_range("2019-01-01", "2021-12-31 23:00", freq="h"); nH = len(horas); nD = nH // 24''', '''horas = pd.date_range(INI, pd.Timestamp(FIN) - pd.Timedelta(hours=1), freq="h"); nH = len(horas); nD = nH // 24''')
rep('''H = pd.concat([pd.read_parquet(f"{PRO}/stuttgart/horario_pm/{a}.parquet", columns=["dev", "hora", "temp", "hum", "excluido", "lat_pm", "lon_pm"]).query("~excluido and temp == temp") for a in (2019, 2020, 2021)])''',
    '''H = pd.concat([pd.read_parquet(f"{PRO}/{RG}/horario_pm/{a}.parquet", columns=["dev", "hora", "temp", "hum", "excluido", "lat_pm", "lon_pm"]).query("~excluido and temp == temp") for a in range(int(INI[:4]), int(FIN[:4]))])''')
rep('''xy = np.c_[(pos.lon.values - 9.18) * 73.3, (pos.lat.values - 48.78) * 111.3]''', '''la_m, lo_m = float(np.median(pos.lat)), float(np.median(pos.lon)); xy = np.c_[(pos.lon.values - lo_m) * 111.32 * np.cos(np.radians(la_m)), (pos.lat.values - la_m) * 111.3]   # enmienda 1''')
rep('''dw = pd.read_parquet(f"{PRO}/stuttgart/dwd_horario.parquet")''', '''dw = pd.read_parquet(f"{PRO}/{RG}/dwd_horario.parquet")''')
rep('''cerca = dpos.index.values[np.argmin(np.hypot((pos.lat.values[:, None] - dpos.lat.values[None]) * 111.3, (pos.lon.values[:, None] - dpos.lon.values[None]) * 73.3), 1)]''',
    '''cerca = dpos.index.values[np.argmin(np.hypot((pos.lat.values[:, None] - dpos.lat.values[None]) * 111.3, (pos.lon.values[:, None] - dpos.lon.values[None]) * 111.32 * np.cos(np.radians(la_m))), 1)]''')
rep('''dias = pd.date_range("2019-01-01", periods=nD); tr_d = np.asarray(dias < "2021-01-01"); va_d = ~tr_d''', '''dias = pd.date_range(INI, periods=nD); tr_d = np.asarray(dias < CORTE); va_d = ~tr_d''')
rep('''disp = pd.read_parquet(f"{PRO}/sel_stuttgart/dispositivos.parquet").set_index("dev").reindex(devs)''', '''disp = pd.read_parquet(f"{PRO}/{CJ}/dispositivos.parquet").set_index("dev").reindex(devs)''')
rep('''    combos = [dict(zip(sp, v)) for v in __import__("itertools").product(*sp.values())]; rngc.shuffle(combos)''',
    '''    combos = [dict(zip(sp, v)) for v in __import__("itertools").product(*sp.values())]; rngc.shuffle(combos)
    if CONG: combos = [{k: (tuple(v) if isinstance(v, list) else v) for k, v in CONG[fam].items()}]   # solo la configuración congelada''')
open(f, "w", encoding="utf8").write(t); print("parcheado")
