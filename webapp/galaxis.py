"""Dienst für den Galaxis-Modus: Kachel-Download, Demo-Galaxis, Objekte, Abfragen.

Drei Kataloge nebeneinander (werden nie vermischt):
  "dr4"  – Gaia DR4 aus dem Archiv (daten/katalog_dr4/), WISE und 2MASS selbst zugeordnet ("echt" = alter Name)
  "demo" – künstliche Galaxis zum Ausprobieren (daten/katalog_demo/)
  "dr3"  – alte Gaia-DR3-Kacheln (daten/katalog/): nur Nachschlagewerk für Vergleiche, nicht in der Oberfläche
Die Objektkataloge (Sternhaufen, Pulsare …) sind immer echt.
"""

from __future__ import annotations

import io
import json
import logging
import statistics
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# astropy hier laden, nicht erst bei Bedarf: Beim Start griffen zwei Threads gleichzeitig darauf zu, der zweite fand ein halb
# geladenes Paket vor, und die Ebene „Planetensystem“ blieb leer
import astropy.units  # noqa: F401
import numpy as np
import pandas as pd


from scanner import archiv, detektoren, herkunft, sprache
from scanner.detektoren import HINTERGRUND_SPALTEN
from scanner.demo_daten import erzeuge_demo_daten, erzeuge_demo_galaxis, erzeuge_demo_toi
from scanner.kacheln import anzahl_kacheln
from scanner.katalog import FILTER_SPALTEN, Katalog, bereite_kachel_auf, release_ordner, sql_pfad, werte_je_id
from scanner.konfiguration import fehler_faktor, lade_konfiguration
from scanner.objekte import planetensysteme, vereinheitliche
from scanner.objekttypen import detektor_info

from . import binaer
from .dienst import (DETEKTOR_BITS, QUALITAET_BIT, ZITIERHINWEIS, TessKatalog, json_wert, links, live_daten,
                     planeten_als_json)

log = logging.getLogger(__name__)


from .galaxis_download import DownloadMixin, DownloadZustand, _titel, _z  # noqa: F401
from .galaxis_werkzeuge import WerkzeugMixin


# Zusatzwerte der Detektoren, die pro Stern gespeichert werden (für die Infotafel)
DETEKTOR_WERTE = ["staerke_sigma", "w1_w3", "z_w1_w3", "w1_w4", "z_w1_w4", "ks_w3", "z_ks_w3", "ks_w4", "z_ks_w4",
                  "ir_basis", "auf_hauptreihe", "hr_z", "nachbarn_im_diagramm", "richtung", "kategorie",
                  "v_lsr_kms", "v_lsr_3d", "gaia_bahn", "begleiter_art", "ruwe_schwelle", "hoehe_ueber_hauptreihe", "wackel_mas", "wackel_ae",
                  "p_infrarot", "p_schnell", "p_hr", "wise_verschmolzen", "fdr_infrarot", "q_infrarot", "fdr_ruwe", "q_ruwe",
                  "ks_w3_ueber_photosphaere", "photosphaere_bestaetigt", *HINTERGRUND_SPALTEN,
                  "hr_grund", "unter_hauptreihe_mag", "verdunkelt_sigma", "min_metall",
                  "p_wert_infrarot", "p_wert_ruwe", "p_wert_schnell", "p_wert_hr",
                  "q_gesamt", "p_kombiniert", "anzahl_detektoren"]


SICHTBAR = ("dr4", "demo")                      # was Status und Oberfläche zeigen


class GalaxisDienst(DownloadMixin, WerkzeugMixin):
    def __init__(self, konfig: dict):
        self.konfig = konfig
        self.g = konfig["galaxis"]
        ordner = Path(self.g["katalog_ordner"])
        self.kataloge = {q: Katalog(release_ordner(ordner, q), self.g["schichten"]) for q in ("dr4", "demo", "dr3")}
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
        self._objekte: dict | None = None
        self._objekte_zeit = 0.0      # wann zuletzt (ggf. unvollständig) geladen
        self._planeten: pd.DataFrame | None = None
        self.tess = TessKatalog(konfig, konfig["webapp"]["cache_ordner"])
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
        if konfig.get("pma", {}).get("aktiv", True):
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
            except Exception:                         # noqa: BLE001 – darf den Start nie verhindern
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
        r0 = float(self.g["r0_pc"])
        l, b = np.radians(self.g["sgra_l"]), np.radians(self.g["sgra_b"])
        return {
            "downloads": {r: self._download_status(r) for r in self.downloads if r in SICHTBAR},
            "demo_status": self.demo_status,
            "archiv": archiv.anmelde_status(),
            "kataloge": {q: self.kataloge[q].statistik() for q in SICHTBAR},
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
            "spektren": {**self.spektren_status, "kataloge": {q: self.kataloge[q].rv_spektro_info() for q in SICHTBAR}},
            "max_punkte": {"global": self.g["max_punkte_global"], "detail": self.g["max_punkte_detail"]},
            "detektoren": {n: {**detektor_info(n), "bit": b} for n, b in DETEKTOR_BITS.items()},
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
        except Exception:                             # noqa: BLE001
            log.exception("Demo-Galaxis fehlgeschlagen")
            self.demo_status = "fehler"

    # ---------------------------------------------------------------- Güte der Detektoren (scanner/validierung.py)
    def validierung(self) -> dict:
        """Ergebnisse der letzten Messungen (python -m scanner.validierung …), falls vorhanden:
        empfindlichkeit (Injection-Recovery + Karte), goldstandard und gruppensuche. Fehlt etwas: nicht enthalten."""
        ordner = Path(self.g["katalog_ordner"]).parent
        ergebnis: dict = {}
        for datei, schluessel in (("validierung.json", "empfindlichkeit"), ("validierung_gold.json", None),
                                  ("validierung_gruppen.json", None)):      # eigene Messung der Gruppensuche gilt zuletzt
            pfad = ordner / datei
            if not pfad.is_file():
                continue
            try:
                inhalt = json.loads(pfad.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            # Nur Messungen am DR4-Katalog: Ältere Berichte (DR3) sagen nichts über die Treffer, die hier zu sehen sind
            if (inhalt.get("herkunft") or {}).get("daten", {}).get("release") != "dr4":
                continue
            if schluessel:
                ergebnis[schluessel] = inhalt
            else:
                if "goldstandard" in inhalt:
                    ergebnis["goldstandard"] = inhalt["goldstandard"]
                if "gruppensuche" in inhalt:
                    ergebnis["gruppensuche"] = {k: v for k, v in inhalt["gruppensuche"].items() if k != "einzeln"}
        return ergebnis

    # ---------------------------------------------------------------- Radialgeschwindigkeiten aus Spektroskopie
    def _lade_spektren(self) -> None:
        """Einmal beim Start (eigener Thread, VizieR statt Gaia-Archiv): APOGEE/GALAH laden bzw. aus dem
        Zwischenspeicher lesen, dann für jeden Katalog mit Daten zuordnen und die Detektoren neu laufen lassen."""
        k = self.konfig.get("spektren", {})
        if not k.get("aktiv"):
            self.spektren_status = {"status": "aus"}
            return
        import pyarrow.parquet as pq

        from scanner import spektren
        ordner = Path(self.g["katalog_ordner"]).parent / "spektren"
        ordner.mkdir(parents=True, exist_ok=True)
        tabellen, fehler = [], {}
        for eintrag in k["kataloge"]:
            datei = ordner / f"{eintrag['name']}.parquet"
            try:
                if not datei.is_file() or "fe_h" not in pq.read_schema(datei).names or time.time() - datei.stat().st_mtime > float(k["neu_laden_tage"]) * 86400:
                    self.spektren_status = {"status": "laedt", "katalog": eintrag["name"]}
                    spalten = [eintrag[s] for s in ("id", "rv", "fehler", "streuung", "besuche", "metall", "metall_fehler") if eintrag.get(s)]
                    spalten += eintrag.get("metall_flaggen", [])
                    spektren.vereinheitliche(archiv.lade_vizier_spalten(eintrag["quelle"], spalten, self.g["vizier_spiegel"]),
                                             eintrag).to_parquet(datei, index=False)
                tabellen.append(pd.read_parquet(datei))
            except Exception as f:                    # noqa: BLE001 – ein Katalog darf ausfallen
                log.warning("Spektroskopie-Katalog %s: %s", eintrag["name"], f)
                fehler[eintrag["name"]] = str(f)
                if datei.is_file():                   # VizieR gestört: lieber die ältere Datei (evtl. ohne Metallgehalt) als gar nichts
                    tabellen.append(pd.read_parquet(datei).reindex(columns=spektren.SPALTEN))
        self._spektren_roh = tabellen
        self.spektren_status = {"status": "fertig", "fehler": fehler}
        for quelle in ("dr4",):                       # DR3 ist nur noch Nachschlagewerk und wird nicht mehr ausgewertet
            if self.kataloge[quelle].hat_daten():
                self._werte_sicher_aus(quelle, vollstaendig=self.ist_vollstaendig(quelle))
        # Sonst fehlten die Werte bis zum nächsten Neustart (der Server läuft oft tagelang)
        if fehler and float(k.get("erneut_nach_min", 0)) > 0:
            nochmal = threading.Timer(60 * float(k["erneut_nach_min"]), self._lade_spektren)
            nochmal.daemon = True
            nochmal.start()

    def _lade_pma(self, ordner: Path) -> None:
        """Hipparcos–Gaia-Eigenbewegungsanomalie (Kervella et al. 2022, scanner/pma.py): einmal laden (VizieR,
        Zwischenspeicher wie bei den Spektren), danach nur lokal. Fällt VizieR aus, fehlt nur diese Gegenprobe."""
        from scanner import pma
        datei = ordner / "pma_kervella2022.parquet"
        try:
            ordner.mkdir(parents=True, exist_ok=True)
            if not datei.is_file() or time.time() - datei.stat().st_mtime > float(self.konfig.get("spektren", {}).get("neu_laden_tage", 90)) * 86400:
                pma.vereinheitliche(archiv.lade_vizier_spalten(pma.QUELLE, pma.SPALTEN, self.g["vizier_spiegel"])).to_parquet(datei, index=False)
            self._pma = pd.read_parquet(datei).set_index("source_id")
        except Exception as f:                        # noqa: BLE001 – nur eine Zusatz-Gegenprobe
            log.warning("Hipparcos–Gaia-Anomalie (Kervella 2022) nicht ladbar: %s", f)

    def pma_fuer(self, dr3_id) -> dict:
        """Eigenbewegungsanomalie eines Sterns (leer, wenn nicht im Katalog von Kervella et al. – dort nur helle Sterne)."""
        tabelle = getattr(self, "_pma", None)
        if tabelle is None or dr3_id is None or int(dr3_id) not in tabelle.index:
            return {}
        z = tabelle.loc[int(dr3_id)]
        return {"pma_snr": json_wert(z["pma_snr"]), "pma_dvt_ms": json_wert(z["pma_dvt_ms"]),
                "pma_dvt_fehler_ms": json_wert(z["pma_dvt_fehler_ms"])}

    def _aktualisiere_rv(self, quelle: str) -> None:
        """Spektroskopie-Werte den Sternen dieses Katalogs zuordnen (rv_spektro.parquet). Nur lokal, Sekunden.
        Nur Sterne, die im Katalog sind – sonst müsste jede Abfrage eine Million fremde Zeilen mitlesen."""
        tabellen = getattr(self, "_spektren_roh", None)
        if not tabellen or self._quelle(quelle) == "demo":
            return
        from scanner import spektren
        k, katalog = self.konfig["spektren"], self.katalog(quelle)
        try:
            sterne = katalog._df("SELECT dr3_source_id AS source_id, rv_gaia AS radial_velocity, phot_g_mean_mag FROM sterne "
                                 "WHERE dr3_source_id <> 0").drop_duplicates("source_id")
            gaia = sterne[sterne["radial_velocity"].notna()]
            versatz, info = {}, {}
            for t in tabellen:
                name = str(t["quelle"].iloc[0]) if len(t) else "?"
                versatz[name] = spektren.nullpunkt(t, gaia, int(k["min_vergleich"]))
                eintrag: dict = next((e for e in k["kataloge"] if e["name"] == name), {})
                info[name] = {"titel": eintrag.get("titel", name), "sterne": int(len(t)),
                              "versatz_kms": round(versatz[name]["versatz"], 3), "vergleichssterne": versatz[name]["paare"],
                              "versatz_je_g": [[round(g, 2), round(v, 3)] for g, v in zip(versatz[name]["g"], versatz[name]["je_g"])]}
            alle = spektren.kombiniere([t[t["source_id"].isin(sterne["source_id"])] for t in tabellen], versatz,
                                       sterne.set_index("source_id")["phot_g_mean_mag"])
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
            daten = detektoren.bereite_vor(roh[~schlecht], self.konfig["hr_diagramm"], self.nullpunkt(quelle), self.fehler_faktor(quelle))
            ergebnisse = detektoren.fuehre_alle_aus(daten, self.detektor_konfig(quelle))
        flags = pd.DataFrame({"source_id": daten["source_id"].astype("int64"), "flags": 0})
        # hr_z für ALLE Sterne (nicht nur Treffer) – wird in der Infotafel angezeigt
        werte = pd.DataFrame({"source_id": daten["source_id"].astype("int64"), "hr_z": daten["hr_z"]})
        for name, tabelle in ergebnisse.items():
            if tabelle.empty:
                continue
            treffer = flags["source_id"].isin(tabelle["source_id"])
            flags.loc[treffer, "flags"] |= DETEKTOR_BITS[name]
            doppelt = [c for c in DETEKTOR_WERTE if c in tabelle.columns and c in werte.columns and c != "hr_z"]
            if doppelt:      # zwei Detektoren mit gleich benannter Spalte: der zweite ginge verloren
                raise ValueError(f"Spalte(n) {doppelt} von {name} gibt es schon von einem anderen Detektor")
            zusatz = [c for c in DETEKTOR_WERTE if c in tabelle.columns and c not in werte.columns]
            if zusatz:
                werte = werte.merge(tabelle[["source_id", *zusatz]], on="source_id", how="left")
        # Über alle Detektoren zusammen: Benjamini-Hochberg über alle Tests, Fisher für Mehrfach-Treffer
        gesamt, gesamt_info = detektoren.gesamt_bewertung(ergebnisse)
        if len(gesamt):
            werte = werte.merge(gesamt, on="source_id", how="left")
        ergebnis = flags.merge(werte, on="source_id", how="left")
        for spalte in ("richtung", "kategorie", "ir_basis", "hr_grund", "begleiter_art"):
            if spalte in ergebnis:
                ergebnis[spalte] = ergebnis[spalte].astype("string")
        for spalte in ("auf_hauptreihe", "v_lsr_3d", "wise_verschmolzen", "photosphaere_bestaetigt", "gaia_bahn"):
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
            # Detektoren, die mit einem Fehler abgebrochen sind (deren „0 Treffer“ heißt dann NICHT „nichts gefunden“)
            "fehlgeschlagen": {n: t.attrs["fehler"] for n, t in ergebnisse.items() if t.attrs.get("fehler")},
            # Gemeinsame Kontrolle (Benjamini-Hochberg über alle Detektoren): Treffer mit q < 5 % je Detektor
            "gesamt": gesamt_info,
            # Anteil der Treffer an den ausgewerteten Sternen – roh und für Gaias Lücken korrigiert (Cantat-Gaudin 2023)
            "anteile": self._anteile(daten, ergebnisse),
            # Wie viele Treffer sind schon durch Zufall/Messfehler zu erwarten? (je Detektor eigene Methode)
            "fehlalarme": {n: t.attrs.get("fehlalarme") for n, t in ergebnisse.items() if t.attrs.get("fehlalarme")},
            # Nachvollziehbarkeit: Code-Stand, Einstellungen, Datenstand (scanner/herkunft.py)
            "herkunft": herkunft.herkunft(self.detektor_konfig(quelle), {
                "quelle": self._quelle(quelle),
                "kacheln": {s["name"]: len(katalog.vorhandene_kacheln(s["name"])) for s in self.g["schichten"]},
                "staubquelle": ("karte" if detektoren.staub_aus_karte(daten.head(1), self.konfig["hr_diagramm"]) is not None
                                else "gspphot") if len(daten) else None,
                "nullpunkt_je_stern": self.nullpunkt_je_stern(quelle),
                "spektroskopie_rv": (katalog.rv_spektro_info() or {}).get("im_katalog")}, katalog.ordner),
            # Nachvollziehbarkeit: mit welchen Korrekturen ausgewertet wurde
            "parallaxe_nullpunkt_mas": self.nullpunkt(quelle),
            "parallaxe_fehler_faktor": self.fehler_faktor(quelle),
            "staub_korrigiert": int(pd.to_numeric(daten.get("a_g"), errors="coerce").notna().sum())
                                if "a_g" in daten and self.konfig["hr_diagramm"].get("staub_korrektur") else 0,
        })
        return int((flags["flags"] > 0).sum())      # Detektor-Treffer

    def _anteile(self, daten: pd.DataFrame, ergebnisse: dict) -> dict:
        """Je Detektor: Anteil der Treffer an allen ausgewerteten Sternen, roh und gewichtet mit 1/Vollständigkeit
        (Gaia-Auswahlfunktion, scanner/auswahlfunktion.py). Ohne Karte nur roh."""
        from scanner import auswahlfunktion
        if daten.empty or "ra" not in daten.columns:
            return {}
        karte = auswahlfunktion.lade(str(self.g.get("auswahlfunktion", ""))) if self.g.get("auswahlfunktion") else None
        vollst = auswahlfunktion.vollstaendigkeit(karte, daten["ra"], daten["dec"], daten["phot_g_mean_mag"]) if karte else None
        ids = daten["source_id"].astype("int64").to_numpy()
        ergebnis: dict[str, Any] = {}
        for name, t in ergebnisse.items():
            treffer = np.isin(ids, t["source_id"].astype("int64").to_numpy()) if len(t) else np.zeros(len(ids), bool)
            eintrag = {"roh": round(float(treffer.mean()), 6)}
            if vollst is not None:
                eintrag["gaia_korrigiert"] = round(auswahlfunktion.gewichteter_anteil(treffer, vollst), 6)
            ergebnis[name] = eintrag
        if vollst is not None:
            ergebnis["_mittlere_vollstaendigkeit"] = round(float(np.nanmean(vollst)), 4)
        return ergebnis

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
                   for n, bit in DETEKTOR_BITS.items() if int(werte.get("flags") or 0) & bit]
        planeten = [p for p in self.planeten_im_katalog(quelle) if p["stern_id"] == str(source_id)]
        quelle = self._quelle(quelle)
        epoche = self.abfrage[self.release_von(quelle)]["referenzepoche"]
        werte["tess"] = self.tess.fuer_stern(werte, epoche, tabelle=self._demo_toi() if quelle == "demo" else None)
        return {"werte": werte, "treffer": treffer, "planeten": planeten, "release": self.release_von(quelle),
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
        if not datei.is_file():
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
                "parallaxe_nullpunkt_je_stern": self.nullpunkt_je_stern(quelle),
                "herkunft": herkunft.herkunft(self.detektor_konfig(quelle), {"auswertung": katalog.auswertung()}, katalog.ordner),
                "zitierhinweis": ZITIERHINWEIS + " Distances: Bailer-Jones et al. (2021), AJ 161, 147.",
            }, indent=2, ensure_ascii=False, default=str))
            z.writestr("sterne.csv", katalog.export_csv(filter_, grenze))
        return puffer.getvalue(), info
