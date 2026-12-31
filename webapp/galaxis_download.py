"""Galaxis-Dienst, Teil Download: Kacheln aus dem Gaia-Archiv laden, Spalten nachtragen, Teilabfragen.

Als Mixin in GalaxisDienst eingebunden (webapp/galaxis.py) – die Methoden greifen auf dessen Zustand zu
(self.downloads, self.kataloge, self.abfrage …). Ausgelagert nur der Übersicht wegen, Verhalten unverändert.
"""

from __future__ import annotations

import contextvars
import json
import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Callable

import pandas as pd

from scanner import archiv, sprache, vertraege
from scanner import kachel_dr4
from scanner.dateien import geduldig, ist_platte_voll, schreibe_text
from scanner.kacheln import anzahl_kacheln, kachel_bereich, lade_reihenfolge
from scanner.katalog import Katalog, bereite_kachel_auf

log = logging.getLogger(__name__)


def _z(de: str, en: str) -> dict:
    """Zweisprachiger Text; welche Sprache gezeigt wird, entscheidet sprache.text() beim Ausliefern."""
    return {"de": de, "en": en}


def _titel(eintrag: dict) -> dict:
    """Titel einer Schicht/eines Objektkatalogs aus config.toml (titel, titel_en)."""
    return _z(eintrag["titel"], eintrag.get("titel_en", eintrag["titel"]))


@dataclass
class DownloadZustand:
    status: str = "bereit"          # bereit | laeuft | pausiert | angehalten | fertig | fehler
    meldung: dict | str = ""        # zweisprachig ({"de", "en"}), übersetzt erst beim Ausliefern
    schicht: str = ""
    fertig: dict = field(default_factory=dict)       # Schicht -> fertige Kacheln
    gesamt_kacheln: int = 0
    gestartet: float = 0.0
    dauern: list = field(default_factory=list)       # Sekunden je geladener Kachel (laufende Schicht)
    kachel_seit: float = 0.0
    stopp: bool = False


class DownloadMixin:
    WIEDERHOLUNG_PAUSEN_S: tuple[float, ...] = (15.0, 60.0)      # so lange warten vor dem 2. und 3. Versuch einer Abfrage
    DURCHGAENGE = 3                                              # so oft werden fehlgeschlagene Kacheln noch einmal angegangen

    # Was dieser Teil vom GalaxisDienst benutzt (dort angelegt) – nur für die Typprüfung angegeben
    g: dict
    abfrage: dict[str, dict]
    downloads: dict[str, DownloadZustand]
    kataloge: dict[str, Katalog]
    _arbeiter: ThreadPoolExecutor
    _quelle: Callable[[str], str]
    nullpunkt: Callable[[str], float]
    nullpunkt_je_stern: Callable[[str], bool]
    fehler_faktor: Callable[[str], float]
    _werte_sicher_aus: Callable[..., None]

    # ---------------------------------------------------------------- Download (echt)
    def _wunsch_datei(self, release: str):
        return self.kataloge[release].ordner / "download_soll_laufen.json"

    def _merke_wunsch(self, release: str, laufen: bool) -> None:
        """Merkt sich über einen Neustart hinweg, ob der Download laufen SOLL (der Nutzer hat ihn gestartet und
        weder angehalten noch ist er fertig). Anlass: Die App startet den Server bei Änderungen neu – danach
        stand der Download stundenlang still, bis jemand „Fortsetzen“ klickte."""
        datei = self._wunsch_datei(release)
        try:
            schreibe_text(json.dumps({"soll_laufen": bool(laufen), "seit": time.time()}), datei)
        except OSError as fehler:                 # nur eine Bequemlichkeit – darf nie den Download stören
            log.warning("Download-Wunsch nicht gespeichert: %s", fehler)

    def soll_laufen(self, release: str) -> bool:
        """War der Download vor dem Neustart gewollt? (Datei fehlt oder ist kaputt: nein)"""
        try:
            return bool(json.loads(geduldig(self._wunsch_datei(release).read_text, encoding="utf-8")).get("soll_laufen"))
        except (OSError, ValueError):
            return False

    def setze_downloads_fort(self) -> list[str]:
        """Beim Start: alle Downloads wieder aufnehmen, die vor dem Neustart liefen. Rückgabe: welche."""
        fortgesetzt = [r for r in self.downloads if r != "dr3" and self.soll_laufen(r)]     # DR3 nur noch von Hand
        for r in fortgesetzt:
            log.info("Download %s lief vor dem Neustart – wird automatisch fortgesetzt.", r)
            self.starte_download(r)
        return fortgesetzt

    def starte_download(self, release: str = "dr4") -> None:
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
        d.dauern = []
        self._merke_wunsch(release, True)
        # Sprache der Anfrage mitgeben (z. B. für Archiv-Fehlermeldungen im Hintergrund-Thread)
        self._arbeiter.submit(contextvars.copy_context().run, self._lade_kacheln, release)

    def stoppe_download(self, release: str = "dr4") -> None:
        d = self.downloads[self._quelle(release)]
        if d.status not in ("laeuft", "wartet"):
            return
        d.stopp = True
        self._merke_wunsch(self._quelle(release), False)       # bewusst angehalten -> nach Neustart NICHT fortsetzen
        # Sofortige Rückmeldung; der Download-Thread bricht den Archiv-Auftrag innerhalb
        # weniger Sekunden ab (archiv.lade_kachel fragt regelmäßig nach)
        d.meldung = _z("Wird angehalten – breche den laufenden Archiv-Auftrag ab …", "Stopping – aborting the running archive job …")

    def _lade_kacheln(self, release: str = "dr4") -> None:
        d = self.downloads[release]
        d.status, d.gestartet = "laeuft", time.time()
        self._neu_seit_auswertung = 0
        meldung: dict | str
        try:
            status, meldung = self._lade_schleife(release)       # meldung: zweisprachig {"de", "en"}
        except Exception as fehler:
            log.exception("Download abgebrochen")
            status, meldung = "fehler", _z(str(fehler), str(fehler))
        # Angehalten / pausiert / Fehler: was schon geladen ist, trotzdem auswerten –
        # VOR dem Setzen des Endstatus, damit die Oberfläche danach gleich die Markierungen sieht
        if self._neu_seit_auswertung > 0:
            d.meldung = _z("Werte die geladenen Sterne aus …", "Evaluating the loaded stars …")
            self._werte_sicher_aus(release, vollstaendig=False)
        minuten = float(self.g.get("pause_weiter_nach_min", 0))
        if status == "pausiert" and minuten > 0 and isinstance(meldung, dict):
            meldung = _z(f"{meldung['de']} Geht in {minuten:g} Minuten von selbst weiter.", f"{meldung['en']} Continues by itself in {minuten:g} minutes.")
            self._plane_fortsetzung(release, 60 * minuten)
        d.status, d.meldung = status, meldung
        # Fertig oder 3 Fehler in Folge: nach einem Neustart nicht von selbst weitermachen. Pausiert (Archiv
        # überlastet) und angehalten bleiben wie gemerkt (angehalten wurde schon in stoppe_download gemerkt).
        if status in ("fertig", "fehler"):
            self._merke_wunsch(release, False)

    def _plane_fortsetzung(self, release: str, sekunden: float) -> None:
        """Nach einer Pause von selbst weitermachen – außer jemand hat inzwischen angehalten oder schon fortgesetzt."""
        d = self.downloads[release]
        start = d.gestartet

        def weiter() -> None:
            if d.status == "pausiert" and d.gestartet == start and self.soll_laufen(release):
                log.info("Download %s geht nach der Pause weiter.", release)
                self.starte_download(release)
        uhr = threading.Timer(sekunden, weiter)
        uhr.daemon = True
        uhr.start()

    def _nachtraege(self, release: str) -> list[tuple[dict, list[str], Callable[..., str]]]:
        """Was in älteren Kacheln fehlen kann: (Beschreibung, Spalten, Abfrage-Baustein)."""
        konfig_abfrage = self.abfrage[release]
        if konfig_abfrage.get("nss_dr4"):
            return []                             # DR4: unvollständige Kacheln werden ganz neu geladen (_unvollstaendig)
        liste = []
        if str(konfig_abfrage.get("fidelity_tabelle", "")).strip():
            liste.append((_z("Qualitätswerte", "quality values"), ["fidelity"], archiv.baue_fidelity_abfrage))
        if konfig_abfrage.get("mit_staubwerten"):
            liste.append((_z("Staubwerte", "dust values"), ["a_g", "e_bp_rp"], archiv.baue_staub_abfrage))
        # Die allerersten Kacheln entstanden, bevor 2MASS mitgeladen wurde. Ohne Ks vergleicht der Infrarot-Detektor
        # dort nur über W1, das bei hellen Sternen oft überbelichtet ist.
        if str(konfig_abfrage.get("tmass_crossmatch", "")).strip():
            liste.append((_z("2MASS-Helligkeiten", "2MASS magnitudes"), ["ks_m", "j_m", "h_m", "tmass_ph_qual"],
                          archiv.baue_tmass_abfrage))
        # Messfehler in EINER Abfrage: Infrarot (WISE/2MASS, für den Infrarot-Detektor) + Gaia (Monte-Carlo,
        # Farbgüte). Erkannt an der ersten Spalte (die zuletzt hinzugekommene) – auch Kacheln, die einen Teil
        # schon haben, bekommen so den Rest (vorhandene Werte werden dabei nur noch einmal gleich geschrieben).
        name = archiv.spalten_name
        neueste = archiv.NEUESTE_FEHLER_SPALTE
        spalten = [neueste] + [name(s) for s in archiv.WISE_FEHLER_SPALTEN]
        if str(konfig_abfrage.get("tmass_crossmatch", "")).strip():
            spalten += [name(s) for s in archiv.TMASS_FEHLER_SPALTEN]
        spalten += [name(s) for s in archiv.fehler_spalten(konfig_abfrage) if name(s) != neueste]
        liste.append((_z("Messfehler", "measurement errors"), spalten, archiv.baue_ir_fehler_abfrage))
        return liste

    def _in_schritten(self, release: str, schicht: dict) -> bool:
        """Diese Schicht in kleinen Schritten laden (scanner/kachel_dr4.py)? Nur DR4, nur die Schicht mit Infrarot."""
        return bool(self.abfrage[release].get("nss_dr4") and schicht.get("mit_wise"))

    def _unvollstaendig(self, release: str, schicht: dict) -> set[int]:
        """Kacheln aus einer älteren Version ohne Doppelstern-Spalten. Sie bleiben nutzbar, bis die neue da ist."""
        return set(self.kataloge[release].kacheln_ohne_spalte(schicht["name"], "nss_typ")) if self._in_schritten(release, schicht) else set()

    def _lade_eine_kachel(self, release: str, schicht: dict, kachel: int, d: DownloadZustand) -> pd.DataFrame:
        von, bis = kachel_bereich(int(self.g["kachel_stufe"]), kachel)
        konfig_abfrage = self.abfrage[release]
        grenze = 60 * float(self.g["kachel_zeitlimit_min"])

        def lader(adql: str, hochladen: pd.DataFrame | None = None) -> pd.DataFrame:
            zusatz = {"hochladen": hochladen} if hochladen is not None else {}
            return self._mit_wiederholung(lambda: archiv.lade_kachel(adql, abbrechen=lambda: d.stopp, zeitlimit_s=grenze, **zusatz), d)

        if not self._in_schritten(release, schicht):
            return lader(archiv.baue_kachel_abfrage(schicht, konfig_abfrage, self.g, von, bis))
        kopf = d.meldung if isinstance(d.meldung, dict) else _z(d.meldung, d.meldung)

        def melde(de: str, en: str) -> None:
            d.meldung = _z(f"{kopf['de']} – {de}", f"{kopf['en']} – {en}")

        def irsa(adql: str, hochladen: pd.DataFrame) -> pd.DataFrame:
            if d.stopp:
                raise archiv.DownloadAbgebrochen("angehalten")
            return archiv.frage_irsa(adql, hochladen)
        return kachel_dr4.lade(schicht, konfig_abfrage, von, bis, lader, irsa, melde)

    def _mit_wiederholung(self, laden: Callable[[], pd.DataFrame], d: DownloadZustand) -> pd.DataFrame:
        """Kurze Störungen des Archivs überbrücken: höchstens zweimal nach einer Pause noch einmal (archiv.ist_voruebergehend).
        Anlass (15.12.2026): Ein einzelner Serverfehler verwarf die halbfertige Kachel oder ließ sie ohne alte Nummern."""
        for pause in self.WIEDERHOLUNG_PAUSEN_S:
            try:
                return laden()
            except RuntimeError as fehler:
                if isinstance(fehler, (archiv.DownloadAbgebrochen, archiv.ArchivUeberlastet)) or not archiv.ist_voruebergehend(str(fehler)):
                    raise
                log.info("Archiv kurz gestört, neuer Versuch in %g s: %s", pause, str(fehler)[:200])
            ende = time.time() + pause
            while time.time() < ende and not d.stopp:              # „Anhalten“ soll auch in der Pause sofort wirken
                time.sleep(0.2)
        return laden()

    def _trage_alte_nummern_nach(self, release: str, schicht: dict) -> None:
        """Kacheln, bei denen der Schritt „alte Nummer“ ausgefallen war, bekommen sie nachträglich (nur DR4). Klappt es wieder
        nicht, bleibt die Kachel nutzbar und kommt beim nächsten Mal dran."""
        if not self._in_schritten(release, schicht):
            return
        d, katalog, konfig_abfrage = self.downloads[release], self.kataloge[release], self.abfrage[release]
        offen = [nr for nr in katalog.kacheln_ohne_werte(schicht["name"], "dr3_source_id")
                 if nr not in self._unvollstaendig(release, schicht)]
        for i, nr in enumerate(offen):
            if d.stopp:
                return
            d.meldung = _z(f"Nummern aus anderen Katalogen nachtragen: Kachel {i + 1}/{len(offen)}", f"Adding IDs from other catalogues: tile {i + 1}/{len(offen)}")
            von, bis = kachel_bereich(int(self.g["kachel_stufe"]), nr)
            try:
                werte = kachel_dr4.lade_alte_nummern(schicht, konfig_abfrage, von, bis, lambda adql: self._mit_wiederholung(
                    lambda: archiv.lade_kachel(adql, abbrechen=lambda: d.stopp, zeitlimit_s=60 * float(self.g["kachel_zeitlimit_min"])), d))
            except RuntimeError as fehler:
                log.warning("Alte Nummern für Kachel %s/%d weiter nicht ladbar: %s", schicht["name"], nr, str(fehler)[:300])
                return                                  # Archiv gestört: nicht alle weiteren Kacheln auch noch versuchen
            katalog.trage_nach(schicht["name"], nr, werte, ["dr3_source_id"])
            self._neu_seit_auswertung += 1

    def _trage_wackeln_nach(self, release: str, schicht: dict) -> None:
        """Kacheln von früher um das gemessene Wackeln und die Bahngröße ergänzen (nur DR4), in einem Zug und mit einer Auswertung am Ende."""
        if not self._in_schritten(release, schicht):
            return
        d, katalog, konfig_abfrage = self.downloads[release], self.kataloge[release], self.abfrage[release]
        offen = [nr for nr in katalog.kacheln_ohne_spalte(schicht["name"], "astrometric_excess_noise")
                 if nr not in self._unvollstaendig(release, schicht)]
        for i, nr in enumerate(offen):
            if d.stopp:
                return
            d.meldung = _z(f"Gemessenes Wackeln nachtragen: Kachel {i + 1}/{len(offen)}", f"Adding measured wobble: tile {i + 1}/{len(offen)}")
            von, bis = kachel_bereich(int(self.g["kachel_stufe"]), nr)
            kachel = geduldig(pd.read_parquet, katalog.kachel_datei(schicht["name"], nr), columns=["source_id", "nss_periode"])
            try:
                werte = kachel_dr4.lade_wackeln(schicht, konfig_abfrage, von, bis, kachel, lambda adql: self._mit_wiederholung(
                    lambda: archiv.lade_kachel(adql, abbrechen=lambda: d.stopp, zeitlimit_s=60 * float(self.g["kachel_zeitlimit_min"])), d))
            except RuntimeError as fehler:
                log.warning("Wackeln für Kachel %s/%d nicht ladbar: %s", schicht["name"], nr, str(fehler)[:300])
                return                                  # Archiv gestört: beim nächsten Mal weiter
            katalog.trage_nach(schicht["name"], nr, werte, ["astrometric_excess_noise", "nss_a0_mas"])
            self._neu_seit_auswertung += 1

    def _trage_vertrauen_nach(self, release: str) -> tuple[str, dict] | None:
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
            if ("nu_eff_used_in_astrometry" in spalten and schicht["entfernung"] == "parallaxe"
                    and self.nullpunkt_je_stern(release)):
                # Jetzt sind die Werte für den Nullpunkt je Stern da -> Entfernungen und Bewegungen neu rechnen
                katalog.korrigiere_nullpunkt(schicht, nr, float(self.g["r0_pc"]), self.nullpunkt(release), True, self.fehler_faktor(release))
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

    def _lade_schleife(self, release: str) -> tuple[str, dict]:
        """Lädt alle fehlenden Kacheln. Gibt (Endstatus, Meldung) zurück."""
        d, katalog = self.downloads[release], self.kataloge[release]
        stufe = int(self.g["kachel_stufe"])
        alle_n = max(1, int(self.g["auswerten_alle_kacheln"]))
        fehler_in_folge = 0
        ende = self._trage_vertrauen_nach(release)     # erst die Qualität des Vorhandenen sichern
        if ende:
            return ende
        for schicht in [s for _ in range(self.DURCHGAENGE) for s in self.g["schichten"]]:
            if d.schicht != schicht["name"]:
                d.dauern = []                          # andere Schicht, anderes Tempo
            d.schicht = schicht["name"]
            self._trage_alte_nummern_nach(release, schicht)
            self._trage_wackeln_nach(release, schicht)
            fertig = katalog.vorhandene_kacheln(schicht["name"]) - self._unvollstaendig(release, schicht)
            geschafft = len(fertig)
            for kachel in lade_reihenfolge(stufe, self.g["lade_reihenfolge"]):
                if kachel in fertig:
                    continue                           # Fortsetzen: schon da -> überspringen
                if d.stopp:
                    return "angehalten", _z("Angehalten – 'Fortsetzen' lädt den Rest.", "Stopped – 'Resume' loads the rest.")
                d.kachel_seit = time.time()
                titel = _titel(schicht)
                d.meldung = _z(f"{titel['de']}: Kachel {geschafft + 1}/{anzahl_kacheln(stufe)}",
                               f"{titel['en']}: tile {geschafft + 1}/{anzahl_kacheln(stufe)}")
                try:
                    roh = vertraege.KACHEL_ROH.pruefe(self._lade_eine_kachel(release, schicht, kachel, d))
                    fertige = bereite_kachel_auf(roh, schicht, float(self.g["r0_pc"]), self.nullpunkt(release),
                                                 self.nullpunkt_je_stern(release), self.fehler_faktor(release))
                    katalog.speichere_kachel(schicht["name"], kachel, fertige)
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
                    if ist_platte_voll(fehler):        # weiterladen hieße: jede Kachel aus dem Archiv holen und wegwerfen
                        return "fehler", _z("Die Festplatte ist voll – angehalten. Fertige Kacheln sind unverändert; nach dem Freiräumen lädt 'Fortsetzen' den Rest.",
                                            "The disk is full – stopped. Finished tiles are unchanged; after freeing space 'Resume' loads the rest.")
                    if fehler_in_folge >= 3:
                        if archiv.ist_voruebergehend(str(fehler)):       # das Archiv ist gestört, nicht unsere Abfrage
                            return "pausiert", _z("Das Gaia-Archiv ist gerade gestört (3 Fehler in Folge).", "The Gaia archive is currently failing (3 errors in a row).")
                        return "fehler", _z(f"3 Fehler in Folge, angehalten. Letzter: {fehler}", f"3 errors in a row, stopped. Last: {fehler}")
                    continue
                d.dauern.append(time.time() - d.kachel_seit)
                geschafft += 1
                self._neu_seit_auswertung += 1
                if self._neu_seit_auswertung >= alle_n:
                    # Zwischenstand: neue Sterne bekommen gleich ihre Markierungen
                    self._werte_sicher_aus(release, vollstaendig=False)
                    self._neu_seit_auswertung = 0
        # Fehlgeschlagene Kacheln wurden übersprungen. Anlass: Danach stand hier trotzdem „Katalog vollständig“.
        fehlen = sum(anzahl_kacheln(stufe) - len(katalog.vorhandene_kacheln(s["name"]) - self._unvollstaendig(release, s))
                     for s in self.g["schichten"])
        if fehlen:
            return "fehler", _z(f"{fehlen} Kacheln ließen sich auch nach {self.DURCHGAENGE} Durchgängen nicht laden – 'Fortsetzen' versucht es erneut.",
                                f"{fehlen} tiles could not be loaded even after {self.DURCHGAENGE} passes – 'Resume' tries again.")
        d.meldung = _z("Alle Kacheln geladen – werte Detektoren aus …", "All tiles loaded – evaluating detectors …")
        self._werte_sicher_aus(release, vollstaendig=True)
        self._neu_seit_auswertung = 0
        return "fertig", _z("Katalog vollständig.", "Catalogue complete.")
