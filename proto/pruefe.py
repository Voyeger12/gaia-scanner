"""Startet eine installierte App, rechnet die künstlichen Sterne durch und vergleicht mit dem Lauf aus dem Quelltext."""
import hashlib, json, os, subprocess, sys, time, urllib.request as u
from pathlib import Path
name, daten, *befehl = sys.argv[1:]; port = "8124"; B = f"http://127.0.0.1:{port}"; env = {**os.environ, "GAIA_PROBE": "1", "GAIA_DATEN": daten, "GAIA_PORT": port}; sag = lambda *x: print("MESSUNG", name, *x, flush=True)
def h(p, m="GET", t=300): return json.load(u.urlopen(u.Request(B + p, method=m), timeout=t))
t = time.time(); p = subprocess.Popen(befehl, env=env, stdout=open(f"aus_{name}.txt", "w+b"), stderr=subprocess.STDOUT)
for _ in range(120):
    try: i = h("/api/proto", t=60); break
    except Exception:
        if p.poll() is not None: sag("ABGESTÜRZT", Path(f"aus_{name}.txt").read_text(errors="replace")[-1500:].replace("\n", " / ")); sys.exit(0)
        time.sleep(1)
else: sag("KEINE ANTWORT"); p.kill(); sys.exit(0)
sag("läuft nach", round(time.time() - t, 1), "s", i); h("/api/galaxis/demo", "POST")
for _ in range(150):
    if h("/api/galaxis/status")["demo_status"] not in ("laeuft", "rechnet", "wartet"): break
    time.sleep(1)
a = h("/api/galaxis/auswerten?quelle=demo", "POST")["auswertung"]; import duckdb
f = next(Path(daten).rglob("katalog_demo/flags.parquet")).as_posix(); z = duckdb.connect().execute(f"select source_id, flags, round(p_schnell,6), round(hr_z,6) from '{f}' order by 1").fetchall(); s = hashlib.sha256(repr(z).encode()).hexdigest()[:16]
star = next(r[0] for r in z if r[1]); h(f"/api/galaxis/bahn/{star}?quelle=demo")
for _ in range(120):
    b = h(f"/api/galaxis/bahn/{star}?quelle=demo", t=60)
    if b.get("status") == "fehler" or (b.get("status") == "fertig" and b.get("faecher_status") != "rechnet"): break
    time.sleep(1)
sag("Treffer", a["treffer"], "fehlgeschlagen", a["fehlgeschlagen"], "Prüfwert", s, "Bahn", b.get("status"), b.get("faecher_status"), b.get("rperi_kpc"), b.get("rapo_kpc"), "Fächer s", b.get("faecher_zeit_s"), b.get("meldung", "")[:200])
v = Path("vergleich.json")
if name == "quelle": v.write_text(json.dumps([s, a["treffer"], b.get("rperi_kpc")]))
elif v.exists(): r = json.loads(v.read_text()); sag("GLEICH mit Quelltext:", r[0] == s, r[1] == a["treffer"], r[2] == b.get("rperi_kpc"))
if "--laufen-lassen" not in os.environ.get("PRUEF", ""): p.terminate()
