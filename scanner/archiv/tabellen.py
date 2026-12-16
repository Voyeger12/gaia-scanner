"""Antworten der Archive in einheitliche Tabellen bringen."""

from __future__ import annotations

import pandas as pd


# Spalten, die das restliche Programm erwartet.
ERWARTETE_SPALTEN = [
    "source_id", "ra", "dec", "l", "b",
    "parallax", "parallax_over_error", "pmra", "pmdec", "radial_velocity",
    "phot_g_mean_mag", "bp_rp", "ruwe",
    "w1mpro", "w2mpro", "w3mpro", "w4mpro", "ph_qual", "cc_flags",
]


def bytes_zu_text(spalte: pd.Series) -> pd.Series:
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
        df[spalte] = bytes_zu_text(df[spalte])
    if "tmass_ph_qual" in df.columns:
        df["tmass_ph_qual"] = bytes_zu_text(df["tmass_ph_qual"])
    if "dr3_source_id" in df.columns:            # nur bei DR4-Abfragen vorhanden
        df["dr3_source_id"] = als_ganzzahl(df["dr3_source_id"])
    # Doppelte Zeilen pro Stern entfernen.
    # Bei DR3 sollte es keine geben. Bei DR4 kann ein Stern über die Brückentabelle
    # mehrere DR3-Partner haben -> wir behalten den Partner mit dem KLEINSTEN Abstand.
    if "dr3_abstand" in df.columns:
        df = df.sort_values("dr3_abstand", na_position="last", kind="stable")
    df = df.drop_duplicates(subset="source_id").reset_index(drop=True)
    return df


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
