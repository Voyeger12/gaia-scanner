"""Gemeinsame Bausteine der Web-App: TESS-Abgleich, Live-Daten, JSON-Umwandlung, Links.

Separation of Concerns:
  - Hier steht KEIN HTTP (das macht server.py) und KEINE Wissenschaft
    (die steckt in scanner/). Internetzugriffe laufen ausschließlich über scanner/archiv.py.
  - Die Galaxis (galaxis.py) und die Prüfliste (pruefliste.py) benutzen diese Funktionen.
"""

from __future__ import annotations

import logging
import threading

import numpy as np
import pandas as pd

from scanner import archiv
from scanner.objekttypen import detektor_info, nss_typ_text, objekttyp_text, toi_status_text
from scanner.physik import partner_im_umkreis, position_zur_epoche

log = logging.getLogger(__name__)

class TessKatalog:
    """TESS-Kandidaten im Hintergrund laden und für Sternabfragen bereithalten.

    Blockiert nie: Solange die Tabelle noch lädt (oder nicht erreichbar ist), liefert
    fuer_stern() None – die Infotafel zeigt dann "nicht verfügbar" statt zu warten.
    """

    def __init__(self, konfig: dict, cache_ordner: str):
        self.k = konfig["tess"]
        self.cache = cache_ordner
        self.tabelle: pd.DataFrame | None = None
        self.fehler: str | None = None
        self._sperre = threading.Lock()
        self._laeuft = False

    def _lade(self) -> None:
        try:
            self.tabelle = archiv.lade_toi(self.k, self.cache)
            self.fehler = None
        except Exception as fehler:          # noqa: BLE001 – TESS darf nie den Rest stören
            self.fehler = str(fehler)
            log.warning("TESS: %s", fehler)
        finally:
            self._laeuft = False

    def starte_laden(self) -> None:
        with self._sperre:
            if self.tabelle is not None or self._laeuft:
                return
            self._laeuft = True
        threading.Thread(target=self._lade, name="tess", daemon=True).start()

    def fuer_stern(self, werte: dict, referenzepoche: float, tabelle: pd.DataFrame | None = None) -> list[dict] | None:
        """TOIs am Ort des Sterns. None = Katalog (noch) nicht verfügbar, [] = keiner.

        tabelle: eigene TOI-Tabelle (Demo-Modus) – gleicher Abgleich wie mit dem echten Katalog.
        """
        if tabelle is None:
            if self.tabelle is None:
                self.starte_laden()
                return None
            tabelle = self.tabelle
        ra, dec = werte.get("ra"), werte.get("dec")
        if ra is None or dec is None:
            return []
        # Gaia-Position auf die TOI-Epoche zurückrechnen (Sterne bewegen sich!)
        ra0, dec0 = position_zur_epoche(ra, dec, werte.get("pmra"), werte.get("pmdec"),
                                        float(self.k["epoche"]) - float(referenzepoche), werte.get("parallax"), werte.get("radial_velocity"))
        t = tabelle
        idx, abstand = partner_im_umkreis(float(ra0), float(dec0), t["ra"], t["dec"], float(self.k["radius_bogensek"]))
        ergebnis = []
        for i, a in zip(idx, abstand, strict=True):
            z = t.iloc[int(i)]
            status = str(z["tfopwg_disp"]) if pd.notna(z["tfopwg_disp"]) else ""
            ergebnis.append({
                "toi": str(z["toi"]), "tic": int(z["tid"]) if pd.notna(z["tid"]) else None,
                "demo": str(z["toi"]).startswith("DEMO"),
                "status": status, "status_text": toi_status_text(status),
                "periode_tage": json_wert(z["pl_orbper"]), "radius_erde": json_wert(z["pl_rade"]),
                "temperatur_k": json_wert(z["pl_eqt"]), "abstand_bogensek": round(float(a), 2),
            })
        return ergebnis


# Jeder Detektor bekommt ein Bit. So passt "welche Detektoren haben angeschlagen?"
# in EINE kleine Zahl pro Stern (z. B. 1 + 2 = 3 -> Infrarot UND RUWE).
DETEKTOR_BITS = {
    "infrarot_ueberschuss": 1,
    "unsichtbare_begleiter": 2,
    "schnelllaeufer": 4,
    "hr_sonderlinge": 8,
}

# Infrarot-Überschuss klar gemessen, aber Herkunft offen (Spalte ir_vorbehalt). Kein eigener Detektor, aber eine eigene Ebene der Karte
OFFEN_BIT = 32
EBENEN_BITS = {**DETEKTOR_BITS, "infrarot_offen": OFFEN_BIT}

# Kein Detektor, sondern eine Warnung: Der Messung dieses Sterns ist nicht zu trauen.
QUALITAET_BIT = 16

ZITIERHINWEIS = (
    "This work has made use of data from the European Space Agency (ESA) mission Gaia "
    "(https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis "
    "Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the "
    "DPAC has been provided by national institutions, in particular the institutions "
    "participating in the Gaia Multilateral Agreement. Infrared data: NASA WISE/AllWISE. "
    "Exoplanets: NASA Exoplanet Archive. Object types: SIMBAD (CDS, Strasbourg)."
)


# ---------------------------------------------------------------- Hilfsfunktionen
def _json_wert(v):
    """numpy/pandas-Werte -> JSON-taugliche Python-Werte (NaN und ±∞ -> None: beides gibt es in JSON nicht)."""
    if v is None or v is pd.NA:
        return None
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return float(v) if np.isfinite(v) else None
    if isinstance(v, (np.bool_,)):
        return bool(v)
    return v


def ohne_nan(obj):
    """Ganze Antwort (verschachtelte dicts/Listen) JSON-tauglich machen. Ein einziges NaN irgendwo ließe sonst
    die Antwort scheitern (FastAPI: Fehler 500) bzw. der Browser könnte sie nicht lesen (JSON.parse)."""
    if isinstance(obj, dict):
        return {k: ohne_nan(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [ohne_nan(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return [ohne_nan(v) for v in obj.tolist()]
    return _json_wert(obj)


def live_daten(konfig: dict, source_id: int, dr3: str | None) -> dict:
    """Live aus dem Internet: vollständige Gaia-Zeile + SIMBAD (über Sesame).

    Jede Quelle einzeln abgesichert – fällt eine aus, kommt die andere trotzdem.
    """
    ergebnis: dict = {"gaia": None, "simbad": None, "doppelstern": None, "fehler": {}}
    try:
        ergebnis["gaia"] = archiv.lade_stern_details(konfig["abfrage"]["gaia_tabelle"], source_id)
    except Exception as fehler:            # noqa: BLE001
        ergebnis["fehler"]["gaia"] = str(fehler)
    if dr3 and not konfig["abfrage"].get("nss_dr4") and str(konfig["abfrage"].get("nss_tabelle", "")).strip():   # DR4: steht schon im Katalog
        try:
            bahnen = archiv.lade_doppelstern_bahn(int(dr3), konfig["abfrage"])
            ergebnis["doppelstern"] = [{**b, "typ_text": nss_typ_text(b.get("nss_solution_type"))}
                                       for b in bahnen]
        except Exception as fehler:        # noqa: BLE001
            ergebnis["fehler"]["doppelstern"] = str(fehler)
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


def links(werte: dict, dr3: str | None) -> dict:
    """Weiterführende Seiten zum Stern (SIMBAD über die DR3-Nummer, Himmelsbilder über die Position)."""
    ra, dec = werte.get("ra"), werte.get("dec")
    ergebnis = {}
    if dr3:
        ergebnis["SIMBAD"] = f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=Gaia+DR3+{dr3}"
    if ra is not None and dec is not None:
        ergebnis["ESASky"] = (f"https://sky.esa.int/esasky/?target={ra:.6f}%20{dec:.6f}"
                              "&hips=DSS2+color&fov=0.1&cooframe=J2000&sci=true")
        ergebnis["Aladin"] = f"https://aladin.cds.unistra.fr/AladinLite/?target={ra:.6f}%20{dec:.6f}&fov=0.1"
    return ergebnis


def konfig_fuer_oberflaeche(konfig: dict) -> dict:
    """Was die Oberfläche beim Start braucht: Releases, Detektor-Beschreibungen, Zitierhinweis."""
    return {
        "releases": [r for r in konfig["webapp"]["releases"] if r != "dr3"],
        "detektoren": {n: {**detektor_info(n), "bit": b} for n, b in EBENEN_BITS.items()},
        "zitierhinweis": ZITIERHINWEIS,
    }
