"""Welche Sterne stehen verlässlich im HR-Diagramm? (Güte der Farbe, Parallaxe und Helligkeit)"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..physik import farbguete_c_stern
from .vorbereitung import korrigierte_parallaxe


def farbe_verfaelscht(df: pd.DataFrame, konfig: dict) -> pd.Series:
    """True, wo die BP−RP-Farbe nach Riello et al. (2021) verfälscht ist: |C*| > farbguete_sigma · σ_C*(G).
    Ohne Prüfwert (ältere Kacheln, Spalte leer) oder ohne Einstellung: nie verfälscht."""
    n_sigma = konfig.get("farbguete_sigma")
    def spalte(name):
        return pd.to_numeric(df[name], errors="coerce") if name in df.columns else pd.Series(np.nan, index=df.index)
    if not n_sigma:
        return pd.Series(False, index=df.index)
    c_stern, sigma = farbguete_c_stern(spalte("phot_bp_rp_excess_factor"), df["bp_rp"], df["phot_g_mean_mag"])
    # DR4: BP, RP und G sind neu geeicht, Riellos Formel läge dort 13–15 σ daneben. Das Archiv rechnet C* selbst aus.
    fertig = spalte("farbguete_c_stern").to_numpy(float)
    c_stern = np.where(np.isfinite(fertig), fertig, c_stern)
    return pd.Series(np.nan_to_num(np.abs(c_stern) > float(n_sigma) * sigma, nan=0).astype(bool), index=df.index)


# Saubere Stichprobe für das HR-Diagramm nach Gaia Collaboration, Babusiaux et al. (2018, A&A 616, A10, Abschn. 2.1):
# Spalte -> (Einstellung, Vergleich). Die Farbgüte (dort phot_bp_rp_excess_factor) prüft schon farbe_verfaelscht
# mit der neueren Form von Riello et al. (2021); statt astrometric_chi2_al gilt RUWE < 1,4 (Lindegren et al. 2018).
HR_SAUBER = {
    "phot_g_mean_flux_over_error": ("sauber_min_g_snr", "min"),
    "phot_bp_mean_flux_over_error": ("sauber_min_bp_rp_snr", "min"),
    "phot_rp_mean_flux_over_error": ("sauber_min_bp_rp_snr", "min"),
    "visibility_periods_used": ("sauber_min_sichtbarkeit", "min"),
    "ruwe": ("sauber_max_ruwe", "max"),
}


def hr_sauber(df: pd.DataFrame, konfig: dict) -> tuple[pd.Series, list[str]]:
    """Welche Sterne stehen verlässlich im HR-Diagramm? (Babusiaux et al. 2018)

    Ohne diese Auswahl füllen lichtschwache rote Sterne die Gegend unter der Hauptreihe: Ihr BP-Fluss ist durch
    Hintergrund überschätzt, die Farbe zu blau – bei G = 19–20 liegt die Hälfte von ihnen scheinbar > 1,5 mag
    unter der Hauptreihe (gemessen). Fehlt ein Wert bei einem Stern, gilt er als nicht sauber. Hat KEIN Stern
    einen Wert (Spalte fehlt oder noch nicht nachgetragen), wird diese Bedingung übersprungen und zurückgemeldet.
    Rückgabe: (Maske, übersprungene Spalten)."""
    ok = pd.Series(True, index=df.index)
    if not konfig.get("saubere_stichprobe"):
        return ok, []
    uebersprungen = []
    fehler = pd.to_numeric(df["parallax_error"], errors="coerce") if "parallax_error" in df.columns else None
    if fehler is None or not fehler.notna().any():
        uebersprungen.append("parallax_error")
    else:
        ok &= (korrigierte_parallaxe(df) / fehler > float(konfig["sauber_min_parallaxe_snr"])).fillna(False)
    for spalte, (einstellung, art) in HR_SAUBER.items():
        werte = pd.to_numeric(df[spalte], errors="coerce") if spalte in df.columns else None
        if werte is None or not werte.notna().any():
            uebersprungen.append(spalte)
            continue
        grenze = float(konfig[einstellung])
        ok &= ((werte > grenze) if art == "min" else (werte < grenze)).fillna(False)
    return ok, uebersprungen
