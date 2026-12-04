# Corrección técnica (2 dic 2026, 21:40 UTC): la descarga SC se colgó 1 h 50 min con 32 hilos esperando en sockets.
# timeout=60 de requests limita cada lectura, no la petición entera; se añade un plazo total de 120 s por fichero (lectura en trozos).
import sys, pathlib
p = pathlib.Path(sys.argv[1]); s = p.read_text(encoding="utf8")
viejo = """                    r = ses.get(u, timeout=60)
                    if r.status_code == 200: return (fecha, sid, 200, r.content if u.endswith(".gz") else __import__("gzip").compress(r.content, mtime=0))
                    if r.status_code == 404: return (fecha, sid, 404, b"")"""
nuevo = """                    t0 = time.time()
                    with ses.get(u, timeout=(15, 30), stream=True) as r:
                        if r.status_code == 404: return (fecha, sid, 404, b"")
                        if r.status_code == 200:
                            buf = bytearray()
                            for ch in r.iter_content(65536):
                                buf += ch
                                if time.time() - t0 > 120: raise TimeoutError("plazo total")
                            c = bytes(buf)
                            return (fecha, sid, 200, c if u.endswith(".gz") else __import__("gzip").compress(c, mtime=0))"""
assert s.count(viejo) == 1, "no encuentro el bloque"
p.write_text(s.replace(viejo, nuevo), encoding="utf8"); print("parcheado", p)
# Segunda corrección (2 dic 2026, decisión del IP): concurrencia de la descarga SC de 32 a 8 conexiones tras el probable bloqueo de la IP de elcano.
s = p.read_text(encoding="utf8"); s2 = s.replace("with ThreadPoolExecutor(32) as ex: res = list(ex.map(baja, [(f, s) for f in dias", "with ThreadPoolExecutor(8) as ex: res = list(ex.map(baja, [(f, s) for f in dias")
if s2 != s: p.write_text(s2, encoding="utf8"); print("concurrencia SC: 8")
