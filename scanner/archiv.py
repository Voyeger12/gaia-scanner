"""Zugriff auf das Gaia-Archiv der ESA (inkl. Zwischenspeicher).

Dieses Modul ist das EINZIGE, das mit dem Internet spricht. Fällt die
Verbindung aus, sind alle anderen Module davon nicht betroffen.
"""

from __future__ import annotations

import hashlib
import json
import logging
import socket
import threading
import time
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from typing import Any

import pandas as pd

from . import sprache

log = logging.getLogger(__name__)


def _z(de: str, en: str) -> dict:
    return {"de": de, "en": en}

# Spalten, die das restliche Programm erwartet.
ERWARTETE_SPALTEN = [
    "source_id", "ra", "dec", "l", "b",
    "parallax", "parallax_over_error", "pmra", "pmdec", "radial_velocity",
    "phot_g_mean_mag", "bp_rp", "ruwe",
    "w1mpro", "w2mpro", "w3mpro", "w4mpro", "ph_qual", "cc_flags",
]


# Zusatzspalten, die nur bei einer DR4-Abfrage (mit DR3-Brücke) entstehen.
#   dr3_source_id : Nummer desselben Sterns in Gaia DR3
#   dr3_abstand   : Winkelabstand DR4 <-> DR3-Position (zum Aussortieren von Mehrfachtreffern)

# 2MASS-Spalten (Nahinfrarot): j_m, h_m, ks_m; ph_qual heißt bei uns tmass_ph_qual (WISE hat auch eine ph_qual)


def tmass_verbindung(konfig_abfrage: dict, dr3_schluessel: str) -> tuple[list[str], str]:
    """Spalten + JOIN-Text für 2MASS (über die DR3-Nummer). Leer, wenn nicht konfiguriert.

    LEFT OUTER JOIN: Sterne ohne 2MASS-Gegenstück (z. B. sehr lichtschwache) bleiben erhalten.
    """
    xm = str(konfig_abfrage.get("tmass_crossmatch", "")).strip()
    if not xm:
        return [], ""
    spalten = ["t.j_m", "t.h_m", "t.ks_m", "t.ph_qual AS tmass_ph_qual"]
    join = (f"\nLEFT OUTER JOIN {xm} AS tx ON {dr3_schluessel} = tx.source_id"
            f"\nLEFT OUTER JOIN {konfig_abfrage['tmass_join']} AS tj ON tx.clean_tmass_psc_xsc_oid = tj.clean_tmass_psc_xsc_oid"
            f"\nLEFT OUTER JOIN {konfig_abfrage['tmass_katalog']} AS t ON tj.original_psc_source_id = t.designation")
    return spalten, join


def fidelity_verbindung(konfig_abfrage: dict, dr3_schluessel: str) -> tuple[list[str], str]:
    """Spalte + JOIN-Text für den Vertrauenswert der Messung. Leer, wenn nicht konfiguriert."""
    tabelle = str(konfig_abfrage.get("fidelity_tabelle", "")).strip()
    if not tabelle:
        return [], ""
    return (["q.fidelity_v2 AS fidelity"],
            f"\nLEFT OUTER JOIN {tabelle} AS q ON {dr3_schluessel} = q.source_id")


def baue_fidelity_abfrage(schicht: dict, konfig_abfrage: dict, von_id: int, bis_id: int) -> str:
    """Nur die Vertrauenswerte EINER schon geladenen Kachel (zum Nachtragen, nur DR3)."""
    zusatz = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    return (f"SELECT g.source_id, q.fidelity_v2 AS fidelity\nFROM {konfig_abfrage['gaia_tabelle']} AS g\n"
            f"JOIN {konfig_abfrage['fidelity_tabelle']} AS q ON g.source_id = q.source_id\n"
            f"WHERE g.source_id BETWEEN {int(von_id)} AND {int(bis_id)}\n  AND ({schicht['bedingung']})"
            + (f"\n  AND ({zusatz})" if zusatz else ""))


# Staubwerte aus Gaias eigener Sternanalyse (GSP-Phot) – bei uns mit kurzen Namen
STAUB_SPALTEN = ["g.ag_gspphot AS a_g", "g.ebpminrp_gspphot AS e_bp_rp"]


def _nachtrag_abfrage(spalten: list[str], schicht: dict, konfig_abfrage: dict, von_id: int, bis_id: int) -> str:
    zusatz = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    return (f"SELECT g.source_id, {', '.join(spalten)}\nFROM {konfig_abfrage['gaia_tabelle']} AS g\n"
            f"WHERE g.source_id BETWEEN {int(von_id)} AND {int(bis_id)}\n  AND ({schicht['bedingung']})"
            + (f"\n  AND ({zusatz})" if zusatz else ""))


def baue_staub_abfrage(schicht: dict, konfig_abfrage: dict, von_id: int, bis_id: int) -> str:
    """Nur die Staubwerte EINER schon geladenen Kachel (zum Nachtragen)."""
    return _nachtrag_abfrage(STAUB_SPALTEN, schicht, konfig_abfrage, von_id, bis_id)


# Messfehler und Korrelationen der Gaia-Astrometrie (für die Monte-Carlo-Rechnung). Die Korrelationen
# sind wichtig: Parallaxe und Eigenbewegung werden gemeinsam aus denselben Messungen bestimmt.
FEHLER_SPALTEN = ["g.pmra_error", "g.pmdec_error", "g.radial_velocity_error",
                  "g.pmra_pmdec_corr", "g.parallax_pmra_corr", "g.parallax_pmdec_corr",
                  # Güte der BP/RP-Farbe (Riello et al. 2021): bei lichtschwachen roten Sternen oft durch
                  # Nachbarlicht verfälscht -> Stern rutscht scheinbar unter die Hauptreihe (HR-Detektor)
                  "g.phot_bp_rp_excess_factor",
                  # Parallaxen-Nullpunkt JE STERN (Lindegren et al. 2021, Paket gaiadr3-zeropoint)
                  "g.astrometric_params_solved", "g.nu_eff_used_in_astrometry", "g.pseudocolour", "g.ecl_lat",
                  # Bildanalyse: Hinweise auf zwei dicht beieinander stehende Quellen (RUWE richtig deuten)
                  "g.ipd_gof_harmonic_amplitude", "g.ipd_frac_multi_peak", "g.ipd_frac_odd_win",
                  # Saubere HR-Stichprobe nach Gaia Collaboration, Babusiaux et al. (2018): Signal/Rauschen der
                  # Helligkeiten (lichtschwache rote Sterne: BP-Fluss zu hoch -> scheinbar unter der Hauptreihe)
                  # und Zahl der Sichtbarkeitsperioden
                  "g.phot_g_mean_flux_over_error", "g.phot_bp_mean_flux_over_error", "g.phot_rp_mean_flux_over_error",
                  "g.visibility_periods_used"]
# Zuletzt hinzugekommene Fehlerspalte: Kacheln ohne sie bekommen den ganzen Messfehler-Nachtrag
NEUESTE_FEHLER_SPALTE = "phot_bp_mean_flux_over_error"


def spalten_name(ausdruck: str) -> str:
    """Name, unter dem ein Abfrage-Ausdruck ankommt: "x.number_of_mates AS wise_mates" -> "wise_mates"."""
    return ausdruck.split(" AS ")[-1].split(".")[-1]


def fehler_spalten(konfig_abfrage: dict) -> list[str]:
    """FEHLER_SPALTEN, angepasst an das Release. DR4 hat zwei dieser Spalten nicht mehr (spalten_entfallen) und
    liefert dafür Neues (zusatz_spalten: offizielle Farbgüte, Parallaxen-Nullpunkt je Stern, Herkunft der Astrometrie)."""
    entfallen = set(konfig_abfrage.get("spalten_entfallen", []))
    return [s for s in FEHLER_SPALTEN if spalten_name(s) not in entfallen] + list(konfig_abfrage.get("zusatz_spalten", []))


def baue_adql_abfrage(konfig_abfrage: dict) -> str:
    """Erzeugt die ADQL-Abfrage (SQL-Dialekt der Astronomie).

    - Distanzgrenze über die Parallaxe: d < D  <=>  parallax > 1000/D
    - LEFT OUTER JOIN: Sterne OHNE WISE-Gegenstück bleiben erhalten
      (für Dichte, RUWE, Geschwindigkeit brauchen wir kein WISE).

    DR4-Sonderfall: Für Gaia DR4 gibt es (noch) keine eigene AllWISE-Crossmatch-
    Tabelle. Ist in der Konfiguration 'dr3_bruecke' gesetzt, gehen wir einen
    Umweg:  DR4-Stern -> gleicher Stern in DR3 (Brückentabelle) -> AllWISE.
    Ist 'dr3_bruecke' leer, wird direkt über source_id verbunden (DR3-Weg).
    """
    min_parallaxe = 1000.0 / float(konfig_abfrage["max_distanz_pc"])
    bruecke = str(konfig_abfrage.get("dr3_bruecke", "")).strip()

    if bruecke:
        # Nur Paare, die laut Gaia "wahrscheinlich dasselbe Objekt" sind.
        # probable_match ist eine Wahr/Falsch-Spalte; das Gaia-Archiv vergleicht
        # solche Spalten mit dem Text 'True'.
        zusatz_spalten = ",\n       n.dr3_source_id, n.angular_distance AS dr3_abstand"
        verbindung = f"""LEFT OUTER JOIN {bruecke} AS n
     ON g.source_id = n.source_id AND n.probable_match = 'True'
LEFT OUTER JOIN {konfig_abfrage['wise_crossmatch']} AS x
     ON n.dr3_source_id = x.source_id"""
    else:
        zusatz_spalten = ""
        verbindung = f"""LEFT OUTER JOIN {konfig_abfrage['wise_crossmatch']} AS x
     ON g.source_id = x.source_id"""

    tmass_spalten, tmass_join = tmass_verbindung(konfig_abfrage, "n.dr3_source_id" if bruecke else "g.source_id")
    if tmass_spalten:
        zusatz_spalten += ",\n       " + ", ".join(tmass_spalten)

    q_spalten, q_join = fidelity_verbindung(konfig_abfrage, "n.dr3_source_id" if bruecke else "g.source_id")
    if q_spalten:
        zusatz_spalten += ",\n       " + ", ".join(q_spalten)
    tmass_join += q_join

    # Zusätzliche Qualitätsbedingung aus der Konfiguration (config.toml, zusatz_bedingung)
    extra = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    zusatz = f"\n  AND ({extra})" if extra else ""

    # Achtung: In ADQL immer Kommazahlen schreiben (20.0 statt 20),
    # sonst drohen Ganzzahl-Divisionen.
    return f"""
SELECT g.source_id, g.ra, g.dec, g.l, g.b,
       g.parallax, g.parallax_over_error, g.pmra, g.pmdec, g.radial_velocity,
       g.phot_g_mean_mag, g.bp_rp, g.ruwe,
       w.w1mpro, w.w2mpro, w.w3mpro, w.w4mpro, w.ph_qual, w.cc_flags{zusatz_spalten}
FROM {konfig_abfrage['gaia_tabelle']} AS g
{verbindung}
LEFT OUTER JOIN {konfig_abfrage['wise_katalog']} AS w
     ON x.allwise_oid = w.allwise_oid{tmass_join}
WHERE g.parallax > {min_parallaxe:.6f}
  AND g.parallax_over_error > {float(konfig_abfrage['min_parallaxe_snr']):.1f}{zusatz}
""".strip()


def _bytes_zu_text(spalte: pd.Series) -> pd.Series:
    """Manche Textspalten kommen als Bytes (b'AAUU') an – in normalen Text umwandeln."""
    return spalte.map(lambda v: v.decode() if isinstance(v, (bytes, bytearray)) else v)


# Beim Lesen von CSV-Dateien als TEXT einlesen:
#  - ph_qual/cc_flags sind Codes wie "AAUU" (keine Zahlen)
#  - dr3_source_id hat Lücken; pandas würde sie sonst als Kommazahl lesen und die
#    19-stelligen Nummern runden. Umwandlung in Ganzzahl macht dann normalisiere().
CSV_TEXTSPALTEN = {"ph_qual": str, "cc_flags": str, "dr3_source_id": str, "tmass_ph_qual": str}


def als_ganzzahl(spalte: pd.Series) -> pd.Series:
    """Wandelt IDs verlustfrei in Ganzzahlen (Int64, Lücken erlaubt) um.

    Erlaubt sind Text ("123"), Ganzzahlen und Lücken. Kommazahlen werden
    abgelehnt, weil dort die letzten Stellen schon verloren sein können.
    """
    if pd.api.types.is_float_dtype(spalte) and spalte.notna().any():
        raise ValueError(f"Spalte {spalte.name} ist schon eine Kommazahl – IDs wären gerundet.")
    return pd.array([pd.NA if pd.isna(v) else int(v) for v in spalte], dtype="Int64")


def normalisiere(df: pd.DataFrame) -> pd.DataFrame:
    """Spaltennamen klein schreiben, Text-Spalten säubern, Vollständigkeit prüfen."""
    df = df.copy()
    df.columns = [str(c).lower() for c in df.columns]
    fehlend = [s for s in ERWARTETE_SPALTEN if s not in df.columns]
    if fehlend:
        raise ValueError(f"Diese Spalten fehlen in den Daten: {', '.join(fehlend)}")
    for spalte in ("ph_qual", "cc_flags"):
        df[spalte] = _bytes_zu_text(df[spalte])
    if "tmass_ph_qual" in df.columns:
        df["tmass_ph_qual"] = _bytes_zu_text(df["tmass_ph_qual"])
    if "dr3_source_id" in df.columns:            # nur bei DR4-Abfragen vorhanden
        df["dr3_source_id"] = als_ganzzahl(df["dr3_source_id"])
    # Doppelte Zeilen pro Stern entfernen.
    # Bei DR3 sollte es keine geben. Bei DR4 kann ein Stern über die Brückentabelle
    # mehrere DR3-Partner haben -> wir behalten den Partner mit dem KLEINSTEN Abstand.
    if "dr3_abstand" in df.columns:
        df = df.sort_values("dr3_abstand", na_position="last", kind="stable")
    df = df.drop_duplicates(subset="source_id").reset_index(drop=True)
    return df


# ---------------------------------------------------------------- Anmeldung
# Ohne Anmeldung teilen sich ALLE anonymen Nutzer eine Warteschlange (50 Aufträge).
# Mit einem (kostenlosen) ESA-Cosmos-Konto gibt es eine eigene. Die Zugangsdaten
# stehen in einer Textdatei (Zeile 1: Benutzername, Zeile 2: Passwort), die NUR
# lokal liegt – erstellt mit "python main.py --anmelden".
_anmeldung: dict[str, Any] = {"datei": None, "angemeldet": False, "fehler": None, "benutzer": None}
_anmelde_sperre = threading.Lock()


def _gaia_klasse():
    """Eigene Funktion, damit Tests das Archiv durch einen Ersatz austauschen können."""
    try:
        from astroquery.gaia import Gaia
    except ImportError as fehler:
        raise SystemExit("Bitte zuerst installieren: pip install astroquery") from fehler
    return Gaia


def setze_zugangsdaten(pfad: str | Path | None) -> None:
    """Merkt sich, wo die Zugangsdaten-Datei liegt (angemeldet wird erst bei Bedarf)."""
    with _anmelde_sperre:
        _anmeldung.update(datei=Path(pfad) if pfad else None, angemeldet=False, fehler=None, benutzer=None, hinweis=None)


def gaia():
    """Liefert den Gaia-Zugang – angemeldet, falls eine Zugangsdaten-Datei existiert.

    Schlägt die Anmeldung fehl, geht es anonym weiter (mit verständlicher Meldung).
    Das Passwort wird nie ausgegeben oder protokolliert.
    """
    Gaia = _gaia_klasse()
    with _anmelde_sperre:
        datei = _anmeldung["datei"]
        if (datei is not None and datei.is_file() and not _anmeldung["angemeldet"]
                and _anmeldung["fehler"] is None):
            try:
                Gaia.login(credentials_file=str(datei))
                _anmeldung["angemeldet"] = True
                _anmeldung["hinweis"] = None
                _anmeldung["benutzer"] = datei.read_text(encoding="utf-8").splitlines()[0].strip()
                log.info("Beim Gaia-Archiv angemeldet als %s.", _anmeldung["benutzer"])
            except Exception as fehler:   # nur der Fehlertyp wird gemeldet, nie Inhalte der Datei
                if ist_netzwerkfehler(fehler):
                    # Server überlastet/nicht erreichbar: NICHT als "falsches Passwort" werten,
                    # beim nächsten Archivzugriff erneut versuchen (diesmal anonym weiter).
                    _anmeldung["hinweis"] = _z(f"Archiv gerade nicht erreichbar ({type(fehler).__name__}) – Anmeldung wird erneut versucht.",
                                               f"Archive currently unreachable ({type(fehler).__name__}) – login will be retried.")
                    log.warning(_anmeldung["hinweis"]["de"])
                else:
                    _anmeldung["fehler"] = abgelehnt = _z(f"Anmeldung abgelehnt ({type(fehler).__name__}) – "
                                              "Benutzername/Passwort prüfen (Knopf „Anmelden“ in der App).",
                                              f"Login rejected ({type(fehler).__name__}) – check username/password (“Log in” button in the app).")
                    log.warning(abgelehnt["de"])
    return Gaia


def lade_text(url: str, timeout_s: float = 60) -> str:
    """Eine kleine Textdatei laden (Extinktionskurve, Filterkurven). Fehler werden weitergereicht."""
    import requests
    antwort = requests.get(url, timeout=(30, timeout_s), headers={"User-Agent": "gaia-scanner"})
    antwort.raise_for_status()
    return antwort.text


IRSA_URL = "https://irsa.ipac.caltech.edu/TAP/sync"


def frage_irsa(adql: str, hochladen: pd.DataFrame, timeout_s: float = 300, versuche: int = 3) -> pd.DataFrame:
    """Abfrage beim Infrarotarchiv IRSA (Caltech) mit hochgeladener Liste (dort TAP_UPLOAD.my_table). Ohne Anmeldung."""
    from io import BytesIO

    import requests
    from astropy.table import Table
    puffer = BytesIO()
    Table.from_pandas(hochladen).write(puffer, format="votable")
    fehler = ""
    for versuch in range(versuche):
        try:
            antwort = requests.post(IRSA_URL, data={"QUERY": adql, "FORMAT": "csv", "LANG": "ADQL", "REQUEST": "doQuery",
                                                    "UPLOAD": "my_table,param:liste"},
                                    files={"liste": ("liste.xml", puffer.getvalue(), "application/x-votable+xml")}, timeout=(30, timeout_s))
            # Fehler meldet IRSA mit HTTP 200 und einer XML-Antwort
            if antwort.ok and not antwort.text.lstrip().startswith("<"):
                return pd.read_csv(StringIO(antwort.text), dtype={"cc_flags": str, "ph_qual": str, "designation": str})
            fehler = antwort.text[:600] if antwort.ok else f"HTTP {antwort.status_code}"
        except requests.exceptions.RequestException as f:
            fehler = type(f).__name__
        if versuch + 1 < versuche:
            time.sleep(5.0 * (versuch + 1))
    raise RuntimeError(f"Infrarotarchiv IRSA: {fehler}")


DATALINK_URL = "https://gea.esac.esa.int/data-server/data"


def lade_lichtkurve_text(dr4_id: int, timeout_s: float = 120) -> str:
    """Einzelmessungen EINES Sterns aus Gaia DR4 als CSV-Text (DataLink, ohne Anmeldung; live geprüft 15.12.2026,
    ~20 s je Stern). Auswertung: scanner/lichtkurve.py."""
    import requests
    antwort = requests.get(DATALINK_URL, timeout=(30, timeout_s), headers={"User-Agent": "gaia-scanner"}, params={
        "ID": f"Gaia DR4 {int(dr4_id)}", "RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY", "RELEASE": "Gaia DR4",
        "DATA_STRUCTURE": "DATAMODEL_STANDARD", "FORMAT": "csv"})
    antwort.raise_for_status()
    if antwort.text.lstrip().startswith("<"):           # Fehlerseite trotz HTTP 200
        raise RuntimeError("Das Archiv hat statt der Lichtkurve eine Fehlerseite geschickt.")
    return antwort.text


def finde_dr4_nummer(dr3_id: int, bruecke: str, versuche: int = 4, pause_s: float = 5.0) -> int | None:
    """DR3-Nummer -> Nummer desselben Sterns in DR4 (nächster wahrscheinlicher Partner); None = keiner."""
    import re
    adql = (f"SELECT source_id, angular_distance FROM {bruecke} WHERE dr3_source_id = {int(dr3_id)} "
            "AND probable_match = 'True' ORDER BY angular_distance")
    for versuch in range(versuche):
        try:
            df = mit_sitzungs_erneuerung(lambda Gaia: Gaia.launch_job(adql).get_results()).to_pandas()
            return int(df.iloc[0, 0]) if len(df) else None
        except Exception as fehler:                   # noqa: BLE001
            # Seit dem DR4-Start ist die Warteschlange für kurze Abfragen oft voll (503) – nach ein paar Sekunden ist Platz
            if versuch + 1 == versuche or not (re.search(r"(?<!\d)503(?!\d)", str(fehler)) or ist_ueberlastet(str(fehler))):
                raise
            time.sleep(pause_s)
    return None


def setze_netz_zeitlimit(sekunden: float | None) -> None:
    """Grundregel für ALLE Netzverbindungen: So lange ohne ein einziges Byte -> Abbruch mit Fehler.

    astroquery setzt selbst kein Zeitlimit. Ohne diese Regel kann eine eingeschlafene Verbindung
    (auch beim Anmelden oder bei Stern-Details) für immer hängen. Ein laufender, großer Download
    ist nicht betroffen, solange Daten ankommen.
    """
    if sekunden:
        socket.setdefaulttimeout(float(sekunden))


def ist_netzwerkfehler(fehler: Exception) -> bool:
    """Verbindungsabbruch/Zeitüberschreitung/Überlastung -> vorübergehend, kein falsches Passwort."""
    import http.client
    import socket

    import requests
    if isinstance(fehler, (ConnectionError, TimeoutError, socket.timeout, http.client.RemoteDisconnected,
                           requests.exceptions.ConnectionError, requests.exceptions.Timeout)):
        return True
    text = f"{type(fehler).__name__} {fehler}"
    return any(s in text for s in ("RemoteDisconnected", "Timeout", "timed out", "Connection", "429", "503", "502"))


def ist_sitzung_abgelaufen(fehler: BaseException) -> bool:
    """HTTP 401 mit "Credentials expiration": Das Archiv kennt unsere (alte) Sitzung nicht mehr.

    Passiert z. B., wenn die Anmeldung bei Überlastung abbricht, aber noch ein altes
    Sitzungs-Cookie mitgeschickt wird. Das ist KEIN falsches Passwort.
    """
    text = f"{fehler}"
    return "401" in text and ("expir" in text.lower() or "Unauthorized" in text)


def _sitzung_verwerfen(Gaia) -> None:
    """Altes Sitzungs-Cookie wegwerfen; beim nächsten gaia()-Aufruf wird neu angemeldet."""
    try:
        Gaia.logout()
    except Exception:                         # Abmelden darf scheitern (Sitzung ist ja schon ungültig)
        pass
    # astroquery hält das Cookie in den Verbindungen von TAP- und Daten-Server -> sicher entfernen
    for tap in (Gaia, getattr(Gaia, "_GaiaClass__gaiadata", None)):
        if tap is None:
            continue
        try:
            tap._TapPlus__getconnhandler().unset_cookie()
            tap._TapPlus__isLoggedIn = False
        except Exception:
            pass
    with _anmelde_sperre:
        _anmeldung["angemeldet"] = False
        _anmeldung["hinweis"] = _z("Archiv-Sitzung war abgelaufen – neu angemeldet.", "Archive session had expired – logged in again.")
    log.warning(_anmeldung["hinweis"]["de"])


def mit_sitzungs_erneuerung(versuch):
    """Führt versuch(Gaia) aus; bei abgelaufener Sitzung GENAU EINMAL neu anmelden und wiederholen.

    Kein Endlos-Wiederholen (schont das Archiv) – andere Fehler gehen unverändert weiter.
    """
    Gaia = gaia()
    try:
        return versuch(Gaia)
    except DownloadAbgebrochen:
        raise
    except Exception as fehler:
        ursache = fehler.__cause__ or fehler
        if not (ist_sitzung_abgelaufen(fehler) or ist_sitzung_abgelaufen(ursache)):
            raise
        _sitzung_verwerfen(Gaia)
        return versuch(gaia())


def anmelde_status() -> dict:
    datei = _anmeldung["datei"]
    return {"datei_vorhanden": bool(datei and datei.is_file()), "angemeldet": _anmeldung["angemeldet"],
            "benutzer": _anmeldung["benutzer"], "fehler": sprache.text(_anmeldung["fehler"]),
            "hinweis": sprache.text(_anmeldung.get("hinweis"))}


def _job_aufraeumen(Gaia, job) -> None:
    """Angemeldet bleiben Aufträge im persönlichen Archiv-Speicher -> nach dem Abholen löschen."""
    if _anmeldung["angemeldet"]:
        try:
            Gaia.remove_jobs([job.jobid])
        except Exception:                 # Aufräumen darf nie einen Scan scheitern lassen
            log.debug("Auftrag %s konnte nicht gelöscht werden.", getattr(job, "jobid", "?"))


def melde_an(pfad: str | Path, benutzer: str, passwort: str) -> tuple[bool, str]:
    """Prüft Benutzername + Passwort beim Archiv und speichert sie NUR bei Erfolg.

    Wird vom Terminal (--anmelden) und vom Anmeldefenster der Web-App benutzt.
    Rückgabe: (geklappt?, Meldung). Das Passwort taucht in keiner Meldung auf.
    """
    benutzer, passwort = benutzer.strip(), passwort.strip()
    if not benutzer or not passwort:
        return False, sprache.text(_z("Benutzername und Passwort dürfen nicht leer sein.", "Username and password must not be empty."))
    Gaia = _gaia_klasse()
    with _anmelde_sperre:
        try:
            Gaia.login(user=benutzer, password=passwort)
        except Exception as fehler:
            if ist_netzwerkfehler(fehler):
                return False, sprache.text(_z(f"Das ESA-Archiv ist gerade nicht erreichbar ({type(fehler).__name__}). "
                                              "Bitte gleich nochmal versuchen. Nichts gespeichert.",
                                              f"The ESA archive is currently unreachable ({type(fehler).__name__}). "
                                              "Please try again shortly. Nothing was stored."))
            return False, sprache.text(_z(f"Anmeldung abgelehnt ({type(fehler).__name__}). Benutzername/Passwort prüfen "
                                          "– oder das Konto ist noch nicht per E-Mail bestätigt. Nichts gespeichert.",
                                          f"Login rejected ({type(fehler).__name__}). Check username/password "
                                          "– or the account has not been confirmed by e-mail yet. Nothing was stored."))
        pfad = Path(pfad)
        pfad.write_text(f"{benutzer}\n{passwort}\n", encoding="utf-8")
        # Wir SIND jetzt angemeldet – Zustand direkt übernehmen
        _anmeldung.update(datei=pfad, angemeldet=True, fehler=None, benutzer=benutzer)
    log.info("Beim Gaia-Archiv angemeldet als %s (Zugangsdaten gespeichert).", benutzer)
    return True, sprache.text(_z(f"Angemeldet als {benutzer}. Ab jetzt eigene Warteschlange.", f"Logged in as {benutzer}. Own queue from now on."))


def melde_ab(pfad: str | Path) -> None:
    """Abmelden und die gespeicherten Zugangsdaten löschen."""
    Gaia = _gaia_klasse()
    with _anmelde_sperre:
        if _anmeldung["angemeldet"]:
            try:
                Gaia.logout()
            except Exception:
                pass
        Path(pfad).unlink(missing_ok=True)
        _anmeldung.update(angemeldet=False, fehler=None, benutzer=None)


def speichere_zugangsdaten_interaktiv(pfad: str | Path) -> bool:
    """Terminal-Variante: fragt Benutzername + Passwort ab (Passwort verdeckt)."""
    import getpass

    print("Anmeldung beim ESA-Gaia-Archiv (Konto: https://www.cosmos.esa.int/web/gaia-users/register)")
    print("Tipp: Einfacher geht es in der Web-App über den Knopf „Anmelden“ oben rechts.")
    benutzer = input("Benutzername: ")
    passwort = getpass.getpass("Passwort (wird nicht angezeigt, Einfügen mit Rechtsklick): ")
    geklappt, meldung = melde_an(pfad, benutzer, passwort)
    print(meldung)
    if geklappt:
        print("Hinweis: Die Datei enthält dein Passwort – nicht weitergeben oder hochladen.")
    return geklappt


def _frage_archiv_ab(konfig_abfrage: dict) -> pd.DataFrame:
    """Schickt die Abfrage asynchron ans Gaia-Archiv (für große Ergebnismengen nötig)."""
    abfrage = baue_adql_abfrage(konfig_abfrage)
    log.info("Sende Abfrage an das Gaia-Archiv (kann einige Minuten dauern) ...")
    log.debug("ADQL:\n%s", abfrage)

    def versuch(Gaia):
        job = Gaia.launch_job_async(abfrage)
        tabelle = job.get_results()
        _job_aufraeumen(Gaia, job)
        return tabelle

    try:
        tabelle = mit_sitzungs_erneuerung(versuch)
    except Exception as fehler:  # Netzwerk- oder Serverfehler verständlich melden
        raise RuntimeError(erklaere_archivfehler(fehler)) from fehler

    log.info("%d Sterne empfangen.", len(tabelle))
    return normalisiere(tabelle.to_pandas())


def erklaere_archivfehler(fehler: Exception) -> str:
    """Macht aus einem Server-Fehler eine verständliche Meldung mit Tipp.

    Sonderfall HTTP 429 ("Too Many Requests"): Das Archiv ist überlastet.
    Alle Nutzer ohne Anmeldung teilen sich EINE Warteschlange (max. 50 Aufträge);
    an Release-Tagen ist sie oft voll. Dann hilft nur Warten – nicht in einer
    Schleife neu senden, das verlängert die Schlange nur.
    """
    text = str(fehler)
    if ist_ueberlastet(text):
        tipp = _z("Das Gaia-Archiv ist gerade überlastet (Warteschlange voll).\n"
                  "Tipps: in 30–60 Minuten erneut versuchen, oder mit einem eigenen "
                  "(kostenlosen) ESA-Cosmos-Konto anmelden – dann gilt eine eigene Warteschlange.",
                  "The Gaia archive is currently overloaded (queue full).\n"
                  "Tips: try again in 30–60 minutes, or log in with your own "
                  "(free) ESA Cosmos account – you then get your own queue.")
    else:
        tipp = _z("Tipps: Internetverbindung prüfen; mit 'python main.py --spalten' "
                  "kontrollieren, ob die Tabellen-/Spaltennamen in config.toml stimmen.",
                  "Tips: check the internet connection; use 'python main.py --spalten' "
                  "to verify the table/column names in config.toml.")
    return sprache.text(_z("Die Abfrage beim Gaia-Archiv ist fehlgeschlagen.\nGrund: {text}\n{tipp}",
                           "The query to the Gaia archive failed.\nReason: {text}\n{tipp}"), text=text, tipp=sprache.text(tipp))


def ist_ueberlastet(text: str) -> bool:
    """HTTP 429 / volle Warteschlange – unabhängig von der Sprache der Meldung.

    Nur die ALLEINSTEHENDE Zahl 429 zählt: Fehlertexte enthalten die ganze Abfrage, und eine Gaia-Nummer
    wie 4071254063142928383 enthält "429" mittendrin (so wurde ein Speicherfehler als Überlastung gedeutet).
    """
    import re
    return bool(re.search(r"(?<!\d)429(?!\d)", text)) or "maximum number of jobs" in text


def ist_voruebergehend(text: str) -> bool:
    """Störung auf Seiten des Archivs, die nach kurzer Zeit oft weg ist: interner Serverfehler (500/502/503), Datenbank
    gerade nicht erreichbar, abgerissene Verbindung. Nicht: 429 (Warteschlange voll – Wiederholen machte es schlimmer),
    Speicher- und Zeitgrenzen (dieselbe Abfrage scheitert wieder) und echte Abfragefehler."""
    import re
    if ist_ueberlastet(text) or ist_zu_gross(text) or "Maximum execution time" in text:
        return False
    return bool(re.search(r"(?<!\d)50[023](?!\d)", text)) or any(s in text for s in (
        "EntityManager", "Could not open JPA", "RemoteDisconnected", "WinError 10054", "WinError 10060", "Connection reset", "Connection aborted"))


def ist_zu_gross(text: str) -> bool:
    """Das Archiv hatte für die Abfrage nicht genug Speicher (sehr dichte Kachel) -> in Teilen abfragen."""
    return "out of memory" in text.lower() or "memory limit" in text.lower()


def zeige_spalten(konfig_abfrage: dict) -> None:
    """Gibt die Spalten der verwendeten Tabellen aus (Hilfe bei Fehlersuche / DR4)."""
    Gaia = gaia()

    tabellen = [konfig_abfrage["gaia_tabelle"]]
    if str(konfig_abfrage.get("dr3_bruecke", "")).strip():   # nur bei DR4
        tabellen.append(konfig_abfrage["dr3_bruecke"])
    tabellen += [konfig_abfrage["wise_crossmatch"], konfig_abfrage["wise_katalog"]]

    for name in tabellen:
        print(f"\n=== {name} ===")
        try:
            tabelle = Gaia.load_table(name)
            print(", ".join(spalte.name for spalte in tabelle.columns))
        except Exception as fehler:
            print(f"  Konnte Tabelle nicht laden: {fehler}")


# =====================================================================
#  Erweiterungen für die Web-App
#  (weiterhin: NUR dieses Modul spricht mit dem Internet)
# =====================================================================


def cache_schluessel(text: str) -> str:
    """Kurzer, eindeutiger Name für eine Abfrage (gleiche Abfrage -> gleicher Name).

    Dafür wird ein 'Fingerabdruck' (SHA-1-Hash) des Abfragetextes gebildet.
    Ändert sich auch nur ein Zeichen (z. B. der Radius), entsteht ein neuer Name.
    """
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


def lade_daten_gecacht(konfig_abfrage: dict, cache_ordner: str | Path,
                       neu_laden: bool = False) -> tuple[pd.DataFrame, dict]:
    """Daten aus dem Zwischenspeicher oder – falls nötig – aus dem Gaia-Archiv; eine Cache-Datei PRO ABFRAGE.

    Gibt (Daten, Metadaten) zurück. Die Metadaten machen ein Ergebnis
    reproduzierbar: exakte ADQL-Abfrage, Tabelle, Zeitpunkt der Abfrage.
    """
    adql = baue_adql_abfrage(konfig_abfrage)
    ordner = Path(cache_ordner)
    schluessel = cache_schluessel(adql)
    csv_datei = ordner / f"gaia_{schluessel}.csv"
    meta_datei = ordner / f"gaia_{schluessel}.json"

    if csv_datei.is_file() and meta_datei.is_file() and not neu_laden:
        log.info("Cache-Treffer %s", csv_datei.name)
        meta = json.loads(meta_datei.read_text(encoding="utf-8"))
        meta["aus_cache"] = True
        df = pd.read_csv(csv_datei, dtype=CSV_TEXTSPALTEN)
        return normalisiere(df), meta

    df = _frage_archiv_ab(konfig_abfrage)
    meta = {
        "adql": adql,
        "gaia_tabelle": konfig_abfrage["gaia_tabelle"],
        "abgefragt_am": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "zeilen": int(len(df)),
        "aus_cache": False,
    }
    ordner.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_datei, index=False)
    meta_datei.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return df, meta


# Spalten aus dem NASA Exoplanet Archive (Tabelle pscomppars)
PLANETEN_SPALTEN = [
    "pl_name", "hostname", "gaia_dr3_id", "sy_dist", "ra", "dec",
    "pl_orbsmax",    # große Halbachse der Bahn in AE (1 AE = Abstand Erde–Sonne)
    "pl_orbper",     # Umlaufzeit in Tagen
    "pl_orbeccen",   # Exzentrizität (0 = Kreis)
    "pl_rade",       # Radius in Erdradien
    "pl_bmasse",     # Masse in Erdmassen (beste Schätzung)
    "pl_eqt",        # Gleichgewichtstemperatur in Kelvin
    "discoverymethod", "disc_year",
]


def lade_exoplaneten(max_distanz_pc: float, konfig_exo: dict,
                     cache_ordner: str | Path) -> pd.DataFrame:
    """Alle bekannten Exoplaneten bis max_distanz_pc (live, mit Wochen-Cache).

    Ergebnis enthält zusätzlich 'dr3_source_id' (Zahl) für die exakte Zuordnung.
    Fällt der Dienst aus, kommt eine leere Tabelle zurück – der Scan läuft trotzdem.
    """
    import requests

    adql = (f"SELECT {', '.join(PLANETEN_SPALTEN)} FROM {konfig_exo['tabelle']} "
            f"WHERE sy_dist < {float(max_distanz_pc) * 1.1:.1f}")  # 10 % Puffer am Rand
    datei = Path(cache_ordner) / f"planeten_{cache_schluessel(adql)}.csv"
    max_alter_s = float(konfig_exo["cache_max_alter_tage"]) * 86400

    if datei.is_file() and time.time() - datei.stat().st_mtime < max_alter_s:
        df = pd.read_csv(datei)
    else:
        try:
            antwort = requests.get(konfig_exo["tap_url"],
                                   params={"query": adql, "format": "csv"}, timeout=60)
            antwort.raise_for_status()
            df = pd.read_csv(StringIO(antwort.text))
        except Exception as fehler:
            log.warning("Exoplaneten-Katalog nicht erreichbar: %s", fehler)
            if datei.is_file():            # lieber alte Daten als gar keine
                df = pd.read_csv(datei)
            else:
                return pd.DataFrame(columns=PLANETEN_SPALTEN + ["dr3_source_id"])
        else:
            datei.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(datei, index=False)

    return ergaenze_dr3_nummer(df)


# TESS Objects of Interest (Spaltennamen live geprüft am 02.12.2026)
TOI_SPALTEN = ["toi", "tid", "tfopwg_disp", "ra", "dec", "st_pmra", "st_pmdec", "st_dist",
               "pl_orbper", "pl_rade", "pl_eqt"]


def lade_toi(konfig_tess: dict, cache_ordner: str | Path) -> pd.DataFrame:
    """Alle TESS-Planetenkandidaten (~8 000 Zeilen, Wochen-Cache).

    Fällt der Dienst aus, wird ein alter Cache benutzt; ohne Cache -> Fehler (der Aufrufer
    zeigt dann "TESS nicht verfügbar", der Rest der App läuft weiter).
    """
    import requests

    adql = f"SELECT {', '.join(TOI_SPALTEN)} FROM {konfig_tess['tabelle']}"
    datei = Path(cache_ordner) / f"toi_{cache_schluessel(adql)}.csv"
    max_alter_s = float(konfig_tess["cache_max_alter_tage"]) * 86400
    if datei.is_file() and time.time() - datei.stat().st_mtime < max_alter_s:
        return pd.read_csv(datei, dtype={"toi": str})
    try:
        antwort = requests.get(konfig_tess["tap_url"], params={"query": adql, "format": "csv"}, timeout=60)
        antwort.raise_for_status()
        df = pd.read_csv(StringIO(antwort.text), dtype={"toi": str})
    except Exception as fehler:
        if datei.is_file():
            log.warning("TESS-Katalog nicht erreichbar (%s) – nutze alten Cache.", fehler)
            return pd.read_csv(datei, dtype={"toi": str})
        raise RuntimeError(f"TESS-Katalog nicht erreichbar: {erklaere_archivfehler(fehler)}") from fehler
    datei.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(datei, index=False)
    return df


def ergaenze_dr3_nummer(planeten: pd.DataFrame) -> pd.DataFrame:
    """'Gaia DR3 123456' (Text) -> 123456 (Zahl) in der neuen Spalte dr3_source_id."""
    planeten = planeten.copy()
    nummer = planeten["gaia_dr3_id"].astype(str).str.extract(r"Gaia DR3 (\d+)")[0]
    # ACHTUNG: NICHT pd.to_numeric verwenden! Das rechnet über Kommazahlen (float),
    # die nur ~16 Stellen genau sind – Gaia-Nummern haben 19 Stellen und würden
    # unbemerkt gerundet (dann hinge ein Planet am falschen Stern).
    # Python-int ist dagegen beliebig genau.
    planeten["dr3_source_id"] = pd.array(
        [int(n) if isinstance(n, str) else pd.NA for n in nummer], dtype="Int64")
    return planeten


def lade_stern_details(gaia_tabelle: str, source_id: int) -> dict:
    """ALLE Spalten eines einzelnen Sterns live aus dem Gaia-Archiv (inkl. Messfehler)."""
    abfrage = f"SELECT * FROM {gaia_tabelle} WHERE source_id = {int(source_id)}"
    try:
        tabelle = mit_sitzungs_erneuerung(lambda Gaia: Gaia.launch_job(abfrage).get_results())
    except Exception as fehler:
        raise RuntimeError(erklaere_archivfehler(fehler)) from fehler
    if len(tabelle) == 0:
        return {}
    zeile = tabelle.to_pandas().iloc[0]
    # In einfache Python-Werte umwandeln (für JSON); NaN -> None
    return {str(k).lower(): (None if pd.isna(v) else (v.item() if hasattr(v, "item") else v))
            for k, v in zeile.items()}


# Doppelstern-Bahnen (Gaia DR3 Non-Single Stars) – Spalten live geprüft am 03.12.2026
DOPPELSTERN_SPALTEN = ["o.nss_solution_type", "o.period", "o.period_error", "o.eccentricity", "o.eccentricity_error",
                       "o.inclination", "o.inclination_error", "o.mass_ratio", "o.semi_amplitude_primary",
                       "o.significance", "o.goodness_of_fit",
                       "m.m1", "m.m1_lower", "m.m1_upper", "m.m2", "m.m2_lower", "m.m2_upper", "m.fluxratio",
                       "m.combination_method"]


def baue_doppelstern_abfrage(dr3_id: int, konfig_abfrage: dict) -> str:
    """Bahnlösung(en) eines Sterns + (falls vorhanden) die daraus bestimmten Massen beider Sterne."""
    return (f"SELECT {', '.join(DOPPELSTERN_SPALTEN)}\nFROM {konfig_abfrage['nss_tabelle']} AS o\n"
            f"LEFT OUTER JOIN {konfig_abfrage['binaer_massen_tabelle']} AS m ON o.source_id = m.source_id\n"
            f"WHERE o.source_id = {int(dr3_id)}")


def lade_doppelstern_bahn(dr3_id: int, konfig_abfrage: dict) -> list[dict]:
    """Gaias eigene Doppelstern-Bahn(en) für einen Stern. Leere Liste = Gaia hat keine bestimmt."""
    adql = baue_doppelstern_abfrage(dr3_id, konfig_abfrage)
    try:
        tabelle = mit_sitzungs_erneuerung(lambda Gaia: Gaia.launch_job(adql).get_results())
    except Exception as fehler:
        raise RuntimeError(erklaere_archivfehler(fehler)) from fehler
    df = tabelle.to_pandas()
    df.columns = [str(c).lower() for c in df.columns]
    return [{k: _python_wert(v) for k, v in zeile.items()} for _, zeile in df.iterrows()]


ASTROMETRISCHE_BAHNTYPEN = ["Orbital", "OrbitalAlternative", "OrbitalAlternativeValidated",
                            "OrbitalTargetedSearch", "OrbitalTargetedSearchValidated", "AstroSpectroSB1"]


def baue_nss_bahnen_abfrage(konfig_abfrage: dict, min_parallaxe_mas: float) -> str:
    """Alle Sterne mit einer ASTROMETRISCHEN Gaia-Bahnlösung (Wackeln nachgewiesen) in der Sonnenumgebung –
    Gegenprobe für den RUWE-Detektor (validierung.py)."""
    typen = ", ".join(f"'{t}'" for t in ASTROMETRISCHE_BAHNTYPEN)
    return (f"SELECT source_id, nss_solution_type, period, parallax\nFROM {konfig_abfrage['nss_tabelle']}\n"
            f"WHERE nss_solution_type IN ({typen}) AND parallax > {float(min_parallaxe_mas):.4f}")


def lade_nss_bahnen(konfig_abfrage: dict, min_parallaxe_mas: float) -> pd.DataFrame:
    return lade_kachel(baue_nss_bahnen_abfrage(konfig_abfrage, min_parallaxe_mas), zeitlimit_s=1800)


# ---------------------------------------------------------------- 3D-Staubkarte (Edenhofer et al. 2024)
def _fits_bereich(url: str, von: int, bis: int, timeout_s: float = 120) -> bytes:
    """Nur einen Teil einer großen Datei laden (HTTP-Range) – die Karte hat 3,3 GB, wir brauchen ~750 MB davon."""
    import requests
    antwort = requests.get(url, headers={"Range": f"bytes={von}-{bis}"}, timeout=(30, timeout_s))
    antwort.raise_for_status()
    return antwort.content


def _fits_wert(kopf: bytes, schluessel: str) -> str:
    """Wert einer FITS-Kopfzeile (80 Zeichen je Zeile: Schlüssel in 1–8, '= ' in 9–10, Wert bis zum Kommentar '/')."""
    for i in range(0, len(kopf), 80):
        zeile = kopf[i:i + 80].decode("ascii", "replace")
        if zeile[:8].strip() == schluessel and zeile[8:10] == "= ":
            return zeile[10:].split("/")[0].strip().strip("'").strip()
    raise KeyError(schluessel)


def _fits_kopf_ende(daten: bytes, start: int) -> int:
    """Position, an der die Daten nach einem FITS-Kopf (ab 'start') beginnen (Blöcke zu 2880 Byte)."""
    j = start
    while daten[j:j + 80].strip() != b"END":
        j += 80
        if j >= len(daten):
            raise ValueError("FITS-Kopf ohne END")
    return start + ((j - start) // 2880 + 1) * 2880


def _fits_teile(url: str) -> dict[str, dict]:
    """Inhaltsverzeichnis einer FITS-Datei über HTTP-Range: je Teil (EXTNAME) Beginn der Daten und Achsenlängen.
    Gelesen werden nur die Köpfe (je ein paar KB), nicht die Daten."""
    import numpy as np
    import requests
    groesse = int(requests.head(url, allow_redirects=True, timeout=60).headers["Content-Length"])
    teile, pos = {}, 0
    while pos < groesse:
        kopf = _fits_bereich(url, pos, min(pos + 28799, groesse - 1))
        ende = _fits_kopf_ende(kopf, 0)
        k = kopf[:ende]
        try:
            name = _fits_wert(k, "EXTNAME")
        except KeyError:
            name = ""
        naxis = int(_fits_wert(k, "NAXIS"))
        achsen = [int(_fits_wert(k, f"NAXIS{i}")) for i in range(1, naxis + 1)]
        bytes_daten = abs(int(_fits_wert(k, "BITPIX"))) // 8 * int(np.prod(achsen)) if naxis else 0
        teile[name] = {"daten": pos + ende, "achsen": achsen, "kopf": k}
        pos += ende + (bytes_daten + 2879) // 2880 * 2880
    return teile


def _fits_vektor(url: str, teil: dict, anzahl: int):
    import numpy as np
    return np.frombuffer(_fits_bereich(url, teil["daten"], teil["daten"] + anzahl * 4 - 1), ">f4").astype(np.float32)


def anzahl_staubschichten(radien, max_pc: float) -> int:
    """Wie viele Entfernungsschichten bis max_pc gebraucht werden: eine über max_pc hinaus (zum Interpolieren),
    aber nie mehr, als die Karte hat – sonst scheitert das Lesen, wenn max_pc schon der Kartenrand ist."""
    import numpy as np
    return min(int(np.sum(np.asarray(radien) <= max_pc)) + 1, len(radien))


def lade_staubkarte_teile(url: str, max_pc: float, teil: str = "MEAN"):
    """Edenhofer et al. (2024): Staubdichte je HEALPix-Pixel (nside 256, NEST) und Entfernungsschicht.

    teil: "MEAN" (Mittelwert) oder "STD." (Unsicherheit je Zelle). Liefert zuerst ein Wörterbuch (radien, grenzen,
    innen = über die innersten 68,8 pc aufsummiert bzw. dessen Unsicherheit, nside, anzahl_schichten), danach je
    Schicht bis max_pc ein Array (E pro pc). Gelesen wird nur, was gebraucht wird (HTTP-Range)."""
    import numpy as np
    teile = _fits_teile(url)
    dichte = teile[teil]
    pixel = dichte["achsen"][0]
    nside = int(_fits_wert(dichte["kopf"], "NSIDE"))
    radien = _fits_vektor(url, teile["RADIAL PIXEL CENTERS"], teile["RADIAL PIXEL CENTERS"]["achsen"][-1])
    grenzen = _fits_vektor(url, teile["RADIAL PIXEL BOUNDARIES"], teile["RADIAL PIXEL BOUNDARIES"]["achsen"][-1])
    innen_name = next(n for n in teile if n.startswith("MEAN OF INTEGRATED" if teil == "MEAN" else "STD. OF INTEGRATED"))
    innen = _fits_vektor(url, teile[innen_name], pixel)
    n = anzahl_staubschichten(radien, max_pc)
    yield {"radien": radien[:n], "grenzen": grenzen[:n + 1], "innen": innen, "nside": nside, "anzahl_schichten": n}
    schicht = pixel * 4
    for k in range(n):
        roh = _fits_bereich(url, dichte["daten"] + k * schicht, dichte["daten"] + (k + 1) * schicht - 1, timeout_s=600)
        yield np.frombuffer(roh, ">f4").astype(np.float32)


def frage_sesame(name: str, konfig_simbad: dict) -> dict | None:
    """Fragt SIMBAD (über den CDS-Dienst Sesame) nach einem Objekt.

    'name' kann ein Name ("Proxima Centauri") oder eine Kennung ("Gaia DR3 …") sein.
    Rückgabe: Hauptname, Objekttyp, Spektraltyp, Gaia-DR3-Nummer, alle Namen –
    oder None, wenn SIMBAD das Objekt nicht kennt.
    """
    import requests
    from urllib.parse import quote

    antwort = requests.get(f"{konfig_simbad['sesame_url']}?{quote(name)}",
                           timeout=float(konfig_simbad["timeout_s"]))
    antwort.raise_for_status()
    return parse_sesame(antwort.text)


def parse_sesame(text: str) -> dict | None:
    """Zerlegt die Textantwort von Sesame (eigene Funktion -> ohne Internet testbar)."""
    ergebnis: dict = {"namen": []}
    for zeile in text.splitlines():
        if zeile.startswith("#!"):            # "Nothing found"
            return None
        kennung, _, wert = zeile.partition(" ")
        wert = wert.strip()
        if kennung == "%I.0":
            ergebnis["hauptname"] = wert
        elif kennung == "%I":
            ergebnis["namen"].append(wert)
        elif kennung == "%C.0":
            ergebnis["objekttyp"] = wert
        elif kennung == "%S":
            ergebnis["spektraltyp"] = wert.split(" ")[0]
        elif kennung == "%J":
            teile = wert.split()
            ergebnis["ra"], ergebnis["dec"] = float(teile[0]), float(teile[1])
        elif kennung == "%X":                  # Parallaxe in mas (falls bekannt)
            try:
                ergebnis["parallaxe"] = float(wert.split()[0])
            except (ValueError, IndexError):
                pass
    if "hauptname" not in ergebnis and "objekttyp" not in ergebnis:
        return None
    for n in ergebnis["namen"]:
        if n.startswith("Gaia DR3 "):
            ergebnis["dr3_source_id"] = int(n.split()[-1])
    return ergebnis


# =====================================================================
#  Galaxis-Karte: Himmels-Kacheln und Objektkataloge
# =====================================================================
class ArchivUeberlastet(RuntimeError):
    """Das Archiv lehnt gerade ab (HTTP 429) -> Download pausieren, NICHT wiederholen."""


def baue_kachel_abfrage(schicht: dict, konfig_abfrage: dict, konfig_galaxis: dict,
                        von_id: int, bis_id: int) -> str:
    """ADQL für EINE Kachel einer Schicht (Zahlenbereich der source_id, siehe kacheln.py)."""
    spalten = ["g.source_id", "g.ra", "g.dec", "g.l", "g.b", "g.parallax", "g.parallax_error",
               "g.parallax_over_error", "g.pmra", "g.pmdec", "g.radial_velocity",
               "g.phot_g_mean_mag", "g.bp_rp", "g.ruwe", *fehler_spalten(konfig_abfrage)]
    if konfig_abfrage.get("mit_staubwerten"):
        spalten += STAUB_SPALTEN
    verbindung = ""
    dr3_schluessel = "g.source_id"
    bruecke = str(konfig_abfrage.get("dr3_bruecke", "")).strip()
    if bruecke:
        # DR4: WISE-Zuordnung und Bailer-Jones-Entfernungen gibt es nur für DR3-Nummern
        # -> über die Brückentabelle zum gleichen Stern in DR3 (wie in der Kommandozeilen-Pipeline)
        spalten += ["n.dr3_source_id", "n.angular_distance AS dr3_abstand"]
        art = "JOIN" if schicht["entfernung"] == "bailer_jones" else "LEFT OUTER JOIN"
        verbindung += f"\n{art} {bruecke} AS n ON g.source_id = n.source_id AND n.probable_match = 'True'"
        dr3_schluessel = "n.dr3_source_id"
    if schicht.get("mit_wise"):
        spalten += ["w.w1mpro", "w.w2mpro", "w.w3mpro", "w.w4mpro", "w.ph_qual", "w.cc_flags", *WISE_FEHLER_SPALTEN]
        verbindung += _wise_verbindung(konfig_abfrage, dr3_schluessel)
        # 2MASS nur in den Schichten mit WISE (dort laufen die Detektoren und die Prüfung)
        tmass_spalten, tmass_join = tmass_verbindung(konfig_abfrage, dr3_schluessel)
        spalten += tmass_spalten + (TMASS_FEHLER_SPALTEN if tmass_spalten else [])
        verbindung += tmass_join
    if schicht["entfernung"] == "bailer_jones":
        # INNER JOIN: nur Sterne, für die es eine Entfernungsschätzung gibt
        spalten += ["d.r_med_geo", "d.r_lo_geo", "d.r_hi_geo"]
        verbindung += f"\nJOIN {konfig_galaxis['bailer_jones_tabelle']} AS d ON {dr3_schluessel} = d.source_id"
    q_spalten, q_join = fidelity_verbindung(konfig_abfrage, dr3_schluessel)
    spalten += q_spalten
    verbindung += q_join
    zusatz = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    return (f"SELECT {', '.join(spalten)}\nFROM {konfig_abfrage['gaia_tabelle']} AS g{verbindung}\n"
            f"WHERE g.source_id BETWEEN {int(von_id)} AND {int(bis_id)}\n  AND ({schicht['bedingung']})"
            + (f"\n  AND ({zusatz})" if zusatz else ""))


# Messfehler der Infrarot-Helligkeiten: Ohne sie zählt ein Stern an der Nachweisgrenze (Signal/Rauschen 3)
# genauso wie ein sauber gemessener – an echten Daten stieg die Trefferquote des Infrarot-Detektors darum
# mit schwächerem W3 von 0,8 % auf 3,9 % (siehe detektoren.finde_infrarot_ueberschuss).
WISE_FEHLER_SPALTEN = ["w.w1mpro_error", "w.w3mpro_error", "w.w4mpro_error",
                       # Verschmelzung im WISE-Bildpunkt (6–12″): weitere Gaia-Sterne an derselben WISE-Quelle,
                       # Abstand der Zuordnung, ausgedehnte Quelle (Galaxie)
                       "x.number_of_mates AS wise_mates", "x.angular_distance AS wise_abstand", "w.ext_flag"]
TMASS_FEHLER_SPALTEN = ["t.ks_msigcom"]


def _wise_verbindung(konfig_abfrage: dict, dr3_schluessel: str) -> str:
    return (f"\nLEFT OUTER JOIN {konfig_abfrage['wise_crossmatch']} AS x ON {dr3_schluessel} = x.source_id"
            f"\nLEFT OUTER JOIN {konfig_abfrage['wise_katalog']} AS w ON x.allwise_oid = w.allwise_oid")


def baue_ir_fehler_abfrage(schicht: dict, konfig_abfrage: dict, von_id: int, bis_id: int) -> str:
    """Nur die Infrarot-Messfehler (WISE, 2MASS) EINER schon geladenen Kachel (zum Nachtragen).
    Gleiche Zuordnung wie beim Laden – bei DR4 über die DR3-Brücke."""
    verbindung, dr3_schluessel = "", "g.source_id"
    bruecke = str(konfig_abfrage.get("dr3_bruecke", "")).strip()
    if bruecke:
        verbindung += f"\nLEFT OUTER JOIN {bruecke} AS n ON g.source_id = n.source_id AND n.probable_match = 'True'"
        dr3_schluessel = "n.dr3_source_id"
    verbindung += _wise_verbindung(konfig_abfrage, dr3_schluessel)
    tmass_spalten, tmass_join = tmass_verbindung(konfig_abfrage, dr3_schluessel)
    # Gaias eigene Fehler gleich mit: EINE Abfrage je Kachel statt zwei (das Nachtragen dauert ~6 min je Kachel)
    spalten = ["g.source_id", *WISE_FEHLER_SPALTEN] + (TMASS_FEHLER_SPALTEN if tmass_spalten else []) + fehler_spalten(konfig_abfrage)
    zusatz = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    return (f"SELECT {', '.join(spalten)}\nFROM {konfig_abfrage['gaia_tabelle']} AS g{verbindung}{tmass_join}\n"
            f"WHERE g.source_id BETWEEN {int(von_id)} AND {int(bis_id)}\n  AND ({schicht['bedingung']})"
            + (f"\n  AND ({zusatz})" if zusatz else ""))


def baue_tmass_abfrage(schicht: dict, konfig_abfrage: dict, von_id: int, bis_id: int) -> str:
    """Nur die 2MASS-Helligkeiten (J, H, Ks) und ihre Güte EINER schon geladenen Kachel (zum Nachtragen)."""
    verbindung, dr3_schluessel = "", "g.source_id"
    bruecke = str(konfig_abfrage.get("dr3_bruecke", "")).strip()
    if bruecke:
        verbindung += f"\nLEFT OUTER JOIN {bruecke} AS n ON g.source_id = n.source_id AND n.probable_match = 'True'"
        dr3_schluessel = "n.dr3_source_id"
    spalten, tmass_join = tmass_verbindung(konfig_abfrage, dr3_schluessel)
    zusatz = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    return (f"SELECT g.source_id, {', '.join(spalten)}\nFROM {konfig_abfrage['gaia_tabelle']} AS g{verbindung}{tmass_join}\n"
            f"WHERE g.source_id BETWEEN {int(von_id)} AND {int(bis_id)}\n  AND ({schicht['bedingung']})"
            + (f"\n  AND ({zusatz})" if zusatz else ""))


class DownloadAbgebrochen(RuntimeError):
    """Der Nutzer hat "Anhalten" geklickt; der laufende Archiv-Auftrag wurde abgebrochen."""


def _job_abbrechen(Gaia, job) -> None:
    """Bricht einen LAUFENDEN Auftrag im Archiv ab (TAP-Standard: PHASE=ABORT).

    Hinweis: astroquerys eigenes job.abort() wirkt nur, solange der Auftrag noch nicht
    gestartet ist (Phase PENDING) – unsere laufen aber sofort an. Darum direkt senden.
    """
    from urllib.parse import urlencode
    try:
        job.connHandler.execute_tappost(subcontext=f"async/{job.jobid}/phase",
                                        data=urlencode({"PHASE": "ABORT"}))
    except Exception as fehler:            # Abbrechen ist "bestmöglich" – nie selbst abstürzen
        log.debug("Abbruch von Auftrag %s nicht bestätigt: %s", getattr(job, "jobid", "?"), fehler)
    _job_aufraeumen(Gaia, job)


def lade_kachel(adql: str, abbrechen=None, pruef_intervall_s: float = 5.0,
                zeitlimit_s: float | None = None, hochladen: pd.DataFrame | None = None) -> pd.DataFrame:
    """Schickt eine Kachel-Abfrage ans Gaia-Archiv (asynchron, also ohne Zeilen-Limit).

    abbrechen: Funktion ohne Argumente; liefert sie True, wird der laufende Auftrag
    SOFORT abgebrochen. zeitlimit_s: nach so vielen Sekunden ohne Ergebnis wird aufgegeben.

    hochladen: kleine Tabelle, die in der Abfrage als tap_upload.nummern zur Verfügung steht (z. B. Sternnummern).

    Wichtig: Die Netzverbindungen von astroquery haben KEIN eigenes Zeitlimit. Antwortet das
    Archiv nicht mehr, wartet so ein Aufruf endlos. Darum läuft die Archiv-Arbeit in einem
    eigenen Hilfs-Thread, und dieser Wächter hier kann jederzeit aufgeben – egal, wo es hängt.
    """
    aufgeben = threading.Event()
    ablage: dict = {}

    def versuch(Gaia):
        zusatz: dict = {}
        if hochladen is not None:
            from astropy.table import Table
            zusatz = {"upload_resource": Table.from_pandas(hochladen), "upload_table_name": "nummern"}
        job = Gaia.launch_job_async(adql, background=True, **zusatz)
        ablage["auftrag"] = (Gaia, job)
        while True:
            if aufgeben.is_set():
                raise DownloadAbgebrochen("aufgegeben")
            phase = str(job.get_phase(update=True)).upper()
            if phase in ("COMPLETED", "ERROR", "ABORTED"):
                break
            aufgeben.wait(pruef_intervall_s)
        if phase != "COMPLETED":
            raise RuntimeError(f"Archiv-Auftrag endete mit Phase {phase}: {job.get_error() if hasattr(job, 'get_error') else ''}")
        ergebnis = job.get_results()
        _job_aufraeumen(Gaia, job)
        return ergebnis

    def arbeite():
        try:
            ablage["tabelle"] = mit_sitzungs_erneuerung(versuch)
        except BaseException as fehler:          # noqa: BLE001 – an den Wächter weiterreichen
            ablage["fehler"] = fehler

    arbeiter = threading.Thread(target=arbeite, name="archiv-kachel", daemon=True)
    start = time.monotonic()
    arbeiter.start()
    grund: Exception | None = None
    while arbeiter.is_alive():
        arbeiter.join(min(1.0, pruef_intervall_s))
        if not arbeiter.is_alive():
            break
        if abbrechen is not None and abbrechen():
            grund = DownloadAbgebrochen(sprache.text(_z("Vom Nutzer angehalten – laufender Archiv-Auftrag abgebrochen.",
                                                        "Stopped by the user – running archive job aborted.")))
        elif zeitlimit_s and time.monotonic() - start > zeitlimit_s:
            grund = RuntimeError(sprache.text(_z(f"Das Archiv antwortet nicht (nach {zeitlimit_s / 60:.0f} min aufgegeben).",
                                                 f"The archive is not responding (gave up after {zeitlimit_s / 60:.0f} min).")))
        else:
            continue
        aufgeben.set()
        if "auftrag" in ablage:                  # dem Archiv Bescheid geben – auch das darf nicht hängen
            melden = threading.Thread(target=_job_abbrechen, args=ablage["auftrag"], daemon=True)
            melden.start()
            melden.join(5.0)
        raise grund

    fehler = ablage.get("fehler")
    if isinstance(fehler, DownloadAbgebrochen):
        raise fehler
    if fehler is not None:
        text = erklaere_archivfehler(fehler)
        if ist_ueberlastet(str(fehler)):
            raise ArchivUeberlastet(text) from fehler
        raise RuntimeError(text) from fehler
    tabelle = ablage["tabelle"]
    df = tabelle.to_pandas()
    df.columns = [str(c).lower() for c in df.columns]
    for spalte in ("ph_qual", "cc_flags", "tmass_ph_qual", "astrometry_origin", "ap_origin", "nss_typ", "masse_methode"):
        if spalte in df.columns:
            df[spalte] = _bytes_zu_text(df[spalte])
    return df


def parse_vizier_tsv(text: str) -> pd.DataFrame:
    """Zerlegt die Tabellen-Antwort von VizieR (ASU-TSV-Format).

    Aufbau: Kommentarzeilen (#), dann Spaltennamen, Einheiten, eine Strichlinie,
    danach die Daten – alles mit Tabulatoren getrennt. Werte bleiben hier Text.
    """
    zeilen = [z for z in text.splitlines() if z.strip() and not z.startswith("#")]
    if len(zeilen) < 3:
        return pd.DataFrame()
    kopf = [k.strip() for k in zeilen[0].split("\t")]
    daten = [[w.strip() for w in z.split("\t")] for z in zeilen[3:]]
    daten = [d for d in daten if len(d) == len(kopf)]
    return pd.DataFrame(daten, columns=kopf)


def lade_vizier_spalten(quelle: str, spalten: list[str], spiegel: list[str], timeout_s: float = 900) -> pd.DataFrame:
    """Ganze VizieR-Tabelle, nur die genannten Spalten (Werte als Text). Für große Tabellen
    (APOGEE: ~730 000 Zeilen) – darum langes Zeitlimit und Download in Stücken."""
    import requests

    parameter = {"-source": quelle, "-out.max": "unlimited", "-out": ",".join(spalten), "-oc.form": "dec"}
    fehler_liste = []
    for url in spiegel:
        try:
            with requests.get(url, params=parameter, timeout=(30, timeout_s), stream=True) as antwort:
                antwort.raise_for_status()
                text = b"".join(antwort.iter_content(1 << 20)).decode("utf-8", errors="replace")
            df = parse_vizier_tsv(text)
            if not df.empty:
                return df
            fehler_liste.append(f"{url}: leere Antwort")
        except Exception as fehler:     # nächsten Spiegel probieren
            fehler_liste.append(f"{url}: {type(fehler).__name__}")
    raise RuntimeError(f"Katalog {quelle} nicht erreichbar: " + "; ".join(fehler_liste))


def lade_vizier_katalog(objekt: dict, spiegel: list[str], timeout_s: float = 120) -> pd.DataFrame:
    """Lädt einen VizieR-Katalog; probiert die Spiegelserver der Reihe nach."""
    import requests

    spalten = [objekt["name"], objekt["entfernung"], *objekt.get("extra", [])]
    parameter = {"-source": objekt["quelle"], "-out.max": "unlimited", "-out": ",".join(spalten),
                 "-out.add": "_Glon,_Glat", "-oc.form": "dec"}
    fehler_liste = []
    for url in spiegel:
        try:
            antwort = requests.get(url, params=parameter, timeout=timeout_s)
            antwort.raise_for_status()
            df = parse_vizier_tsv(antwort.text)
            if not df.empty:
                return df
            fehler_liste.append(f"{url}: leere Antwort")
        except Exception as fehler:     # nächsten Spiegel probieren
            fehler_liste.append(f"{url}: {type(fehler).__name__}")
    raise RuntimeError(f"Katalog {objekt['quelle']} nicht erreichbar: " + "; ".join(fehler_liste))


# =====================================================================
#  Kandidaten-Prüfung: Archivdaten für viele Kandidaten auf einmal
# =====================================================================
def baue_pruef_abfragen(dr3_ids: list[int], konfig_abfrage: dict, k: dict) -> tuple[str, str]:
    """Zwei ADQL-Abfragen für ALLE Kandidaten zusammen (schont das Archiv).

    1) Gaia-Klassifikation, Veränderlichkeit, WISE-Zuordnung und WISE-Qualität
    2) Helle Gaia-Nachbarn innerhalb der WISE-Auflösung (Positionssuche mit CONTAINS)
    Immer gegen DR3 (dafür gibt es die AllWISE-Zuordnung).
    """
    ids = ", ".join(str(int(i)) for i in dr3_ids)
    gaia = "gaiadr3.gaia_source"
    haupt = f"""SELECT g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.phot_variable_flag,
       g.classprob_dsc_combmod_galaxy, g.classprob_dsc_combmod_quasar, g.in_galaxy_candidates,
       x.angular_distance, x.number_of_neighbours, x.number_of_mates,
       w.ext_flag, w.var_flag, w.w3mpro_error, w.w4mpro_error
FROM {gaia} AS g
LEFT OUTER JOIN {konfig_abfrage['wise_crossmatch']} AS x ON g.source_id = x.source_id
LEFT OUTER JOIN {konfig_abfrage['wise_katalog']} AS w ON x.allwise_oid = w.allwise_oid
WHERE g.source_id IN ({ids})"""
    radius_grad = float(k["nachbar_radius_bogensek"]) / 3600.0
    nachbarn = f"""SELECT c.source_id AS ziel, n.source_id AS nachbar, n.phot_g_mean_mag AS g,
       DISTANCE(POINT(c.ra, c.dec), POINT(n.ra, n.dec)) * 3600.0 AS abstand
FROM {gaia} AS c
JOIN {gaia} AS n ON 1 = CONTAINS(POINT(n.ra, n.dec), CIRCLE(c.ra, c.dec, {radius_grad:.8f}))
WHERE c.source_id IN ({ids}) AND n.source_id <> c.source_id
  AND n.phot_g_mean_mag < c.phot_g_mean_mag + {float(k['nachbar_mag_differenz']):.2f}"""
    return haupt, nachbarn


def _python_wert(v):
    """numpy/astropy-Werte -> einfache Python-Werte (maskiert/NaN -> None, Bytes -> Text)."""
    if v is None or v is pd.NA:
        return None
    if isinstance(v, (bytes, bytearray)):
        return v.decode()
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float) and v != v:       # NaN
        return None
    return v


def fasse_pruef_infos(haupt: pd.DataFrame, nachbarn: pd.DataFrame) -> dict[int, dict]:
    """Ergebnisse der beiden Abfragen -> {dr3_source_id: {...}} (ohne Internet testbar)."""
    infos: dict[int, dict] = {}
    for _, zeile in haupt.iterrows():
        sid = int(zeile["source_id"])
        infos[sid] = {str(k).lower(): _python_wert(v) for k, v in zeile.items()}
        infos[sid]["helle_nachbarn"] = []
    for _, n in nachbarn.sort_values("abstand").iterrows():
        ziel = int(n["ziel"])
        if ziel in infos:
            infos[ziel]["helle_nachbarn"].append(
                {"g": float(n["g"]), "abstand": float(n["abstand"]), "source_id": str(int(n["nachbar"]))})
    return infos


def lade_pruef_infos(dr3_ids: list[int], konfig_abfrage: dict, k: dict) -> dict[int, dict]:
    """Holt die Prüfdaten für viele Kandidaten aus dem Gaia-Archiv (zwei Abfragen)."""
    if not dr3_ids:
        return {}
    haupt_adql, nachbar_adql = baue_pruef_abfragen(dr3_ids, konfig_abfrage, k)
    tabellen = []
    for adql in (haupt_adql, nachbar_adql):
        def versuch(Gaia, adql=adql):
            job = Gaia.launch_job_async(adql)
            df = job.get_results().to_pandas()
            _job_aufraeumen(Gaia, job)
            return df
        try:
            df = mit_sitzungs_erneuerung(versuch)
        except Exception as fehler:
            text = erklaere_archivfehler(fehler)
            raise (ArchivUeberlastet(text) if ist_ueberlastet(str(fehler)) else RuntimeError(text)) from fehler
        df.columns = [str(c).lower() for c in df.columns]
        tabellen.append(df)
    return fasse_pruef_infos(*tabellen)
