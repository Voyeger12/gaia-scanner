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
    multiprocessing.freeze_support(); sys.path.insert(0, str(PROGRAMM)); t = time.time()
    d = datenordner(); (d / "konfiguration").mkdir(parents=True, exist_ok=True); eigene = d / "konfiguration" / "config.toml"
    if not eigene.exists():      # nur Abweichungen; die Vorgaben bleiben beim Programm und werden mit ihm ersetzt
        eigene.write_text("# Eigene Einstellungen\n", encoding="utf-8")
    wirksam = d / "konfiguration" / "wirksam.toml"
    wirksam.write_text(f'basis = "{(PROGRAMM / "konfiguration" / "config.toml").as_posix()}"\ngrundordner = ".."\n' + ('[spektren]\naktiv = false\n' if os.environ.get("GAIA_PROBE") else ""), encoding="utf-8")
    for n in ("config_dr3.toml",):
        q = PROGRAMM / "konfiguration" / n
        if q.is_file(): (d / "konfiguration" / n).write_text(q.read_text(encoding="utf-8").replace('basis = "config.toml"', f'basis = "{(PROGRAMM / "konfiguration" / "config.toml").as_posix()}"'), encoding="utf-8")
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
