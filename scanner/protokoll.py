"""Protokoll des Programms: Terminal und Datei daten/protokoll/gaia-scanner.log.

Die Datei bleibt nach einem Absturz erhalten und reicht für Fehlerberichte. Sie wächst nicht unbegrenzt (5 Dateien zu je 1 MB, die älteste
wird überschrieben) und enthält weder Zugangsdaten noch den Ordnernamen des Benutzers. Hochgeladen wird sie nie (.gitignore).
"""

from __future__ import annotations

import logging
import platform
import ssl
import sys
import threading
from logging.handlers import RotatingFileHandler
from pathlib import Path

log = logging.getLogger(__name__)
PROJEKT = Path(__file__).resolve().parents[1]
DATEI = PROJEKT / "daten" / "protokoll" / "gaia-scanner.log"
STUFEN = ("debug", "info", "warning", "error")
# Bibliotheken, die auf Stufe "debug" Tausende Zeilen ohne Nutzen schreiben
_LAUT = ("matplotlib", "urllib3", "asyncio", "PIL", "fontTools", "httpcore", "httpx", "watchfiles", "keyring", "multipart", "python_multipart")


class _EineMeldung(logging.Formatter):
    """Nur echte Meldungen beginnen am Zeilenanfang. Fortsetzungen (Fehlerspuren, Umbrüche in fremdem Text) sind eingerückt, damit fremder
    Text keine Protokollzeile vortäuschen kann; Steuerzeichen werden sichtbar statt vom Terminal ausgeführt."""

    def format(self, record: logging.LogRecord) -> str:
        zeilen = super().format(record).splitlines() or [""]
        return "\n    ".join("".join(z if z.isprintable() or z == "\t" else repr(z)[1:-1] for z in zeile) for zeile in zeilen)


class _OhnePersoenliches(_EineMeldung):
    """Für die Datei: ersetzt zusätzlich den Benutzerordner durch „~“, auch in Fehlerspuren."""

    def format(self, record: logging.LogRecord) -> str:
        from .herkunft import ohne_persoenliches
        return str(ohne_persoenliches(super().format(record)))


def einrichten(stufe: str = "info", datei: Path | None = None) -> Path | None:
    """Einmal beim Programmstart. Ohne Angabe gilt DATEI (erst hier gelesen, damit Tests sie umleiten können). Rückgabe: Pfad der Protokolldatei oder None, wenn sie sich nicht schreiben lässt."""
    wurzel = logging.getLogger()
    for alt in [h for h in wurzel.handlers if getattr(h, "_gaia_scanner", False)]:
        wurzel.removeHandler(alt)
        alt.close()
    wurzel.setLevel(stufe.upper())
    for name in _LAUT:
        logging.getLogger(name).setLevel(logging.WARNING)
    terminal = logging.StreamHandler()
    terminal.setFormatter(_EineMeldung("%(asctime)s  %(levelname)-7s %(message)s", datefmt="%H:%M:%S"))
    behandler: list[logging.Handler] = [terminal]
    ziel: Path | None = datei or DATEI
    try:
        assert ziel is not None
        ziel.parent.mkdir(parents=True, exist_ok=True)
        d = RotatingFileHandler(ziel, maxBytes=1_000_000, backupCount=4, encoding="utf-8", delay=False)
        d.setFormatter(_OhnePersoenliches("%(asctime)s %(levelname)-7s %(name)s [%(threadName)s] %(message)s"))
        behandler.append(d)
    except OSError as fehler:                 # schreibgeschützter Ordner: weiter ohne Datei
        ziel = None
        print(f"Hinweis: Protokolldatei nicht möglich ({type(fehler).__name__}).", file=sys.stderr)
    for h in behandler:
        h._gaia_scanner = True  # type: ignore[attr-defined]
        wurzel.addHandler(h)
    _fange_abstuerze()
    log.info("Start: Python %s, %s, %s %s, Protokollstufe %s", platform.python_version(), ssl.OPENSSL_VERSION, platform.system(), platform.release(), stufe)
    return ziel


def _fange_abstuerze() -> None:
    """Unbehandelte Fehler landen auch in der Datei, nicht nur im Terminal, das sich vielleicht gerade schließt."""
    log = logging.getLogger("absturz")

    def haupt(art, wert, spur) -> None:
        if issubclass(art, KeyboardInterrupt):
            sys.__excepthook__(art, wert, spur)
        else:
            log.critical("Unbehandelter Fehler", exc_info=(art, wert, spur))

    def faden(a: threading.ExceptHookArgs) -> None:
        if a.exc_value is not None and not issubclass(a.exc_type, SystemExit):
            log.critical("Unbehandelter Fehler im Thread %s", a.thread.name if a.thread else "?", exc_info=(a.exc_type, a.exc_value, a.exc_traceback))
    sys.excepthook = haupt
    threading.excepthook = faden
