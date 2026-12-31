"""Dateien lesen und ersetzen, während andere Threads oder Programme dasselbe tun.

Windows sperrt eine Datei für einen Augenblick, wenn sie ersetzt wird, und verweigert das Ersetzen, solange jemand liest. Beides ist
kein Fehler, sondern nach Millisekunden vorbei. Ohne zweiten Versuch brach dabei eine Kartenabfrage oder die Pflege des Katalogs ab
(PermissionError, WinError 32), wenn gleichzeitig ein Download Kacheln schrieb.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import TYPE_CHECKING, Callable, TypeVar

if TYPE_CHECKING:
    import pandas as pd

T = TypeVar("T")


def geduldig(funktion: Callable[..., T], *args, versuche: int = 8, **kwargs) -> T:
    """funktion(*args, **kwargs); bei gesperrter Datei kurz warten und wiederholen (8 Versuche: höchstens 1,4 s).
    Bleibt sie gesperrt, kommt der ursprüngliche Fehler. Alle anderen Fehler gehen sofort weiter."""
    for versuch in range(1, versuche):
        try:
            return funktion(*args, **kwargs)
        except PermissionError:
            time.sleep(0.05 * versuch)
    return funktion(*args, **kwargs)


def ersetze(neu: Path, ziel: Path) -> None:
    """Fertige Hilfsdatei an die Stelle von ziel setzen. Wartet länger als beim Lesen (höchstens 10 s): Eine Abfrage darf zu Ende lesen."""
    geduldig(neu.replace, ziel, versuche=21)


def _hilfsdatei(ziel: Path) -> Path:
    ziel.parent.mkdir(parents=True, exist_ok=True)
    return ziel.with_name(ziel.name + ".tmp")


def schreibe_tabelle(df: pd.DataFrame, ziel: Path) -> None:
    """Parquet erst vollständig in eine Hilfsdatei, dann umbenennen ("atomar"): Wer gleichzeitig liest, sieht die alte oder die neue
    Datei, nie eine halbe; nach einem Absturz bleibt keine kaputte Datei zurück."""
    tmp = _hilfsdatei(ziel)
    df.to_parquet(tmp, index=False)
    ersetze(tmp, ziel)


def schreibe_text(text: str, ziel: Path) -> None:
    """Wie schreibe_tabelle, für Textdateien (UTF-8)."""
    tmp = _hilfsdatei(ziel)
    tmp.write_text(text, encoding="utf-8")
    ersetze(tmp, ziel)
