"""Datenlage eines Ergebnisses: Worauf beruht es, was fehlte, und was bedeutet das für die Aussage?

Drei Zustände (docs/entscheidungen.md, E12):
  vollstaendig       alles da, was diese Auswertung braucht
  unvollstaendig     sinnvoll auswertbar, aber mit eingeschränkter Grundlage
  nicht_auswertbar   eine wesentliche Voraussetzung fehlt; es gibt dann bewusst kein Ergebnis

Festgestellt wird das nur hier und in katalog.Katalog.datenlage. Das Wörterbuch wird am Ergebnis gespeichert; Oberfläche, Berichte und
Exporte zeigen genau dieses. Ein gespeichertes Ergebnis behält seinen Zustand, auch wenn die fehlenden Daten später wieder da sind.
Texte stehen in beiden Sprachen darin, damit sie auch ohne das Programm lesbar bleiben.
"""

from __future__ import annotations

from datetime import datetime, timezone

from . import sprache

VOLLSTAENDIG, UNVOLLSTAENDIG, NICHT_AUSWERTBAR = "vollstaendig", "unvollstaendig", "nicht_auswertbar"
TITEL = {VOLLSTAENDIG: {"de": "Vollständige Datengrundlage", "en": "Complete data basis"},
         UNVOLLSTAENDIG: {"de": "Unvollständige Datengrundlage", "en": "Incomplete data basis"},
         NICHT_AUSWERTBAR: {"de": "Nicht auswertbar", "en": "Cannot be evaluated"}}
# Zusatz im Dateinamen, in beiden Sprachen: Wer nur die Tabelle bekommt, soll es auch sehen
DATEI_ZUSATZ = {VOLLSTAENDIG: "", UNVOLLSTAENDIG: "_UNVOLLSTAENDIG_INCOMPLETE", NICHT_AUSWERTBAR: "_NICHT-AUSWERTBAR_NOT-EVALUABLE"}
UNBEKANNT = {"de": "Auswirkung unbekannt: Wie stark das Ergebnis abweicht, lässt sich ohne die fehlenden Daten nicht sagen.",
             "en": "Effect unknown: without the missing data it cannot be said how much the result deviates."}


class NichtAuswertbar(ValueError):
    """Kontrollierter Abbruch: Eine wesentliche Voraussetzung fehlt. Der Text nennt sie in der Sprache der Anfrage."""

    def __init__(self, lage: dict) -> None:
        self.lage = lage
        super().__init__(als_text(lage))


def grund(art: str, de: str, en: str, auswirkung: dict | None = None, wesentlich: bool = False, **angaben) -> dict:
    """Was fehlt und warum. auswirkung: bekannte Folge (de/en) oder None = unbekannt. wesentlich: ohne das kein Ergebnis."""
    return {"art": art, "text": {"de": de, "en": en}, "auswirkung": auswirkung or UNBEKANNT, "auswirkung_bekannt": auswirkung is not None,
            "wesentlich": wesentlich, **angaben}


def feststellen(gruende: list[dict]) -> dict:
    zustand = NICHT_AUSWERTBAR if any(g["wesentlich"] for g in gruende) else UNVOLLSTAENDIG if gruende else VOLLSTAENDIG
    return {"zustand": zustand, "gruende": gruende, "festgestellt_am": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def verlange_auswertbar(lage: dict) -> dict:
    if lage["zustand"] == NICHT_AUSWERTBAR:
        raise NichtAuswertbar(lage)
    return lage


def aus_detektoren(fehlgeschlagen: dict[str, str]) -> list[dict]:
    """Detektoren, die mit einem Fehler abgebrochen sind: „0 Treffer“ hieße dort nicht „nichts gefunden“."""
    return [grund("detektor_ausgefallen", f"Der Detektor „{name}“ ist ausgefallen ({fehler}).", f"The detector “{name}” failed ({fehler}).",
                  {"de": "Seine Treffer fehlen ganz; auch „von mehreren Suchen gemeldet“ und die gemeinsame Fehlerkontrolle sind ohne ihn gerechnet.",
                   "en": "Its hits are missing entirely; “reported by several searches” and the joint error control were computed without it."}, detektor=name)
            for name, fehler in fehlgeschlagen.items()]


def lokalisiert(lage: dict) -> dict:
    """Für die Oberfläche: dieselbe Datenlage mit Texten in der Sprache der Anfrage."""
    return {**lage, "titel": sprache.text(TITEL[lage["zustand"]]),
            "gruende": [{**g, "text": sprache.text(g["text"]), "auswirkung": sprache.text(g["auswirkung"])} for g in lage["gruende"]]}


def als_text(lage: dict, sprachen: tuple[str, ...] | None = None, vorsatz: str = "") -> str:
    """Klartext für Meldungen, Berichte und die Textdatei im Export. Ohne sprachen: die Sprache der Anfrage."""
    teile = []
    for s in sprachen or (sprache.aktuell(),):
        zeilen = [TITEL[lage["zustand"]][s] + (":" if lage["gruende"] else ".")]
        zeilen += [f"{vorsatz}{g['text'][s]} {g['auswirkung'][s]}" for g in lage["gruende"]]
        teile.append("\n".join(zeilen))
    return "\n\n".join(teile)
