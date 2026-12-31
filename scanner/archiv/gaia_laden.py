"""Daten aus dem Gaia-Archiv holen (Aufträge, Kacheln, einzelne Sterne)."""

from __future__ import annotations

import hashlib
import json
import logging
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .. import sprache
from .abfragen import baue_adql_abfrage, baue_doppelstern_abfrage, baue_nss_bahnen_abfrage, baue_pruef_abfragen
from .anmeldung import _anmeldung, gaia, mit_sitzungs_erneuerung
from .fehler import _z, ArchivUeberlastet, DownloadAbgebrochen, erklaere_archivfehler, ist_ueberlastet
from .tabellen import bytes_zu_text, _python_wert, CSV_TEXTSPALTEN, normalisiere

log = logging.getLogger(__name__)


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
        except Exception as fehler:
            # Seit dem DR4-Start ist die Warteschlange für kurze Abfragen oft voll (503) – nach ein paar Sekunden ist Platz
            if versuch + 1 == versuche or not (re.search(r"(?<!\d)503(?!\d)", str(fehler)) or ist_ueberlastet(str(fehler))):
                raise
            time.sleep(pause_s)
    return None


def _job_aufraeumen(Gaia, job) -> None:
    """Angemeldet bleiben Aufträge im persönlichen Archiv-Speicher -> nach dem Abholen löschen."""
    if _anmeldung["angemeldet"]:
        try:
            Gaia.remove_jobs([job.jobid])
        except Exception:                 # noqa: BLE001 – Aufräumen darf nie einen Scan scheitern lassen
            log.debug("Auftrag %s konnte nicht gelöscht werden.", getattr(job, "jobid", "?"))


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
        except Exception as fehler:       # noqa: BLE001 – die nächste Tabelle trotzdem zeigen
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
    return hashlib.sha1(text.encode("utf-8"), usedforsecurity=False).hexdigest()[:16]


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


def lade_nss_bahnen(konfig_abfrage: dict, min_parallaxe_mas: float) -> pd.DataFrame:
    return lade_kachel(baue_nss_bahnen_abfrage(konfig_abfrage, min_parallaxe_mas), zeitlimit_s=1800)


def _job_abbrechen(Gaia, job) -> None:
    """Bricht einen LAUFENDEN Auftrag im Archiv ab (TAP-Standard: PHASE=ABORT).

    Hinweis: astroquerys eigenes job.abort() wirkt nur, solange der Auftrag noch nicht
    gestartet ist (Phase PENDING) – unsere laufen aber sofort an. Darum direkt senden.
    """
    from urllib.parse import urlencode
    try:
        job.connHandler.execute_tappost(subcontext=f"async/{job.jobid}/phase",
                                        data=urlencode({"PHASE": "ABORT"}))
    except Exception as fehler:            # noqa: BLE001 – Abbrechen ist "bestmöglich" – nie selbst abstürzen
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
            df[spalte] = bytes_zu_text(df[spalte])
    return df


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
