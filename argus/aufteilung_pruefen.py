"""Wer darf wen lernen, und ist der eingefrorene Stand unverändert? Braucht nur numpy und läuft darum in beiden Umgebungen."""

import hashlib
import json
from pathlib import Path

import numpy as np

ANZAHL, SCHLUSS, GESPERRT = 5, 5, 6


def lernzeilen(teil: np.ndarray, gruppe: int) -> np.ndarray:
    """Die vier anderen Sterngruppen. Nie die eigene, nie Schlusssterne oder deren Verwandte."""
    z = np.flatnonzero((teil < ANZAHL) & (teil != gruppe))
    if np.isin(teil[z], [gruppe, SCHLUSS, GESPERRT]).any():
        raise RuntimeError("Verbotene Sterne unter den Lernsternen")
    return z


def eigene_zeilen(teil: np.ndarray, gruppe: int) -> np.ndarray:
    """Die Sterne, die nur die Netze dieser Gruppe beurteilen dürfen."""
    return np.flatnonzero(teil == gruppe)


def pruefsumme(datei: Path) -> str:
    h = hashlib.sha256()
    with datei.open("rb") as f:
        while block := f.read(1 << 24):
            h.update(block)
    return h.hexdigest()


def pruefe_eingefroren(stand: Path) -> None:
    """Bricht ab, wenn es keinen eingefrorenen Stand gibt oder sich seitdem irgendeine Datei geändert hat."""
    if not stand.exists():
        raise SystemExit("Argus 1.0 ist noch nicht eingefroren (python -m argus.schluss einfrieren).")
    anders = [n for n, summe in json.loads(stand.read_text(encoding="utf-8"))["sha256"].items() if not Path(n).exists() or pruefsumme(Path(n)) != summe]
    if anders:
        raise SystemExit(f"Seit dem Einfrieren geändert: {anders}. Die Schlussprüfung ist gesperrt.")
