"""Objektkataloge (Sternhaufen, Pulsare, Maser, Planetensysteme …) vereinheitlichen.

Jeder Katalog hat eigene Spaltennamen und Einheiten. Hier wird alles in EINE
Tabelle mit gleichen Spalten umgerechnet:
    typ, name, l, b, distanz_pc, x, y, z, extra (Wörterbuch mit Zusatzinfos)
Reine Rechnung, kein Netzwerk -> ohne Internet testbar.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .physik import galaktisch_kartesisch

STANDARD_SPALTEN = ["typ", "name", "l", "b", "distanz_pc", "x", "y", "z", "extra"]


def _zahl(spalte: pd.Series) -> pd.Series:
    """Text -> Zahl; leere oder kaputte Werte werden NaN."""
    return pd.to_numeric(spalte.astype(str).str.strip().replace("", np.nan), errors="coerce")


def entfernung_in_pc(werte: pd.Series, einheit: str) -> pd.Series:
    """Rechnet die Entfernungsangabe eines Katalogs in Parsec um."""
    w = _zahl(werte)
    if einheit == "pc":
        return w
    if einheit == "kpc":
        return w * 1000.0
    if einheit == "mas":                       # Parallaxe -> Entfernung
        return (1000.0 / w).where(w > 0)
    raise ValueError(f"Unbekannte Einheit '{einheit}' (erlaubt: pc, kpc, mas)")


def vereinheitliche(roh: pd.DataFrame, objekt: dict) -> pd.DataFrame:
    """VizieR-Tabelle (siehe archiv.lade_vizier_katalog) -> Standard-Objekttabelle."""
    if roh.empty:
        return pd.DataFrame(columns=STANDARD_SPALTEN)
    df = pd.DataFrame({
        "typ": objekt["typ"],
        "name": roh[objekt["name"]].astype(str).str.strip().str.replace("_", " "),
        "l": _zahl(roh["_Glon"]),
        "b": _zahl(roh["_Glat"]),
        "distanz_pc": entfernung_in_pc(roh[objekt["entfernung"]], objekt["einheit"]),
    })
    extra_spalten = objekt.get("extra", [])
    df["extra"] = [
        {k: _als_wert(zeile[k]) for k in extra_spalten if k in roh.columns}
        for _, zeile in roh.iterrows()
    ]
    # Ohne Entfernung kein Platz in der 3D-Karte
    df = df[df["distanz_pc"].notna() & (df["distanz_pc"] > 0) & df["l"].notna() & df["b"].notna()]
    return _mit_xyz(df.reset_index(drop=True))


def planetensysteme(planeten: pd.DataFrame) -> pd.DataFrame:
    """Ein Objekt pro Stern mit Planeten (Planeten selbst stehen in 'extra')."""
    if planeten.empty:
        return pd.DataFrame(columns=STANDARD_SPALTEN)
    from astropy import units as u
    from astropy.coordinates import SkyCoord

    p = planeten.dropna(subset=["ra", "dec", "sy_dist"])
    gruppen = p.groupby("hostname", sort=False)
    erste = gruppen.first()
    gal = SkyCoord(ra=erste["ra"].to_numpy() * u.deg, dec=erste["dec"].to_numpy() * u.deg).galactic
    df = pd.DataFrame({
        "typ": "planetensystem",
        "name": erste.index.astype(str),
        "l": gal.l.deg, "b": gal.b.deg,
        "distanz_pc": erste["sy_dist"].to_numpy(dtype=float),
    })
    df["extra"] = [
        {"planeten": list(g["pl_name"]), "anzahl": int(len(g)),
         "gaia_dr3_id": None if pd.isna(erste.loc[name, "gaia_dr3_id"]) else str(erste.loc[name, "gaia_dr3_id"])}
        for name, g in gruppen
    ]
    return _mit_xyz(df)


def _mit_xyz(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["x"], df["y"], df["z"] = galaktisch_kartesisch(df["l"], df["b"], df["distanz_pc"])
    return df[STANDARD_SPALTEN]


def _als_wert(text):
    """'8.48' -> 8.48, 'o' -> 'o', '' -> None."""
    t = str(text).strip()
    if t == "":
        return None
    try:
        return float(t)
    except ValueError:
        return t
