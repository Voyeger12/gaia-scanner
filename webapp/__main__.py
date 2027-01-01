"""Startet die Web-App:  python -m webapp   (danach im Browser http://127.0.0.1:8000 öffnen)

Optionen:
  --browser        Browser automatisch öffnen, sobald der Server bereit ist
  --port 8001      anderen Port verwenden (Standard aus config.toml)
  --config DATEI   andere Konfigurationsdatei
  --stufe debug    ausführliches Protokoll (Standard: info); Datei: daten/protokoll/gaia-scanner.log
                   dazu die technische API-Dokumentation unter /docs (lädt Skripte aus dem Internet)
"""

from __future__ import annotations

import sys

if sys.version_info < (3, 13):   # vor allen anderen Importen prüfen -> verständliche Meldung
    sys.exit(f"Gaia Scanner braucht Python 3.13 oder neuer (gefunden: {sys.version.split()[0]}).")

import argparse
import threading
import webbrowser
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))   # damit 'scanner' gefunden wird, egal von wo gestartet

from scanner import laufzeit, protokoll  # noqa: E402
from scanner.konfiguration import lade_konfiguration  # noqa: E402


def main() -> None:
    import uvicorn

    from webapp.server import erstelle_app

    parser = argparse.ArgumentParser(description="Gaia-Scanner Web-Oberfläche")
    parser.add_argument("--config", default=str(PROJEKT / "konfiguration" / "config.toml"))
    parser.add_argument("--port", type=int, default=None, help="Port (Standard: aus config.toml)")
    parser.add_argument("--browser", action="store_true", help="Browser automatisch öffnen")
    parser.add_argument("--stufe", choices=protokoll.STUFEN, default="info", help="wie ausführlich das Protokoll ist (Standard: info)")
    args = parser.parse_args()

    datei = protokoll.einrichten(args.stufe)
    for hinweis in laufzeit.hinweise():
        print(f"\n  Achtung: {hinweis} Bitte Python erneuern: https://www.python.org/downloads/")
        protokoll.log.warning(hinweis)
    web = lade_konfiguration(args.config)["webapp"]
    port = args.port or int(web["port"])
    adresse = f"http://{web['host']}:{port}"
    if not (PROJEKT / "webapp" / "static" / "index.html").is_file():
        print("Hinweis: Die Oberfläche ist nicht gebaut (webapp/static fehlt). "
              "Siehe README: cd webapp/frontend && npm install && npm run build")
    print(f"\n  Gaia-Scanner läuft:  {adresse}\n  Protokoll:           {datei or 'nur hier im Terminal'}\n  Beenden mit Strg+C\n", flush=True)
    if args.browser:
        # kurz warten, bis der Server Anfragen annimmt
        threading.Timer(1.5, lambda: webbrowser.open(adresse)).start()
    # log_config=None: uvicorn schreibt in dasselbe Protokoll. Einzelne Anfragen meldet webapp/zeitmessung.py (langsame immer, alle mit --stufe debug)
    uvicorn.run(erstelle_app(args.config, api_doku=args.stufe == "debug"), host=web["host"], port=port, log_config=None, access_log=False)


if __name__ == "__main__":
    main()
