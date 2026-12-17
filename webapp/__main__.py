"""Startet die Web-App:  python -m webapp   (danach im Browser http://127.0.0.1:8000 öffnen)

Optionen:
  --browser        Browser automatisch öffnen, sobald der Server bereit ist
  --port 8001      anderen Port verwenden (Standard aus config.toml)
  --config DATEI   andere Konfigurationsdatei
"""

from __future__ import annotations

import sys

if sys.version_info < (3, 10):   # vor allen anderen Importen prüfen -> verständliche Meldung
    sys.exit(f"Gaia Scanner braucht Python 3.10 oder neuer (gefunden: {sys.version.split()[0]}).")

import argparse  # noqa: E402
import logging  # noqa: E402
import threading  # noqa: E402
import webbrowser  # noqa: E402
from pathlib import Path  # noqa: E402

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))   # damit 'scanner' gefunden wird, egal von wo gestartet

from scanner.konfiguration import lade_konfiguration  # noqa: E402


def main() -> None:
    import uvicorn

    from webapp.server import erstelle_app

    parser = argparse.ArgumentParser(description="Gaia-Scanner Web-Oberfläche")
    parser.add_argument("--config", default=str(PROJEKT / "konfiguration" / "config.toml"))
    parser.add_argument("--port", type=int, default=None, help="Port (Standard: aus config.toml)")
    parser.add_argument("--browser", action="store_true", help="Browser automatisch öffnen")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-7s %(message)s",
                        datefmt="%H:%M:%S")
    web = lade_konfiguration(args.config)["webapp"]
    port = args.port or int(web["port"])
    adresse = f"http://{web['host']}:{port}"
    if not (PROJEKT / "webapp" / "static" / "index.html").is_file():
        print("Hinweis: Die Oberfläche ist nicht gebaut (webapp/static fehlt). "
              "Siehe README: cd webapp/frontend && npm install && npm run build")
    print(f"\n  Gaia-Scanner läuft:  {adresse}\n  Beenden mit Strg+C\n")
    if args.browser:
        # kurz warten, bis der Server Anfragen annimmt
        threading.Timer(1.5, lambda: webbrowser.open(adresse)).start()
    uvicorn.run(erstelle_app(args.config), host=web["host"], port=port)


if __name__ == "__main__":
    main()
