"""Andere Dienste: IRSA, NASA Exoplanet Archive, TESS, SIMBAD/Sesame, VizieR."""

from __future__ import annotations

import logging
import time
from io import StringIO
from pathlib import Path

import pandas as pd

from .fehler import erklaere_archivfehler
from .gaia_laden import cache_schluessel

log = logging.getLogger(__name__)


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
        except Exception as fehler:       # noqa: BLE001 – Dienst gestört: ältere Daten benutzen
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
        except Exception as fehler:     # noqa: BLE001 – nächsten Spiegel probieren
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
        except Exception as fehler:     # noqa: BLE001 – nächsten Spiegel probieren
            fehler_liste.append(f"{url}: {type(fehler).__name__}")
    raise RuntimeError(f"Katalog {objekt['quelle']} nicht erreichbar: " + "; ".join(fehler_liste))
