"""Die echte App mit leerem Datenordner, ohne Zugangsdaten und ohne Internet – für Browsertests und zum Ausprobieren.

    python -m tests.probe_app --port 8124        (Datenordner ist ein Wegwerf-Ordner und wird beim Beenden gelöscht)

Künstliche Sterne erzeugt der Knopf „Demo“. Eigene Kataloge, Zugangsdaten und Prüfliste bleiben unberührt."""

from __future__ import annotations

import argparse
import socket
import tempfile
from pathlib import Path

LOKAL = (None, "", "localhost", "127.0.0.1", "::1")


def ohne_internet() -> None:
    echt = socket.getaddrinfo

    def nur_lokal(host, *args, **kwargs):
        if (host.decode() if isinstance(host, bytes) else host) in LOKAL:
            return echt(host, *args, **kwargs)
        raise socket.gaierror(f"Probe-App läuft ohne Internet ({host})")
    socket.getaddrinfo = nur_lokal


def main() -> None:
    import uvicorn

    from tests.test_webapp import PROJEKT, ohne_echte_daten
    from webapp.server import erstelle_app
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    p.add_argument("--port", type=int, default=8124)
    a = p.parse_args()
    ohne_internet()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as ordner:
        datei = Path(ordner) / "config.toml"
        vorlage = (PROJEKT / "konfiguration" / "config.toml").read_text(encoding="utf-8")
        datei.write_text(ohne_echte_daten(vorlage, Path(ordner)), encoding="utf-8")
        uvicorn.run(erstelle_app(str(datei)), host="127.0.0.1", port=a.port, log_level="warning")


if __name__ == "__main__":
    main()
