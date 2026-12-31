"""Galaxis-Dienst, Teil Objekte: Objektkataloge (Sternhaufen, Pulsare, Maser …) und Exoplaneten.

Als Mixin in GalaxisDienst eingebunden (webapp/galaxis.py).
"""

from __future__ import annotations

import json
import logging
import threading
import time
from pathlib import Path
from typing import Callable

import pandas as pd

from scanner import archiv
from scanner.dateien import geduldig, schreibe_tabelle
from scanner.katalog import Katalog, werte_je_id
from scanner.objekte import planetensysteme, vereinheitliche

from .dienst import json_wert, planeten_als_json

log = logging.getLogger(__name__)


class ObjekteMixin:
    # Was dieser Teil vom GalaxisDienst benutzt (dort angelegt) – nur für die Typprüfung angegeben
    konfig: dict
    g: dict
    _sperre: threading.Lock
    _objekte: dict | None
    _objekte_zeit: float
    _planeten: pd.DataFrame | None
    _quelle: Callable[[str], str]
    katalog: Callable[[str], Katalog]

    def objekte(self) -> dict:
        """Alle Objektkataloge (echt, aus VizieR + NASA), mit Datei-Cache."""
        with self._sperre:
            # Vollständig -> immer aus dem Speicher. Unvollständig (ein Katalog fiel aus) ->
            # höchstens alle 10 Minuten neu versuchen, sonst blockiert jede Suche minutenlang.
            if self._objekte is not None and (not self._objekte["fehler"] or time.time() - self._objekte_zeit < 600):
                return self._objekte
            cache = Path(self.g["katalog_ordner"]) / "objekte"
            cache.mkdir(parents=True, exist_ok=True)
            max_alter = float(self.g["objekt_cache_tage"]) * 86400
            listen, fehler = [], {}
            for o in self.g["objekte"]:
                datei = cache / f"{o['typ']}.parquet"
                try:
                    df = None
                    if datei.is_file() and time.time() - datei.stat().st_mtime < max_alter:
                        df = geduldig(pd.read_parquet, datei)
                        df["extra"] = df["extra"].map(json.loads)
                        # Neue Zusatzspalten in config.toml -> alter Zwischenspeicher hat sie nicht: neu laden
                        vorhanden = set().union(*df["extra"]) if len(df) else set()
                        if not set(o.get("extra", [])) <= vorhanden:
                            df = None
                    if df is None:
                        roh = archiv.lade_vizier_katalog(o, self.g["vizier_spiegel"])
                        df = vereinheitliche(roh, o)
                        speicher = df.copy()
                        speicher["extra"] = speicher["extra"].map(lambda e: json.dumps(e, ensure_ascii=False))
                        schreibe_tabelle(speicher, datei)
                    listen.append(df)
                except Exception as f:                # noqa: BLE001 – ein Katalog darf ausfallen
                    log.warning("Objektkatalog %s: %s", o["typ"], f)
                    fehler[o["typ"]] = str(f)
            try:
                listen.append(planetensysteme(self._alle_planeten()))
            except Exception as f:                    # noqa: BLE001
                fehler["planetensystem"] = str(f)
            alle = pd.concat(listen, ignore_index=True) if listen else pd.DataFrame()
            ergebnis = {"objekte": [
                {"typ": z.typ, "name": z.name, "l": round(float(z.l), 4), "b": round(float(z.b), 4),
                 "distanz_pc": round(float(z.distanz_pc), 2),
                 "x": round(float(z.x), 2), "y": round(float(z.y), 2), "z": round(float(z.z), 2),
                 "extra": {k: json_wert(v) for k, v in (z.extra or {}).items()}}
                for z in alle.itertuples()], "fehler": fehler}
            self._objekte, self._objekte_zeit = ergebnis, time.time()
            return ergebnis

    def _alle_planeten(self) -> pd.DataFrame:
        if self._planeten is None:
            self._planeten = archiv.lade_exoplaneten(1e7, self.konfig["exoplaneten"],
                                                     self.konfig["webapp"]["cache_ordner"])
        return self._planeten

    def _planeten_je_stern(self, quelle: str) -> dict[int, int]:
        if self._quelle(quelle) == "demo":
            return {}
        try:
            p = self._alle_planeten()
        except Exception as fehler:                   # noqa: BLE001 – Karte geht weiter, nur ohne Planeten-Markierung
            log.warning("Exoplaneten-Katalog nicht verfügbar (%s) – Sterne ohne Planeten-Markierung.", fehler)
            return {}
        zahl = p.dropna(subset=["dr3_source_id"]).groupby("dr3_source_id").size()
        return {int(k): int(v) for k, v in zahl.items()}

    def planeten_im_katalog(self, quelle: str) -> list[dict]:
        """Planeten, deren Stern im Katalog ist (für Klick auf Stern -> Planetensystem)."""
        if self._quelle(quelle) == "demo":
            return []
        p = self._alle_planeten().dropna(subset=["dr3_source_id"])
        # DR3-Nummer des Gastgebersterns -> source_id im gewählten Katalog (DR3 oder DR4)
        zuordnung = self.katalog(quelle).zuordnung_dr3([int(i) for i in p["dr3_source_id"].unique()])
        p = p[p["dr3_source_id"].astype("int64").isin(zuordnung)]
        p = p.assign(stern_id=werte_je_id(p["dr3_source_id"], zuordnung))   # alle vorhanden (isin oben)
        return planeten_als_json(p)
