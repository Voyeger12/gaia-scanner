"""Dienst für den Galaxis-Modus: Kachel-Download, Demo-Galaxis, Objekte, Abfragen.

Drei Kataloge nebeneinander (werden nie vermischt):
  "dr3"  – Gaia DR3 aus dem Archiv (daten/katalog/)        ("echt" = alter Name, gleichbedeutend)
  "dr4"  – Gaia DR4 aus dem Archiv (daten/katalog_dr4/), WISE + Entfernungen über die DR3-Brücke
  "demo" – künstliche Galaxis zum Ausprobieren (daten/katalog_demo/)
Die Objektkataloge (Sternhaufen, Pulsare …) sind in BEIDEN Fällen echt.
"""

from __future__ import annotations

import io
import json
import logging
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import contextvars

from scanner import archiv, detektoren, physik, sprache
from scanner.demo_daten import erzeuge_demo_daten, erzeuge_demo_galaxis, erzeuge_demo_toi
from scanner.kacheln import anzahl_kacheln, kachel_bereich, lade_reihenfolge
from scanner.katalog import FILTER_SPALTEN, Katalog, bereite_kachel_auf, werte_je_id
from scanner.konfiguration import lade_konfiguration
from scanner.objekte import planetensysteme, vereinheitliche
from scanner.objekttypen import detektor_info

from . import binaer
from .dienst import (DETEKTOR_BITS, QUALITAET_BIT, ZITIERHINWEIS, TessKatalog, json_wert, links, live_daten,
                     planeten_als_json)

log = logging.getLogger(__name__)


def _z(de: str, en: str) -> dict:
    """Zweisprachiger Text; welche Sprache gezeigt wird, entscheidet sprache.text() beim Ausliefern."""
    return {"de": de, "en": en}


def _titel(eintrag: dict) -> dict:
    """Titel einer Schicht/eines Objektkatalogs aus config.toml (titel, titel_en)."""
    return _z(eintrag["titel"], eintrag.get("titel_en", eintrag["titel"]))

# Zusatzwerte der Detektoren, die pro Stern gespeichert werden (für die Infotafel)
DETEKTOR_WERTE = ["staerke_sigma", "w1_w3", "z_w1_w3", "w1_w4", "z_w1_w4", "ks_w3", "z_ks_w3", "ks_w4", "z_ks_w4",
                  "ir_basis", "auf_hauptreihe", "hr_z", "nachbarn_im_diagramm", "richtung", "kategorie",
                  "v_lsr_kms", "v_lsr_3d", "ruwe_schwelle", "hoehe_ueber_hauptreihe"]


@dataclass
class DownloadZustand:
    status: str = "bereit"          # bereit | laeuft | pausiert | angehalten | fertig | fehler
    meldung: dict | str = ""        # zweisprachig ({"de", "en"}), übersetzt erst beim Ausliefern
    schicht: str = ""
    fertig: dict = field(default_factory=dict)       # Schicht -> fertige Kacheln
    gesamt_kacheln: int = 0
    gestartet: float = 0.0
    kacheln_diese_sitzung: int = 0
    stopp: bool = False


class GalaxisDienst:
    def __init__(self, konfig: dict):
        self.konfig = konfig
        self.g = konfig["galaxis"]
        ordner = Path(self.g["katalog_ordner"])
        self.kataloge = {
            "dr3": Katalog(ordner, self.g["schichten"]),
            "dr4": Katalog(ordner.parent / (ordner.name + "_dr4"), self.g["schichten"]),
            "demo": Katalog(ordner.parent / (ordner.name + "_demo"), self.g["schichten"]),
        }
        # Abfrage-Einstellungen je Release (Tabellennamen, DR3-Brücke, Qualitätsbedingung)
        releases = konfig.get("webapp", {}).get("releases", {})
        self.abfrage = {"dr3": konfig["abfrage"]}
        if "dr4" in releases:
            self.abfrage["dr4"] = lade_konfiguration(releases["dr4"])["abfrage"]
        n = anzahl_kacheln(int(self.g["kachel_stufe"]))
        self.downloads = {r: DownloadZustand(gesamt_kacheln=n) for r in self.abfrage}
        self.demo_status = "bereit"
        self._objekte: dict | None = None
        self._objekte_zeit = 0.0      # wann zuletzt (ggf. unvollständig) geladen
        self._planeten: pd.DataFrame | None = None
        self.tess = TessKatalog(konfig, konfig["webapp"]["cache_ordner"])
        self._sperre = threading.Lock()
        self._auswerte_sperre = threading.Lock()   # nie zwei Auswertungen gleichzeitig
        self._arbeiter = ThreadPoolExecutor(max_workers=1, thread_name_prefix="galaxis")
        # Kacheln aus älteren Versionen auf den Stand bringen – im selben Arbeiter wie die Downloads,
        # damit nie zwei Stellen gleichzeitig dieselbe Datei schreiben
        self._arbeiter.submit(self._pflege_kataloge)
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

    def nullpunkt(self, quelle: str) -> float:
        """Parallaxen-Nullpunkt (mas) des Releases; Demo wie DR3 (die Demo-Parallaxen enthalten ihn)."""
        return float(self.abfrage[self.release_von(quelle)].get("parallaxe_nullpunkt_mas", 0.0))

    def _pflege_kataloge(self) -> None:
        """Ältere Kacheln ohne Nullpunkt-Korrektur lokal neu berechnen (kein Download nötig)."""
        for quelle, katalog in self.kataloge.items():
            try:
                geaendert = 0
                for schicht in self.g["schichten"]:
                    if schicht["entfernung"] != "parallaxe":
                        continue
                    for nr in katalog.kacheln_ohne_spalte(schicht["name"], "parallaxe_nullpunkt"):
                        katalog.korrigiere_nullpunkt(schicht, nr, float(self.g["r0_pc"]), self.nullpunkt(quelle))
                        geaendert += 1
                if geaendert:
                    log.info("%s: %d Kacheln mit Parallaxen-Nullpunkt neu berechnet.", quelle, geaendert)
                    self._werte_sicher_aus(quelle, vollstaendig=self.ist_vollstaendig(quelle))
            except Exception:                         # noqa: BLE001 – darf den Start nie verhindern
                log.exception("Pflege des Katalogs %s fehlgeschlagen", quelle)

    @staticmethod
    def _quelle(quelle: str) -> str:
        return "dr3" if quelle == "echt" else quelle          # alter Name bleibt gültig

    def katalog(self, quelle: str) -> Katalog:
        quelle = self._quelle(quelle)
        if quelle not in self.kataloge:
            raise ValueError(sprache.text(_z(f"quelle muss eine von {', '.join(self.kataloge)} sein.",
                                             f"source must be one of {', '.join(self.kataloge)}.")))
        return self.kataloge[quelle]

    def release_von(self, quelle: str) -> str:
        """Für Demo gelten die DR3-Regeln."""
        quelle = self._quelle(quelle)
        return quelle if quelle in self.abfrage else "dr3"

    def ist_vollstaendig(self, quelle: str) -> bool:
        """Sind alle Kacheln aller Schichten da? (Demo: immer vollständig)"""
        quelle = self._quelle(quelle)
        if quelle == "demo":
            return True
        gesamt = anzahl_kacheln(int(self.g["kachel_stufe"]))
        return all(len(self.kataloge[quelle].vorhandene_kacheln(s["name"])) >= gesamt for s in self.g["schichten"])

    # ---------------------------------------------------------------- Status
    def _download_status(self, release: str) -> dict:
        d = self.downloads[release]
        for s in self.g["schichten"]:
            d.fertig[s["name"]] = len(self.kataloge[release].vorhandene_kacheln(s["name"]))
        dauer = time.time() - d.gestartet if d.status == "laeuft" else 0
        rest = sum(d.gesamt_kacheln - n for n in d.fertig.values())
        eta = (dauer / d.kacheln_diese_sitzung * rest) if d.kacheln_diese_sitzung else None
        return {"status": d.status, "meldung": sprache.text(d.meldung) or "", "schicht": d.schicht, "fertig": d.fertig,
                "stopp_angefordert": d.stopp and d.status in ("laeuft", "wartet"),
                "kacheln_pro_schicht": d.gesamt_kacheln, "restzeit_s": eta,
                "tabelle": self.abfrage[release]["gaia_tabelle"]}

    def status(self) -> dict:
        r0 = float(self.g["r0_pc"])
        l, b = np.radians(self.g["sgra_l"]), np.radians(self.g["sgra_b"])
        return {
            "downloads": {r: self._download_status(r) for r in self.downloads},
            "demo_status": self.demo_status,
            "archiv": archiv.anmelde_status(),
            "kataloge": {q: k.statistik() for q, k in self.kataloge.items()},
            "schichten": [{"name": s["name"], "titel": sprache.text(_titel(s)), "entfernung": s["entfernung"]}
                          for s in self.g["schichten"]],
            "filter_spalten": {k: sprache.text(v) for k, v in FILTER_SPALTEN.items()},
            "objekttypen": {o["typ"]: sprache.text(_titel(o)) for o in self.g["objekte"]}
                           | {"planetensystem": sprache.text(_z("Planetensysteme (NASA Exoplanet Archive)", "Planetary systems (NASA Exoplanet Archive)"))},
            "sgra": {"x": r0 * np.cos(b) * np.cos(l), "y": r0 * np.cos(b) * np.sin(l), "z": r0 * np.sin(b)},
            "r0_pc": r0,
            # Für die kosmische Zeitachse (gleiche Formeln wie physik.epizykel_parameter)
            "bahnmodell": {"v_kreis_kms": self.g["v_kreis_kms"], "sonne_geschw_kms": self.g["sonne_geschw_kms"],
                           "nu_sonne_pro_myr": self.g["nu_sonne_pro_myr"],
                           "skalenlaenge_pc": self.g["scheiben_skalenlaenge_pc"],
                           "steigung_kms_pro_pc": float(self.g.get("rotationskurve_steigung_kms_pro_kpc", 0.0)) / 1000.0,
                           "z_sonne_pc": float(self.g["z_sonne_pc"]),
                           "max_hoehe_pc": float(self.g["bahnmodell_max_hoehe_pc"]),
                           "ausblenden_myr": list(self.g["bahnmodell_ausblenden_myr"])},
            "mitbeweger": {"radius_pc": self.konfig["mitbeweger"]["radius_pc"],
                           "max_dv_kms": self.konfig["mitbeweger"]["max_dv_kms"]},
            "haufen": {"radius_pc": self.konfig["haufen"]["radius_pc"], "max_radius_pc": self.konfig["haufen"]["max_radius_pc"]},
            "spektren": {**self.spektren_status, "kataloge": {q: k.rv_spektro_info() for q, k in self.kataloge.items()}},
            "max_punkte": {"global": self.g["max_punkte_global"], "detail": self.g["max_punkte_detail"]},
            "detektoren": {n: {**detektor_info(n), "bit": b} for n, b in DETEKTOR_BITS.items()},
        }

    # ---------------------------------------------------------------- Download (echt)
    def starte_download(self, release: str = "dr3") -> None:
        release = self._quelle(release)
        if release not in self.downloads:
            raise ValueError(sprache.text(_z(f"Unbekanntes Release '{release}'.", f"Unknown release '{release}'.")))
        d = self.downloads[release]
        if d.status in ("laeuft", "wartet"):
            return
        d.stopp = False
        # Downloads laufen nacheinander (ein Arbeiter) – ein zweiter wartet in der Schlange
        d.status = "wartet" if any(x.status == "laeuft" for x in self.downloads.values()) else "laeuft"
        d.meldung = (_z("Wartet, bis der andere Download fertig ist …", "Waiting for the other download to finish …")
                     if d.status == "wartet" else _z("Starte …", "Starting …"))
        d.kacheln_diese_sitzung = 0
        # Sprache der Anfrage mitgeben (z. B. für Archiv-Fehlermeldungen im Hintergrund-Thread)
        self._arbeiter.submit(contextvars.copy_context().run, self._lade_kacheln, release)

    def stoppe_download(self, release: str = "dr3") -> None:
        d = self.downloads[self._quelle(release)]
        if d.status not in ("laeuft", "wartet"):
            return
        d.stopp = True
        # Sofortige Rückmeldung; der Download-Thread bricht den Archiv-Auftrag innerhalb
        # weniger Sekunden ab (archiv.lade_kachel fragt regelmäßig nach)
        d.meldung = _z("Wird angehalten – breche den laufenden Archiv-Auftrag ab …", "Stopping – aborting the running archive job …")

    def _lade_kacheln(self, release: str = "dr3") -> None:
        d = self.downloads[release]
        d.status, d.gestartet = "laeuft", time.time()
        self._neu_seit_auswertung = 0
        try:
            status, meldung = self._lade_schleife(release)
        except Exception as fehler:                   # noqa: BLE001
            log.exception("Download abgebrochen")
            status, meldung = "fehler", _z(str(fehler), str(fehler))
        # Angehalten / pausiert / Fehler: was schon geladen ist, trotzdem auswerten –
        # VOR dem Setzen des Endstatus, damit die Oberfläche danach gleich die Markierungen sieht
        if self._neu_seit_auswertung > 0:
            d.meldung = _z("Werte die geladenen Sterne aus …", "Evaluating the loaded stars …")
            self._werte_sicher_aus(release, vollstaendig=False)
        d.status, d.meldung = status, meldung

    def _nachtraege(self, release: str) -> list[tuple[str, list[str], object]]:
        """Was in älteren Kacheln fehlen kann: (Beschreibung, Spalten, Abfrage-Baustein)."""
        konfig_abfrage = self.abfrage[release]
        liste = []
        if str(konfig_abfrage.get("fidelity_tabelle", "")).strip():
            liste.append((_z("Qualitätswerte", "quality values"), ["fidelity"], archiv.baue_fidelity_abfrage))
        if konfig_abfrage.get("mit_staubwerten"):
            liste.append((_z("Staubwerte", "dust values"), ["a_g", "e_bp_rp"], archiv.baue_staub_abfrage))
        # Messfehler in EINER Abfrage: Infrarot (WISE/2MASS, für den Infrarot-Detektor) + Gaia (Monte-Carlo,
        # Farbgüte). Erkannt an der ersten Spalte (die zuletzt hinzugekommene) – auch Kacheln, die einen Teil
        # schon haben, bekommen so den Rest (vorhandene Werte werden dabei nur noch einmal gleich geschrieben).
        spalten = ["phot_bp_rp_excess_factor"] + [s.split(".")[1] for s in archiv.WISE_FEHLER_SPALTEN]
        if str(konfig_abfrage.get("tmass_crossmatch", "")).strip():
            spalten += [s.split(".")[1] for s in archiv.TMASS_FEHLER_SPALTEN]
        spalten += [s.removeprefix("g.") for s in archiv.FEHLER_SPALTEN if s != "g.phot_bp_rp_excess_factor"]
        liste.append((_z("Messfehler", "measurement errors"), spalten, archiv.baue_ir_fehler_abfrage))
        return liste

    def _trage_vertrauen_nach(self, release: str) -> tuple[str, str] | None:
        """Ältere Kacheln um fehlende Spalten ergänzen (Qualität, Staub). None = weiter mit dem Download."""
        for titel, spalten, baue in self._nachtraege(release):
            ende = self._trage_spalten_nach(release, titel, spalten, baue)
            if ende:
                return ende
        return None

    def _trage_spalten_nach(self, release: str, titel: dict, spalten: list[str], baue) -> tuple[str, dict] | None:
        d, katalog, konfig_abfrage = self.downloads[release], self.kataloge[release], self.abfrage[release]
        stufe = int(self.g["kachel_stufe"])
        alle_n = max(1, int(self.g["auswerten_alle_kacheln"]))
        offen = [(s, nr) for s in self.g["schichten"] for nr in katalog.kacheln_ohne_spalte(s["name"], spalten[0])]
        fehler_in_folge = 0
        for i, (schicht, nr) in enumerate(offen):
            if d.stopp:
                return "angehalten", _z("Angehalten – 'Fortsetzen' macht weiter.", "Stopped – 'Resume' continues.")
            d.meldung = _z(f"{titel['de']} nachtragen: Kachel {i + 1}/{len(offen)}", f"Adding {titel['en']}: tile {i + 1}/{len(offen)}")
            try:
                werte = self._lade_in_teilen(baue, schicht, konfig_abfrage, *kachel_bereich(stufe, nr), d)
                fehler_in_folge = 0
            except archiv.DownloadAbgebrochen:
                return "angehalten", _z("Angehalten – 'Fortsetzen' macht weiter.", "Stopped – 'Resume' continues.")
            except archiv.ArchivUeberlastet as fehler:
                return "pausiert", _z(str(fehler), str(fehler))
            except Exception as fehler:               # noqa: BLE001
                fehler_in_folge += 1
                log.warning("%s für Kachel %s/%d fehlgeschlagen: %s", titel["de"], schicht["name"], nr, fehler)
                if fehler_in_folge >= 3:
                    return "fehler", _z(f"3 Fehler in Folge, angehalten. Letzter: {fehler}", f"3 errors in a row, stopped. Last: {fehler}")
                continue
            katalog.trage_nach(schicht["name"], nr, werte, spalten)
            self._neu_seit_auswertung += 1
            if self._neu_seit_auswertung >= alle_n:
                self._werte_sicher_aus(release, vollstaendig=False)
                self._neu_seit_auswertung = 0
        return None

    def _lade_in_teilen(self, baue, schicht: dict, konfig_abfrage: dict, von: int, bis: int, d: DownloadZustand,
                        tiefe: int = 0) -> pd.DataFrame:
        """Eine Nachtrag-Abfrage; reicht dem Archiv der Speicher nicht (sehr dichte Kachel, z. B. Richtung
        Milchstraßenzentrum), wird der Nummernbereich halbiert – bis zu 4-mal (also höchstens 16 Teile)."""
        try:
            return archiv.lade_kachel(baue(schicht, konfig_abfrage, von, bis), abbrechen=lambda: d.stopp,
                                      zeitlimit_s=60 * float(self.g["kachel_zeitlimit_min"]))
        except RuntimeError as fehler:
            if tiefe >= 4 or not archiv.ist_zu_gross(str(fehler)) or isinstance(fehler, archiv.DownloadAbgebrochen):
                raise
            log.info("Archiv: zu wenig Speicher für %d…%d – frage in zwei Hälften ab", von, bis)
            mitte = (von + bis) // 2
            return pd.concat([self._lade_in_teilen(baue, schicht, konfig_abfrage, von, mitte, d, tiefe + 1),
                              self._lade_in_teilen(baue, schicht, konfig_abfrage, mitte + 1, bis, d, tiefe + 1)],
                             ignore_index=True)

    def _lade_schleife(self, release: str) -> tuple[str, str]:
        """Lädt alle fehlenden Kacheln. Gibt (Endstatus, Meldung) zurück."""
        d, katalog = self.downloads[release], self.kataloge[release]
        konfig_abfrage = self.abfrage[release]
        stufe = int(self.g["kachel_stufe"])
        alle_n = max(1, int(self.g["auswerten_alle_kacheln"]))
        fehler_in_folge = 0
        ende = self._trage_vertrauen_nach(release)     # erst die Qualität des Vorhandenen sichern
        if ende:
            return ende
        for schicht in self.g["schichten"]:
            d.schicht = schicht["name"]
            fertig = katalog.vorhandene_kacheln(schicht["name"])
            geschafft = len(fertig)
            for kachel in lade_reihenfolge(stufe, self.g["lade_reihenfolge"]):
                if kachel in fertig:
                    continue                           # Fortsetzen: schon da -> überspringen
                if d.stopp:
                    return "angehalten", _z("Angehalten – 'Fortsetzen' lädt den Rest.", "Stopped – 'Resume' loads the rest.")
                von, bis = kachel_bereich(stufe, kachel)
                adql = archiv.baue_kachel_abfrage(schicht, konfig_abfrage, self.g, von, bis)
                titel = _titel(schicht)
                d.meldung = _z(f"{titel['de']}: Kachel {geschafft + 1}/{anzahl_kacheln(stufe)}",
                               f"{titel['en']}: tile {geschafft + 1}/{anzahl_kacheln(stufe)}")
                try:
                    roh = archiv.lade_kachel(adql, abbrechen=lambda: d.stopp,
                                             zeitlimit_s=60 * float(self.g["kachel_zeitlimit_min"]))
                    fehler_in_folge = 0
                except archiv.DownloadAbgebrochen:
                    return "angehalten", _z("Angehalten – 'Fortsetzen' lädt den Rest (fertige Kacheln bleiben).",
                                            "Stopped – 'Resume' loads the rest (finished tiles are kept).")
                except archiv.ArchivUeberlastet as fehler:
                    # NICHT erneut versuchen – das würde die Warteschlange nur verlängern
                    return "pausiert", _z(str(fehler), str(fehler))
                except Exception as fehler:           # noqa: BLE001
                    fehler_in_folge += 1
                    log.warning("Kachel %s/%d fehlgeschlagen: %s", schicht["name"], kachel, fehler)
                    if fehler_in_folge >= 3:
                        return "fehler", _z(f"3 Fehler in Folge, angehalten. Letzter: {fehler}", f"3 errors in a row, stopped. Last: {fehler}")
                    continue
                katalog.speichere_kachel(schicht["name"], kachel,
                                         bereite_kachel_auf(roh, schicht, float(self.g["r0_pc"]), self.nullpunkt(release)))
                d.kacheln_diese_sitzung += 1
                geschafft += 1
                self._neu_seit_auswertung += 1
                if self._neu_seit_auswertung >= alle_n:
                    # Zwischenstand: neue Sterne bekommen gleich ihre Markierungen
                    self._werte_sicher_aus(release, vollstaendig=False)
                    self._neu_seit_auswertung = 0
        d.meldung = _z("Alle Kacheln geladen – werte Detektoren aus …", "All tiles loaded – evaluating detectors …")
        self._werte_sicher_aus(release, vollstaendig=True)
        self._neu_seit_auswertung = 0
        return "fertig", _z("Katalog vollständig.", "Catalogue complete.")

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
        except Exception:                             # noqa: BLE001
            log.exception("Demo-Galaxis fehlgeschlagen")
            self.demo_status = "fehler"

    # ---------------------------------------------------------------- Radialgeschwindigkeiten aus Spektroskopie
    def _lade_spektren(self) -> None:
        """Einmal beim Start (eigener Thread, VizieR statt Gaia-Archiv): APOGEE/GALAH laden bzw. aus dem
        Zwischenspeicher lesen, dann für jeden Katalog mit Daten zuordnen und die Detektoren neu laufen lassen."""
        k = self.konfig.get("spektren", {})
        if not k.get("aktiv"):
            self.spektren_status = {"status": "aus"}
            return
        from scanner import spektren
        ordner = Path(self.g["katalog_ordner"]).parent / "spektren"
        ordner.mkdir(parents=True, exist_ok=True)
        tabellen, fehler = [], {}
        for eintrag in k["kataloge"]:
            datei = ordner / f"{eintrag['name']}.parquet"
            try:
                if not datei.is_file() or time.time() - datei.stat().st_mtime > float(k["neu_laden_tage"]) * 86400:
                    self.spektren_status = {"status": "laedt", "katalog": eintrag["name"]}
                    spalten = [eintrag[s] for s in ("id", "rv", "fehler", "streuung", "besuche") if eintrag.get(s)]
                    spektren.vereinheitliche(archiv.lade_vizier_spalten(eintrag["quelle"], spalten, self.g["vizier_spiegel"]),
                                             eintrag).to_parquet(datei, index=False)
                tabellen.append(pd.read_parquet(datei))
            except Exception as f:                    # noqa: BLE001 – ein Katalog darf ausfallen
                log.warning("Spektroskopie-Katalog %s: %s", eintrag["name"], f)
                fehler[eintrag["name"]] = str(f)
        self._spektren_roh = tabellen
        self.spektren_status = {"status": "fertig", "fehler": fehler}
        for quelle in ("dr3", "dr4"):
            if self.kataloge[quelle].hat_daten():
                self._werte_sicher_aus(quelle, vollstaendig=self.ist_vollstaendig(quelle))

    def _aktualisiere_rv(self, quelle: str) -> None:
        """Spektroskopie-Werte den Sternen dieses Katalogs zuordnen (rv_spektro.parquet). Nur lokal, Sekunden.
        Nur Sterne, die im Katalog sind – sonst müsste jede Abfrage eine Million fremde Zeilen mitlesen."""
        tabellen = getattr(self, "_spektren_roh", None)
        if not tabellen or self._quelle(quelle) == "demo":
            return
        from scanner import spektren
        k, katalog = self.konfig["spektren"], self.katalog(quelle)
        try:
            gaia = katalog._df("SELECT dr3_source_id AS source_id, rv_gaia AS radial_velocity FROM sterne "
                               "WHERE rv_gaia IS NOT NULL AND NOT isnan(rv_gaia)")
            ids = katalog._df("SELECT dr3_source_id AS source_id FROM sterne")["source_id"]
            versatz, info = {}, {}
            for t in tabellen:
                name = str(t["quelle"].iloc[0]) if len(t) else "?"
                versatz[name], paare = spektren.nullpunkt(t, gaia, int(k["min_vergleich"]))
                eintrag = next((e for e in k["kataloge"] if e["name"] == name), {})
                info[name] = {"titel": eintrag.get("titel", name), "sterne": int(len(t)),
                              "versatz_kms": round(versatz[name], 3), "vergleichssterne": paare}
            alle = spektren.kombiniere(tabellen, versatz)
            alle = alle[alle["source_id"].isin(ids)]
            ohne_gaia = ~alle["source_id"].isin(gaia["source_id"])
            katalog.speichere_rv_spektro(alle.reset_index(drop=True), {
                "erstellt_am": datetime.now(timezone.utc).isoformat(timespec="seconds"), "kataloge": info,
                "im_katalog": int(len(alle)), "neu_ohne_gaia": int(ohne_gaia.sum())})
        except Exception:                             # noqa: BLE001 – darf die Auswertung nie verhindern
            log.exception("Zuordnung der Spektroskopie-Werte fehlgeschlagen (%s)", quelle)

    # ---------------------------------------------------------------- Detektoren
    def _werte_sicher_aus(self, release: str, vollstaendig: bool) -> None:
        """Auswertung während des Downloads: ein Fehler darf den Download NICHT stoppen."""
        try:
            self.werte_detektoren_aus(release, vollstaendig=vollstaendig)
        except Exception:                             # noqa: BLE001
            log.exception("Zwischen-Auswertung der Detektoren fehlgeschlagen (%s)", release)

    def werte_detektoren_aus(self, quelle: str, vollstaendig: bool = True) -> int:
        """Lässt die vier Detektoren über die genau gemessenen Sterne (mit WISE) laufen.

        vollstaendig=False heißt: Zwischenstand während des Downloads. Die Schwellen der
        Detektoren (z. B. "auffällig im Vergleich zu ähnlichen Sternen") hängen von der
        Stichprobe ab – mit mehr Kacheln können sich Treffer also noch ändern.
        """
        with self._auswerte_sperre:
            return self._werte_aus(quelle, vollstaendig)

    def _werte_aus(self, quelle: str, vollstaendig: bool) -> int:
        katalog = self.katalog(quelle)
        self._aktualisiere_rv(quelle)              # neue Kacheln -> auch ihre Sterne bekommen Spektroskopie-Werte
        roh = katalog.daten_fuer_detektoren()
        if roh.empty:
            return 0
        grenze = float(self.konfig["qualitaet"]["min_vertrauen"])
        # Unglaubwürdige Messungen aus Detektoren UND Vergleichswerten heraushalten
        schlecht = detektoren.ist_unzuverlaessig(roh, grenze)
        ohne_wert = int(roh["fidelity"].isna().sum()) if "fidelity" in roh else len(roh)
        if schlecht.all():
            # Nichts Glaubwürdiges zum Auswerten – trotzdem speichern, sonst blieben alte Markierungen stehen
            daten, ergebnisse = pd.DataFrame({"source_id": pd.Series(dtype="int64"), "hr_z": pd.Series(dtype=float)}), {}
        else:
            daten = detektoren.bereite_vor(roh[~schlecht], self.konfig["hr_diagramm"], self.nullpunkt(quelle))
            ergebnisse = detektoren.fuehre_alle_aus(daten, self.konfig)
        flags = pd.DataFrame({"source_id": daten["source_id"].astype("int64"), "flags": 0})
        # hr_z für ALLE Sterne (nicht nur Treffer) – wird in der Infotafel angezeigt
        werte = pd.DataFrame({"source_id": daten["source_id"].astype("int64"), "hr_z": daten["hr_z"]})
        for name, tabelle in ergebnisse.items():
            if tabelle.empty:
                continue
            treffer = flags["source_id"].isin(tabelle["source_id"])
            flags.loc[treffer, "flags"] |= DETEKTOR_BITS[name]
            zusatz = [c for c in DETEKTOR_WERTE if c in tabelle.columns and c not in werte.columns]
            if zusatz:
                werte = werte.merge(tabelle[["source_id", *zusatz]], on="source_id", how="left")
        ergebnis = flags.merge(werte, on="source_id", how="left")
        for spalte in ("richtung", "kategorie", "ir_basis"):
            if spalte in ergebnis:
                ergebnis[spalte] = ergebnis[spalte].astype("string")
        for spalte in ("auf_hauptreihe", "v_lsr_3d"):
            if spalte in ergebnis:
                ergebnis[spalte] = ergebnis[spalte].astype("boolean")
        verdaechtig = katalog.unzuverlaessige_ids(grenze)
        if len(verdaechtig):
            zusatz = pd.DataFrame({"source_id": verdaechtig, "flags": QUALITAET_BIT})
            ergebnis = pd.concat([ergebnis[~ergebnis["source_id"].isin(verdaechtig)], zusatz], ignore_index=True)
            ergebnis["source_id"] = ergebnis["source_id"].astype("int64")
            ergebnis["flags"] = ergebnis["flags"].astype("int64")
        katalog.speichere_flags(ergebnis, {
            "unzuverlaessig": int(len(verdaechtig)),
            "ohne_vertrauenswert": ohne_wert,
            "ausgewertet_am": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sterne": int(len(daten)),
            "vollstaendig": bool(vollstaendig),
            "treffer": {n: int(len(ergebnisse.get(n, []))) for n in DETEKTOR_BITS},
            # Nachvollziehbarkeit: mit welchen Korrekturen ausgewertet wurde
            "parallaxe_nullpunkt_mas": self.nullpunkt(quelle),
            "staub_korrigiert": int(pd.to_numeric(daten.get("a_g"), errors="coerce").notna().sum())
                                if "a_g" in daten and self.konfig["hr_diagramm"].get("staub_korrektur") else 0,
        })
        return int((flags["flags"] > 0).sum())      # Detektor-Treffer

    # ---------------------------------------------------------------- Sterne
    def sterne_binaer(self, quelle: str, filter_: dict) -> bytes:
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
        }
        return binaer.kodiere(meta, spalten)

    # ---------------------------------------------------------------- Objekte & Planeten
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
                        df = pd.read_parquet(datei)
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
                        speicher.to_parquet(datei, index=False)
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
        except Exception:                             # noqa: BLE001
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
        werte["hr_z"] = zusatz.get("hr_z")
        v = werte.get("fidelity")
        werte["unzuverlaessig"] = bool(v is not None and v < float(self.konfig["qualitaet"]["min_vertrauen"]))
        treffer = [{"detektor": n, **detektor_info(n), "werte": {**werte, **zusatz}}
                   for n, bit in DETEKTOR_BITS.items() if int(werte.get("flags") or 0) & bit]
        planeten = [p for p in self.planeten_im_katalog(quelle) if p["stern_id"] == str(source_id)]
        quelle = self._quelle(quelle)
        epoche = self.abfrage[self.release_von(quelle)]["referenzepoche"]
        werte["tess"] = self.tess.fuer_stern(werte, epoche, tabelle=self._demo_toi() if quelle == "demo" else None)
        return {"werte": werte, "treffer": treffer, "planeten": planeten, "release": self.release_von(quelle),
                "demo": quelle == "demo", "links": links(werte, werte["dr3_source_id"] if quelle != "demo" else None)}

    def mitbeweger(self, quelle: str, source_id: int, radius_pc: float | None, max_dv: float | None) -> dict:
        """Sterne in der Nähe mit (fast) gleicher Geschwindigkeit wie der gewählte Stern."""
        k = self.konfig["mitbeweger"]
        radius = float(radius_pc if radius_pc is not None else k["radius_pc"])
        dv = float(max_dv if max_dv is not None else k["max_dv_kms"])
        if not 0 < radius <= float(k["max_radius_pc"]) or not 0 < dv <= float(k["max_dv_grenze"]):
            raise ValueError(sprache.text(_z(f"Umkreis bis {k['max_radius_pc']:g} pc, Unterschied bis {k['max_dv_grenze']:g} km/s.",
                                             f"Radius up to {k['max_radius_pc']:g} pc, difference up to {k['max_dv_grenze']:g} km/s.")))
        katalog = self.katalog(quelle)
        ref = katalog.stern(source_id)
        if ref is None:
            raise KeyError(source_id)
        if not np.isfinite(np.array([ref["vx"], ref["vy"], ref["vz"]], float)).all():
            raise ValueError(sprache.text(_z("Für diesen Stern ist keine Eigenbewegung bekannt.", "No proper motion is known for this star.")))
        mitte = (float(ref["x"]), float(ref["y"]), float(ref["z"]))
        nah = katalog.umgebung(*mitte, radius, ohne_bits=QUALITAET_BIT)     # Fehlmessungen zählen nicht
        nah = nah[nah["source_id"] != int(source_id)].reset_index(drop=True)
        v_ref = np.array([ref["vx"], ref["vy"], ref["vz"]], float)
        rv = ref.get("radial_velocity")
        ref_rv = rv is not None and not pd.isna(rv)
        pos, vel = nah[["x", "y", "z"]].to_numpy(float), nah[["vx", "vy", "vz"]].to_numpy(float)
        bekannt = np.isfinite(vel).all(axis=1)
        pos, vel, nah = pos[bekannt], vel[bekannt], nah[bekannt].reset_index(drop=True)
        if len(nah):
            abstand_v, sicher = physik.geschwindigkeitsabstand(pos, vel, nah["rv_bekannt"].to_numpy(bool), v_ref, ref_rv)
            zufall = physik.zufalls_mitbeweger(pos, vel, nah["rv_bekannt"].to_numpy(bool), v_ref, ref_rv, dv)
        else:
            abstand_v, sicher, zufall = np.array([]), np.array([], bool), 0.0
        # Gebunden-Prüfung für ALLE Nachbarn: Ein gebundener Partner bewegt sich per Definition mit, auch
        # wenn seine Bahnbewegung (bei engen Paaren einige km/s) über der Tempo-Grenze für Haufen liegt
        alle_bindung = self._bindung(ref, nah) if len(nah) else None
        gebunden_alle = alle_bindung["gebunden"] if alle_bindung else np.zeros(len(nah), bool)
        passt = np.flatnonzero((abstand_v <= dv) | gebunden_alle)
        bindung = {s: w[passt] for s, w in alle_bindung.items()} if alle_bindung and len(passt) else None
        entfernung = np.linalg.norm(pos[passt] - np.array(mitte), axis=1) if len(passt) else np.array([])
        reihenfolge = np.argsort(entfernung)[: int(k["max_treffer"])]
        treffer = [{"source_id": str(int(nah["source_id"].iloc[passt[j]])),
                    "x": float(pos[passt[j], 0]), "y": float(pos[passt[j], 1]), "z": float(pos[passt[j], 2]),
                    "abstand_pc": round(float(entfernung[j]), 3), "dv_kms": round(float(abstand_v[passt[j]]), 2),
                    "sicher": bool(sicher[passt[j]]),
                    **({"gebunden": bool(bindung["gebunden"][j]), "s_pc": round(float(bindung["s_pc"][j]), 4),
                        "dv_quer_kms": round(float(bindung["dv_quer_kms"][j]), 3),
                        "v_flucht_kms": round(float(bindung["v_flucht_kms"][j]), 3)} if bindung else {})}
                   for j in reihenfolge]
        # Messfehler: Wie sicher ist jeder Treffer? (Monte-Carlo, physik.mitbewegung_wahrscheinlichkeit)
        n_mc = int(k.get("monte_carlo", 0))
        mit_fehlern = False
        if n_mc and treffer:
            auswahl = nah.iloc[[passt[j] for j in reihenfolge]].reset_index(drop=True)
            w_n, w_r = self._mc_werte(auswahl), self._mc_werte(pd.DataFrame([ref]))
            mit_fehlern = bool(np.isfinite(w_r["pmra_error"]).all())
            if mit_fehlern:
                w_r1 = {s: v[0] for s, v in w_r.items()}
                p = physik.mitbewegung_wahrscheinlichkeit(w_r1, w_n, dv, n_mc)
                masse_ref = float(self._masse(ref["abs_g"], ref["bp_rp"]))
                p_bindung = physik.bindung_wahrscheinlichkeit(
                    w_r1, w_n, masse_ref, self._masse(auswahl["abs_g"].to_numpy(float), auswahl["bp_rp"].to_numpy(float)), n_mc)
                for t, pw, pb, fehler_da in zip(treffer, p, p_bindung, w_n["fehler_bekannt"]):
                    if fehler_da:
                        t["wahrscheinlichkeit"] = round(float(pw), 3)
                        t["p_gebunden"] = round(float(pb), 3)
        hinweis = None
        if int(ref.get("flags") or 0) & QUALITAET_BIT:
            hinweis = sprache.text(_z("Achtung: Die Messung des gewählten Sterns gilt als unzuverlässig.",
                                      "Caution: the measurement of the selected star is considered unreliable."))
        elif not ref_rv:
            hinweis = sprache.text(_z("Dem gewählten Stern fehlt die Radialgeschwindigkeit – alle Treffer sind nur Kandidaten.",
                                      "The selected star has no radial velocity – all hits are only candidates."))
        return {"anzahl": int(len(passt)), "geprueft": int(len(nah)), "zufall_erwartet": round(zufall, 1),
                "gebunden": int(bindung["gebunden"].sum()) if bindung else 0,
                "masse_sonnen": round(float(self._masse(ref["abs_g"], ref["bp_rp"])), 2),
                "radius_pc": radius, "max_dv_kms": dv, "treffer": treffer, "hinweis": hinweis,
                "monte_carlo": n_mc if mit_fehlern else 0,
                "wahrscheinlich": sum(1 for t in treffer if t.get("wahrscheinlichkeit", 0) >= 0.9)}

    @staticmethod
    def _mc_werte(df: pd.DataFrame) -> dict:
        """Tabelle -> Spalten-Arrays für physik.ziehe_messwerte (+ Blickrichtung aus x, y, z, rv_bekannt)."""
        spalten = ("ra", "dec", "parallax", "parallax_error", "parallaxe_nullpunkt", "pmra", "pmdec", "pmra_error",
                   "pmdec_error", "pmra_pmdec_corr", "parallax_pmra_corr", "parallax_pmdec_corr", "radial_velocity",
                   "rv_fehler", "distanz_pc", "distanz_lo", "distanz_hi")
        w = {s: pd.to_numeric(df[s], errors="coerce").to_numpy(float) if s in df else np.full(len(df), np.nan) for s in spalten}
        w["parallaxe_nullpunkt"] = np.nan_to_num(w["parallaxe_nullpunkt"])
        w["distanz_quelle"] = df["distanz_quelle"].astype(str).to_numpy() if "distanz_quelle" in df else np.full(len(df), "parallaxe")
        pos = df[["x", "y", "z"]].to_numpy(float)
        w["richtung"] = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-12)
        w["rv_bekannt"] = np.isfinite(w["radial_velocity"])
        w["fehler_bekannt"] = np.isfinite(w["pmra_error"]) & np.isfinite(w["pmdec_error"])
        return w

    # ---------------------------------------------------------------- Bahn eines Sterns (galpy)
    def bahn(self, quelle: str, source_id: int) -> dict:
        """Genaue Bahn im Milchstraßen-Potential. Erster Aufruf startet die Rechnung im Hintergrund
        ({"status": "rechnet"}); danach kommt das Ergebnis aus dem Zwischenspeicher."""
        quelle = self._quelle(quelle)
        zeile = self.katalog(quelle).stern(source_id)
        if zeile is None:
            raise KeyError(source_id)
        werte = {k: json_wert(zeile.get(k)) for k in ("ra", "dec", "distanz_pc", "pmra", "pmdec", "radial_velocity",
                                                      "vx", "vy", "vz", "flags", "x", "y", "z",
                                                      # Messfehler für den Bahnfächer (Monte-Carlo)
                                                      "parallax", "parallax_error", "parallaxe_nullpunkt", "pmra_error",
                                                      "pmdec_error", "pmra_pmdec_corr", "parallax_pmra_corr",
                                                      "parallax_pmdec_corr", "rv_fehler", "distanz_lo", "distanz_hi",
                                                      "distanz_quelle")}
        if any(werte[k] is None for k in ("ra", "dec", "distanz_pc", "pmra", "pmdec")):
            raise ValueError(sprache.text(_z("Für diesen Stern fehlen Entfernung oder Eigenbewegung – keine Bahn möglich.",
                                             "Distance or proper motion missing for this star – no orbit possible.")))
        kb = self.konfig["bahnen"]
        einstellung = {"potential": kb["potential"], "zeitraum_myr": float(kb["zeitraum_myr"]),
                       "schritte": int(kb["schritte"]), "sonne_pekuliar_kms": list(self.konfig["geschwindigkeit"]["sonne_pekuliar_kms"]),
                       "z_sonne_pc": float(self.g["z_sonne_pc"]),
                       "monte_carlo": int(kb.get("monte_carlo", 0) if physik.galpy_mit_c() else kb.get("monte_carlo_ohne_c", 0)),
                       "monte_carlo_schritte": int(kb.get("monte_carlo_schritte", 201))}
        schluessel = archiv.cache_schluessel(json.dumps({"q": quelle, "s": int(source_id), "w": werte, "e": einstellung},
                                                         sort_keys=True, default=str))
        datei = self.katalog(quelle).ordner / "bahnen" / f"{schluessel}.json"
        with self._sperre:
            stand = self._bahnen.get(schluessel)
            if stand is None and datei.is_file():
                stand = self._bahnen[schluessel] = json.loads(datei.read_text(encoding="utf-8"))
            if stand is None:
                stand = self._bahnen[schluessel] = {"status": "rechnet", "c_teil": physik.galpy_mit_c()}
                self._bahn_arbeiter.submit(contextvars.copy_context().run, self._rechne_bahn, schluessel, datei, werte, einstellung)
        return {**stand, "population": self._population(werte)}

    def _rechne_bahn(self, schluessel: str, datei: Path, w: dict, e: dict) -> None:
        start = time.time()
        try:
            b = physik.integriere_bahn(w["ra"], w["dec"], w["distanz_pc"], w["pmra"], w["pmdec"], w["radial_velocity"],
                                       e["zeitraum_myr"], e["schritte"], e["potential"], e["sonne_pekuliar_kms"], e["z_sonne_pc"])
            ergebnis = {"status": "fertig", "rechenzeit_s": round(time.time() - start, 1),
                        "punkte": [[round(float(t), 3), round(float(x), 2), round(float(y), 2), round(float(z), 2)]
                                   for t, x, y, z in zip(b["t_myr"], b["x"], b["y"], b["z"])],
                        **{k: json_wert(v) for k, v in b.items() if k not in ("t_myr", "x", "y", "z")}}
        except Exception as fehler:                   # noqa: BLE001
            log.exception("Bahnberechnung fehlgeschlagen")
            with self._sperre:
                self._bahnen[schluessel] = {"status": "fehler", "meldung": str(fehler)}
            return
        fehler_da = w.get("pmra_error") is not None and w.get("pmdec_error") is not None
        if e.get("monte_carlo") and fehler_da:
            ergebnis["faecher_status"] = "rechnet"           # Hauptbahn schon zeigen, Fächer folgt
        with self._sperre:
            self._bahnen[schluessel] = ergebnis
        if ergebnis.get("faecher_status"):
            try:
                ergebnis = {**ergebnis, **self._bahn_faecher(w, e), "faecher_status": "fertig"}
            except Exception as fehler:               # noqa: BLE001 – die Hauptbahn bleibt gültig
                log.exception("Bahnfächer fehlgeschlagen")
                ergebnis = {**ergebnis, "faecher_status": "fehler", "faecher_meldung": str(fehler)}
        datei.parent.mkdir(parents=True, exist_ok=True)
        datei.write_text(json.dumps(ergebnis), encoding="utf-8")
        with self._sperre:
            self._bahnen[schluessel] = ergebnis

    def _bahn_faecher(self, w: dict, e: dict) -> dict:
        """Messfehler -> mehrere mögliche Bahnen (Monte-Carlo). Spannweite (16./50./84. Perzentil, entspricht ±1σ)
        und die Bahnen selbst (ausgedünnt) für die Karte. Einzeln nacheinander gerechnet: galpy ohne C-Teil
        braucht für mehrere Bahnen auf einmal unverhältnismäßig lange."""
        start = time.time()
        z = physik.ziehe_messwerte({k: np.atleast_1d(np.nan if v is None else v) for k, v in w.items()},
                                   int(e["monte_carlo"]), seed=0)
        kennzahlen = {k: [] for k in ("rperi_kpc", "rapo_kpc", "zmax_kpc", "exzentrizitaet")}
        faecher = []
        for j in range(int(e["monte_carlo"])):
            d = float(z["d_pc"][0, j])
            if not np.isfinite(d):
                continue
            b = physik.integriere_bahn(w["ra"], w["dec"], d, float(z["pmra"][0, j]), float(z["pmdec"][0, j]),
                                       float(z["rv"][0, j]), e["zeitraum_myr"], e["monte_carlo_schritte"], e["potential"],
                                       e["sonne_pekuliar_kms"], e["z_sonne_pc"])
            for k in kennzahlen:
                kennzahlen[k].append(float(b[k]))
            faecher.append([[round(float(x), 1), round(float(y), 1), round(float(zz), 1)] for x, y, zz in zip(b["x"], b["y"], b["z"])])
        streuung = {k: [round(float(p), 4) for p in np.percentile(v, [16, 50, 84])] for k, v in kennzahlen.items() if v}
        return {"streuung": streuung, "faecher": faecher, "monte_carlo": len(faecher),
                "faecher_zeit_s": round(time.time() - start, 1)}

    # ---------------------------------------------------------------- Gruppen finden (HDBSCAN)
    def haufen(self, quelle: str, source_id: int, radius_pc: float | None) -> dict:
        """Sternhaufen/Bewegungsgruppen im Umkreis eines Sterns. Wie bei den Bahnen: Der erste Aufruf
        startet die Rechnung im Hintergrund ({"status": "rechnet"}), danach kommt das gespeicherte Ergebnis."""
        k = self.konfig["haufen"]
        radius = float(radius_pc if radius_pc is not None else k["radius_pc"])
        if not 0 < radius <= float(k["max_radius_pc"]):
            raise ValueError(sprache.text(_z(f"Umkreis bis {k['max_radius_pc']:g} pc.", f"Radius up to {k['max_radius_pc']:g} pc.")))
        quelle = self._quelle(quelle)
        katalog = self.katalog(quelle)
        ref = katalog.stern(source_id)
        if ref is None:
            raise KeyError(source_id)
        mitte = [round(float(ref[a]), 2) for a in ("x", "y", "z")]
        einstellung = {s: k[s] for s in ("max_sterne", "min_parallaxe_snr", "skala_ort_pc", "skala_tempo_kms", "min_groesse",
                                         "min_dichte", "max_anteil_gruppe", "mitglied_max_abw_kms", "mitglied_radius_faktor",
                                         "min_kontrast", "max_ausdehnung_anteil", "abgleich_faktor", "abgleich_dv_kms")}
        # Der Sternbestand gehört zum Schlüssel: Nach neuen Kacheln wird neu gesucht
        bestand = katalog.statistik()["sterne"]
        schluessel = archiv.cache_schluessel(json.dumps({"q": quelle, "m": mitte, "r": radius, "e": einstellung, "n": bestand},
                                                         sort_keys=True))
        datei = katalog.ordner / "haufen" / f"{schluessel}.json"
        with self._sperre:
            stand = self._haufen.get(schluessel)
            if stand is None and datei.is_file():
                stand = self._haufen[schluessel] = json.loads(datei.read_text(encoding="utf-8"))
            if stand is None:
                stand = self._haufen[schluessel] = {"status": "rechnet"}
                self._haufen_arbeiter.submit(contextvars.copy_context().run, self._rechne_haufen, schluessel, datei,
                                             quelle, mitte, radius, einstellung)
        return stand

    def _rechne_haufen(self, schluessel: str, datei: Path, quelle: str, mitte: list[float], radius: float, e: dict) -> None:
        from scanner import haufen

        start = time.time()
        try:
            nah = self.katalog(quelle).umgebung(*mitte, radius, ohne_bits=QUALITAET_BIT)
            with np.errstate(divide="ignore", invalid="ignore"):
                snr = nah["parallax"].to_numpy(float) / nah["parallax_error"].to_numpy(float)
            nah = nah[(snr >= float(e["min_parallaxe_snr"])) & np.isfinite(nah[["vx", "vy", "vz"]].to_numpy(float)).all(axis=1)]
            pos = nah[["x", "y", "z"]].to_numpy(float)
            abstand = np.linalg.norm(pos - np.array(mitte), axis=1)
            radius_effektiv = radius
            if len(nah) > int(e["max_sterne"]):
                # Zu viele: die nächsten max_sterne behalten (kleinerer Umkreis, aber vollständig)
                auswahl = np.argsort(abstand)[: int(e["max_sterne"])]
                radius_effektiv = float(abstand[auswahl[-1]])
                nah, pos = nah.iloc[np.sort(auswahl)].reset_index(drop=True), pos[np.sort(auswahl)]
            ergebnis = haufen.finde_gruppen(pos, nah[["vx", "vy", "vz"]].to_numpy(float), nah["rv_bekannt"].to_numpy(bool), e)
            bekannte = haufen.bekannte_aus_objekten(self.objekte()["objekte"])
            # Gezeigt werden nur Gruppen mit deutlichem Kontrast; die übrigen Kandidaten werden nur gezählt
            gruppen = haufen.vergleiche_mit_bekannten([g for g in ergebnis["gruppen"] if g["kompakt"]], bekannte,
                                                      e["abgleich_faktor"], e["abgleich_dv_kms"])
            ids = nah["source_id"].to_numpy(np.int64)
            for g in gruppen:
                g["mitglieder"] = [str(int(i)) for i in ids[ergebnis["labels"] == g["nr"]]]
                for s in ("entfernung_pc", "r50_pc", "streuung_kms", "erwartet", "kontrast", "bekannt_abstand_pc", "bekannt_dv_kms"):
                    if g.get(s) is not None:
                        g[s] = round(float(g[s]), 3)
                for s in ("mitte", "v_quer", "v_raum"):
                    if g.get(s) is not None:
                        g[s] = [round(w, 2) for w in g[s]]
            stand = {"status": "fertig", "rechenzeit_s": round(time.time() - start, 1), "geprueft": int(len(nah)),
                     "radius_pc": radius, "radius_effektiv_pc": round(radius_effektiv, 2), "mitte": mitte,
                     "zufall_gruppen": ergebnis["zufall_gruppen"], "gruppen": gruppen,
                     "verworfen": len(ergebnis["gruppen"]) - len(gruppen),
                     "bekannte_im_katalog": int(len(bekannte)), "einstellung": e}
            datei.parent.mkdir(parents=True, exist_ok=True)
            datei.write_text(json.dumps(stand), encoding="utf-8")
        except Exception as fehler:                   # noqa: BLE001
            log.exception("Gruppensuche fehlgeschlagen")
            stand = {"status": "fehler", "meldung": str(fehler)}
        with self._sperre:
            self._haufen[schluessel] = stand

    def _population(self, w: dict) -> dict | None:
        """Dünne/dicke Scheibe/Halo nach Bensby et al. (2014) – nur mit voller 3D-Geschwindigkeit."""
        if w.get("radial_velocity") is None or any(w.get(k) is None for k in ("vx", "vy", "vz")):
            return None
        u_, v_, w_ = physik.geschwindigkeit_lsr(w["vx"], w["vy"], w["vz"], self.konfig["geschwindigkeit"]["sonne_pekuliar_kms"])
        p = physik.populations_wahrscheinlichkeit(u_, v_, w_)
        return {"wahrscheinlichkeit": {n: round(float(v), 4) for n, v in p.items()},
                "v_lsr_kms": [round(float(u_), 1), round(float(v_), 1), round(float(w_), 1)]}

    def _masse(self, abs_g, bp_rp):
        hr = self.konfig["hr_diagramm"]
        return physik.masse_aus_helligkeit(abs_g, bp_rp, hr["wd_steigung"], hr["wd_achsenabschnitt"])

    def _bindung(self, ref: dict, nachbarn: pd.DataFrame) -> dict | None:
        """Gravitativ gebunden? (physik.gebunden_pruefung) – None, wenn Messwerte fehlen."""
        noetig = ("ra", "dec", "pmra", "pmdec", "parallax", "parallax_error", "distanz_pc")
        if any(ref.get(s) is None or pd.isna(ref.get(s)) for s in noetig):
            return None
        spalten = {s: nachbarn[s].to_numpy(float) for s in ("ra", "dec", "pmra", "pmdec", "parallax", "parallax_error")}
        return physik.gebunden_pruefung(ref, spalten, float(self._masse(ref.get("abs_g"), ref.get("bp_rp"))),
                                        self._masse(nachbarn["abs_g"].to_numpy(float), nachbarn["bp_rp"].to_numpy(float)))

    def _demo_toi(self) -> pd.DataFrame:
        """Künstliche TESS-Kandidaten zur Demo-Galaxis (einmal erzeugt, als Datei gespeichert)."""
        datei = self.kataloge["demo"].ordner / "toi_demo.csv"
        if getattr(self, "_demo_toi_tabelle", None) is not None and datei.is_file():
            return self._demo_toi_tabelle
        if datei.is_file():
            tabelle = pd.read_csv(datei, dtype={"toi": str})
        else:
            sterne = self.kataloge["demo"]._df(
                "SELECT source_id, ra, dec, pmra, pmdec, parallax FROM sterne WHERE schicht = 'nah' AND distanz_pc < 40")
            tabelle = erzeuge_demo_toi(sterne, gaia_epoche=float(self.abfrage["dr3"]["referenzepoche"]),
                                       toi_epoche=float(self.konfig["tess"]["epoche"]))
            datei.parent.mkdir(parents=True, exist_ok=True)
            tabelle.to_csv(datei, index=False)
        self._demo_toi_tabelle = tabelle
        return tabelle

    def _detektor_werte(self, quelle: str, source_id: int) -> dict:
        datei = self.katalog(quelle).ordner / "flags.parquet"
        if not datei.is_file():
            return {}
        import duckdb
        con = duckdb.connect()
        try:
            df = con.execute(f"SELECT * FROM read_parquet('{datei.as_posix()}') WHERE source_id = ?",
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

    # ---------------------------------------------------------------- Suche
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

    # ---------------------------------------------------------------- Export
    def export_zip(self, quelle: str, filter_: dict) -> tuple[bytes, dict]:
        """ZIP mit Metadaten + CSV. Rückgabe: (Datei, {"geliefert", "passend"}) – der Aufrufer muss
        melden, wenn nicht alle passenden Sterne in die Datei gepasst haben."""
        katalog = self.katalog(quelle)
        grenze = int(self.g.get("max_export_sterne", 1_000_000))
        passend = katalog.anzahl(filter_)
        info = {"geliefert": min(passend, grenze), "passend": passend}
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
                "hinweis": (f"Nur die {grenze:,} nächsten von {passend:,} passenden Sternen (Grenze max_export_sterne "
                            "in config.toml). Für alle: Filter enger stellen.").replace(",", ".") if passend > grenze else None,
                "parallaxe_nullpunkt_mas": self.nullpunkt(quelle),
                "zitierhinweis": ZITIERHINWEIS + " Distances: Bailer-Jones et al. (2021), AJ 161, 147.",
            }, indent=2, ensure_ascii=False, default=str))
            z.writestr("sterne.csv", katalog.export_csv(filter_, grenze))
        return puffer.getvalue(), info
