"""Galaxis-Dienst, Teil Auswertung: Detektoren über einen Katalog laufen lassen, Ergebnis speichern, Güte-Messungen lesen.

Als Mixin in GalaxisDienst eingebunden (webapp/galaxis.py).
"""

from __future__ import annotations

import json
import logging
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from scanner import datenlage, detektoren, herkunft
from scanner.dateien import geduldig
from scanner.detektoren import HINTERGRUND_SPALTEN
from scanner.katalog import Katalog

from .dienst import DETEKTOR_BITS, OFFEN_BIT, QUALITAET_BIT

log = logging.getLogger(__name__)


# Zusatzwerte der Detektoren, die pro Stern gespeichert werden (für die Infotafel)
DETEKTOR_WERTE = ["staerke_sigma", "w1_w3", "z_w1_w3", "w1_w4", "z_w1_w4", "ks_w3", "z_ks_w3", "ks_w4", "z_ks_w4",
                  "ir_basis", "auf_hauptreihe", "hr_z", "nachbarn_im_diagramm", "richtung", "kategorie",
                  "v_lsr_kms", "v_lsr_3d", "gaia_bahn", "begleiter_art", "begleiter_falsch", "ruwe_schwelle", "hoehe_ueber_hauptreihe", "wackel_mas", "wackel_ae",
                  "p_infrarot", "p_fremd", "ir_vorbehalt", "p_schnell", "p_hr", "wise_verschmolzen", "fdr_infrarot", "q_infrarot", "fdr_ruwe", "q_ruwe",
                  "ks_w3_ueber_photosphaere", "photosphaere_bestaetigt", *HINTERGRUND_SPALTEN,
                  "hr_grund", "hr_erklaerung", "ks_abweichung_mag", "unter_hauptreihe_mag", "verdunkelt_sigma", "min_metall",
                  "p_wert_infrarot", "p_wert_ruwe", "p_wert_schnell", "p_wert_hr",
                  "q_gesamt", "p_kombiniert", "anzahl_detektoren"]


class AuswertungMixin:
    # Was dieser Teil vom GalaxisDienst benutzt (dort angelegt) – nur für die Typprüfung angegeben
    konfig: dict
    g: dict
    _auswerte_sperre: threading.Lock
    _quelle: Callable[[str], str]
    katalog: Callable[[str], Katalog]
    nullpunkt: Callable[[str], float]
    nullpunkt_je_stern: Callable[[str], bool]
    fehler_faktor: Callable[[str], float]
    detektor_konfig: Callable[[str], dict]
    _aktualisiere_rv: Callable[[str], None]
    datenlage: Callable[..., dict]

    def _werte_sicher_aus(self, release: str, vollstaendig: bool) -> None:
        """Auswertung während des Downloads: ein Fehler darf den Download NICHT stoppen."""
        try:
            self.werte_detektoren_aus(release, vollstaendig=vollstaendig)
        except Exception:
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
        roh = katalog.daten_fuer_detektoren()      # mit allen Radialgeschwindigkeiten, auch den zuletzt verworfenen
        if roh.empty:
            return 0
        grenze = float(self.konfig["qualitaet"]["min_vertrauen"])
        # Unglaubwürdige Messungen aus Detektoren UND Vergleichswerten heraushalten
        schlecht = detektoren.ist_unzuverlaessig(roh, grenze)
        ohne_wert = int(roh["fidelity"].isna().sum()) if "fidelity" in roh else len(roh)
        if schlecht.all():
            # Nichts Glaubwürdiges zum Auswerten – trotzdem speichern, sonst blieben alte Markierungen stehen
            daten, ergebnisse = pd.DataFrame({"source_id": pd.Series(dtype="int64"), "hr_z": pd.Series(dtype=float)}), detektoren.Ergebnisse()
        else:
            daten = detektoren.bereite_vor(roh[~schlecht], self.konfig["hr_diagramm"], self.nullpunkt(quelle), self.fehler_faktor(quelle),
                                             self.konfig["geschwindigkeit"])
            ergebnisse = detektoren.fuehre_alle_aus(daten, self.detektor_konfig(quelle))
        flags = pd.DataFrame({"source_id": daten["source_id"].astype("int64"), "flags": 0})
        # hr_z für ALLE Sterne (nicht nur Treffer) – wird in der Infotafel angezeigt
        werte = pd.DataFrame({"source_id": daten["source_id"].astype("int64"), "hr_z": daten["hr_z"]})
        if "rv_fehlmessung" in daten:         # für ALLE Sterne: Der Katalog blendet falsche Radialgeschwindigkeiten danach überall aus
            werte["rv_fehlmessung"] = daten["rv_fehlmessung"]
        offen: pd.DataFrame = ergebnisse.infrarot_offen
        for name, treffer in ergebnisse.items():
            tabelle = treffer
            if not tabelle.empty:
                flags.loc[flags["source_id"].isin(tabelle["source_id"]), "flags"] |= DETEKTOR_BITS[name]
            if name == "infrarot_ueberschuss" and len(offen):           # dieselben Werte auch für Überschüsse mit offener Herkunft
                flags.loc[flags["source_id"].isin(offen["source_id"]), "flags"] |= OFFEN_BIT
                tabelle = offen if tabelle.empty else pd.concat([tabelle, offen], ignore_index=True)
            if tabelle.empty:
                continue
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
        for spalte in ("richtung", "kategorie", "ir_basis", "ir_vorbehalt", "hr_grund", "hr_erklaerung", "begleiter_art"):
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
        fehlgeschlagen = {n: t.attrs["fehler"] for n, t in ergebnisse.items() if t.attrs.get("fehler")}
        # Fehlende Kacheln zählen; die alte Auswertung selbst nicht, denn sie wird hier gerade ersetzt
        lage = datenlage.feststellen([g for g in self.datenlage(quelle)["gruende"] if g["art"] in ("kachel_fehlt", "kachel_beschaedigt", "spektroskopie_beschaedigt")]
                                     + datenlage.aus_detektoren(fehlgeschlagen))
        katalog.speichere_flags(ergebnis, {
            "datenlage": lage,
            "unzuverlaessig": int(len(verdaechtig)),
            "ohne_vertrauenswert": ohne_wert,
            "ausgewertet_am": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sterne": int(len(daten)),
            "rv_verworfen": int((werte["rv_fehlmessung"] > float(self.konfig["geschwindigkeit"]["rv_fehlmessung_grenze"])).sum()) if "rv_fehlmessung" in werte else 0,
            "vollstaendig": bool(vollstaendig),
            "treffer": {n: int(len(ergebnisse.get(n, []))) for n in DETEKTOR_BITS},
            # Detektoren, die mit einem Fehler abgebrochen sind (deren „0 Treffer“ heißt dann NICHT „nichts gefunden“)
            "fehlgeschlagen": fehlgeschlagen,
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
        return int(((flags["flags"] & ~OFFEN_BIT) > 0).sum())      # Detektor-Treffer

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
                inhalt = json.loads(geduldig(pfad.read_text, encoding="utf-8"))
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
