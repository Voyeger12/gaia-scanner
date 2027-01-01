"""Lokaler Sternkatalog für die Galaxis-Karte (Kachel-Cache + Filter-Abfragen).

Aufbau auf der Festplatte:
    daten/katalog/<schicht>/kachel_00042.parquet   eine Datei pro Himmelskachel
    daten/katalog/flags.parquet                   Ergebnisse der Detektoren
Parquet ist ein spaltenweises, komprimiertes Tabellenformat. DuckDB kann darin
Millionen Zeilen in Sekundenbruchteilen filtern – wie eine Datenbank, aber ohne Server.

Kein Netzwerk in diesem Modul: Heruntergeladen wird in archiv.py.
"""

from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path

import time

import numpy as np
import pandas as pd

from . import datenlage, esa_korrekturen, vertraege
from .dateien import geduldig, schreibe_tabelle, schreibe_text
from .physik import (absolute_helligkeit, entfernung_posterior, galaktisch_kartesisch, galaktozentrischer_radius, nullpunkt_je_stern,
                     raumgeschwindigkeit_galaktisch, tangentialgeschwindigkeit)

log = logging.getLogger(__name__)

# Spalten, die jede Kachel nach dem Aufbereiten hat (gleiche Reihenfolge, gleiche Typen)
KATALOG_SPALTEN = {
    "source_id": "int64", "schicht": "string", "ra": "float64", "dec": "float64",
    "l": "float64", "b": "float64", "parallax": "float64", "parallax_error": "float64",
    "parallax_over_error": "float64", "pmra": "float64", "pmdec": "float64",
    "radial_velocity": "float64", "phot_g_mean_mag": "float64", "bp_rp": "float64",
    "ruwe": "float64", "w1mpro": "float64", "w2mpro": "float64", "w3mpro": "float64",
    "w4mpro": "float64", "ph_qual": "string", "cc_flags": "string",
    "j_m": "float64", "h_m": "float64", "ks_m": "float64", "tmass_ph_qual": "string",   # 2MASS
    "fidelity": "float64",        # Vertrauen in die Messung (0..1); leer = noch nicht nachgetragen
    "a_g": "float64", "e_bp_rp": "float64",   # Staub: Abschwächung in G, Rötung in BP−RP (mag; GSP-Phot)
    "parallaxe_nullpunkt": "float64",         # abgezogener Parallaxen-Nullpunkt (mas); 0 = keine Korrektur
    # Messfehler und Korrelationen (für die Monte-Carlo-Rechnung, physik.ziehe_messwerte); Gaia-Archiv-Namen
    "pmra_error": "float64", "pmdec_error": "float64", "radial_velocity_error": "float64",
    "pmra_pmdec_corr": "float64", "parallax_pmra_corr": "float64", "parallax_pmdec_corr": "float64",
    # Messfehler der Infrarot-Helligkeiten (mag) – der Infrarot-Detektor wertet Überschüsse gegen sie
    "w1mpro_error": "float64", "w3mpro_error": "float64", "w4mpro_error": "float64", "ks_msigcom": "float64",
    "phot_bp_rp_excess_factor": "float64",    # Güte der BP/RP-Farbe (physik.farbguete_c_stern)
    # Parallaxen-Nullpunkt je Stern (Lindegren et al. 2021) und Bildanalyse-Werte (Doppelquellen)
    "astrometric_params_solved": "float64", "nu_eff_used_in_astrometry": "float64", "pseudocolour": "float64",
    "ecl_lat": "float64", "ipd_gof_harmonic_amplitude": "float64", "ipd_frac_multi_peak": "float64",
    "ipd_frac_odd_win": "float64",
    # Saubere HR-Stichprobe (Babusiaux et al. 2018): Signal/Rauschen der Helligkeiten, Sichtbarkeitsperioden
    "phot_g_mean_flux_over_error": "float64", "phot_bp_mean_flux_over_error": "float64",
    "phot_rp_mean_flux_over_error": "float64", "visibility_periods_used": "float64",
    # Verschmelzung im WISE-Bildpunkt
    "ir_nachbar_abstand": "float64",          # Abstand zur nächsten anderen 2MASS-Quelle (″; nur DR4)
    "wise_mates": "float64", "wise_abstand": "float64", "ext_flag": "float64",
    # Nur DR4: Gaias eigener Parallaxen-Nullpunkt je Stern, offiziell korrigierte Farbgüte C* und welches Modul die
    # Astrometrie lieferte (nss_… = Gaia hat selbst eine Doppelstern-Lösung bestimmt, dann ist RUWE leer)
    "tentative_parallax_bias": "float64", "farbguete_c_stern": "float64", "astrometry_origin": "string",
    # Nur DR4 (scanner/kachel_dr4.py): Sternwerte aus Gaias Spektren, Doppelstern-Lösung, Massen beider Sterne (Sonnenmassen)
    "teff": "float64", "logg": "float64", "mh": "float64", "ap_origin": "string",
    "nss_typ": "string", "nss_periode": "float64", "nss_exzentrizitaet": "float64", "nss_signifikanz": "float64",
    "nss_gof": "float64", "nss_beschleunigung": "float64",
    "nss_a0_mas": "float64",                  # Größe der Bahn des Lichtschwerpunkts (mas)
    "astrometric_excess_noise": "float64",    # gemessenes Wackeln je Einzelmessung (mas)
    "m1": "float64", "m1_lo": "float64", "m1_hi": "float64",
    "m2": "float64", "m2_lo": "float64", "m2_hi": "float64", "begleiter_licht": "float64", "masse_methode": "string",
    "distanz_pc": "float64", "distanz_lo": "float64", "distanz_hi": "float64",
    "distanz_quelle": "string", "x": "float32", "y": "float32", "z": "float32",
    "vx": "float32", "vy": "float32", "vz": "float32", "abs_g": "float32",
    "v_tan_kms": "float32", "r_gc_pc": "float32", "zufall": "float64",
    "dr3_source_id": "Int64",       # bei DR3 = source_id, bei DR4 der Partner aus der Brückentabelle
}

# pandas-Typ -> SQL-Typ (für leere Ergänzungsspalten alter Kacheln)
_SQL_TYP = {"int64": "BIGINT", "Int64": "BIGINT", "float64": "DOUBLE", "float32": "FLOAT", "string": "VARCHAR"}

# Diese Spalten dürfen in Filtern vorkommen (Schutz: nur bekannte Namen gelangen ins SQL)
FILTER_SPALTEN = {
    "distanz_pc": {"de": "Entfernung [pc]", "en": "Distance [pc]"},
    "r_gc_pc": {"de": "Abstand zum Zentrum [pc]", "en": "Distance from the centre [pc]"},
    "z": {"de": "Höhe über der Ebene [pc]", "en": "Height above the plane [pc]"},
    "phot_g_mean_mag": {"de": "Helligkeit G [mag]", "en": "Brightness G [mag]"},
    "abs_g": {"de": "Absolute Helligkeit M_G [mag]", "en": "Absolute magnitude M_G [mag]"},
    "bp_rp": {"de": "Farbe BP−RP [mag]", "en": "Colour BP−RP [mag]"},
    "v_tan_kms": {"de": "Quergeschwindigkeit [km/s]", "en": "Transverse velocity [km/s]"},
    "radial_velocity": {"de": "Radialgeschwindigkeit [km/s]", "en": "Radial velocity [km/s]"},
    "ruwe": {"de": "RUWE", "en": "RUWE"},
    "parallax_over_error": {"de": "Parallaxe S/N", "en": "Parallax S/N"},
    "fidelity": {"de": "Vertrauen in die Messung (0–1)", "en": "Measurement fidelity (0–1)"},
}

# Was an den Browser geht (Reihenfolge = Reihenfolge im Binärformat)
AUSGABE_SPALTEN = ["source_id", "x", "y", "z", "vx", "vy", "vz", "bp_rp", "abs_g",
                   "distanz_pc", "ruwe", "ir_farbe", "fidelity", "flags", "rv_bekannt"]


def werte_je_id(ids: pd.Series, zuordnung: dict[int, int]) -> np.ndarray:
    """Wert je Gaia-Nummer (0, wenn die Nummer nicht vorkommt) – rein mit 64-Bit-Ganzzahlen.

    Bewusst ohne pandas .map(): Ältere pandas-Versionen rechnen dabei intern über
    Kommazahlen, dann werden benachbarte 19-stellige Nummern verwechselt.
    """
    if not zuordnung or not len(ids):
        return np.zeros(len(ids), dtype=np.int64)
    gesucht = ids.astype("Int64").fillna(-1).to_numpy(dtype=np.int64)       # -1 = keine Nummer
    paare = sorted(zuordnung.items())
    schluessel = np.array([k for k, _ in paare], dtype=np.int64)
    werte = np.array([v for _, v in paare], dtype=np.int64)
    stelle = np.minimum(np.searchsorted(schluessel, gesucht), len(schluessel) - 1)
    return np.where(schluessel[stelle] == gesucht, werte[stelle], 0)


def zufallswert(source_ids) -> np.ndarray:
    """Fester 'Zufallswert' 0..1 pro Stern (aus der ID berechnet, immer gleich).

    Damit ist "die ersten N nach Zufallswert" eine gleichmäßige Stichprobe, die bei
    jeder Abfrage gleich ausfällt – und beim Hineinzoomen lassen sich genau die
    Sterne nachladen, die noch fehlen (Zufallswert größer als die Grenze).

    Verfahren: "SplitMix64" – mischt die Bits der ID gründlich durch. Komplett mit
    numpy (vektorisiert): ~100× schneller als eine Python-Schleife (wichtig für Stufe M).
    """
    x = np.asarray(source_ids, dtype=np.int64).astype(np.uint64)
    with np.errstate(over="ignore"):              # Überlauf ist hier gewollt (Rechnen modulo 2^64)
        x = x + np.uint64(0x9E3779B97F4A7C15)
        x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        x = x ^ (x >> np.uint64(31))
    return (x >> np.uint64(11)).astype(np.float64) / float(2 ** 53)


def jeder_stern_einmal(df: pd.DataFrame) -> pd.DataFrame:
    """Doppelte Sterne zusammenfassen. Werte, in denen sich die Zeilen widersprechen, sind danach leer statt geraten.

    Anlass: Passen zwei 2MASS-Quellen gleich gut zu einem Stern, liefert das DR3-Archiv ihn zweimal (5 Fälle in 192 Kacheln)."""
    doppelt = df["source_id"].duplicated(keep=False)
    if not doppelt.any():
        return df
    gruppen = df[doppelt].groupby("source_id")
    einzeln = df.drop_duplicates("source_id").copy()
    for spalte in df.columns.drop("source_id"):
        uneinig = gruppen[spalte].nunique(dropna=False)
        uneinig = uneinig.index[uneinig > 1]
        if len(uneinig):
            einzeln[spalte] = einzeln[spalte].mask(einzeln["source_id"].isin(uneinig))
    return einzeln


def bereite_kachel_auf(roh: pd.DataFrame, schicht: dict, r0_pc: float, nullpunkt_mas: float = 0.0,
                      je_stern: bool = False, fehler_faktor: float = 1.0) -> pd.DataFrame:
    """Rohdaten einer Archiv-Kachel -> einheitliche Katalog-Tabelle mit 3D-Größen.

    nullpunkt_mas: systematischer Fehler der Parallaxen (siehe config.toml), wird VOR der
    Entfernungsrechnung abgezogen. Die Spalte 'parallax' bleibt der Rohwert aus dem Archiv.
    je_stern: Nullpunkt je Stern nach Lindegren et al. (2021) statt pauschal (physik.nullpunkt_je_stern);
    der Pauschalwert gilt dann nur noch, wo die nötigen Gaia-Werte fehlen.
    fehler_faktor: um so viel größer als angegeben ist der Parallaxenfehler wirklich (config.toml parallaxe_fehler_faktor);
    die Spalte parallax_error bleibt der Wert aus dem Archiv.
    """
    df = roh.copy()
    df.columns = [str(c).lower() for c in df.columns]
    if "dr3_abstand" in df.columns:
        # DR4: ein Stern kann mehrere DR3-Partner haben -> den nächsten behalten
        df = df.sort_values("dr3_abstand", na_position="last", kind="stable").drop_duplicates("source_id")
    df = jeder_stern_einmal(df)
    if "dr3_source_id" in df.columns:
        from .archiv import als_ganzzahl
        df["dr3_source_id"] = als_ganzzahl(df["dr3_source_id"])
    else:
        df["dr3_source_id"] = df["source_id"].astype("Int64")   # DR3: die Nummer selbst
    for spalte in KATALOG_SPALTEN:
        if spalte not in df.columns:
            df[spalte] = np.nan
    df["schicht"] = schicht["name"]

    if schicht["entfernung"] == "parallaxe":
        # Nullpunkt je Stern (Lindegren 2021), wo die nötigen Werte da sind; sonst der Pauschalwert
        df["parallaxe_nullpunkt"] = (nullpunkt_je_stern(df["phot_g_mean_mag"], df["nu_eff_used_in_astrometry"],
                                                        df["pseudocolour"], df["ecl_lat"], df["astrometric_params_solved"],
                                                        float(nullpunkt_mas))
                                     if je_stern else float(nullpunkt_mas))
        # DR4 liefert den Nullpunkt je Stern gleich mit (Lindegren et al. 2026); laut Doku ebenfalls ABZUZIEHEN
        gaia_wert = pd.to_numeric(df["tentative_parallax_bias"], errors="coerce").astype(float)
        df["parallaxe_nullpunkt"] = gaia_wert.fillna(df["parallaxe_nullpunkt"])
        p = df["parallax"].astype(float) - df["parallaxe_nullpunkt"].astype(float)
        e = df["parallax_error"].astype(float) * float(fehler_faktor)
        # Median und 16-%/84-%-Grenze aus Parallaxe + Vorwissen (Bailer-Jones), nicht einfach 1000/Parallaxe
        df[["distanz_pc", "distanz_lo", "distanz_hi"]] = entfernung_posterior(p, e)
        df["distanz_quelle"] = "parallaxe"
    else:
        df["distanz_pc"] = df["r_med_geo"].astype(float)
        df["distanz_lo"] = df["r_lo_geo"].astype(float)
        df["distanz_hi"] = df["r_hi_geo"].astype(float)
        df["distanz_quelle"] = "bailer_jones"
        df["parallaxe_nullpunkt"] = 0.0          # Bailer-Jones haben den Nullpunkt schon berücksichtigt

    df = df[df["distanz_pc"].notna() & (df["distanz_pc"] > 0)].copy()
    d = df["distanz_pc"].to_numpy(float)
    parallaxe_aequivalent = 1000.0 / d          # passend zur gewählten Entfernung
    df["x"], df["y"], df["z"] = galaktisch_kartesisch(df["l"], df["b"], d)
    df["vx"], df["vy"], df["vz"] = raumgeschwindigkeit_galaktisch(
        df["ra"], df["dec"], df["pmra"], df["pmdec"], df["radial_velocity"], parallaxe_aequivalent)
    df["abs_g"] = absolute_helligkeit(df["phot_g_mean_mag"], parallaxe_aequivalent)
    df["v_tan_kms"] = tangentialgeschwindigkeit(df["pmra"], df["pmdec"], parallaxe_aequivalent)
    df["r_gc_pc"] = galaktozentrischer_radius(df["x"], df["y"], r0_pc)
    df["zufall"] = zufallswert(df["source_id"])
    df["source_id"] = df["source_id"].astype("int64")
    return df[list(KATALOG_SPALTEN)].astype(KATALOG_SPALTEN)


def sql_pfad(pfad) -> str:
    """Dateipfad als SQL-Text für DuckDB ('…'), mit verdoppeltem Hochkomma – ein Ordnername wie O'Brien
    würde die Abfrage sonst zerbrechen. Platzhalter (*) bleiben erhalten."""
    return "'" + Path(pfad).as_posix().replace("'", "''") + "'"


def release_ordner(grundname: str | Path, quelle: str = "dr4") -> Path:
    """Datenordner einer Quelle: daten/katalog -> daten/katalog_dr4 bzw. _demo; DR3-Kacheln liegen im Grundordner selbst."""
    g = Path(grundname)
    return g if quelle == "dr3" else g.with_name(f"{g.name}_{quelle}")


class Katalog:
    """Verwaltet die Kachel-Dateien und beantwortet Filter-Abfragen mit DuckDB."""

    def __init__(self, ordner: str | Path, schichten: list[dict], rv_fehlmessung_grenze: float = 0.5, r0_pc: float | None = None):
        """r0_pc: Abstand Sonne–Zentrum. Damit wird r_gc_pc bei jeder Abfrage gerechnet; ohne Angabe gilt der Wert aus der Kachel."""
        self.rv_fehlmessung_grenze = float(rv_fehlmessung_grenze)
        self.r0_pc = None if r0_pc is None else float(r0_pc)
        self._zustand: dict[Path, tuple[tuple[int, int], bool]] = {}      # Datei -> (Änderungszeit und Größe, lesbar?)
        self._summe: tuple[tuple[int, int], str] = ((0, 0), "")            # Prüfsumme von flags.parquet, einmal je Fassung
        self.ordner = Path(ordner)
        self.schichten = schichten
        # DR3-Kacheln und Demo: Fehlt die Spalte dr3_source_id, ist die eigene Nummer die DR3-Nummer. In DR4 gilt das NICHT:
        # Rund 5 % der Sterne haben keinen DR3-Partner, und ihre DR4-Nummer kann in DR3 ein anderer Stern sein.
        self.eigene_nummer_ist_dr3 = not self.ordner.name.endswith("_dr4")
        # Die Berichtigungen der ESA nennen DR4-Nummern; dieselbe Nummer kann in DR3 ein anderer Stern sein
        self.esa_berichtigt = self.ordner.name.endswith("_dr4")
        self.prioritaet = {s["name"]: i for i, s in enumerate(schichten)}  # vorne = genauer
        # Anteil je Schicht in der Übersicht (dichte Schichten sonst ein weißer Fleck)
        self.anteile = {s["name"]: float(s.get("anteil_uebersicht", 1.0)) for s in schichten}

    # ---------------------------------------------------------------- Dateien
    def kachel_datei(self, schicht: str, kachel: int) -> Path:
        return self.ordner / schicht / f"kachel_{kachel:05d}.parquet"

    def nutzbar(self, datei: Path, gruendlich: bool = False) -> bool:
        """Ist die Parquet-Datei da und lesbar? Geprüft wird einmal je Fassung (Änderungszeit und Größe): der Dateikopf, gründlich alle Werte.

        Anlass (31.12.2026): Eine einzige beschädigte Kachel (Absturz des Rechners, Plattenfehler) ließ jede Abfrage scheitern; Karte
        und Status blieben leer. Beschädigte Dateien werden ausgelassen, nie gelöscht. Eine Kachel gilt dann als fehlend und wird beim
        nächsten Laden ersetzt."""
        import pyarrow as pa
        import pyarrow.parquet as pq
        try:
            s = datei.stat()
        except OSError:
            self._zustand.pop(datei, None)
            return False
        fassung = (s.st_mtime_ns, s.st_size)
        bekannt = self._zustand.get(datei)
        if bekannt and bekannt[0] == fassung and not (gruendlich and bekannt[1]):
            return bekannt[1]
        try:
            geduldig(pq.read_table if gruendlich else pq.read_schema, datei)
            gut = True
        except (PermissionError, FileNotFoundError):         # gesperrt oder gerade verschwunden: sagt nichts über den Inhalt
            return True
        except (pa.ArrowException, OSError) as fehler:
            log.error("Datei beschädigt, wird ausgelassen: %s/%s (%s)", datei.parent.name, datei.name, str(fehler)[:150])
            gut = False
        self._zustand[datei] = (fassung, gut)
        return gut

    def _kacheln(self, schicht: str = "*") -> list[Path]:
        """Alle lesbaren Kachel-Dateien einer Schicht (oder aller)."""
        return [p for p in sorted(self.ordner.glob(f"{schicht}/kachel_*.parquet")) if self.nutzbar(p)]

    def beschaedigte_dateien(self) -> list[str]:
        return sorted(p.relative_to(self.ordner).as_posix() for p, (_, gut) in list(self._zustand.items()) if not gut and p.is_file() and not self.nutzbar(p))

    def _pruefe_alle_gruendlich(self) -> bool:
        """Nach einer gescheiterten Abfrage: jede Datei ganz lesen (Sekunden). True, wenn dabei eine neue beschädigte auffiel."""
        vorher = self.beschaedigte_dateien()
        for p in [*self.ordner.glob("*/kachel_*.parquet"), self.ordner / "flags.parquet", self.ordner / "rv_spektro.parquet"]:
            self.nutzbar(p, gruendlich=True)
        return self.beschaedigte_dateien() != vorher

    def vorhandene_kacheln(self, schicht: str) -> set[int]:
        return {int(p.stem.split("_")[1]) for p in self._kacheln(schicht)}

    def speichere_kachel(self, schicht: str, kachel: int, df: pd.DataFrame) -> None:
        """Wirft VertragsFehler, wenn die Tabelle keine gültige Kachel ist – dann bleibt die Datei, wie sie war."""
        vertraege.KACHEL.pruefe(df)
        schreibe_tabelle(df, self.kachel_datei(schicht, kachel))

    def kacheln_ohne_spalte(self, schicht: str, spalte: str) -> list[int]:
        """Kacheln aus einer älteren Version, denen eine Spalte ganz fehlt – größte zuerst
        (die übervollen Felder brauchen den Vertrauenswert am dringendsten)."""
        import pyarrow.parquet as pq
        fehlend = []
        for nr in self.vorhandene_kacheln(schicht):
            datei = self.kachel_datei(schicht, nr)
            if spalte not in geduldig(pq.read_schema, datei).names:
                fehlend.append((-datei.stat().st_size, nr))
        return [nr for _, nr in sorted(fehlend)]

    def kacheln_ohne_werte(self, schicht: str, spalte: str) -> list[int]:
        """Kacheln, in denen eine Spalte zwar da, aber bei JEDEM Stern leer ist (ein Ladeschritt war ausgefallen).
        Gelesen wird nur die Statistik im Dateikopf."""
        import pyarrow.parquet as pq
        leer = []
        for nr in sorted(self.vorhandene_kacheln(schicht)):
            kopf = geduldig(pq.ParquetFile, self.kachel_datei(schicht, nr))
            try:
                if spalte not in kopf.schema_arrow.names or not kopf.metadata.num_rows:
                    continue
                i = kopf.schema_arrow.names.index(spalte)
                werte = [kopf.metadata.row_group(g).column(i).statistics for g in range(kopf.metadata.num_row_groups)]
                if all(s is not None and s.null_count == kopf.metadata.row_group(g).num_rows for g, s in enumerate(werte)):
                    leer.append(nr)
            finally:
                kopf.close()
        return leer

    def trage_nach(self, schicht: str, kachel: int, werte: pd.DataFrame, spalten: str | list[str]) -> None:
        """Spalten in eine vorhandene Kachel ergänzen (Zuordnung über die exakte source_id)."""
        df = jeder_stern_einmal(geduldig(pd.read_parquet, self.kachel_datei(schicht, kachel)))
        ziel = pd.Index(df["source_id"].to_numpy(dtype=np.int64))
        for spalte in [spalten] if isinstance(spalten, str) else spalten:
            if KATALOG_SPALTEN.get(spalte) == "Int64":                       # 19-stellige Nummern: nie über Kommazahlen
                from .archiv import als_ganzzahl
                nummern = pd.Series(als_ganzzahl(werte[spalte]), index=pd.Index(werte["source_id"].to_numpy(dtype=np.int64)))
                df[spalte] = nummern[~nummern.index.duplicated()].reindex(ziel).array
                continue
            text = KATALOG_SPALTEN.get(spalte) == "string"                   # z. B. 2MASS-Güte "AAA"
            if text:
                from .archiv import bytes_zu_text
                inhalt = bytes_zu_text(werte[spalte]).to_numpy(dtype=object)
            else:
                inhalt = pd.to_numeric(werte[spalte], errors="coerce").to_numpy(dtype=float)
            neu = pd.Series(inhalt, index=pd.Index(werte["source_id"].to_numpy(dtype=np.int64)))
            neu = neu[~neu.index.duplicated()].reindex(ziel)
            df[spalte] = pd.array(neu.to_numpy(), dtype="string") if text else neu.to_numpy()
        self.speichere_kachel(schicht, kachel, df)

    def braucht_nullpunkt_je_stern(self, schicht: str, kachel: int) -> bool:
        """Hat die Kachel die Werte für den Nullpunkt je Stern, rechnet aber noch pauschal (ein Wert für alle)?"""
        import pyarrow.parquet as pq
        datei = self.kachel_datei(schicht, kachel)
        namen = geduldig(pq.read_schema, datei).names
        if "nu_eff_used_in_astrometry" not in namen or "parallaxe_nullpunkt" not in namen:
            return False            # ganz alte Kachel: wird ohnehin über die fehlende Nullpunkt-Spalte neu gerechnet
        werte = geduldig(pd.read_parquet, datei, columns=["parallaxe_nullpunkt", "nu_eff_used_in_astrometry"])
        return bool(werte["nu_eff_used_in_astrometry"].notna().any() and werte["parallaxe_nullpunkt"].nunique() <= 1)

    def braucht_entfernung_neu(self, schicht: str, kachel: int, fehler_faktor: float = 1.0) -> bool:
        """Stammen die Entfernungen der Kachel aus einer älteren Rechnung (1000/Parallaxe, anderer Fehler-Faktor)? Geprüft wird an den
        100 Sternen mit dem größten relativen Fehler, denn dort unterscheiden sich die Verfahren am deutlichsten."""
        import pyarrow.parquet as pq
        datei = self.kachel_datei(schicht, kachel)
        spalten = ["parallax", "parallax_error", "parallaxe_nullpunkt", "distanz_pc"]
        if not set(spalten) <= set(geduldig(pq.read_schema, datei).names):
            return False            # wird schon über die fehlende Nullpunkt-Spalte neu gerechnet
        w = geduldig(pd.read_parquet, datei, columns=spalten).astype(float).dropna()
        w = w[w["parallax_error"] > 0]
        w = w.loc[(w["parallax_error"] / w["parallax"].abs()).nlargest(100).index]
        soll = entfernung_posterior(w["parallax"] - w["parallaxe_nullpunkt"], w["parallax_error"] * fehler_faktor, (0.5,))[:, 0]
        return bool(len(w)) and not np.allclose(w["distanz_pc"], soll, rtol=1e-4)

    def korrigiere_nullpunkt(self, schicht: dict, kachel: int, r0_pc: float, nullpunkt_mas: float,
                             je_stern: bool = False, fehler_faktor: float = 1.0) -> None:
        """Ältere Kachel (ohne Nullpunkt-Korrektur oder mit alter Entfernungsrechnung) aus ihren gespeicherten Rohwerten neu berechnen.

        Kein Download nötig: Parallaxe, Position und Eigenbewegung stehen in der Kachel. Spalten,
        die die Kachel bisher nicht hatte, werden NICHT ergänzt (sonst sähe das Nachtragen von
        Staub- oder Qualitätswerten sie fälschlich als "schon vorhanden" an).
        """
        alt = geduldig(pd.read_parquet, self.kachel_datei(schicht["name"], kachel))
        neu = bereite_kachel_auf(alt, schicht, r0_pc, nullpunkt_mas, je_stern, fehler_faktor)
        behalten = [s for s in neu.columns if s in alt.columns or s == "parallaxe_nullpunkt"]
        self.speichere_kachel(schicht["name"], kachel, neu[behalten])

    def unzuverlaessige_ids(self, min_vertrauen: float) -> np.ndarray:
        """Nummern aller Sterne (alle Schichten) mit einem Vertrauenswert unter der Grenze."""
        if not self.hat_daten():
            return np.array([], dtype=np.int64)
        df = self._df("SELECT source_id FROM sterne WHERE fidelity < ?", [float(min_vertrauen)])
        return df["source_id"].to_numpy(dtype=np.int64)

    def umgebung(self, x: float, y: float, z: float, radius_pc: float, ohne_bits: int = 0) -> pd.DataFrame:
        """Alle Sterne im Umkreis (3D) eines Punktes. ohne_bits: Sterne mit diesen Flags weglassen."""
        r = float(radius_pc)
        return self._df("""
            SELECT source_id, x, y, z, vx, vy, vz, flags, ra, dec, pmra, pmdec, parallax, parallax_error,
                   abs_g, bp_rp, ks_m, tmass_ph_qual, m1, m2,
                   -- für die Monte-Carlo-Rechnung (physik.ziehe_messwerte)
                   parallaxe_nullpunkt, pmra_error, pmdec_error, pmra_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr,
                   radial_velocity, rv_fehler, distanz_pc, distanz_lo, distanz_hi, distanz_quelle,
                   (radial_velocity IS NOT NULL AND NOT isnan(radial_velocity)) AS rv_bekannt
            FROM sterne
            WHERE x BETWEEN ? AND ? AND y BETWEEN ? AND ? AND z BETWEEN ? AND ?
              AND (x - ?) * (x - ?) + (y - ?) * (y - ?) + (z - ?) * (z - ?) <= ?
              AND (flags & ?) = 0""",
                        [x - r, x + r, y - r, y + r, z - r, z + r, x, x, y, y, z, z, r * r, int(ohne_bits)])

    def hat_daten(self) -> bool:
        return any(self.nutzbar(p) for p in self.ordner.glob("*/kachel_*.parquet"))

    def stand(self) -> tuple:
        """Fingerabdruck aller Dateien, aus denen die Sterne der Karte entstehen. Gleich geblieben = Ergebnisse von vorhin gelten noch."""
        dateien = sorted([*self.ordner.glob("*/kachel_*.parquet"), *self.ordner.glob("*.parquet")])
        return tuple((str(p), p.stat().st_mtime_ns, p.stat().st_size) for p in dateien)

    def statistik(self) -> dict:
        schichten = {}
        for s in self.schichten:
            dateien = self._kacheln(s["name"])
            schichten[s["name"]] = {"kacheln": len(dateien),
                                    "bytes": int(sum(p.stat().st_size for p in dateien))}
        info = {"schichten": schichten, "sterne": 0, "auswertung": self.auswertung()}
        if self.hat_daten():
            # Das Zählen (mit Entfernen der Doppelten) ist bei vielen Sternen teuer und der
            # Status wird alle 2 s abgefragt -> nur neu zählen, wenn sich Dateien geändert haben.
            fingerabdruck = self.stand()
            if getattr(self, "_statistik_cache", (None,))[0] != fingerabdruck:
                gesamt = int(self._zeilen("SELECT count(*) FROM sterne")[0][0])
                pro = dict(self._zeilen("SELECT schicht, count(*) FROM sterne GROUP BY schicht"))
                self._statistik_cache = (fingerabdruck, gesamt, pro)
            _, info["sterne"], pro = self._statistik_cache
            for name, anzahl in pro.items():
                if name in schichten:
                    schichten[name]["sterne"] = int(anzahl)
        info["beschaedigt"] = self.beschaedigte_dateien()
        return info

    # ---------------------------------------------------------------- DuckDB
    def _df(self, abfrage: str, parameter: list | None = None) -> pd.DataFrame:
        """Abfrage -> Tabelle; die Verbindung wird danach sicher geschlossen."""
        return self._hole(abfrage, parameter, lambda con: con.df())

    def _zeilen(self, abfrage: str, parameter: list | None = None) -> list:
        return self._hole(abfrage, parameter, lambda con: con.fetchall())

    def _hole(self, abfrage: str, parameter: list | None, lesen):
        """Führt eine Abfrage aus; scheitert DuckDB, wird GENAU EINMAL neu versucht.

        Anlass: Direkt nach dem Start mit mehreren gleichzeitigen Anfragen kam einmal ein
        vorübergehender Fehler ("don't know what type"). Ein echter Fehler (falsche Abfrage)
        tritt beim zweiten Versuch wieder auf und wird dann gemeldet. Liegt es an einer
        beschädigten Datei, wird sie vorher gesucht und ausgelassen (siehe nutzbar).
        """
        import duckdb
        import pyarrow as pa
        for versuch in (1, 2):
            con = None
            try:
                con = self._sql(abfrage, parameter)
                return lesen(con)
            except (duckdb.Error, pa.ArrowException, OSError) as fehler:
                if versuch == 2:
                    raise
                log.warning("Katalog-Abfrage wird wiederholt: %s", str(fehler)[:200])
                if isinstance(fehler, (duckdb.BinderException, duckdb.ParserException, duckdb.CatalogException, duckdb.ConversionException)) \
                        or not self._pruefe_alle_gruendlich():
                    time.sleep(0.2)
            finally:
                if con is not None:
                    con.close()
        raise AssertionError("unerreichbar: Der zweite Versuch endet mit Ergebnis oder Fehler")

    def _sql(self, abfrage: str, parameter: list | None = None):
        """Neue DuckDB-Verbindung je Abfrage (sicher bei mehreren Threads) mit der
        Sicht 'sterne': alle Kacheln, doppelte Sterne nur einmal (genaueste Schicht).
        Aufrufer müssen die Verbindung schließen – darum _df/_zeilen benutzen."""
        import duckdb

        con = duckdb.connect()
        kacheln = self._kacheln()
        muster = sql_pfad(self.ordner / "*" / "kachel_*.parquet")
        if len(kacheln) < sum(1 for _ in self.ordner.glob("*/kachel_*.parquet")):      # beschädigte dabei: die guten einzeln nennen
            muster = f"[{', '.join(sql_pfad(p) for p in kacheln)}]"
        fall = " ".join(f"WHEN '{n}' THEN {p}" for n, p in self.prioritaet.items())
        flags = self.ordner / "flags.parquet"
        mit_flags = self.nutzbar(flags) and not self.auswertung_beschaedigt()
        flags_join = f"LEFT JOIN read_parquet({sql_pfad(flags)}) AS f USING (source_id)" if mit_flags else ""
        flags_spalte = "coalesce(f.flags, 0)" if mit_flags else "0"
        # Ältere Kacheln (vor DR4-Unterstützung) haben keine Spalte dr3_source_id.
        # Für sie gilt: DR3-Nummer = eigene Nummer. Darum hier ergänzen statt neu laden. DR4-Sterne ohne Partner bekommen 0
        # ("keine") statt NULL: Mit Lücken gäbe DuckDB die Spalte als Kommazahl aus und rundete 19-stellige Nummern.
        ersatz = "source_id" if self.eigene_nummer_ist_dr3 else "0"
        spalten = {z[0] for z in con.execute(
            f"DESCRIBE SELECT * FROM read_parquet({muster}, union_by_name = true)").fetchall()}
        quelle = (f"SELECT * REPLACE (coalesce(dr3_source_id, {ersatz})::BIGINT AS dr3_source_id) "
                  f"FROM read_parquet({muster}, union_by_name = true)"
                  if "dr3_source_id" in spalten else
                  f"SELECT *, {ersatz}::BIGINT AS dr3_source_id FROM read_parquet({muster}, union_by_name = true)")
        # Spalten, die es erst seit einer späteren Version gibt (z. B. 2MASS), fehlen in alten
        # Kacheln ganz. Als leere Werte (NULL) ergänzen -> jede Abfrage sieht dieselben Spalten.
        fehlend = [s for s in KATALOG_SPALTEN if s not in spalten and s != "dr3_source_id"]
        if fehlend:
            leer = ", ".join(f"NULL::{_SQL_TYP[KATALOG_SPALTEN[s]]} AS {s}" for s in fehlend)
            quelle = f"SELECT *, {leer} FROM ({quelle})"
        if self.esa_berichtigt:
            quelle = esa_korrekturen.sicht(quelle)
        rv_join, rv_spalten = self._rv_sicht()
        import pyarrow.parquet as pq
        fehlmessung = "f.rv_fehlmessung" if mit_flags and "rv_fehlmessung" in geduldig(pq.read_schema, flags).names else "NULL::DOUBLE"
        con.execute(f"""
            CREATE VIEW sterne_gemessen AS
            SELECT k.* {rv_spalten}, {flags_spalte}::INTEGER AS flags, {fehlmessung} AS rv_fehlmessung
            FROM (
              {quelle}
              QUALIFY row_number() OVER (PARTITION BY source_id ORDER BY CASE schicht {fall} ELSE 99 END) = 1
            ) AS k {flags_join} {rv_join}""")
        # Radialgeschwindigkeiten, die laut letzter Auswertung wahrscheinlich Fehlmessungen sind (rv_pruefung.py), gelten als unbekannt.
        # Ihr Anteil zeigt genau in Richtung des Sterns und lässt sich deshalb aus der Raumbewegung wieder abziehen (wie in _rv_sicht).
        falsch = f"(rv_quelle = 'gaia' AND rv_fehlmessung > {self.rv_fehlmessung_grenze:.6f})"
        ohne_rv = ", ".join(f"CASE WHEN {falsch} THEN v{a} - radial_velocity * {a} / distanz_pc ELSE v{a} END AS v{a}" for a in "xyz")
        # Abhängig vom Zentrumsabstand der Konfiguration: nicht aus der Kachel nehmen, sonst gälte nach einer Änderung der alte Wert weiter
        zentrum = f"sqrt((x - {self.r0_pc!r}) ** 2 + y ** 2)::FLOAT AS r_gc_pc, " if self.r0_pc is not None else ""
        con.execute(f"""
            CREATE VIEW sterne AS SELECT * REPLACE ({zentrum}{ohne_rv},
              CASE WHEN {falsch} THEN NULL ELSE radial_velocity END AS radial_velocity, CASE WHEN {falsch} THEN NULL ELSE rv_fehler END AS rv_fehler,
              CASE WHEN {falsch} THEN 'gaia_verworfen' ELSE rv_quelle END AS rv_quelle) FROM sterne_gemessen""")
        return con.execute(abfrage, parameter or [])

    def _rv_sicht(self) -> tuple[str, str]:
        """Beste Radialgeschwindigkeit je Stern: Gaia oder Spektroskopie (rv_spektro.parquet, siehe spektren.py).

        Spektroskopie gilt, wenn Gaia keinen Wert hat oder einen ungenaueren (nur wenn Gaias Fehler bekannt ist).
        Dann wird auch die gespeicherte 3D-Bewegung angepasst – ohne Neuberechnung der Kachel, denn der Anteil
        entlang der Sichtlinie zeigt genau in Richtung des Sterns:  v_neu = v_alt + (RV_neu − RV_alt) · (x, y, z) / d.
        Die Spalte radial_velocity ist in der Sicht darum der BESTE Wert; Gaias eigener Wert steht in rv_gaia,
        die Herkunft in rv_quelle ('gaia', 'apogee_dr17', …), der Fehler in rv_fehler.
        """
        gaia_ok = "(k.radial_velocity IS NOT NULL AND NOT isnan(k.radial_velocity))"
        datei = self.ordner / "rv_spektro.parquet"
        fe_h, vorhanden = "", self.nutzbar(datei)
        if vorhanden:                             # Dateien aus älteren Versionen haben noch keinen Metallgehalt
            import pyarrow.parquet as pq
            fe_h = ", r.fe_h AS fe_h_spektro" if "fe_h" in geduldig(pq.read_schema, datei).names else ""
        if not vorhanden:
            return "", (f", k.radial_velocity AS rv_gaia, CASE WHEN {gaia_ok} THEN 'gaia' END AS rv_quelle, "
                        f"k.radial_velocity_error AS rv_fehler")
        nimm = f"(r.rv IS NOT NULL AND (NOT {gaia_ok} OR r.rv_fehler < coalesce(k.radial_velocity_error, 0)))"
        plus = f"(r.rv - CASE WHEN {gaia_ok} THEN k.radial_velocity ELSE 0 END)"
        ersetze = ", ".join(f"CASE WHEN {nimm} THEN k.v{a} + {plus} * k.{a} / k.distanz_pc ELSE k.v{a} END AS v{a}"
                            for a in "xyz")
        spalten = (f" REPLACE (CASE WHEN {nimm} THEN r.rv ELSE k.radial_velocity END AS radial_velocity, {ersetze}), "
                   f"k.radial_velocity AS rv_gaia, "
                   f"CASE WHEN {nimm} THEN r.quelle WHEN {gaia_ok} THEN 'gaia' END AS rv_quelle, "
                   f"CASE WHEN {nimm} THEN r.rv_fehler ELSE k.radial_velocity_error END AS rv_fehler{fe_h}")
        return f"LEFT JOIN read_parquet({sql_pfad(datei)}) AS r ON r.source_id = k.dr3_source_id", spalten

    def speichere_rv_spektro(self, df: pd.DataFrame, meta: dict) -> None:
        """Ergebnis von spektren.kombiniere (+ Beschreibung) im Katalogordner ablegen."""
        self.ordner.mkdir(parents=True, exist_ok=True)
        schreibe_tabelle(df, self.ordner / "rv_spektro.parquet")
        schreibe_text(json.dumps(meta, indent=2, ensure_ascii=False), self.ordner / "rv_spektro.json")

    def rv_spektro_info(self) -> dict | None:
        datei = self.ordner / "rv_spektro.json"
        if not (datei.is_file() and self.nutzbar(self.ordner / "rv_spektro.parquet")):
            return None
        try:
            return json.loads(geduldig(datei.read_text, encoding="utf-8"))
        except (OSError, ValueError):
            return None

    @staticmethod
    def baue_bedingung(filter_: dict) -> tuple[str, list]:
        """Filter (aus der Oberfläche) -> SQL-WHERE-Teil + Parameterliste.

        Zahlen gehen IMMER als Parameter (?) ins SQL, Spaltennamen nur aus der
        Positivliste FILTER_SPALTEN. So kann keine Eingabe das SQL verändern.
        """
        teile, werte = ["TRUE"], []
        schichten = filter_.get("schichten")
        if schichten:
            teile.append(f"schicht IN ({', '.join('?' for _ in schichten)})")
            werte += list(schichten)
        for spalte, (unten, oben) in (filter_.get("bereiche") or {}).items():
            if spalte not in FILTER_SPALTEN:
                raise ValueError(f"Nach '{spalte}' kann nicht gefiltert werden.")
            if unten is not None:
                teile.append(f"{spalte} >= ?"); werte.append(float(unten))
            if oben is not None:
                teile.append(f"{spalte} <= ?"); werte.append(float(oben))
        maske = int(filter_.get("flags_maske") or 0)
        if maske:
            teile.append("(flags & ?) <> 0"); werte.append(maske)
        quelle = filter_.get("entfernung_quelle", "alle")
        if quelle in ("parallaxe", "bailer_jones"):
            teile.append("distanz_quelle = ?"); werte.append(quelle)
        if filter_.get("nur_mit_rv"):
            teile.append("radial_velocity IS NOT NULL AND NOT isnan(radial_velocity)")
        box = filter_.get("box")
        if box:
            for achse in ("x", "y", "z"):
                teile.append(f"{achse} BETWEEN ? AND ?")
                werte += [float(box[achse]) - float(box["halb"]), float(box[achse]) + float(box["halb"])]
        return " AND ".join(teile), werte

    def _uebersicht_bedingung(self) -> tuple[str, list]:
        """Welche Sterne kommen überhaupt für die Übersicht in Frage?
        Pro Schicht nur der Anteil 'anteil_uebersicht' (über den festen Zufallswert)."""
        teile, werte = [], []
        for name, anteil in self.anteile.items():
            teile.append("(schicht = ? AND zufall < ?)"); werte += [name, anteil]
        return "(" + " OR ".join(teile) + ")", werte

    def abfrage(self, filter_: dict, limit: int, uebersicht: bool = False) -> tuple[pd.DataFrame, int, float | None]:
        """Gefilterte Sterne. Rückgabe: (Sterne, Anzahl insgesamt, Zufallsgrenze).

        limit <= 0: kein Limit, ALLE Treffer.

        uebersicht=True: nur der Übersichts-Anteil jeder Schicht, sortiert nach Zufallswert.
        Die Zufallsgrenze ist der größte Zufallswert der gelieferten Sterne (None = alle
        Übersichts-Sterne geliefert). Beim Nachladen (Filter 'ab_zufall' = diese Grenze)
        werden genau die Sterne ausgeschlossen, die schon in der Übersicht sind.
        """
        if not self.hat_daten():
            return pd.DataFrame(columns=AUSGABE_SPALTEN), 0, None
        bedingung, werte = self.baue_bedingung(filter_)
        gesamt = int(self._zeilen(f"SELECT count(*) FROM sterne WHERE {bedingung}", werte)[0][0])
        ueb, ueb_werte = self._uebersicht_bedingung()
        # Passen ohnehin alle Treffer in die Übersicht (z. B. bei engen Filtern),
        # werden sie vollständig geliefert – der Anteil gilt nur bei zu vielen Sternen.
        if limit <= 0:
            limit = gesamt                       # kein Limit
        if uebersicht and gesamt <= limit:
            uebersicht = False
        if uebersicht:
            bedingung, werte = f"{bedingung} AND {ueb}", werte + ueb_werte
        elif filter_.get("ab_zufall") is not None:
            # Nachladen: alles außer dem, was die Übersicht schon geliefert hat
            bedingung = f"{bedingung} AND NOT ({ueb} AND zufall <= ?)"
            werte = werte + ueb_werte + [float(filter_["ab_zufall"])]
        df = self._df(f"""
            SELECT source_id, dr3_source_id, x, y, z, vx, vy, vz, bp_rp, abs_g, distanz_pc, ruwe, flags,
                   (w1mpro - w3mpro) AS ir_farbe, fidelity,
                   (radial_velocity IS NOT NULL AND NOT isnan(radial_velocity))::INTEGER AS rv_bekannt,
                   zufall
            FROM sterne WHERE {bedingung} ORDER BY zufall LIMIT ?""", werte + [int(limit)])
        grenze = float(df["zufall"].max()) if len(df) == limit < gesamt else None   # None = alles geliefert
        return df.drop(columns="zufall"), gesamt, grenze

    def stern(self, source_id: int) -> dict | None:
        if not self.hat_daten():
            return None
        df = self._df("SELECT * FROM sterne WHERE source_id = ?", [int(source_id)])
        if df.empty:
            return None
        werte = df.iloc[0].to_dict()
        werte["dr3_source_id"] = int(werte["dr3_source_id"]) or None         # 0 = kein DR3-Partner
        return werte

    def zuordnung_dr3(self, dr3_ids: list[int], spalte: str = "dr3_source_id") -> dict[int, int]:
        """DR3-Nummern -> source_id im Katalog (bei DR3 gleich, bei DR4 über die Brücke)."""
        if not dr3_ids or not self.hat_daten():
            return {}
        if spalte not in ("dr3_source_id", "source_id"):
            raise ValueError(spalte)

        def suche(con) -> list:
            con.execute("CREATE TEMP TABLE gesucht AS SELECT unnest(?::BIGINT[]) AS id", [list(dr3_ids)])
            return con.execute(f"SELECT s.{spalte}, s.source_id FROM sterne s JOIN gesucht g ON s.{spalte} = g.id WHERE g.id <> 0").fetchall()
        return {int(a): int(b) for a, b in self._hole("SELECT 1", None, suche)}

    def anzahl(self, filter_: dict) -> int:
        """Wie viele Sterne passen zum Filter?"""
        if not self.hat_daten():
            return 0
        bedingung, werte = self.baue_bedingung(filter_)
        return int(self._zeilen(f"SELECT count(*) FROM sterne WHERE {bedingung}", werte)[0][0])

    def export_csv(self, filter_: dict, limit: int) -> str:
        if not self.hat_daten():                 # leerer Katalog: nur die Kopfzeile (statt Fehler)
            return ",".join(KATALOG_SPALTEN) + "\n"
        bedingung, werte = self.baue_bedingung(filter_)
        df = self._df(f"SELECT * EXCLUDE (zufall) FROM sterne WHERE {bedingung} ORDER BY distanz_pc LIMIT ?",
                      werte + [int(limit)])
        df["dr3_source_id"] = df["dr3_source_id"].astype("Int64").replace(0, pd.NA)      # kein DR3-Partner -> leer
        return df.to_csv(index=False)

    # ---------------------------------------------------------------- Detektoren
    def daten_fuer_detektoren(self) -> pd.DataFrame:
        """Sterne aus Schichten mit WISE-Daten (nur dort sind die Detektoren sinnvoll)."""
        namen = [s["name"] for s in self.schichten if s.get("mit_wise")]
        if not namen or not self.hat_daten():
            return pd.DataFrame()
        platz = ", ".join("?" for _ in namen)
        return self._df(f"SELECT * EXCLUDE (flags, rv_fehlmessung) FROM sterne_gemessen WHERE schicht IN ({platz})", namen)

    def auswertung(self) -> dict | None:
        """Wann und mit welchem Ergebnis die Detektoren zuletzt liefen (None = noch nie)."""
        datei = self.ordner / "flags.json"
        if not (datei.is_file() and self.nutzbar(self.ordner / "flags.parquet")):
            return None
        try:
            meta = json.loads(geduldig(datei.read_text, encoding="utf-8"))
        except (OSError, ValueError):
            return None
        # Tabelle und Beschreibung sind zwei Dateien: Brach das Schreiben dazwischen ab, gehören sie nicht zusammen
        return meta if meta.get("flags_sha256") in (None, self._flags_summe()) else None

    def _flags_summe(self) -> str:
        datei = self.ordner / "flags.parquet"
        s = datei.stat()
        if self._summe[0] != (s.st_mtime_ns, s.st_size):
            self._summe = ((s.st_mtime_ns, s.st_size), hashlib.sha256(geduldig(datei.read_bytes)).hexdigest())
        return self._summe[1]

    def auswertung_beschaedigt(self) -> bool:
        """Es gab eine Auswertung, aber sie ist nicht mehr benutzbar (im Gegensatz zu: noch nie ausgewertet)."""
        return self.auswertung() is None and any((self.ordner / n).is_file() for n in ("flags.parquet", "flags.json"))

    def spektroskopie_beschaedigt(self) -> bool:
        datei = self.ordner / "rv_spektro.parquet"
        return datei.is_file() and not self.nutzbar(datei)

    # ---------------------------------------------------------------- Datenlage (scanner/datenlage.py)
    def _kacheln_im_gebiet(self, stufe: int, mitte, radius_pc: float) -> set[int] | None:
        """Himmelskacheln, in die eine Kugel hineinreicht (mit Rand, eher eine zu viel). None = alle: Die Sonne liegt in der Kugel."""
        from astropy import units as u
        from astropy_healpix import HEALPix

        from .physik.grundlagen import ICRS_ZU_GALAKTISCH
        m = np.asarray(mitte, float)
        d = float(np.linalg.norm(m))
        if d <= radius_pc:
            return None
        x, y, z = ICRS_ZU_GALAKTISCH.T @ (m / d)
        treffer = HEALPix(nside=2 ** stufe, order="nested").cone_search_lonlat(np.arctan2(y, x) * u.rad, np.arcsin(np.clip(z, -1, 1)) * u.rad, np.arcsin(radius_pc / d) * u.rad)
        return {int(i) for i in np.atleast_1d(treffer)}

    def datenlage(self, stufe: int | None = None, gebiet: tuple | None = None, bewertung_noetig: bool = False) -> dict:
        """Worauf beruht ein Ergebnis aus diesem Katalog? stufe: HEALPix-Stufe der Kacheln (None = Demo: Kacheln ohne festen Ort).
        gebiet: (Mitte in Kartenkoordinaten, Radius in pc), None = ganzer Katalog. bewertung_noetig: Ohne Auswertung (Radialgeschwindigkeiten
        geprüft, unzuverlässige Sterne markiert) ist das Ergebnis nicht belastbar.
        Schichten, von denen noch keine Kachel geladen ist, sind eine Wahl des Benutzers und zählen nicht als fehlend."""
        from .kacheln import anzahl_kacheln
        g: list[dict] = []
        dateien = {s["name"]: {int(p.stem.split("_")[1]) for p in self.ordner.glob(f"{s['name']}/kachel_*.parquet")} for s in self.schichten}
        if not self.hat_daten():
            return datenlage.feststellen([datenlage.grund("keine_sterne", "Es sind keine lesbaren Sterndaten vorhanden.", "There are no readable star data.",
                                                          {"de": "Es gibt nichts auszuwerten.", "en": "There is nothing to evaluate."}, wesentlich=True)])
        im_gebiet = self._kacheln_im_gebiet(stufe, *gebiet) if gebiet and stufe is not None else None
        wo = ({"de": " im Suchgebiet", "en": " in the search area"} if gebiet and stufe is not None else {"de": "", "en": ""})
        for s in self.schichten:
            name = s["name"]
            if not dateien[name]:
                continue
            da = self.vorhandene_kacheln(name)
            kaputt = dateien[name] - da
            fehlt = set(range(anzahl_kacheln(stufe))) - dateien[name] if stufe is not None else set()
            if im_gebiet is not None:
                kaputt, fehlt = kaputt & im_gebiet, fehlt & im_gebiet
            folge = {"de": "Sterne aus diesen Himmelsgegenden fehlen: Anzahlen sind zu klein, Gruppen und Nachbarn dort können unentdeckt bleiben.",
                     "en": "Stars from these parts of the sky are missing: counts are too low, groups and neighbours there may go unnoticed."}
            titel = {"de": s.get("titel", name), "en": s.get("titel_en", s.get("titel", name))}
            if kaputt:
                g.append(datenlage.grund("kachel_beschaedigt", f"{len(kaputt)} beschädigte Kachel(n){wo['de']} ({titel['de']}).",
                                         f"{len(kaputt)} damaged tile(s){wo['en']} ({titel['en']}).", folge, schicht=name, kacheln=sorted(kaputt)))
            if fehlt:
                g.append(datenlage.grund("kachel_fehlt", f"{len(fehlt)} Kachel(n){wo['de']} noch nicht geladen ({titel['de']}).",
                                         f"{len(fehlt)} tile(s){wo['en']} not loaded yet ({titel['en']}).", folge, schicht=name, kacheln=sorted(fehlt)))
        weit = [float(s["reichweite_pc"]) for s in self.schichten if s.get("reichweite_pc")]
        if gebiet and weit and float(np.linalg.norm(gebiet[0])) + float(gebiet[1]) > max(weit):
            g.append(datenlage.grund("nur_stichprobe", f"Das Suchgebiet reicht über {max(weit):g} pc hinaus; dort enthält der Katalog nur eine Stichprobe.",
                                     f"The search area extends beyond {max(weit):g} pc, where the catalogue only holds a sample.",
                                     {"de": "Jenseits dieser Entfernung fehlen die meisten Sterne; Gruppen werden dort kaum gefunden.",
                                      "en": "Beyond this distance most stars are missing; groups are hardly found there."}))
        meta = self.auswertung()
        ungeprueft = {"de": "Falsche Radialgeschwindigkeiten und unzuverlässige Messungen sind nicht aussortiert.",
                      "en": "Wrong radial velocities and unreliable measurements are not filtered out."}
        if meta is None:
            kaputt_ = self.auswertung_beschaedigt()
            g.append(datenlage.grund("bewertung_beschaedigt" if kaputt_ else "bewertung_fehlt",
                                     "Die Auswertung der Sterne ist beschädigt." if kaputt_ else "Die Sterne sind noch nicht ausgewertet.",
                                     "The evaluation of the stars is damaged." if kaputt_ else "The stars have not been evaluated yet.", ungeprueft, wesentlich=bewertung_noetig))
        else:
            damals = ((meta.get("herkunft") or {}).get("daten") or {}).get("kacheln") or {}
            neu = sum(max(0, len(self.vorhandene_kacheln(n)) - int(v)) for n, v in damals.items() if n in dateien)
            if neu:
                g.append(datenlage.grund("bewertung_veraltet", f"{neu} Kachel(n) kamen nach der letzten Auswertung dazu.", f"{neu} tile(s) were added after the last evaluation.",
                                         {"de": "Bei ihren Sternen fehlen Markierungen und die Prüfung der Radialgeschwindigkeiten.",
                                          "en": "Their stars lack markers and the check of radial velocities."}))
            g += datenlage.aus_detektoren(meta.get("fehlgeschlagen") or {})
        if self.spektroskopie_beschaedigt():
            g.append(datenlage.grund("spektroskopie_beschaedigt", "Die Radialgeschwindigkeiten aus der Spektroskopie sind beschädigt.", "The spectroscopic radial velocities are damaged.",
                                     {"de": "Es gelten Gaias eigene Werte; manchen Sternen fehlt die Radialgeschwindigkeit ganz.",
                                      "en": "Gaia's own values are used; some stars have no radial velocity at all."}))
        return datenlage.feststellen(g)

    def speichere_flags(self, flags: pd.DataFrame, meta: dict) -> None:
        vertraege.FLAGS.pruefe(flags)
        self.ordner.mkdir(parents=True, exist_ok=True)
        schreibe_tabelle(flags, self.ordner / "flags.parquet")
        meta = {**meta, "flags_sha256": self._flags_summe()}
        schreibe_text(json.dumps(meta, indent=2, ensure_ascii=False), self.ordner / "flags.json")
