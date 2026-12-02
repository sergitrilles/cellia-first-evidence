"""fl_C.py y fl_C24.py → evaluables con el protocolo congelado (CELLIA_C_REGION, CELLIA_C_INI, CELLIA_C_CORTE, CELLIA_C_FIN, CELLIA_C_CONGELADO)."""
import re
for f, clave, ini0, fin0, corte0 in (("fl_C.py", "C_1h", "2019-01-01", "2021-12-31 23:00", "2021-01-01"), ("fl_C24.py", "C_24h_icon", "2024-01-19", "2024-12-31 23:00", "2024-09-01")):
    t = open(f, encoding="utf8").read()
    def rep(a, b):
        global t
        assert a in t, (f, a[:70]); t = t.replace(a, b, 1)
    rep(f'''horas = pd.date_range("{ini0}", "{fin0}", freq="h"); nH = len(horas)''',
        f'''RG = os.environ.get("CELLIA_C_REGION", "stuttgart"); CI = os.environ.get("CELLIA_C_INI", "{ini0}"); CC = os.environ.get("CELLIA_C_CORTE", "{corte0}"); CF = os.environ.get("CELLIA_C_FIN", "{fin0}")
CONG = json.load(open(os.environ["CELLIA_C_CONGELADO"], encoding="utf8"))["{clave}"] if os.environ.get("CELLIA_C_CONGELADO") else None
horas = pd.date_range(CI, CF, freq="h"); nH = len(horas)''')
    t = re.sub(r'for a in \((20\d\d,? ?)+\)\]\)', 'for a in range(int(CI[:4]), int(CF[:4]) + 1)])', t, count=1)
    rep('f"{PRO}/stuttgart/horario_pm/{a}.parquet"', 'f"{PRO}/{RG}/horario_pm/{a}.parquet"')
    rep('''xyA = np.c_[(cob.lon.values - 9.18) * 73.3, (cob.lat.values - 48.78) * 111.3]''', '''la_m, lo_m = float(cob.lat.median()), float(cob.lon.median()); xyA = np.c_[(cob.lon.values - lo_m) * 111.32 * np.cos(np.radians(la_m)), (cob.lat.values - la_m) * 111.3]   # enmienda 1''')
    rep('f"{PRO}/stuttgart/dwd_horario.parquet"', 'f"{PRO}/{RG}/dwd_horario.parquet"')
    rep('f"{PRO}/sel_stuttgart/dispositivos.parquet"', 'f"{PRO}/{"sel_stuttgart" if not CONG else "ev_" + RG}/dispositivos.parquet"')
    rep(f'''"val": horas[idx] >= pd.Timestamp("{corte0}")''', '''"val": horas[idx] >= pd.Timestamp(CC)''')
    if f == "fl_C24.py": rep('f"{RAIZ}/data_p2/raw/icon/stuttgart_celda_', 'f"{RAIZ}/data_p2/raw/icon/{RG}_celda_')
    rep('''rng = np.random.default_rng(SEM); filas = []''', '''rng = np.random.default_rng(SEM); filas = []
if CONG:   # EVALUACIÓN: solo las configuraciones congeladas, 3 semillas
    for clv, c in sorted(CONG.items()):
        conj, est, mod = clv.split("|")
        for s in range(3):
            t0_ = time.time(); r, mae, byt = evalua(est, mod, conj, c, SEM + 100 * s)
            filas.append(dict(conj=conj, estrategia=est, modelo=mod, semilla=s, config=json.dumps(c, sort_keys=True), mae=mae, bytes=byt, seg=time.time() - t0_, **r))
            L("congelado", conj, est, mod, s, f"mae={mae:.4f}"); pd.DataFrame(filas).to_csv(f"{OUT}/eval_C.csv", index=False)
    L("FIN"); sys.exit(0)''')
    open(f, "w", encoding="utf8").write(t); print(f, "parcheado")
