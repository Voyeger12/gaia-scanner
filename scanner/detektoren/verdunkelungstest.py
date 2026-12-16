"""Verdunkelungs-Test: Steht ein Stern tiefer als jede Hauptreihe, die Metallgehalt und Alter erlauben?"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .. import isochronen
from ..extinktion import koeffizienten
from ..parallel import verteile
from ..physik import geschwindigkeit_lsr, populations_wahrscheinlichkeit_quer
from .vorbereitung import korrigierte_parallaxe, parallaxenfehler


PORTION = 50_000


def metall_grenze(df: pd.DataFrame, aus_bewegung: np.ndarray, konfig: dict) -> np.ndarray:
    """Kleinster plausibler Metallgehalt je Stern: gemessen, wo es ein verlässliches Spektrum gibt, sonst aus der Bewegung.

    Verlässlich sind hochaufgelöste Spektren: APOGEE/GALAH (fe_h_spektro) und Gaias RVS (mh mit ap_origin "ap_rvs").
    Gaias Metallgehalt aus den FARBSPEKTREN (ap_xp, 93 % aller Werte) ist es nicht. Verglichen mit APOGEE an 29 381 nahen
    Sternen (15.12.2026) meldet er metallarme Sterne meist als normal (−2,3 -> −0,2). Er darf die Grenze darum nur
    SENKEN (vorsichtiger machen), nie anheben – sonst gälten echte Unterzwerge als verdunkelt."""
    def spalte(name):
        return pd.to_numeric(df[name], errors="coerce").to_numpy(float) if name in df.columns else np.full(len(df), np.nan)
    unten = float(konfig["min_metall_halo"])
    grenze = np.asarray(aus_bewegung, float).copy()
    if not konfig.get("metall_gemessen"):
        return grenze
    mh, spektro = spalte("mh"), spalte("fe_h_spektro")
    rvs = (df["ap_origin"].astype("string") == "ap_rvs").fillna(False).to_numpy(bool) if "ap_origin" in df.columns else np.zeros(len(df), bool)
    vorsichtig = mh - float(konfig["metall_spielraum_rvs"])
    grenze = np.where(np.isfinite(mh) & ~rvs, np.fmin(grenze, vorsichtig), grenze)
    grenze = np.where(np.isfinite(mh) & rvs, vorsichtig, grenze)
    grenze = np.where(np.isfinite(spektro), spektro - float(konfig["metall_spielraum_spektro"]), grenze)
    # In 0,1er-Schritten nach unten runden (je Grenze wird die Hauptreihe einmal gerechnet); nie über 0
    return np.clip(np.floor(grenze * 10 + 1e-9) / 10, unten, 0.0)


def verdunkelung(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Steht ein Stern tiefer als JEDE Hauptreihe, die für ihn in Frage kommt? (Verdunkelungs-Test)

    1. Population aus der Bewegung (Bensby et al. 2014; ohne Radialgeschwindigkeit über die Querbewegung, siehe
       physik.populations_wahrscheinlichkeit_quer) -> kleinster plausibler Metallgehalt (Einstellungen
       min_metall_*); wo ein verlässliches Spektrum vorliegt, der gemessene Wert (metall_grenze). Ist Halo bzw. dicke Scheibe mit mehr als population_schwelle möglich, gilt deren Grenze.
    2. Tiefste mögliche Hauptreihe bei dieser Farbe (PARSEC-Isochronen, 30 Mio. bis 10 Mrd. Jahre; isochronen.py).
    3. Abstand darunter in Messfehlern: Parallaxe (2,17 · σϖ/ϖ) und Farbe (aus dem Signal/Rauschen von BP und RP,
       mal Steigung der Hauptreihe), Staub und Ungenauigkeit der Modelle (modell_sigma_mag).
    Rückgabe je Stern: unter_hauptreihe_mag (> 0 = tiefer), verdunkelt_sigma, min_metall. NaN, wo nicht prüfbar
    (Farbe außerhalb der Modelle – z. B. Braune Zwerge –, Weiße Zwerge, fehlende Parallaxenfehler)."""
    n = len(df)
    if n > PORTION:                          # jeder Stern für sich: in Portionen auf alle Kerne
        return pd.concat(verteile(lambda i: verdunkelung(df.iloc[i:i + PORTION], konfig), range(0, n, PORTION)))
    leer = pd.DataFrame({"unter_hauptreihe_mag": np.full(n, np.nan), "verdunkelt_sigma": np.full(n, np.nan),
                         "min_metall": np.full(n, np.nan)}, index=df.index)
    if n == 0 or isochronen.lade() is None or not {"parallax", "parallax_error", "vx", "x"} <= set(df.columns):
        return leer
    farbe = (df["bp_rp0"] if "bp_rp0" in df.columns else df["bp_rp"]).to_numpy(float)
    hell = (df["abs_g0"] if "abs_g0" in df.columns else df["abs_g"]).to_numpy(float)
    # 1. Population -> kleinster plausibler Metallgehalt
    sonne = konfig["sonne_pekuliar_kms"]
    u, v, w = geschwindigkeit_lsr(df["vx"], df["vy"], df["vz"], sonne)
    pos = df[["x", "y", "z"]].to_numpy(float)
    richtung = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-9)
    rv = pd.to_numeric(df["radial_velocity"], errors="coerce").notna().to_numpy() if "radial_velocity" in df.columns \
        else np.zeros(n, bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        p = populations_wahrscheinlichkeit_quer(np.column_stack([u, v, w]), richtung, rv)
    schwelle = float(konfig["population_schwelle"])
    min_mh = np.where(np.nan_to_num(p["halo"]) > schwelle, float(konfig["min_metall_halo"]),
                      np.where(np.nan_to_num(p["dicke_scheibe"]) > schwelle, float(konfig["min_metall_dicke_scheibe"]),
                               float(konfig["min_metall_duenne_scheibe"])))
    min_mh = metall_grenze(df, min_mh, konfig)
    # 2. Tiefste Hauptreihe je Stern (je Metall-Grenze einmal rechnen)
    grenze = np.full(n, np.nan)
    steigung = np.full(n, np.nan)
    for mh in np.unique(min_mh):
        m = min_mh == mh
        grenze[m] = isochronen.tiefste_hauptreihe(farbe[m], float(mh))
        steigung[m] = (isochronen.tiefste_hauptreihe(farbe[m] + 0.02, float(mh))
                       - isochronen.tiefste_hauptreihe(farbe[m] - 0.02, float(mh))) / 0.04
    # 3. Messfehler
    plx = korrigierte_parallaxe(df).to_numpy(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        sigma_m = 5.0 / np.log(10.0) * parallaxenfehler(df).to_numpy(float) / plx
        sigma_c = np.zeros(n)
        if {"phot_bp_mean_flux_over_error", "phot_rp_mean_flux_over_error"} <= set(df.columns):
            snr_bp = pd.to_numeric(df["phot_bp_mean_flux_over_error"], errors="coerce").to_numpy(float)
            snr_rp = pd.to_numeric(df["phot_rp_mean_flux_over_error"], errors="coerce").to_numpy(float)
            sigma_c = np.nan_to_num(2.5 / np.log(10.0) * np.sqrt(1.0 / snr_bp ** 2 + 1.0 / snr_rp ** 2), nan=0.0)
        # Staub: verschiebt den Stern entlang der Rötungsrichtung (A_G nach unten, E(BP−RP) nach rechts). Relativ zur
        # Hauptreihe zählt A_G − Steigung · E(BP−RP), mal Unsicherheit von E (extinktion.py, obere Grenze der Karte)
        sigma_e = pd.to_numeric(df["staub_e_sigma"], errors="coerce").to_numpy(float) if "staub_e_sigma" in df.columns \
            else np.zeros(n)
        sigma_staub = np.zeros(n)
        if np.nan_to_num(sigma_e).any():
            a_je_e, e_je_e = koeffizienten(farbe, pd.to_numeric(df["staub_e"], errors="coerce").to_numpy(float) if "staub_e" in df.columns else 0.0)
            sigma_staub = np.abs(a_je_e - np.nan_to_num(steigung) * e_je_e) * np.nan_to_num(sigma_e)
        sigma = np.sqrt(sigma_m ** 2 + (np.nan_to_num(steigung) * sigma_c) ** 2 + sigma_staub ** 2 + float(konfig["modell_sigma_mag"]) ** 2)
        unter = hell - grenze
        z = unter / sigma
    wz = df["ist_weisser_zwerg"].to_numpy(bool) if "ist_weisser_zwerg" in df.columns else np.zeros(n, bool)
    unter = np.where(wz, np.nan, unter)
    return pd.DataFrame({"unter_hauptreihe_mag": unter, "verdunkelt_sigma": np.where(wz, np.nan, z),
                         "min_metall": min_mh}, index=df.index)
