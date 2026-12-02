"""Himmels-Kacheln über die Gaia-source_id (reine Rechnung, kein Netzwerk).

Trick aus der Gaia-Dokumentation: In jeder source_id steckt die Himmelsposition.
    HEALPix-Index (Stufe 12) = source_id // 2^35
HEALPix teilt die Kugel in gleich große Flächen: Stufe N hat 12 · 4^N Kacheln.
Eine Kachel der Stufe N ist deshalb einfach ein ZAHLENBEREICH von source_ids:
    source_id BETWEEN k · F  AND  (k+1) · F − 1     mit  F = 2^35 · 4^(12−N)
Solche Bereichs-Abfragen beantwortet das Gaia-Archiv sehr schnell.
"""

from __future__ import annotations

STUFE_12_FAKTOR = 2 ** 35


def anzahl_kacheln(stufe: int) -> int:
    """Stufe 0 -> 12 Kacheln, Stufe 1 -> 48, Stufe 2 -> 192, Stufe 3 -> 768 …"""
    if not 0 <= stufe <= 12:
        raise ValueError("HEALPix-Stufe muss zwischen 0 und 12 liegen.")
    return 12 * 4 ** stufe


def kachel_bereich(stufe: int, kachel: int) -> tuple[int, int]:
    """Kleinste und größte source_id der Kachel (beide einschließlich)."""
    if not 0 <= kachel < anzahl_kacheln(stufe):
        raise ValueError(f"Kachel {kachel} gibt es auf Stufe {stufe} nicht.")
    faktor = STUFE_12_FAKTOR * 4 ** (12 - stufe)
    return kachel * faktor, (kachel + 1) * faktor - 1


def kachel_von(source_id: int, stufe: int) -> int:
    """In welcher Kachel liegt dieser Stern?"""
    return int(source_id) // (STUFE_12_FAKTOR * 4 ** (12 - stufe))
