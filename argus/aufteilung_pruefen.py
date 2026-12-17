"""Wer darf wen lernen? Einzige Stelle mit dieser Regel; braucht nur numpy und läuft darum in beiden Umgebungen."""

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
