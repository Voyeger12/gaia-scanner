"""Sprache der Texte, die an die Oberfläche gehen (Deutsch/Englisch).

Die Sprache gilt pro Anfrage: Die Web-App setzt sie am Anfang jeder Anfrage (Parameter ?lang=…)
in eine ContextVar – so stören sich gleichzeitige Anfragen in verschiedenen Sprachen nicht, und
Hintergrund-Threads, die aus einer Anfrage starten, erben die Sprache automatisch.
Ohne Angabe: Deutsch (wie bisher).

Zweisprachige Texte sind Wörterbücher {"de": "...", "en": "..."}; text() wählt die aktuelle Sprache.
"""

from __future__ import annotations

from contextvars import ContextVar, Token
from typing import overload

SPRACHEN = ("de", "en")
STANDARD = "de"
_aktuell: ContextVar[str] = ContextVar("sprache", default=STANDARD)


def setze(sprache: str | None) -> Token:
    """Sprache für den laufenden Ablauf setzen (unbekannt -> Standard). Rückgabe für zuruecksetzen()."""
    return _aktuell.set(sprache if sprache in SPRACHEN else STANDARD)


def zuruecksetzen(token: Token) -> None:
    _aktuell.reset(token)


def aktuell() -> str:
    return _aktuell.get()


@overload
def text(zweisprachig: dict | str, **werte) -> str: ...
@overload
def text(zweisprachig: None, **werte) -> None: ...
@overload
def text(zweisprachig: dict | str | None, **werte) -> str | None: ...


def text(zweisprachig: dict | str | None, **werte) -> str | None:
    """{"de": …, "en": …} -> Text der aktuellen Sprache; {name} wird durch werte ersetzt."""
    if zweisprachig is None or isinstance(zweisprachig, str):
        return zweisprachig.format(**werte) if werte and zweisprachig else zweisprachig
    roh = zweisprachig.get(aktuell()) or zweisprachig[STANDARD]
    return roh.format(**werte) if werte else roh
