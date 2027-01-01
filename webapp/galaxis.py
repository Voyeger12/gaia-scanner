"""Dienst für den Galaxis-Modus: Kachel-Download, Demo-Galaxis, Objekte, Abfragen.

Drei Kataloge nebeneinander (werden nie vermischt):
  "dr4"  – Gaia DR4 aus dem Archiv (daten/katalog_dr4/), WISE und 2MASS selbst zugeordnet ("echt" = alter Name)
  "demo" – künstliche Galaxis zum Ausprobieren (daten/katalog_demo/)
  "dr3"  – alte Gaia-DR3-Kacheln (daten/katalog/): nur Nachschlagewerk für Vergleiche, nicht in der Oberfläche
Die Objektkataloge (Sternhaufen, Pulsare …) sind immer echt.

Diese Datei legt den gemeinsamen Zustand an (Kataloge, Sperren, Arbeiter) und liefert Sterne, Status, Demo und Export.
Alles andere steht in einem Teil je Aufgabe; jeder nennt oben, was er von hier benutzt:
  galaxis_download    Kacheln laden                galaxis_objekte   Objektkataloge und Exoplaneten
  galaxis_spektren    Spektroskopie, Hipparcos     galaxis_suche     Namen und Nummern finden
  galaxis_auswertung  Detektoren laufen lassen     galaxis_werkzeuge Mitbeweger, Bahnen, Gruppen
  galaxis_argus       Urteile des neuronalen Netzes
Datenfluss: Download -> Katalog (Kacheln) -> Auswertung (+ Spektroskopie) -> Flags -> sterne_binaer / stern_json.
"""

from __future__ import annotations

import io
import json
import logging
import shutil
import statistics
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

# astropy hier laden, nicht erst bei Bedarf: Beim Start griffen zwei Threads gleichzeitig darauf zu, der zweite fand ein halb
# geladenes Paket vor, und die Ebene „Planetensystem“ blieb leer
import astropy.units  # noqa: F401
import numpy as np
import pandas as pd


from scanner import archiv, datenlage, esa_korrekturen, herkunft, sprache, vertraege
from scanner.demo_daten import erzeuge_demo_daten, erzeuge_demo_galaxis, erzeuge_demo_toi
from scanner.kacheln import anzahl_kacheln
from scanner.katalog import FILTER_SPALTEN, Katalog, bereite_kachel_auf, release_ordner, sql_pfad, werte_je_id
from scanner.konfiguration import fehler_faktor, lade_konfiguration
from scanner.objekttypen import detektor_info

from . import binaer
from .dienst import (EBENEN_BITS, ZITIERHINWEIS, TessKatalog, json_wert, links, live_daten)

from .galaxis_argus import ArgusMixin
from .galaxis_auswertung import DETEKTOR_WERTE, AuswertungMixin  # noqa: F401
from .galaxis_download import DownloadMixin, DownloadZustand, _titel, _z
from .galaxis_objekte import ObjekteMixin
from .galaxis_spektren import SpektrenMixin
from .galaxis_suche import SucheMixin
from .galaxis_werkzeuge import WerkzeugMixin

log = logging.getLogger(__name__)


SICHTBAR = ("dr4", "demo")                      # was Status und Oberfläche zeigen


class GalaxisDienst(DownloadMixin, SpektrenMixin, AuswertungMixin, ObjekteMixin, SucheMixin, WerkzeugMixin, ArgusMixin):
    def __init__(self, konfig: dict):
        self.konfig = konfig
        self.g = konfig["galaxis"]
        ordner = Path(self.g["katalog_ordner"])
        self.kataloge = {q: Katalog(release_ordner(ordner, q), self.g["schichten"], konfig["geschwindigkeit"]["rv_fehlmessung_grenze"],
                                    self.g["r0_pc"]) for q in ("dr4", "demo", "dr3")}
        # Abfrage-Einstellungen je Release (Tabellennamen, Brücke, Qualitätsbedingung)
        releases = konfig.get("webapp", {}).get("releases", {})
        self.abfrage = {"dr4": konfig["abfrage"]}
        self._anpassung: dict[str, dict] = {}        # Detektor-Grenzwerte, die nur für ein Release gelten
        if "dr3" in releases:
            dr3 = lade_konfiguration(releases["dr3"])
            self.abfrage["dr3"] = dr3["abfrage"]
            self._anpassung["dr3"] = {a: w for a, w in dr3.get("_abweichungen", {}).items() if a not in ("abfrage", "ausgabe")}
        n = anzahl_kacheln(int(self.g["kachel_stufe"]))
        self.downloads = {r: DownloadZustand(gesamt_kacheln=n) for r in self.abfrage}
        self.demo_status = "bereit"
        self._argus_anlegen()
        self._objekte: dict | None = None
        self._objekte_zeit = 0.0      # wann zuletzt (ggf. unvollständig) geladen
        self._planeten: pd.DataFrame | None = None
        self._export_sperre = threading.Lock()
        self._heilung: dict[str, tuple] = {}         # Quelle -> Fassung der beschädigten Dateien, für die es schon versucht wurde
        self.tess = TessKatalog(konfig, konfig["webapp"]["cache_ordner"])
        self._sterne_fertig: tuple[tuple | None, bytes] = (None, b"")      # letzte Antwort von sterne_binaer
        self._sterne_sperre = threading.Lock()
        self._sperre = threading.Lock()
        self._auswerte_sperre = threading.Lock()   # nie zwei Auswertungen gleichzeitig
        self._arbeiter = ThreadPoolExecutor(max_workers=1, thread_name_prefix="galaxis")
        # Kacheln aus älteren Versionen auf den Stand bringen – im selben Arbeiter wie die Downloads,
        # damit nie zwei Stellen gleichzeitig dieselbe Datei schreiben
        nur_lesen = bool(self.g.get("nur_lesen", False))          # Export der Online-Demo: nichts ändern, nichts laden
        if not nur_lesen:
            self._arbeiter.submit(self._pflege_kataloge)
        # Lief vor einem Neustart ein Download, geht er von selbst weiter (nach der Pflege, im selben Arbeiter)
        if self.g.get("download_fortsetzen", True) and not nur_lesen:
            self.setze_downloads_fort()
        # Bahnberechnung (galpy) eigener Arbeiter: dauert ohne C-Teil ~10 s und soll weder den
        # Download blockieren noch von ihm blockiert werden
        self._bahn_arbeiter = ThreadPoolExecutor(max_workers=1, thread_name_prefix="bahnen")
        self._bahnen: dict[str, dict] = {}          # Schlüssel -> {"status": ..., ...}
        # Gruppensuche (HDBSCAN, ~10–40 s) ebenfalls im eigenen Arbeiter, Ergebnisse wie bei den Bahnen gespeichert
        self._haufen_arbeiter = ThreadPoolExecutor(max_workers=1, thread_name_prefix="haufen")
        self._haufen: dict[str, dict] = {}
        # Radialgeschwindigkeiten aus Spektroskopie (APOGEE, GALAH): einmal laden, eigener Thread (VizieR)
        self.spektren_status: dict = {"status": "wartet"}
        self._spektren_roh: list[pd.DataFrame] = []
        threading.Thread(target=self._lade_spektren, name="spektren", daemon=True).start()
        # Hipparcos–Gaia-Eigenbewegungsanomalie (zweiter Begleiter-Nachweis), ebenfalls einmal im Hintergrund
        self._pma: pd.DataFrame | None = None
        if konfig.get("pma", {}).get("aktiv", True) and not nur_lesen:
            threading.Thread(target=self._lade_pma, args=(Path(self.g["katalog_ordner"]).parent / "spektren",),
                             name="pma", daemon=True).start()

    def nullpunkt(self, quelle: str) -> float:
        """Parallaxen-Nullpunkt (mas) des Releases; Demo wie DR4 (die Demo-Parallaxen enthalten ihn)."""
        return float(self.abfrage[self.release_von(quelle)].get("parallaxe_nullpunkt_mas", 0.0))

    def fehler_faktor(self, quelle: str) -> float:
        """Um so viel größer als angegeben ist der Parallaxenfehler (config.toml). Demo: 1 – dort sind die Fehler exakt bekannt."""
        return 1.0 if self._quelle(quelle) == "demo" else fehler_faktor({"abfrage": self.abfrage[self.release_von(quelle)]})

    def nullpunkt_je_stern(self, quelle: str) -> bool:
        """Nullpunkt je Stern nach Lindegren (2021)? Nur für echte DR3-Daten – DR4 liefert ihn selbst (tentative_parallax_bias)."""
        return self._quelle(quelle) != "demo" and bool(self.abfrage[self.release_von(quelle)].get("parallaxe_nullpunkt_je_stern", False))

    def detektor_konfig(self, quelle: str) -> dict:
        """Einstellungen mit den Grenzwerten des Releases (für alte DR3-Kacheln: Abweichungen aus config_dr3.toml)."""
        anpassung = self._anpassung.get(self.release_von(quelle), {})
        return {**self.konfig, **{a: {**self.konfig.get(a, {}), **werte} for a, werte in anpassung.items()}}

    def _pflege_kataloge(self) -> None:
        """Ältere Kacheln lokal neu berechnen (kein Download nötig): ohne Nullpunkt-Korrektur, oder mit den Werten
        für den Nullpunkt je Stern, aber noch pauschal gerechnet, oder mit Entfernung = 1000/Parallaxe."""
        for quelle, katalog in self.kataloge.items():
            try:
                geaendert = 0
                je_stern = self.nullpunkt_je_stern(quelle)
                for schicht in self.g["schichten"]:
                    if schicht["entfernung"] != "parallaxe":
                        continue
                    alt = set(katalog.kacheln_ohne_spalte(schicht["name"], "parallaxe_nullpunkt"))
                    if je_stern:
                        alt |= {nr for nr in katalog.vorhandene_kacheln(schicht["name"])
                                if katalog.braucht_nullpunkt_je_stern(schicht["name"], nr)}
                    alt |= {nr for nr in katalog.vorhandene_kacheln(schicht["name"])
                            if katalog.braucht_entfernung_neu(schicht["name"], nr, self.fehler_faktor(quelle))}
                    for nr in sorted(alt):
                        katalog.korrigiere_nullpunkt(schicht, nr, float(self.g["r0_pc"]), self.nullpunkt(quelle), je_stern,
                                                     self.fehler_faktor(quelle))
                        geaendert += 1
                if geaendert:
                    log.info("%s: Entfernungen in %d Kacheln neu berechnet.", quelle, geaendert)
                    self._werte_sicher_aus(quelle, vollstaendig=self.ist_vollstaendig(quelle))
            except Exception:                         # darf den Start nie verhindern
                log.exception("Pflege des Katalogs %s fehlgeschlagen", quelle)

    @staticmethod
    def _quelle(quelle: str) -> str:
        return "dr4" if quelle == "echt" else quelle          # alter Name bleibt gültig

    def katalog(self, quelle: str) -> Katalog:
        quelle = self._quelle(quelle)
        if quelle not in self.kataloge:
            raise ValueError(sprache.text(_z(f"quelle muss eine von {', '.join(SICHTBAR)} sein.",
                                             f"source must be one of {', '.join(SICHTBAR)}.")))
        return self.kataloge[quelle]

    def release_von(self, quelle: str) -> str:
        """Für Demo gelten die DR4-Regeln."""
        quelle = self._quelle(quelle)
        return quelle if quelle in self.abfrage else "dr4"

    def ist_vollstaendig(self, quelle: str) -> bool:
        """Sind alle Kacheln aller Schichten da? (Demo: immer vollständig)"""
        quelle = self._quelle(quelle)
        if quelle == "demo":
            return True
        gesamt = anzahl_kacheln(int(self.g["kachel_stufe"]))
        return all(len(self.kataloge[quelle].vorhandene_kacheln(s["name"])) >= gesamt for s in self.g["schichten"])

    # ---------------------------------------------------------------- Datenlage
    def datenlage(self, quelle: str, gebiet: tuple | None = None, bewertung_noetig: bool = False) -> dict:
        """Worauf beruht ein Ergebnis dieser Quelle? Siehe scanner/datenlage.py und Katalog.datenlage."""
        demo = self._quelle(quelle) == "demo"         # Demo-Kacheln sind Zeilenblöcke ohne festen Ort am Himmel
        return self.katalog(quelle).datenlage(None if demo else int(self.g["kachel_stufe"]), gebiet, bewertung_noetig)

    def _heile_auswertung(self, quelle: str) -> bool:
        """Beschädigte Auswertung einmal aus den Sterndaten neu rechnen. True = gestartet. Je Schaden nur EIN Versuch: Ist die Platte
        selbst defekt, liefe es sonst im Kreis. Die beschädigten Dateien bleiben als Kopie (Endung .beschaedigt) für die Ursachensuche."""
        katalog = self.katalog(quelle)
        if self.g.get("nur_lesen") or not katalog.hat_daten():
            return False
        if not (katalog.auswertung_beschaedigt() or katalog.spektroskopie_beschaedigt()):
            self._heilung.pop(quelle, None)           # heil, egal auf welchem Weg: Ein späterer Schaden ist ein neuer
            return False
        dateien = [p for n in ("flags.parquet", "flags.json", "rv_spektro.parquet") if (p := katalog.ordner / n).is_file()]
        fassung = tuple((p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in dateien)
        with self._sperre:
            if self._auswerte_sperre.locked() or quelle in self._heilung:       # läuft gerade, oder schon versucht
                return False
            self._heilung[quelle] = fassung
        log.warning("Auswertung von %s ist beschädigt und wird einmal neu gerechnet.", quelle)

        def heile() -> None:
            for p in dateien:
                try:
                    shutil.copy2(p, p.with_name(p.name + ".beschaedigt"))
                except OSError as fehler:             # die Kopie ist nur für die Ursachensuche
                    log.warning("Beschädigte Datei %s nicht aufgehoben (%s).", p.name, type(fehler).__name__)
            self._werte_sicher_aus(quelle, vollstaendig=self.ist_vollstaendig(quelle))
            if katalog.auswertung_beschaedigt() or katalog.spektroskopie_beschaedigt():
                log.error("Auswertung von %s ließ sich nicht erneuern; es bleibt bei der Warnung.", quelle)
            else:
                with self._sperre:
                    self._heilung.pop(quelle, None)          # geheilt: Ein späterer, neuer Schaden darf wieder einmal versucht werden
        threading.Thread(target=heile, name=f"heilung-{quelle}", daemon=True).start()
        return True

    # ---------------------------------------------------------------- Status
    def _download_status(self, release: str) -> dict:
        d = self.downloads[release]
        for s in self.g["schichten"]:
            d.fertig[s["name"]] = len(self.kataloge[release].vorhandene_kacheln(s["name"]))
        # Restzeit der laufenden Schicht aus dem Median der letzten Kacheln. Die Schichten sind verschieden schnell, und eine einzelne
        # hängende Kachel ließ die Anzeige sonst auf Tage springen
        eta = None
        if d.status == "laeuft" and d.dauern and d.schicht in d.fertig:
            je_kachel = statistics.median(d.dauern[-15:])
            eta = max(je_kachel * (d.gesamt_kacheln - d.fertig[d.schicht]) - min(time.time() - d.kachel_seit, je_kachel), 0.0)
        return {"status": d.status, "meldung": sprache.text(d.meldung) or "", "schicht": d.schicht, "fertig": d.fertig,
                "stopp_angefordert": d.stopp and d.status in ("laeuft", "wartet"),
                "kacheln_pro_schicht": d.gesamt_kacheln, "restzeit_s": eta,
                "tabelle": self.abfrage[release]["gaia_tabelle"]}

    def status(self) -> dict:
        for q in SICHTBAR:
            self._heile_auswertung(q)
        r0 = float(self.g["r0_pc"])
        l, b = np.radians(self.g["sgra_l"]), np.radians(self.g["sgra_b"])
        return {
            "downloads": {r: self._download_status(r) for r in self.downloads if r in SICHTBAR},
            "demo_status": self.demo_status,
            "archiv": archiv.anmelde_status(),
            "kataloge": {q: {**self.kataloge[q].statistik(), "datenlage": datenlage.lokalisiert(self.datenlage(q))} for q in SICHTBAR},
            "schichten": [{"name": s["name"], "titel": sprache.text(_titel(s)), "entfernung": s["entfernung"]}
                          for s in self.g["schichten"]],
            "filter_spalten": {k: sprache.text(v) for k, v in FILTER_SPALTEN.items()},
            "objekttypen": {o["typ"]: sprache.text(_titel(o)) for o in self.g["objekte"]}
                           | {"planetensystem": sprache.text(_z("Planetensysteme (NASA Exoplanet Archive)", "Planetary systems (NASA Exoplanet Archive)"))},
            "sgra": {"x": r0 * np.cos(b) * np.cos(l), "y": r0 * np.cos(b) * np.sin(l), "z": r0 * np.sin(b)},
            "r0_pc": r0,
            # Für die kosmische Zeitachse: gleiche Sonne wie bei „Bahn berechnen“ (physik.integriere_bahn)
            "sonnenlage": {"hoehe_pc": float(self.g["z_sonne_pc"]),
                           "pekuliar_kms": [float(v) for v in self.konfig["geschwindigkeit"]["sonne_pekuliar_kms"]]},
            "mitbeweger": {"radius_pc": self.konfig["mitbeweger"]["radius_pc"],
                           "max_dv_kms": self.konfig["mitbeweger"]["max_dv_kms"]},
            "haufen": {"radius_pc": self.konfig["haufen"]["radius_pc"], "max_radius_pc": self.konfig["haufen"]["max_radius_pc"]},
            "spektren": {**self.spektren_status, "kataloge": {q: self.kataloge[q].rv_spektro_info() for q in SICHTBAR}},
            "max_punkte": {"global": self.g["max_punkte_global"], "detail": self.g["max_punkte_detail"]},
            "detektoren": {n: {**detektor_info(n), "bit": b} for n, b in EBENEN_BITS.items()},
        }

    # ---------------------------------------------------------------- Demo-Galaxis
    def erzeuge_demo(self) -> None:
        if self.demo_status == "laeuft":
            return
        self.demo_status = "laeuft"
        self._arbeiter.submit(self._baue_demo)

    def _baue_demo(self) -> None:
        try:
            katalog, r0 = self.kataloge["demo"], float(self.g["r0_pc"])
            schichten = {s["name"]: s for s in self.g["schichten"]}
            # Sonnenumgebung: künstliche Sterne bis 250 pc (dünner besetzt als in echt)
            nah = erzeuge_demo_daten(250.0, dichte_pro_pc3=0.004, seed=21)
            nah["parallax_error"] = nah["parallax"] / nah["parallax_over_error"]
            # "Beobachtet wie von Gaia": mit demselben Nullpunkt-Fehler – die Korrektur hebt ihn wieder auf
            nah["parallax"] = nah["parallax"] + self.nullpunkt("demo")
            fern = erzeuge_demo_galaxis(r0, float(self.g["z_sonne_pc"]))
            teile = []
            if "nah" in schichten:
                teile.append(("nah", nah))
            if "fern" in schichten:
                teile.append(("fern", fern))
            for name, df in teile:
                # In 12 "Kacheln" aufteilen (Zeilennummern teilen – np.array_split auf einer
                # Tabelle liefert in neuen numpy-Versionen nackte Arrays ohne Spaltennamen)
                for k, zeilen in enumerate(np.array_split(np.arange(len(df)), 12)):
                    katalog.speichere_kachel(name, k, bereite_kachel_auf(df.iloc[zeilen], schichten[name], r0,
                                                                         self.nullpunkt("demo")))
            (katalog.ordner / "toi_demo.csv").unlink(missing_ok=True)
            self._demo_toi_tabelle = None
            self.werte_detektoren_aus("demo")
            self.demo_status = "fertig"
        except Exception:
            log.exception("Demo-Galaxis fehlgeschlagen")
            self.demo_status = "fehler"

    # ---------------------------------------------------------------- Sterne
    def sterne_binaer(self, quelle: str, filter_: dict) -> bytes:
        """Sterne für die Karte. Die letzte Antwort (ohne Ausschnitt) bleibt im Speicher: Beim nächsten Öffnen ist sie sofort da, solange sich
        weder Katalog noch Filter noch Planeten geändert haben."""
        if filter_.get("box"):
            return self._baue_sterne(quelle, filter_)
        schluessel = (self._quelle(quelle), json.dumps(filter_, sort_keys=True, default=str), self.katalog(quelle).stand(),
                      hash(frozenset(self._planeten_je_stern(quelle).items())))
        with self._sterne_sperre:                         # zwei gleichzeitige Anfragen bauen nicht beide
            if self._sterne_fertig[0] != schluessel:
                self._sterne_fertig = (None, b"")        # alte Antwort zuerst freigeben
                self._sterne_fertig = (schluessel, self._baue_sterne(quelle, filter_))
            return self._sterne_fertig[1]

    def _baue_sterne(self, quelle: str, filter_: dict) -> bytes:
        detail = bool(filter_.get("box"))
        limit = int(self.g["max_punkte_detail" if detail else "max_punkte_global"])
        katalog = self.katalog(quelle)
        df, gesamt, grenze = katalog.abfrage(filter_, limit, uebersicht=not detail)
        planeten = self._planeten_je_stern(quelle)
        # Planeten hängen an DR3-Nummern (NASA-Katalog) -> über dr3_source_id zuordnen (auch für DR4)
        anzahl_planeten = (werte_je_id(df["dr3_source_id"], planeten).astype("uint8")
                           if len(df) else df["source_id"])
        quelle = self._quelle(quelle)
        meta = {"anzahl": int(len(df)), "gesamt": gesamt,
                # Grenze für das Nachladen: 1.0 = "die ganze Übersicht ist schon geliefert"
                "zufall_grenze": 1.0 if grenze is None else grenze,
                "rest_vorhanden": gesamt > len(df), "quelle": quelle, "detail": detail}
        spalten = {
            "id": ("i8", df["source_id"].to_numpy(dtype=np.int64)),
            **{s: ("f4", df[s].to_numpy(dtype=np.float32)) for s in
               ("x", "y", "z", "vx", "vy", "vz", "bp_rp", "abs_g", "distanz_pc", "ruwe", "ir_farbe", "fidelity")},
            "flags": ("u1", df["flags"].to_numpy(dtype=np.uint8)),
            "rv_bekannt": ("u1", df["rv_bekannt"].to_numpy(dtype=np.uint8)),
            "planeten": ("u1", np.asarray(anzahl_planeten, dtype=np.uint8)),
            "argus": ("u1", self.argus_bits(quelle, df["source_id"].to_numpy(dtype=np.int64))),
        }
        return binaer.kodiere(meta, vertraege.pruefe_sterne_binaer(spalten))

    # ---------------------------------------------------------------- Einzelner Stern
    def stern_json(self, quelle: str, source_id: int) -> dict:
        zeile = self.katalog(quelle).stern(source_id)
        if zeile is None:
            raise KeyError(source_id)
        werte = {k: json_wert(v) for k, v in zeile.items()}
        werte["source_id"] = str(source_id)
        dr3 = werte.get("dr3_source_id")
        werte["dr3_source_id"] = str(int(dr3)) if dr3 is not None else None   # 19 Stellen -> Text
        werte["ist_weisser_zwerg"] = bool(
            werte.get("abs_g") is not None and werte.get("bp_rp") is not None
            and werte["abs_g"] > self.konfig["hr_diagramm"]["wd_steigung"] * werte["bp_rp"]
            + self.konfig["hr_diagramm"]["wd_achsenabschnitt"])
        zusatz = self._detektor_werte(quelle, source_id)
        if self._quelle(quelle) != "demo":
            werte.update(self.pma_fuer(werte["dr3_source_id"]))
        werte["hr_z"] = zusatz.get("hr_z")
        v = werte.get("fidelity")
        werte["unzuverlaessig"] = bool(v is not None and v < float(self.konfig["qualitaet"]["min_vertrauen"]))
        treffer = [{"detektor": n, **detektor_info(n), "werte": {**werte, **zusatz}}
                   for n, bit in EBENEN_BITS.items() if int(werte.get("flags") or 0) & bit]
        planeten = [p for p in self.planeten_im_katalog(quelle) if p["stern_id"] == str(source_id)]
        quelle = self._quelle(quelle)
        epoche = self.abfrage[self.release_von(quelle)]["referenzepoche"]
        werte["tess"] = self.tess.fuer_stern(werte, epoche, tabelle=self._demo_toi() if quelle == "demo" else None)
        # Was die gezeigten Werte und Markierungen DIESES Sterns betrifft; fehlende Nachbarkacheln gehören nicht dazu
        lage = datenlage.feststellen([g for g in self.datenlage(quelle)["gruende"] if g["art"].startswith(("bewertung_", "spektroskopie_", "detektor_"))])
        return {"werte": werte, "treffer": treffer, "planeten": planeten, "release": self.release_von(quelle), "datenlage": datenlage.lokalisiert(lage),
                "demo": quelle == "demo", "links": links(werte, werte["dr3_source_id"] if quelle != "demo" else None)}

    def _demo_toi(self) -> pd.DataFrame:
        """Künstliche TESS-Kandidaten zur Demo-Galaxis (einmal erzeugt, als Datei gespeichert)."""
        datei = self.kataloge["demo"].ordner / "toi_demo.csv"
        if getattr(self, "_demo_toi_tabelle", None) is not None and datei.is_file():
            return self._demo_toi_tabelle
        epoche = float(self.abfrage[self.release_von("demo")]["referenzepoche"])
        tabelle = pd.read_csv(datei, dtype={"toi": str}) if datei.is_file() else None
        # Für eine andere Gaia-Epoche erzeugt (ältere Version)? Dann passen die Positionen nicht mehr -> neu
        if tabelle is None or "gaia_epoche" not in tabelle or not (tabelle["gaia_epoche"] == epoche).all():
            sterne = self.kataloge["demo"]._df(
                "SELECT source_id, ra, dec, pmra, pmdec, parallax FROM sterne WHERE schicht = 'nah' AND distanz_pc < 40 "
                "ORDER BY source_id")                          # feste Reihenfolge, sonst jedes Mal andere Kandidaten
            tabelle = erzeuge_demo_toi(sterne, gaia_epoche=epoche,
                                       toi_epoche=float(self.konfig["tess"]["epoche"])).assign(gaia_epoche=epoche)
            datei.parent.mkdir(parents=True, exist_ok=True)
            tabelle.to_csv(datei, index=False)
        self._demo_toi_tabelle = tabelle
        return tabelle

    def _detektor_werte(self, quelle: str, source_id: int) -> dict:
        datei = self.katalog(quelle).ordner / "flags.parquet"
        if not self.katalog(quelle).nutzbar(datei):
            return {}
        import duckdb
        con = duckdb.connect()
        try:
            df = con.execute(f"SELECT * FROM read_parquet({sql_pfad(datei)}) WHERE source_id = ?",
                             [int(source_id)]).df()
        finally:
            con.close()
        return {} if df.empty else {k: json_wert(v) for k, v in df.iloc[0].items() if k != "source_id"}

    def live_json(self, quelle: str, source_id: int) -> dict:
        quelle = self._quelle(quelle)
        if quelle == "demo":
            return {"hinweis": sprache.text(_z("Demo-Stern: Für künstliche Sterne gibt es keine Live-Daten.",
                                               "Demo star: there is no live data for synthetic stars."))}
        zeile = self.katalog(quelle).stern(source_id) or {}
        dr3 = zeile.get("dr3_source_id")
        dr3 = str(int(dr3)) if dr3 is not None and dr3 == dr3 else None
        return live_daten({**self.konfig, "abfrage": self.abfrage[quelle]}, source_id, dr3)

    # ---------------------------------------------------------------- Export
    def export_zip(self, quelle: str, filter_: dict) -> tuple[bytes, dict]:
        """ZIP mit Metadaten + CSV. Rückgabe: (Datei, {"geliefert", "passend"}) – der Aufrufer muss
        melden, wenn nicht alle passenden Sterne in die Datei gepasst haben. Immer nur ein Export zugleich: Jeder
        hält bis zu eine Million Zeilen im Arbeitsspeicher."""
        with self._export_sperre:
            return self._baue_export(quelle, filter_)

    def _baue_export(self, quelle: str, filter_: dict) -> tuple[bytes, dict]:
        katalog = self.katalog(quelle)
        grenze = int(self.g.get("max_export_sterne", 1_000_000))
        passend = katalog.anzahl(filter_)
        lage = self.datenlage(quelle)
        info = {"geliefert": min(passend, grenze), "passend": passend, "datenlage": lage["zustand"]}
        puffer = io.BytesIO()
        with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("metadaten.json", json.dumps({
                "programm": "Gaia-Scanner (Galaxis-Modus)",
                "exportiert_am": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "quelle": self._quelle(quelle), "demo": self._quelle(quelle) == "demo", "filter": filter_,
                "schichten": self.g["schichten"],
                "adql_vorlage": archiv.baue_kachel_abfrage(self.g["schichten"][0], self.abfrage[self.release_von(quelle)],
                                                           self.g, 0, 0).replace(
                    "BETWEEN 0 AND 0", "BETWEEN <kachel_von> AND <kachel_bis>"),
                "katalog": katalog.statistik(),
                "sterne_im_export": info["geliefert"], "sterne_passend": info["passend"],
                "abgeschnitten": passend > grenze,
                "datenlage": lage,
                "esa_berichtigungen": esa_korrekturen.stand() if katalog.esa_berichtigt else None,
                "hinweis": (f"Nur die {grenze:,} nächsten von {passend:,} passenden Sternen (Grenze max_export_sterne "
                            "in config.toml). Für alle: Filter enger stellen.").replace(",", ".") if passend > grenze else None,
                "parallaxe_nullpunkt_mas": self.nullpunkt(quelle),
                "parallaxe_nullpunkt_je_stern": self.nullpunkt_je_stern(quelle),
                "herkunft": herkunft.herkunft(self.detektor_konfig(quelle), {"auswertung": katalog.auswertung()}, katalog.ordner),
                "zitierhinweis": ZITIERHINWEIS + " Distances: Bailer-Jones et al. (2021), AJ 161, 147.",
            }, indent=2, ensure_ascii=False, default=str))
            # Auch ohne die Metadaten erkennbar: Der Name der Tabelle nennt den Zustand (eine Kommentarzeile darin störte viele Programme)
            z.writestr("DATENLAGE.txt", datenlage.als_text(lage, ("de", "en"), "- ") + f"\n\nFestgestellt am / determined at: {lage['festgestellt_am']}\n")
            z.writestr(f"sterne{datenlage.DATEI_ZUSATZ[lage['zustand']]}.csv", katalog.export_csv(filter_, grenze))
        return puffer.getvalue(), info
