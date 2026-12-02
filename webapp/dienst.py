"""Dienst-Schicht der Web-App: Scans verwalten und Daten für die Oberfläche aufbereiten.

Separation of Concerns:
  - Hier steht KEIN HTTP (das macht server.py) und KEINE Wissenschaft
    (die steckt in scanner/pipeline.py). Diese Datei verbindet beides.
  - Internetzugriffe laufen weiterhin ausschließlich über scanner/archiv.py.

Ein Scan läuft im Hintergrund (eigener Thread), weil eine Archiv-Abfrage
Minuten dauern kann. Die Oberfläche fragt regelmäßig den Status ab.
"""

from __future__ import annotations

import copy
import io
import json
import logging
import threading
import uuid
import zipfile
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from scanner import archiv
from scanner.demo_daten import erzeuge_demo_daten, erzeuge_demo_planeten
from scanner.konfiguration import lade_konfiguration
from scanner.objekttypen import DETEKTOR_INFO, objekttyp_text
from scanner.physik import galaktisch_kartesisch, raumgeschwindigkeit_galaktisch
from scanner.pipeline import Auswertung, analysiere

log = logging.getLogger(__name__)

# Jeder Detektor bekommt ein Bit. So passt "welche Detektoren haben angeschlagen?"
# in EINE kleine Zahl pro Stern (z. B. 1 + 2 = 3 -> Infrarot UND RUWE).
DETEKTOR_BITS = {
    "infrarot_ueberschuss": 1,
    "unsichtbare_begleiter": 2,
    "schnelllaeufer": 4,
    "hr_sonderlinge": 8,
}

ZITIERHINWEIS = (
    "This work has made use of data from the European Space Agency (ESA) mission Gaia "
    "(https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis "
    "Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the "
    "DPAC has been provided by national institutions, in particular the institutions "
    "participating in the Gaia Multilateral Agreement. Infrared data: NASA WISE/AllWISE. "
    "Exoplanets: NASA Exoplanet Archive. Object types: SIMBAD (CDS, Strasbourg)."
)


# ---------------------------------------------------------------- Parameter
@dataclass
class ScanParameter:
    """Alles, was man in der Oberfläche einstellen kann."""
    release: str = "dr3"
    demo: bool = False
    radius_pc: float = 60.0
    min_parallaxe_snr: float = 10.0
    ir_sigma: float = 5.0
    ruwe_schwelle: float = 1.4
    halo_kms: float = 200.0
    hr_sigma: float = 5.0
    neu_laden: bool = False


def baue_konfig(basis: dict, p: ScanParameter) -> dict:
    """Release-Konfiguration kopieren und mit den Werten aus der Oberfläche überschreiben."""
    max_radius = float(basis["webapp"]["max_radius_pc"])
    if not 0 < p.radius_pc <= max_radius:
        raise ValueError(f"Radius muss zwischen 0 und {max_radius:g} pc liegen.")
    if p.min_parallaxe_snr < 1:
        raise ValueError("Parallaxen-Signal/Rausch muss mindestens 1 sein.")

    k = copy.deepcopy(basis)
    k["abfrage"]["max_distanz_pc"] = float(p.radius_pc)
    k["abfrage"]["min_parallaxe_snr"] = float(p.min_parallaxe_snr)
    k["infrarot"]["sigma_schwelle"] = float(p.ir_sigma)
    k["ruwe"]["schwelle"] = float(p.ruwe_schwelle)
    k["geschwindigkeit"]["halo_schwelle_kms"] = float(p.halo_kms)
    k["hr_diagramm"]["sigma_schwelle"] = float(p.hr_sigma)
    # Entfernungsschalen passend zum Radius erzeugen (gleich breit)
    n = int(basis["webapp"]["anzahl_distanz_schalen"])
    k["sektoren"]["distanz_schalen_pc"] = [round(p.radius_pc * i / n, 3) for i in range(n + 1)]
    return k


# ---------------------------------------------------------------- Scan-Zustand
@dataclass
class Scan:
    id: str
    parameter: ScanParameter
    status: str = "wartet"            # wartet | archiv | planeten | analyse | fertig | fehler
    schritte: list = field(default_factory=list)
    fehler: str | None = None
    gestartet: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    konfig: dict | None = None
    meta: dict = field(default_factory=dict)
    auswertung: Auswertung | None = None
    planeten: pd.DataFrame | None = None
    sterne_json: dict | None = None    # fertig aufbereitet, einmal berechnet
    live_cache: dict = field(default_factory=dict)

    def schritt(self, status: str, text: str) -> None:
        self.status = status
        self.schritte.append({"status": status, "text": text,
                              "zeit": datetime.now().strftime("%H:%M:%S")})
        log.info("[Scan %s] %s", self.id, text)

    def zusammenfassung(self) -> dict:
        info = {"id": self.id, "status": self.status, "schritte": self.schritte,
                "fehler": self.fehler, "gestartet": self.gestartet,
                "parameter": self.parameter.__dict__, "meta": self.meta}
        if self.auswertung is not None:
            info["anzahl_sterne"] = int(len(self.auswertung.daten))
            info["treffer"] = {n: int(len(t)) for n, t in self.auswertung.ergebnisse.items()}
            info["mehrfach"] = int(len(self.auswertung.mehrfach))
            info["anzahl_planeten"] = int(len(self.planeten)) if self.planeten is not None else 0
        return info


# ---------------------------------------------------------------- Hilfsfunktionen
def _json_wert(v):
    """numpy/pandas-Werte -> JSON-taugliche Python-Werte (NaN -> None)."""
    if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NA:
        return None
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return None if np.isnan(v) else float(v)
    if isinstance(v, (np.bool_,)):
        return bool(v)
    return v


def _liste(werte, nachkomma: int) -> list:
    """Zahlenreihe runden und NaN durch None ersetzen (spart viel Übertragung)."""
    a = np.round(np.asarray(werte, dtype=float), nachkomma)
    return [None if not np.isfinite(x) else float(x) for x in a]


def _id_text(werte) -> list[str]:
    """IDs als TEXT senden: JavaScript rechnet nur bis 2^53 (16 Stellen) exakt,
    Gaia-IDs haben 19 Stellen."""
    return [str(int(v)) for v in werte]


def live_daten(konfig: dict, source_id: int, dr3: str | None) -> dict:
    """Live aus dem Internet: vollständige Gaia-Zeile + SIMBAD (über Sesame).

    Jede Quelle einzeln abgesichert – fällt eine aus, kommt die andere trotzdem.
    Wird vom Scan-Modus UND vom Galaxis-Modus benutzt.
    """
    ergebnis: dict = {"gaia": None, "simbad": None, "fehler": {}}
    try:
        ergebnis["gaia"] = archiv.lade_stern_details(konfig["abfrage"]["gaia_tabelle"], source_id)
    except Exception as fehler:            # noqa: BLE001
        ergebnis["fehler"]["gaia"] = str(fehler)
    if dr3:
        try:
            info = archiv.frage_sesame(f"Gaia DR3 {dr3}", konfig["simbad"])
            if info:
                info["objekttyp_text"] = objekttyp_text(info.get("objekttyp"))
                info.pop("dr3_source_id", None)     # 19 Stellen -> nicht als Zahl senden
            ergebnis["simbad"] = info or {"unbekannt": True}
        except Exception as fehler:        # noqa: BLE001
            ergebnis["fehler"]["simbad"] = str(fehler)
    return ergebnis


def planeten_als_json(planeten: pd.DataFrame | None) -> list[dict]:
    """Planetentabelle (mit Spalte stern_id) -> Liste für die Oberfläche."""
    if planeten is None or planeten.empty:
        return []
    spalten = [s for s in archiv.PLANETEN_SPALTEN if s != "gaia_dr3_id"] + ["stern_id"]
    zeilen = []
    for _, z in planeten[spalten].iterrows():
        eintrag = {s: _json_wert(z[s]) for s in spalten}
        eintrag["stern_id"] = str(int(z["stern_id"]))   # als Text (19 Stellen)
        zeilen.append(eintrag)
    return zeilen


def json_wert(v):
    """Öffentlicher Name für _json_wert (auch von galaxis.py benutzt)."""
    return _json_wert(v)


# ---------------------------------------------------------------- Verwaltung
class ScanVerwaltung:
    """Startet Scans im Hintergrund und hält die letzten Ergebnisse im Speicher."""

    def __init__(self, konfig_pfad: str):
        self.basis_konfig = lade_konfiguration(konfig_pfad)
        archiv.setze_zugangsdaten(self.basis_konfig["abfrage"].get("zugangsdaten_datei"))
        self.releases = {name: lade_konfiguration(pfad)
                         for name, pfad in self.basis_konfig["webapp"]["releases"].items()}
        self.scans: OrderedDict[str, Scan] = OrderedDict()
        self._sperre = threading.Lock()
        # EIN Arbeiter: Scans laufen nacheinander (schont das Archiv und den Speicher)
        self._arbeiter = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scan")

    # ---- Einstellungen für die Oberfläche
    def standardwerte(self) -> dict:
        k = self.basis_konfig
        return {
            "releases": list(self.releases),
            "max_radius_pc": k["webapp"]["max_radius_pc"],
            "standard": ScanParameter(
                radius_pc=k["abfrage"]["max_distanz_pc"],
                min_parallaxe_snr=k["abfrage"]["min_parallaxe_snr"],
                ir_sigma=k["infrarot"]["sigma_schwelle"],
                ruwe_schwelle=k["ruwe"]["schwelle"],
                halo_kms=k["geschwindigkeit"]["halo_schwelle_kms"],
                hr_sigma=k["hr_diagramm"]["sigma_schwelle"]).__dict__,
            "detektoren": {n: {**DETEKTOR_INFO[n], "bit": b} for n, b in DETEKTOR_BITS.items()},
            "zitierhinweis": ZITIERHINWEIS,
        }

    # ---- Scan starten
    def starte(self, p: ScanParameter) -> Scan:
        if p.release not in self.releases:
            raise ValueError(f"Unbekanntes Release '{p.release}'. Möglich: {', '.join(self.releases)}")
        konfig = baue_konfig(self.releases[p.release], p)   # prüft die Werte sofort
        scan = Scan(id=uuid.uuid4().hex[:10], parameter=p, konfig=konfig)
        with self._sperre:
            self.scans[scan.id] = scan
            while len(self.scans) > int(self.basis_konfig["webapp"]["max_gespeicherte_scans"]):
                self.scans.popitem(last=False)                # ältesten Scan vergessen
        scan.schritt("wartet", "Scan eingereiht")
        self._arbeiter.submit(self._fuehre_aus, scan)
        return scan

    def hole(self, scan_id: str) -> Scan:
        if scan_id not in self.scans:
            raise KeyError(scan_id)
        return self.scans[scan_id]

    def _fuehre_aus(self, scan: Scan) -> None:
        """Läuft im Hintergrund-Thread. Fängt JEDEN Fehler ab und meldet ihn verständlich."""
        k, p = scan.konfig, scan.parameter
        cache = k["webapp"]["cache_ordner"]
        try:
            if p.demo:
                scan.schritt("archiv", "DEMO: erzeuge künstliche Sterne")
                roh = archiv.normalisiere(erzeuge_demo_daten(p.radius_pc))
                scan.meta = {"demo": True, "gaia_tabelle": "DEMO (künstlich)", "adql": None}
                scan.schritt("planeten", "DEMO: erzeuge künstliche Planetensysteme")
                planeten = archiv.ergaenze_dr3_nummer(erzeuge_demo_planeten(roh))
            else:
                scan.schritt("archiv", f"Frage {k['abfrage']['gaia_tabelle']} ab "
                             f"(Radius {p.radius_pc:g} pc) – kann einige Minuten dauern")
                roh, scan.meta = archiv.lade_daten_gecacht(k["abfrage"], cache, p.neu_laden)
                scan.schritt("archiv", f"{len(roh):,} Sterne erhalten".replace(",", ".")
                             + (" (aus dem Cache)" if scan.meta.get("aus_cache") else ""))
                scan.schritt("planeten", "Lade bekannte Exoplaneten (NASA Exoplanet Archive)")
                planeten = archiv.lade_exoplaneten(p.radius_pc, k["exoplaneten"], cache)

            scan.schritt("analyse", "Werte aus: Sektoren, Infrarot, RUWE, Geschwindigkeit, HR-Diagramm")
            scan.auswertung = analysiere(roh, k)
            scan.planeten = self._ordne_planeten_zu(scan.auswertung.daten, planeten)
            scan.sterne_json = self._baue_sterne_json(scan)
            scan.schritt("fertig", "Fertig")
        except Exception as fehler:          # noqa: BLE001 – Oberfläche soll IMMER eine Antwort bekommen
            log.exception("Scan %s fehlgeschlagen", scan.id)
            scan.fehler = str(fehler)
            scan.schritt("fehler", "Fehlgeschlagen")

    # ---- Planeten den Sternen zuordnen
    @staticmethod
    def _ordne_planeten_zu(daten: pd.DataFrame, planeten: pd.DataFrame) -> pd.DataFrame:
        """Planeten bekommen die source_id ihres Sterns im aktuellen Scan.

        DR3-Scan: direkt über die DR3-Nummer. DR4-Scan: über die Brücken-Spalte
        dr3_source_id. Planeten, deren Stern nicht im Scan ist (z. B. wegen des
        Qualitätsfilters), werden weggelassen.
        """
        if planeten.empty:
            return planeten.assign(stern_id=pd.Series(dtype="Int64"))
        schluessel = "dr3_source_id" if "dr3_source_id" in daten.columns else "source_id"
        zuordnung = pd.DataFrame({
            "dr3_source_id": daten[schluessel].astype("Int64"),
            "stern_id": daten["source_id"].astype("Int64"),
        }).dropna().drop_duplicates("dr3_source_id")
        return planeten.merge(zuordnung, on="dr3_source_id", how="inner")

    # ---- Sterne für die 3D-Karte (spaltenweise = kompakt)
    @staticmethod
    def _baue_sterne_json(scan: Scan) -> dict:
        d = scan.auswertung.daten
        x, y, z = galaktisch_kartesisch(d["l"], d["b"], d["distanz_pc"])
        vx, vy, vz = raumgeschwindigkeit_galaktisch(
            d["ra"], d["dec"], d["pmra"], d["pmdec"], d["radial_velocity"], d["parallax"])

        flags = np.zeros(len(d), dtype=int)
        for name, bit in DETEKTOR_BITS.items():
            tabelle = scan.auswertung.ergebnisse.get(name, pd.DataFrame())
            if not tabelle.empty:
                flags[d["source_id"].isin(tabelle["source_id"]).to_numpy()] |= bit

        anzahl_planeten = np.zeros(len(d), dtype=int)
        if scan.planeten is not None and not scan.planeten.empty:
            zaehl = scan.planeten["stern_id"].value_counts()
            anzahl_planeten = d["source_id"].map(zaehl).fillna(0).astype(int).to_numpy()

        return {
            "anzahl": int(len(d)),
            "id": _id_text(d["source_id"]),
            "x": _liste(x, 3), "y": _liste(y, 3), "z": _liste(z, 3),
            "vx": _liste(vx, 2), "vy": _liste(vy, 2), "vz": _liste(vz, 2),
            "rv_bekannt": d["radial_velocity"].notna().astype(int).tolist(),
            "bp_rp": _liste(d["bp_rp"], 3),
            "abs_g": _liste(d["abs_g"], 3),
            "g": _liste(d["phot_g_mean_mag"], 3),
            "dist": _liste(d["distanz_pc"], 3),
            "ruwe": _liste(d["ruwe"], 3),
            "wz": d["ist_weisser_zwerg"].astype(int).tolist(),
            "flags": flags.tolist(),
            "planeten": np.asarray(anzahl_planeten).tolist(),
        }

    # ---- Abfragen der Oberfläche
    def planeten_json(self, scan: Scan) -> list[dict]:
        return planeten_als_json(scan.planeten)

    def kandidaten_json(self, scan: Scan) -> dict:
        n = int(self.basis_konfig["webapp"]["max_kandidaten_liste"])
        ausgabe = {}
        for name, tabelle in scan.auswertung.ergebnisse.items():
            kurz = tabelle.head(n)
            ausgabe[name] = {
                **DETEKTOR_INFO[name],
                "gesamt": int(len(tabelle)),
                "zeilen": [{k: (str(int(v)) if k == "source_id" else _json_wert(v))
                            for k, v in zeile.items()} for zeile in kurz.to_dict("records")],
            }
        return ausgabe

    def stern_json(self, scan: Scan, source_id: int) -> dict:
        """Alles, was wir OHNE Internet über einen Stern wissen (sofort verfügbar)."""
        d = scan.auswertung.daten
        zeile = d[d["source_id"] == source_id]
        if zeile.empty:
            raise KeyError(source_id)
        werte = {k: _json_wert(v) for k, v in zeile.iloc[0].items()}
        werte["source_id"] = str(source_id)
        if werte.get("dr3_source_id") is not None:
            werte["dr3_source_id"] = str(int(werte["dr3_source_id"]))

        treffer = []
        for name, tabelle in scan.auswertung.ergebnisse.items():
            if tabelle.empty:
                continue
            t = tabelle[tabelle["source_id"] == source_id]
            if not t.empty:
                details = {k: _json_wert(v) for k, v in t.iloc[0].items() if k != "source_id"}
                treffer.append({"detektor": name, **DETEKTOR_INFO[name], "werte": details})

        planeten = [p for p in self.planeten_json(scan) if p["stern_id"] == str(source_id)]
        dr3 = werte.get("dr3_source_id") or (str(source_id) if scan.parameter.release == "dr3" else None)
        return {
            "werte": werte,
            "treffer": treffer,
            "planeten": planeten,
            "release": scan.parameter.release,
            "demo": scan.parameter.demo,
            "links": self.links(werte, dr3),
        }

    @staticmethod
    def links(werte: dict, dr3: str | None) -> dict:
        ra, dec = werte.get("ra"), werte.get("dec")
        links = {}
        if dr3:
            links["SIMBAD"] = f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=Gaia+DR3+{dr3}"
        if ra is not None and dec is not None:
            links["ESASky"] = (f"https://sky.esa.int/esasky/?target={ra:.6f}%20{dec:.6f}"
                               "&hips=DSS2+color&fov=0.1&cooframe=J2000&sci=true")
            links["Aladin"] = f"https://aladin.cds.unistra.fr/AladinLite/?target={ra:.6f}%20{dec:.6f}&fov=0.1"
        return links

    def live_json(self, scan: Scan, source_id: int) -> dict:
        """Live-Daten (vollständige Gaia-Zeile + SIMBAD) – mit Zwischenspeicher je Scan."""
        if source_id in scan.live_cache:
            return scan.live_cache[source_id]
        if scan.parameter.demo:
            return {"hinweis": "Demo-Stern: Für künstliche Sterne gibt es keine Live-Daten."}
        werte = self.stern_json(scan, source_id)["werte"]
        dr3 = werte.get("dr3_source_id") or (str(source_id) if scan.parameter.release == "dr3" else None)
        ergebnis = live_daten(scan.konfig, source_id, dr3)
        if not ergebnis["fehler"]:
            scan.live_cache[source_id] = ergebnis   # nur vollständige Antworten merken
        return ergebnis

    def suche(self, scan: Scan, text: str) -> dict:
        """Sucht nach source_id, Planeten-/Sternname oder (über SIMBAD) beliebigem Namen."""
        text = text.strip()
        d = scan.auswertung.daten
        if not text:
            return {"gefunden": False, "meldung": "Bitte einen Namen oder eine Nummer eingeben."}

        if text.isdigit():
            nummer = int(text)
            if (d["source_id"] == nummer).any():
                return {"gefunden": True, "source_id": text}
            if "dr3_source_id" in d.columns:
                treffer = d[d["dr3_source_id"] == nummer]
                if not treffer.empty:
                    return {"gefunden": True, "source_id": str(int(treffer.iloc[0]["source_id"]))}

        # Planeten- oder Sternname aus dem Planetenkatalog (funktioniert auch im Demo)
        if scan.planeten is not None and not scan.planeten.empty:
            klein = text.lower()
            p = scan.planeten[(scan.planeten["pl_name"].str.lower() == klein)
                              | (scan.planeten["hostname"].str.lower() == klein)]
            if not p.empty:
                return {"gefunden": True, "source_id": str(int(p.iloc[0]["stern_id"])),
                        "planet": p.iloc[0]["pl_name"] if p.iloc[0]["pl_name"].lower() == klein else None}

        if scan.parameter.demo:
            return {"gefunden": False, "meldung": "Im Demo-Modus nur Nummern und DEMO-Namen."}

        # Sonst: SIMBAD fragen, welche Gaia-DR3-Nummer zu dem Namen gehört
        try:
            info = archiv.frage_sesame(text, scan.konfig["simbad"])
        except Exception as fehler:            # noqa: BLE001
            return {"gefunden": False, "meldung": f"SIMBAD nicht erreichbar: {fehler}"}
        if not info:
            return {"gefunden": False, "meldung": f"SIMBAD kennt '{text}' nicht."}
        dr3 = info.get("dr3_source_id")
        name = info.get("hauptname", text)
        if dr3 is not None:
            spalte = "dr3_source_id" if "dr3_source_id" in d.columns else "source_id"
            treffer = d[d[spalte] == dr3]
            if not treffer.empty:
                return {"gefunden": True, "source_id": str(int(treffer.iloc[0]["source_id"])), "name": name}
        typ = objekttyp_text(info.get("objekttyp"))
        return {"gefunden": False, "name": name, "ra": info.get("ra"), "dec": info.get("dec"),
                "meldung": f"'{name}' ({typ}) ist nicht in diesem Scan – evtl. zu weit weg, "
                           "ein Sternhaufen statt eines Sterns, oder vom Qualitätsfilter aussortiert."}

    def export_zip(self, scan: Scan) -> bytes:
        """ZIP mit allen Ergebnissen + Metadaten (macht den Scan reproduzierbar)."""
        a = scan.auswertung
        puffer = io.BytesIO()
        with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as z:
            meta = {
                "programm": "Gaia-Scanner",
                "exportiert_am": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "demo": scan.parameter.demo,
                "parameter": scan.parameter.__dict__,
                "abfrage": scan.meta,
                "anzahl_sterne": int(len(a.daten)),
                "treffer": {n: int(len(t)) for n, t in a.ergebnisse.items()},
                "hinweis": "Ein Treffer bedeutet 'statistisch ungewöhnlich', nicht 'unerklärlich'.",
                "zitierhinweis": ZITIERHINWEIS,
            }
            z.writestr("metadaten.json", json.dumps(meta, indent=2, ensure_ascii=False, default=str))
            for name, tabelle in a.ergebnisse.items():
                z.writestr(f"{name}.csv", tabelle.to_csv(index=False))
            z.writestr("mehrfach_auffaellige.csv", a.mehrfach.to_csv(index=False))
            z.writestr("sektor_dichte.csv", a.dichte.to_csv(index=False))
            if scan.planeten is not None:
                z.writestr("planeten.csv", scan.planeten.to_csv(index=False))
        return puffer.getvalue()
