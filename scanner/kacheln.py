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


# Die 12 HEALPix-Grundfelder: 0-3 Nordhimmel, 4-7 Äquator, 8-11 Südhimmel. In dieser Folge
# liegen aufeinanderfolgende Felder möglichst weit auseinander.
_GRUNDFELDER_VERTEILT = [0, 6, 8, 2, 4, 10, 1, 7, 9, 3, 5, 11]


def lade_reihenfolge(stufe: int, art: str = "verteilt") -> list[int]:
    """In welcher Reihenfolge die Kacheln geladen werden (alle genau einmal).

    "nummer"   : 0, 1, 2, … – eine Himmelsgegend nach der anderen wird lückenlos fertig
    "verteilt" : quer über den Himmel – früh ist überall etwas da, die Lücken füllen sich

    Kachelnummer = Grundfeld · 4^Stufe + Teilfeld. Beim Teilfeld werden die Ziffern zur Basis 4
    umgedreht: So wechselt zuerst das grobe Viertel, dann das feinere.
    """
    gesamt = anzahl_kacheln(stufe)
    if art == "nummer":
        return list(range(gesamt))
    if art != "verteilt":
        raise ValueError(f"Unbekannte Lade-Reihenfolge '{art}' (verteilt oder nummer).")
    je_feld = 4 ** stufe

    def umgedreht(n: int) -> int:
        ergebnis = 0
        for _ in range(stufe):
            ergebnis, n = ergebnis * 4 + n % 4, n // 4
        return ergebnis

    return [feld * je_feld + umgedreht(i) for i in range(je_feld) for feld in _GRUNDFELDER_VERTEILT]


def kachel_von(source_id: int, stufe: int) -> int:
    """In welcher Kachel liegt dieser Stern?"""
    return int(source_id) // (STUFE_12_FAKTOR * 4 ** (12 - stufe))
