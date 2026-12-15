"""Gegenprobe mit bekannten Objekten aus der Fachliteratur (goldstandard.toml) – reine Rechnung.

Für jedes Objekt: Ist es im Katalog? Schlägt der erwartete Detektor an ("gefunden"/"verpasst")? Schlägt einer
an, der NICHT anschlagen darf ("Fehlalarm")? Dazu die Gegenprobe für den RUWE-Detektor mit Gaias eigenen
Bahnlösungen (astrometrisch nachgewiesenes Wackeln). Die Namen übersetzt archiv.frage_sesame in Gaia-Nummern.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .konfiguration import lade_toml


def lade_liste(pfad: str | Path) -> list[dict]:
    """Objekte aus goldstandard.toml (name, erwartet, nicht, quelle)."""
    return [{"name": o["name"], "erwartet": list(o.get("erwartet", [])), "nicht": list(o.get("nicht", [])),
             "quelle": o.get("quelle", "")} for o in lade_toml(pfad).get("objekt", [])]


def bewerte(objekte: list[dict], im_katalog: set[int], treffer: dict[str, set[int]]) -> pd.DataFrame:
    """Eine Zeile je (Objekt, Detektor-Erwartung).

    objekte: wie lade_liste, zusätzlich "nummer" (Nummer im Katalog; None = Name nicht aufgelöst, 0 = nicht geladen).
    treffer: Detektorname -> Nummern der gemeldeten Sterne.
    status: "gefunden" | "verpasst" | "richtig still" | "Fehlalarm" | "nicht im Katalog" | "nicht aufgelöst"
    """
    zeilen = []
    for o in objekte:
        for art, detektoren in (("erwartet", o["erwartet"]), ("nicht", o["nicht"])):
            for d in detektoren:
                if o.get("nummer") is None:
                    status = "nicht aufgelöst"
                elif int(o["nummer"]) not in im_katalog:
                    status = "nicht im Katalog"
                else:
                    hit = int(o["nummer"]) in treffer.get(d, set())
                    status = ("gefunden" if hit else "verpasst") if art == "erwartet" else ("Fehlalarm" if hit else "richtig still")
                zeilen.append({"name": o["name"], "nummer": str(o["nummer"]) if o.get("nummer") else None, "detektor": d, "art": art, "status": status,
                               "quelle": o["quelle"]})
    return pd.DataFrame(zeilen, columns=["name", "nummer", "detektor", "art", "status", "quelle"])


def zusammenfassung(tabelle: pd.DataFrame) -> dict:
    """Je Detektor: gefunden/geprüft (nur Objekte im Katalog) und Fehlalarme bei den Gegenproben."""
    ergebnis = {}
    for d, teil in tabelle.groupby("detektor"):
        erwartet = teil[teil["art"] == "erwartet"]
        geprueft = erwartet[erwartet["status"].isin(["gefunden", "verpasst"])]
        gegen = teil[(teil["art"] == "nicht") & teil["status"].isin(["Fehlalarm", "richtig still"])]
        ergebnis[d] = {"gefunden": int((geprueft["status"] == "gefunden").sum()), "geprueft": int(len(geprueft)),
                       "fehlalarme": int((gegen["status"] == "Fehlalarm").sum()), "gegenproben": int(len(gegen)),
                       "nicht_im_katalog": int(erwartet["status"].isin(["nicht im Katalog", "nicht aufgelöst"]).sum())}
    return ergebnis


def bahn_gegenprobe(nss_ids, im_katalog: set[int], ruwe_treffer: set[int], hoehe: dict[int, float] | None = None,
                    heller_begleiter_mag: float = 0.3) -> dict:
    """Wie viele Sterne mit Gaia-Bahnlösung meldet der RUWE-Detektor? Aufgeteilt nach Lage zur Hauptreihe:
    über der Hauptreihe (heller Begleiter) meldet er bewusst nichts – dort zählt die Quote nicht."""
    ids = {int(i) for i in nss_ids} & im_katalog
    hoehe = hoehe or {}
    ueber = {i for i in ids if hoehe.get(i, np.nan) < -heller_begleiter_mag}
    rest = ids - ueber
    gefunden = rest & ruwe_treffer
    return {"im_katalog": len(ids), "ueber_hauptreihe": len(ueber), "geprueft": len(rest), "gefunden": len(gefunden),
            "quote": (len(gefunden) / len(rest)) if rest else None}
