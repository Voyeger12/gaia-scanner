"""Unabhängige Teilrechnungen auf alle Prozessorkerne verteilen.

Mit Threads, nicht mit Prozessen: numpy und scipy geben Pythons Sperre beim Rechnen frei, und die Sterntabelle (2 GB) muss nicht kopiert
werden. Die Reihenfolge der Ergebnisse bleibt die der Aufträge – das Ergebnis hängt nicht davon ab, wie viele Kerne rechnen."""

from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Iterable, TypeVar

E = TypeVar("E")
A = TypeVar("A")


def verteile(funktion: Callable[[A], E], auftraege: Iterable[A], arbeiter: int | None = None) -> list[E]:
    """[funktion(a) for a in auftraege], gleichzeitig gerechnet. Ein Fehler in einem Auftrag kommt beim Aufrufer an. Ein Kern bleibt frei,
    damit die Oberfläche während der Auswertung bedienbar ist."""
    liste = list(auftraege)
    n = min(arbeiter or max(1, (os.cpu_count() or 2) - 1), len(liste))
    if n <= 1:
        return [funktion(a) for a in liste]
    with ThreadPoolExecutor(n, thread_name_prefix="rechnen") as pool:
        return list(pool.map(funktion, liste))
