"""Herkunft eines Ergebnisses: Mit welchem Code, welchen Einstellungen und welchen Daten ist es entstanden?

In der Wissenschaft Standard ("Provenienz"): Jeder Treffer soll sich später exakt nachvollziehen lassen.
Gespeichert wird das bei jeder Auswertung (flags.json), in Exporten und in den Validierungs-Berichten.
Kein Netzwerk; git wird nur lokal gefragt (fehlt git, steht "unbekannt" da).
"""

from __future__ import annotations

import hashlib
import json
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


def herkunft(konfig: dict, daten: dict | None = None) -> dict:
    """Alles zusammen für ein Ergebnis. daten: z. B. Kachelzahlen, Sternzahl, Staubquelle."""
    return {"erstellt_am": datetime.now(timezone.utc).isoformat(timespec="seconds"), "code": code_stand(),
            "einstellungen": fingerabdruck(konfig), "daten": daten or {}}
