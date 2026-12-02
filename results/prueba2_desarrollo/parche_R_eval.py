"""Convierte bloque_R.py en evaluable con el protocolo congelado: región, periodos y configuraciones por variables de entorno.
CELLIA_R_REGION (stuttgart|berlin), CELLIA_R_INI, CELLIA_R_CORTE (fin del entrenamiento / inicio de la evaluación), CELLIA_R_FIN,
CELLIA_R_CONGELADO (protocolo_p2_congelado.json). Sin las variables, el comportamiento es el de la selección."""
f = "bloque_R.py"; t = open(f, encoding="utf8").read()
def rep(a, b):
    global t
    assert a in t, a[:80]; t = t.replace(a, b, 1)
rep('''REG = (48.50, 49.05, 8.80, 9.70); C0 = (48.78, 9.18)
H = pd.concat([pd.read_parquet(f"{PRO}/stuttgart/horario_pm/{a}.parquet", columns=["dev", "hora", "pm25", "excluido", "lat_pm", "lon_pm"]).query("~excluido and pm25 == pm25") for a in (2018, 2019, 2020, 2021)])''',
'''RG = os.environ.get("CELLIA_R_REGION", "stuttgart"); INI = os.environ.get("CELLIA_R_INI", "2019-01-01"); CORTE = os.environ.get("CELLIA_R_CORTE", "2021-01-01"); FIN = os.environ.get("CELLIA_R_FIN", "2022-01-01")
CONG = json.load(open(os.environ["CELLIA_R_CONGELADO"], encoding="utf8"))["R"] if os.environ.get("CELLIA_R_CONGELADO") else None
REG, C0 = {"stuttgart": ((48.50, 49.05, 8.80, 9.70), (48.78, 9.18)), "berlin": ((52.25, 52.80, 12.95, 13.85), (52.52, 13.405))}[RG]
A0, A1 = int(INI[:4]) - 1, int(FIN[:4]) - (1 if FIN[5:] == "01-01" else 0)
H = pd.concat([pd.read_parquet(f"{PRO}/{RG}/horario_pm/{a}.parquet", columns=["dev", "hora", "pm25", "excluido", "lat_pm", "lon_pm"]).query("~excluido and pm25 == pm25") for a in range(max(2017, A0), A1 + 1)])''')
rep('''H = H[H.hora >= "2019-01-01"].reset_index(drop=True); horas = pd.date_range("2019-01-01", "2021-12-31 23:00", freq="h"); nH = len(horas)''',
    '''H = H[(H.hora >= INI) & (H.hora < FIN)].reset_index(drop=True); horas = pd.date_range(INI, pd.Timestamp(FIN) - pd.Timedelta(hours=1), freq="h"); nH = len(horas)''')
rep('''tr_h = np.asarray(horas < pd.Timestamp("2021-01-01")); va_h = ~tr_h''', '''tr_h = np.asarray(horas < pd.Timestamp(CORTE)); va_h = ~tr_h''')
rep('''xy_all = np.c_[(cen[:, 1] - C0[1]) * 73.3, (cen[:, 0] - C0[0]) * 111.3]''', '''xy_all = np.c_[(cen[:, 1] - C0[1]) * 111.32 * np.cos(np.radians(C0[0])), (cen[:, 0] - C0[0]) * 111.3]   # enmienda 1: escala de la región''')
rep('''    for _, x in nod[(nod.ini >= "2020-01-01") & (nod.nh >= 24 * 14) & (nod.c >= 0)].iterrows():''', '''    for _, x in nod[(nod.ini >= (CORTE if CONG else "2020-01-01")) & (nod.ini < FIN) & (nod.nh >= 24 * 14) & (nod.c >= 0)].iterrows():''')
rep('''    for k in ((1, 2, 3, 4, 5, 6) if os.environ.get("CELLIA_R2") else (1, 2, 3)):''', '''    for k in ((1, 2, 3, 4, 5, 6) if (os.environ.get("CELLIA_R2") or CONG) else (1, 2, 3)):''')
rep('''    KS, WLS = ((2, 3, 4, 8), (2.0, 4.0, 8.0)) if os.environ.get("CELLIA_R2") else ((4, 8, 16), (0.5, 2.0))
    ORG = {(k, wl): KMeans(k, n_init=10, random_state=SEM).fit_predict(np.c_[xy_all / 10 * wl, E_all])[pobl] for k in KS for wl in WLS}''',
'''    KS, WLS = ((2, 3, 4, 8), (2.0, 4.0, 8.0)) if os.environ.get("CELLIA_R2") else ((4, 8, 16), (0.5, 2.0))
    if CONG:
        CR = {k.split("|")[1]: v for k, v in CONG.items() if k.split("|")[0] == f"res{res}"}
        claves = {(CR["E4_organo"]["k"], CR["E4_organo"]["wl"]), (CR["E5_lkc_cellia"]["org_k"], CR["E5_lkc_cellia"]["org_wl"])}
    else: claves = {(k, wl) for k in KS for wl in WLS}
    ORG = {(k, wl): KMeans(k, n_init=10, random_state=SEM).fit_predict(np.c_[xy_all / 10 * wl, E_all])[pobl] for k, wl in claves}''')
rep('''    for nom, c, f_ in SIMPLES: anota(nom, c, *eval_todo(f_(obj), f_(li)))''', '''    if CONG:   # solo las configuraciones congeladas
        FN = {"E0_region": lambda c: (lambda idx: region(idx)), "E1_idw": lambda c: (lambda idx: fill(idw(idx, c["p"], min(c["k"], P - 1)), idx)),
              "E2_kriging": lambda c: (lambda idx: fill(kriging(idx, min(c["k"], P - 1)), idx)), "E3_tejido": lambda c: (lambda idx: fill(anillo(c["anillo"], idx), idx)),
              "E4_organo": lambda c: (lambda idx: fill(organo(idx, (c["k"], c["wl"])), idx))}
        SIMPLES = [(n, CR[n], FN[n](CR[n])) for n in FN]
    for nom, c, f_ in SIMPLES: anota(nom, c, *eval_todo(f_(obj), f_(li)))''')
rep('''        for _ in range(N * 10):
            if len(vistos) >= N: break''', '''        for it_ in range(N * 10):
            if len(vistos) >= (1 if CONG else N): break''')
rep('''            cl = json.dumps(c, sort_keys=True)
            if cl in vistos: continue''', '''            if CONG: c = dict(CR[nom])
            cl = json.dumps(c, sort_keys=True)
            if cl in vistos: continue''')
open(f, "w", encoding="utf8").write(t); print("parcheado")
