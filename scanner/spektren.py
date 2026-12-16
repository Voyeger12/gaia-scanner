"""Radialgeschwindigkeiten aus Spektroskopie-Durchmusterungen (APOGEE, GALAH) – ergänzen Gaia.

Gaia misst die Radialgeschwindigkeit (Bewegung auf uns zu / von uns weg) nur für hellere Sterne.
APOGEE DR17 (Abdurro'uf et al. 2022) und GALAH DR3 (Buder et al. 2021) haben eigene Spektren mit
derselben Gaia-Nummer (EDR3 = DR3) – die Zuordnung ist darum exakt, nicht über die Position geraten.

Ablauf (reine Rechnung, kein Netzwerk – geladen wird in archiv.py):
  1. vereinheitliche(): je Katalog Spalten source_id, rv, rv_fehler, quelle; Qualitätsschnitte.
  2. nullpunkt(): jede Durchmusterung misst mit leicht anderem Nullpunkt. Der Versatz zu Gaia wird
     an den Sternen gemessen, die beide haben (Median), und abgezogen – so passen alle Werte zusammen.
  3. kombiniere(): je Stern der genaueste Wert.
Welcher Wert am Ende gilt (Gaia oder Spektroskopie), entscheidet die Katalog-Sicht (katalog.py).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

SPALTEN = ["source_id", "rv", "rv_fehler", "quelle", "fe_h"]      # fe_h: Metallgehalt [Fe/H] aus dem Spektrum


def vereinheitliche(roh: pd.DataFrame, k: dict) -> pd.DataFrame:
    """VizieR-Text-Tabelle -> source_id, rv, rv_fehler (km/s), quelle.

    k: Eintrag aus config.toml [[spektren.kataloge]] (Spaltennamen + Schnitte).
    Verworfen: keine Gaia-Nummer, kein Wert, Fehler > max_fehler_kms, und (APOGEE) Sterne, deren
    Geschwindigkeit zwischen den Besuchen stärker streut als max_streuung_kms – das sind meist enge
    Doppelsterne, ihr Mittelwert ist dann nicht die Bewegung des Systems.
    """
    if roh.empty:
        return pd.DataFrame(columns=SPALTEN)
    ids = roh[k["id"]].astype(str).str.strip()
    df = pd.DataFrame({
        # Exakt als Ganzzahl lesen – über eine Kommazahl (pd.to_numeric) gingen bei 19 Stellen die letzten verloren
        "source_id": pd.array([int(t) if t.isdigit() and len(t) <= 19 else pd.NA for t in ids], dtype="Int64"),
        "rv": pd.to_numeric(roh[k["rv"]], errors="coerce"),
        "rv_fehler": pd.to_numeric(roh[k["fehler"]], errors="coerce"),
    })
    fe_h = pd.to_numeric(roh[k["metall"]], errors="coerce") if k.get("metall") else pd.Series(np.nan, index=roh.index)
    if k.get("metall_fehler"):              # ungenaue Metallgehalte leer lassen (die Geschwindigkeit bleibt)
        fe_h = fe_h.where(pd.to_numeric(roh[k["metall_fehler"]], errors="coerce") <= float(k.get("max_metall_fehler", 0.1)))
    for flagge in k.get("metall_flaggen", []):          # nur Werte, die der Katalog selbst als unauffällig kennzeichnet (0)
        fe_h = fe_h.where(pd.to_numeric(roh[flagge], errors="coerce") == 0)
    df["fe_h"] = fe_h.to_numpy(float)
    ok = df["source_id"].notna() & np.isfinite(df["rv"]) & np.isfinite(df["rv_fehler"]) & (df["rv_fehler"] <= float(k["max_fehler_kms"]))
    if k.get("streuung"):
        streuung = pd.to_numeric(roh[k["streuung"]], errors="coerce")
        besuche = pd.to_numeric(roh[k["besuche"]], errors="coerce") if k.get("besuche") else pd.Series(2, index=roh.index)
        ok &= ~((besuche > 1) & (streuung > float(k["max_streuung_kms"])))
    df = df[ok].copy()
    # Fehlerangaben unter dem Untergrenze sind unrealistisch (Systematik der Kalibrierung)
    df["rv_fehler"] = np.maximum(df["rv_fehler"], float(k.get("min_fehler_kms", 0.0)))
    df["quelle"] = k["name"]
    # Mehrfach beobachtete Sterne: der genaueste Eintrag
    df = df.sort_values("rv_fehler", kind="stable").drop_duplicates("source_id")
    return df.astype({"source_id": "int64"})[SPALTEN].reset_index(drop=True)


def nullpunkt(spektro: pd.DataFrame, gaia: pd.DataFrame, min_paare: int = 30) -> dict:
    """Versatz Durchmusterung − Gaia (km/s) an den gemeinsamen Sternen, Median (robust gegen Doppelsterne und Ausreißer).

    Er hängt von der Helligkeit ab: APOGEE liegt bei G = 8–9 um +0,22 ± 0,01, bei G = 10–11 um −0,04 ± 0,01 km/s neben Gaia (gemessen
    16.12.2026 an 23 800 Sternen). Darum je Helligkeitsgruppe ein eigener Median (mindestens 100 Paare), dazwischen linear, außerhalb
    der letzte Wert. gaia: source_id, radial_velocity und (wenn vorhanden) phot_g_mean_mag.
    Rückgabe: {"versatz": Median aller Paare, "paare": Zahl, "g": [...], "je_g": [...]}. Zu wenige Paare -> Versatz 0."""
    spalten = ["source_id", "radial_velocity"] + (["phot_g_mean_mag"] if "phot_g_mean_mag" in gaia.columns else [])
    paare = spektro.merge(gaia[spalten].dropna(), on="source_id")
    ergebnis: dict = {"versatz": 0.0, "paare": int(len(paare)), "g": [], "je_g": []}
    if len(paare) < min_paare:
        return ergebnis
    dv = paare["rv"] - paare["radial_velocity"]
    ergebnis["versatz"] = float(np.median(dv))
    gruppen = min(12, len(paare) // 100)
    if "phot_g_mean_mag" in paare and gruppen >= 2:
        nr = pd.qcut(paare["phot_g_mean_mag"], gruppen, labels=False, duplicates="drop")
        je = pd.DataFrame({"g": paare["phot_g_mean_mag"], "dv": dv}).groupby(nr).median()
        ergebnis["g"], ergebnis["je_g"] = [float(x) for x in je["g"]], [float(x) for x in je["dv"]]
    return ergebnis


def versatz_bei(versatz: dict, g_mag) -> np.ndarray:
    """Versatz für Sterne der Helligkeit g_mag; ohne Helligkeit oder ohne Gruppen der gemeinsame Median."""
    g = np.asarray(g_mag, float)
    if not versatz.get("g"):
        return np.full(g.shape, float(versatz["versatz"]))
    return np.where(np.isfinite(g), np.interp(np.nan_to_num(g), versatz["g"], versatz["je_g"]), float(versatz["versatz"]))


def kombiniere(tabellen: list[pd.DataFrame], versatz: dict[str, dict], helligkeit: pd.Series | None = None) -> pd.DataFrame:
    """Alle Durchmusterungen zusammen, Versatz abgezogen, je Stern der genaueste Wert. helligkeit: G je source_id (Index)."""
    teile = []
    for t in tabellen:
        if not len(t):
            continue
        v = versatz.get(t["quelle"].iloc[0], {"versatz": 0.0})
        g = t["source_id"].map(helligkeit) if helligkeit is not None else pd.Series(np.nan, index=t.index)
        teile.append(t.assign(rv=t["rv"] - versatz_bei(v, g)))
    if not teile:
        return pd.DataFrame(columns=SPALTEN)
    alle = pd.concat(teile, ignore_index=True).sort_values("rv_fehler", kind="stable")
    if "fe_h" in alle:                      # Metallgehalt notfalls von der anderen Durchmusterung
        alle["fe_h"] = alle["fe_h"].fillna(alle.groupby("source_id")["fe_h"].transform("first"))
    return alle.drop_duplicates("source_id").reset_index(drop=True)
