"""Herkunft eines Ergebnisses: Mit welchem Code, welchen Einstellungen und welchen Daten ist es entstanden?

In der Wissenschaft Standard ("Provenienz"): Jeder Treffer soll sich später exakt nachvollziehen lassen.
Gespeichert wird das bei jeder Auswertung (flags.json), in Exporten und in den Validierungs-Berichten.
Kein Netzwerk; git wird nur lokal gefragt (fehlt git, steht "unbekannt" da).
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]

# Abschnitte der Konfiguration, die Ergebnisse der Detektoren beeinflussen
ERGEBNIS_ABSCHNITTE = ("abfrage", "infrarot", "ruwe", "geschwindigkeit", "hr_diagramm", "qualitaet", "haufen", "spektren")


@lru_cache(maxsize=1)
def code_stand() -> dict:
    """Git-Stand des Programms: Commit, ob es ungespeicherte Änderungen gibt."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=PROJEKT, capture_output=True, text=True, timeout=10).stdout.strip()
    try:
        commit = git("rev-parse", "--short", "HEAD")
        geaendert = bool(git("status", "--porcelain", "--untracked-files=no"))
        return {"commit": commit or "unbekannt", "ungespeicherte_aenderungen": geaendert}
    except (OSError, subprocess.SubprocessError):
        return {"commit": "unbekannt", "ungespeicherte_aenderungen": None}


def fingerabdruck(konfig: dict, abschnitte=ERGEBNIS_ABSCHNITTE) -> str:
    """Kurzer Prüfwert der Einstellungen: gleich = gleiche Einstellungen (Reihenfolge egal)."""
    teil = {a: konfig.get(a) for a in abschnitte if a in konfig}
    text = json.dumps(teil, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _pfad_muster(basis: Path) -> re.Pattern:
    """Pfad als Suchmuster: mit / oder \\ getrennt, Groß-/Kleinschreibung egal (Windows)."""
    teile = [re.escape(t) for t in basis.as_posix().strip("/").split("/") if t]
    anfang = "/" if basis.as_posix().startswith("/") else ""
    return re.compile(re.escape(anfang) + r"[\\/]+".join(teile), re.IGNORECASE)


def ohne_persoenliches(wert, projekt: Path = PROJEKT, heim: Path | None = None):
    """Persönliche Pfadteile entfernen, bevor ein Ergebnis gespeichert oder veröffentlicht wird.

    Pfade im Projekt werden relativ ("daten/katalog"), alles andere im Benutzerordner beginnt mit "~" –
    so steht nie der Windows-/Linux-Benutzername in einem Bericht, Export oder der Online-Demo.
    Wirkt auf Texte in beliebig verschachtelten dicts/Listen; alles andere bleibt unverändert."""
    if isinstance(wert, dict):
        return {k: ohne_persoenliches(v, projekt, heim) for k, v in wert.items()}
    if isinstance(wert, (list, tuple)):
        return [ohne_persoenliches(v, projekt, heim) for v in wert]
    if not isinstance(wert, str):
        return wert
    text = wert
    for basis, ersatz in ((projekt, "."), (heim or Path.home(), "~")):
        text = _pfad_muster(basis).sub(ersatz, text)
    if text == wert:
        return wert
    text = text.replace("\\", "/")
    return text[2:] if text.startswith("./") else text


def herkunft(konfig: dict, daten: dict | None = None) -> dict:
    """Alles zusammen für ein Ergebnis. daten: z. B. Kachelzahlen, Sternzahl, Staubquelle (Pfade ohne
    persönliche Teile, siehe ohne_persoenliches)."""
    return {"erstellt_am": datetime.now(timezone.utc).isoformat(timespec="seconds"), "code": code_stand(),
            "einstellungen": fingerabdruck(konfig), "daten": ohne_persoenliches(daten or {})}
