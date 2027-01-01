"""PROTOTYP (Untersuchung Paket F): Start einer installierten App. Programm nur lesen, alle Daten im Benutzerordner."""
import multiprocessing, os, sys, time
from pathlib import Path
PROGRAMM = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))

def datenordner() -> Path:
    if (o := os.environ.get("GAIA_DATEN")): return Path(o)
    if sys.platform == "win32": return Path(os.environ["LOCALAPPDATA"]) / "Gaia Scanner"
    if sys.platform == "darwin": return Path.home() / "Library/Application Support/Gaia Scanner"
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "gaia-scanner"

def main() -> None:
    multiprocessing.freeze_support()
    if getattr(sys, "frozen", False):
        # Manche Bibliotheken rufen sys.executable als "Python" auf. In der gepackten App waere das die App selbst: nie ein zweites Mal starten
        if "-c" in sys.argv[1:] or "-m" in sys.argv[1:]: os._exit(1)
    sys.path.insert(0, str(PROGRAMM)); t = time.time()
    if getattr(sys, "frozen", False):
        ob = PROGRAMM / "Library" / "bin" / "gsopenblas.dll"
        if ob.is_file(): import ctypes; ctypes.CDLL(str(ob))      # muss vor der Weiterleitung geladen sein
        from scanner.physik import galpy_c_vorbereiten; galpy_c_vorbereiten()
        import galpy.util._load_extension_libs as lib; lib._checked_openmp_issue = True   # sucht nur nach Conda-Mischungen, startet dafuer sys.executable
    if "--selbsttest" in sys.argv:      # nach der Installation, vor dem Umschalten: 0 = in Ordnung
        import faulthandler, tempfile, importlib
        if sys.platform == "win32": import ctypes; ctypes.windll.kernel32.SetErrorMode(0x8007)   # keine Fehlerfenster
        log = open(Path(tempfile.gettempdir()) / "gs_selbsttest.txt", "w", encoding="utf-8", buffering=1); faulthandler.enable(log); faulthandler.dump_traceback_later(60, exit=True, file=log); ok = False
        try:
            for m in ("ssl", "duckdb", "pyarrow", "scipy.stats", "sklearn.cluster", "astropy", "scanner.konfiguration", "scanner.physik", "webapp.server"): importlib.import_module(m); log.write(f"{time.time() - t:.1f} {m}\n")
            from scanner.physik import galpy_mit_c; from scanner.konfiguration import lade_konfiguration
            lade_konfiguration(PROGRAMM / "konfiguration" / "config.toml"); c = galpy_mit_c(); log.write(f"{time.time() - t:.1f} galpy_c {c}\n"); ok = c and not (PROGRAMM / "DEFEKT").exists()
        except BaseException as e: log.write(repr(e) + "\n")
        log.write(f"ok={ok}\n"); log.close(); os._exit(0 if ok else 1)
    d = datenordner(); k = d / "konfiguration"; k.mkdir(parents=True, exist_ok=True); import re
    # Prototyp: Vorgaben je Start neu aus dem Programm; die Trennung Vorgaben/eigene Einstellungen braucht eine Änderung in scanner/konfiguration.py
    vorgabe = (PROGRAMM / "konfiguration" / "config.toml").read_text(encoding="utf-8")
    if os.environ.get("GAIA_PROBE"): vorgabe = re.sub(r"(\[spektren\][^\[]*?\naktiv\s*=\s*)true", r"\1false", vorgabe)
    wirksam = k / "config.toml"; wirksam.write_text(vorgabe, encoding="utf-8")
    for q in (PROGRAMM / "konfiguration").glob("*.toml"):
        if q.name != "config.toml": (k / q.name).write_text(q.read_text(encoding="utf-8"), encoding="utf-8")
    os.chdir(d)                  # einige Pfade (Staubkarte) gelten ab dem aktuellen Ordner
    if os.environ.get("GAIA_PROBE"):   # Messung ohne Internet
        import socket; echt = socket.getaddrinfo
        def nur(h, *a, **k):
            if (h.decode() if isinstance(h, bytes) else h) in (None, "", "localhost", "127.0.0.1", "::1"): return echt(h, *a, **k)
            raise socket.gaierror("ohne Internet")
        socket.getaddrinfo = nur
    import uvicorn; from scanner import protokoll; protokoll.DATEI = d / "protokoll" / "gaia-scanner.log"; protokoll.einrichten("info")
    from webapp.server import erstelle_app
    app = erstelle_app(str(wirksam))
    @app.get("/api/proto")
    def proto():
        import ssl; from scanner.physik import galpy_mit_c
        return {"version": (PROGRAMM / "VERSION").read_text().strip() if (PROGRAMM / "VERSION").is_file() else "quelle", "python": sys.version.split()[0], "openssl": ssl.OPENSSL_VERSION, "galpy_c": galpy_mit_c(), "start_s": round(time.time() - t, 1), "programm": str(PROGRAMM), "daten": str(d)}
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("GAIA_PORT", "8124")), log_config=None, access_log=False)

if __name__ == "__main__":
    main()
