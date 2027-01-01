"""Detektor 3: Schnellläufer."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..physik import bewegung_aus_ziehungen, galaktisch_kartesisch, p_scheibenstern, stuetzpunkte, tempo_gegen_lsr, ziehe_messwerte
from .vorbereitung import parallaxenfehler


def finde_schnelllaeufer(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Sterne mit ungewöhnlich hoher Geschwindigkeit quer zur Sichtlinie.

    Natürliche Erklärungen: alte Halo-Sterne, aus Doppelsternen geschleuderte
    Sterne (Supernova), Begegnungen mit dem Schwarzen Loch im Zentrum.
    Gemessen gegen den lokalen Ruhestandard (LSR) – die Eigenbewegung der Sonne ist herausgerechnet.
    Mit Radialgeschwindigkeit die volle 3D-Geschwindigkeit, sonst nur quer (Untergrenze).
    """
    rv_bekannt = pd.to_numeric(df["radial_velocity"], errors="coerce").notna().to_numpy()
    tempo, voll = tempo_gegen_lsr(df["l"], df["b"], df["vx"], df["vy"], df["vz"], rv_bekannt, konfig["sonne_pekuliar_kms"])
    ergebnis = df.assign(v_lsr_kms=tempo, v_lsr_3d=voll)
    kandidaten = ergebnis[ergebnis["v_lsr_kms"] > konfig["halo_schwelle_kms"]].copy()
    kandidaten["kategorie"] = np.where(
        kandidaten["v_lsr_kms"] > konfig["extrem_schwelle_kms"], "extrem schnell", "Halo-Stern")
    # Sicherheit je Treffer: Anteil der möglichen wahren Werte (Parallaxe, Eigenbewegung, RV mit Fehlern und
    # Korrelationen), mit denen der Stern über der Schwelle bleibt
    kandidaten["p_schnell"] = schnell_wahrscheinlichkeit(kandidaten, konfig)
    if "rv_fehlmessung" in kandidaten:
        # Nur durch die Radialgeschwindigkeit schnell? Dann muss auch sie stimmen (Restzweifel unter der Grenze in config.toml)
        quer, _ = tempo_gegen_lsr(kandidaten["l"], kandidaten["b"], kandidaten["vx"], kandidaten["vy"], kandidaten["vz"],
                                  np.zeros(len(kandidaten), bool), konfig["sonne_pekuliar_kms"])
        zweifel = np.where(quer > float(konfig["halo_schwelle_kms"]), 0.0, kandidaten["rv_fehlmessung"].fillna(0.0))
        kandidaten["p_schnell"] = kandidaten["p_schnell"] * (1.0 - zweifel)
    # p-Wert: so schnell wäre ein Scheibenstern (Bensby et al. 2014) nur mit dieser Wahrscheinlichkeit
    kandidaten["p_wert_schnell"] = p_scheibenstern(kandidaten["v_lsr_kms"], kandidaten["v_lsr_3d"].astype(bool),
                                                   np.column_stack(galaktisch_kartesisch(kandidaten["l"], kandidaten["b"], 1.0)))
    spalten = ["source_id", "distanz_pc", "v_tan_kms", "v_lsr_kms", "v_lsr_3d", "radial_velocity", "kategorie",
               "p_schnell", "p_wert_schnell", "phot_g_mean_mag", "bp_rp", "l", "b"]
    tabelle = kandidaten[spalten].sort_values("v_lsr_kms", ascending=False)
    p = tabelle["p_schnell"].to_numpy(float)
    # Erwartete Fehlalarme durch Messfehler: Summe der Wahrscheinlichkeiten, NICHT über der Schwelle zu sein
    tabelle.attrs["fehlalarme"] = {"erwartet": float(round(np.nansum(1.0 - p), 1)) if np.isfinite(p).any() else None,
                                   "bewertet": int(len(df)), "methode": "messfehler"}
    return tabelle


def schnell_wahrscheinlichkeit(kandidaten: pd.DataFrame, konfig: dict, n: int = 1024) -> np.ndarray:
    """Je Kandidat: Bei welchem Anteil der möglichen wahren Werte liegt das Tempo gegen den LSR über der Schwelle?
    Gleichmäßige Stützpunkte statt Zufallszahlen (physik.stuetzpunkte). Ohne Fehlerspalten (ältere Kacheln): NaN.

    Grenze: Berücksichtigt sind nur die Messfehler, nicht die Vorauswahl. Langsame Sterne sind viel häufiger als schnelle, darum rutschen
    mehr über die Schwelle hinauf als hinunter, und mittlere Wahrscheinlichkeiten sind etwas zu hoch (docs/technik.md)."""
    if len(kandidaten) > 2000:                       # in Portionen, sonst reicht der Speicher nicht
        return np.concatenate([schnell_wahrscheinlichkeit(kandidaten.iloc[i:i + 2000], konfig, n) for i in range(0, len(kandidaten), 2000)])
    if not len(kandidaten) or "pmra_error" not in kandidaten.columns:
        return np.full(len(kandidaten), np.nan)
    w = {s: pd.to_numeric(kandidaten[s], errors="coerce").to_numpy(float) if s in kandidaten.columns
         else np.full(len(kandidaten), np.nan)
         for s in ("parallax", "parallax_error", "parallaxe_nullpunkt", "pmra", "pmdec", "pmra_error", "pmdec_error",
                   "pmra_pmdec_corr", "parallax_pmra_corr", "parallax_pmdec_corr", "radial_velocity", "rv_fehler",
                   "distanz_pc", "distanz_lo", "distanz_hi")}
    w["parallaxe_nullpunkt"] = np.nan_to_num(w["parallaxe_nullpunkt"])
    if "rv_fehler" not in kandidaten.columns and "radial_velocity_error" in kandidaten.columns:
        w["rv_fehler"] = pd.to_numeric(kandidaten["radial_velocity_error"], errors="coerce").to_numpy(float)
    w["distanz_quelle"] = (kandidaten["distanz_quelle"].astype(str).to_numpy() if "distanz_quelle" in kandidaten.columns
                           else np.full(len(kandidaten), "parallaxe"))
    w["parallax_error"] = parallaxenfehler(kandidaten).to_numpy(float) if "parallax_error" in kandidaten.columns else w["parallax_error"]
    punkte = stuetzpunkte(n)[0]
    n = len(punkte)
    z = ziehe_messwerte(w, n, punkte=punkte)
    pos = kandidaten[["x", "y", "z"]].to_numpy(float) if {"x", "y", "z"} <= set(kandidaten.columns) else None
    if pos is None:
        return np.full(len(kandidaten), np.nan)
    richtung = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-12)
    _, vel = bewegung_aus_ziehungen(kandidaten["ra"], kandidaten["dec"], richtung, z)
    rv_bekannt = np.isfinite(w["radial_velocity"])
    ueber = np.zeros(len(kandidaten))
    for j in range(n):
        tempo, _ = tempo_gegen_lsr(kandidaten["l"], kandidaten["b"], vel[:, j, 0], vel[:, j, 1], vel[:, j, 2], rv_bekannt,
                                   konfig["sonne_pekuliar_kms"])
        ueber += np.nan_to_num(tempo > float(konfig["halo_schwelle_kms"]), nan=0)
    p = ueber / n
    return np.where(z["fehler_bekannt"], p, np.nan)
