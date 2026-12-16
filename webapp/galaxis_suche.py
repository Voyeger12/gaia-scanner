"""Galaxis-Dienst, Teil Suche: Gaia-Nummer, Objektname, Planet, SIMBAD.

Als Mixin in GalaxisDienst eingebunden (webapp/galaxis.py).
"""

from __future__ import annotations

import logging
from typing import Callable

import numpy as np

from scanner import archiv, sprache
from scanner.katalog import Katalog

from .galaxis_download import _z

log = logging.getLogger(__name__)


class SucheMixin:
    # Was dieser Teil vom GalaxisDienst benutzt (dort angelegt) – nur für die Typprüfung angegeben
    konfig: dict
    _quelle: Callable[[str], str]
    katalog: Callable[[str], Katalog]
    objekte: Callable[[], dict]

    def suche(self, quelle: str, text: str) -> dict:
        """Reihenfolge: Gaia-Nummer -> Objektname -> Planet -> SIMBAD."""
        text = text.strip()
        if not text:
            return {"gefunden": False, "meldung": sprache.text(_z("Bitte einen Namen oder eine Nummer eingeben.", "Please enter a name or an ID."))}
        katalog = self.katalog(quelle)
        if text.isascii() and text.isdigit():
            if len(text) > 19 or int(text) >= 2 ** 63:
                return {"gefunden": False, "meldung": sprache.text(_z("Gaia-Nummern haben höchstens 19 Stellen – bitte die Nummer prüfen.",
                                                                     "Gaia IDs have at most 19 digits – please check the number."))}
            if katalog.stern(int(text)) is not None:
                return {"gefunden": True, "art": "stern", "source_id": text}
            treffer = katalog.zuordnung_dr3([int(text)])            # DR3-Nummer im DR4-Katalog?
            if treffer:
                return {"gefunden": True, "art": "stern", "source_id": str(treffer[int(text)])}

        klein = text.lower().replace("_", " ")
        alle_objekte = self.objekte()["objekte"]        # EINMAL holen, nicht pro Schleife
        for o in alle_objekte:
            namen = [o["name"].lower()] + ([str(o["extra"].get("Name", "")).lower()] if o["extra"].get("Name") else [])
            if klein in namen:
                return {"gefunden": True, "art": "objekt", "objekt": o}
        for o in alle_objekte:
            if o["typ"] == "planetensystem" and any(klein == p.lower() for p in o["extra"].get("planeten", [])):
                return {"gefunden": True, "art": "objekt", "objekt": o, "planet": text}

        try:
            info = archiv.frage_sesame(text, self.konfig["simbad"])
        except Exception as fehler:                  # noqa: BLE001
            return {"gefunden": False, "meldung": sprache.text(_z(f"SIMBAD nicht erreichbar: {fehler}", f"SIMBAD not reachable: {fehler}"))}
        if not info:
            return {"gefunden": False, "meldung": sprache.text(_z(f"SIMBAD kennt '{text}' nicht.", f"SIMBAD does not know '{text}'."))}
        name = info.get("hauptname", text)
        # SIMBAD kennt viele Namen pro Objekt ("Hyades" = "Cl Melotte 25" = "Melotte_25" …).
        # Passt einer davon zu einem Objekt in unseren Katalogen, nehmen wir das.
        objekt = self._objekt_mit_namen([name, *info.get("namen", [])])
        if objekt:
            return {"gefunden": True, "art": "objekt", "objekt": objekt, "name": name}
        dr3 = info.get("dr3_source_id")
        if dr3 is not None and self._quelle(quelle) != "demo":
            treffer = katalog.zuordnung_dr3([int(dr3)])
            if treffer:
                return {"gefunden": True, "art": "stern", "source_id": str(treffer[int(dr3)]), "name": name}
        if info.get("parallaxe") and info["parallaxe"] > 0 and "ra" in info:
            # Nicht im Katalog, aber Position bekannt -> dorthin fliegen
            from astropy import units as u
            from astropy.coordinates import SkyCoord
            gal = SkyCoord(ra=info["ra"] * u.deg, dec=info["dec"] * u.deg).galactic
            d = 1000.0 / info["parallaxe"]
            lr, br = np.radians(gal.l.deg), np.radians(gal.b.deg)
            return {"gefunden": True, "art": "ort", "name": name, "typ": info.get("objekttyp"),
                    "ort": {"x": d * np.cos(br) * np.cos(lr), "y": d * np.cos(br) * np.sin(lr), "z": d * np.sin(br)},
                    "meldung": sprache.text(_z(f"'{name}' ist nicht im geladenen Katalog – zeige seine Position ({d:,.0f} pc).".replace(",", "."),
                                               f"'{name}' is not in the loaded catalogue – showing its position ({d:,.0f} pc)."))}
        return {"gefunden": False, "meldung": sprache.text(_z(f"'{name}' gefunden, aber ohne Entfernung – kann nicht in 3D gezeigt werden.",
                                                              f"'{name}' found, but without a distance – cannot be shown in 3D."))}

    @staticmethod
    def _normiere(name: str) -> str:
        """'Cl Melotte  25' / 'Melotte_25' / 'NAME Hyades' -> 'melotte25' / 'hyades'."""
        n = str(name).strip()
        for vorsilbe in ("NAME ", "Cl ", "Cl* ", "* ", "V* ", "PSR "):
            if n.startswith(vorsilbe):
                n = n[len(vorsilbe):]
        return "".join(ch for ch in n.lower() if ch.isalnum() or ch in "+-.")

    def _objekt_mit_namen(self, namen: list[str]) -> dict | None:
        gesucht = {self._normiere(n) for n in namen if n}
        for o in self.objekte()["objekte"]:
            kandidaten = [o["name"], str(o["extra"].get("Name") or "")]
            if any(self._normiere(k) in gesucht for k in kandidaten if k):
                return o
        return None
