"""Welche Messwerte die KI sieht, und welche sie beim Bewerten verdeckt. Einzige Quelle für alle Verfahren.

Absichtlich NICHT dabei: Himmelsposition (sonst lernt sie das Teleskop statt der Sterne), Ergebnisse unserer Detektoren
(sonst schreibt sie ab) und Temperatur/Metallgehalt aus Gaia (selbst schon geschätzt).
"""

import numpy as np
import pandas as pd

# Farben immer gegen G: So ändert ein verdeckter Infrarotwert nicht mehrere Merkmale zugleich.
INFRAROT = {"g_j": "j_m", "g_h": "h_m", "g_ks": "ks_m", "g_w1": "w1mpro", "g_w2": "w2mpro", "g_w3": "w3mpro", "g_w4": "w4mpro"}
BEWERTET = ["abs_g", "bp_rp", *INFRAROT, "lg_ruwe", "lg_rauschen", "lg_tempo", "farbguete"]
# Nur Begleitwissen: sagt, wie genau gemessen wurde, kann selbst aber nicht "auffällig" sein
KONTEXT = ["g_mag", "lg_schaerfe_g", "lg_schaerfe_parallaxe"]
MERKMALE = BEWERTET + KONTEXT

# Was gemeinsam verdeckt wird. Ohne Gruppen verrät ein zu helles W4, dass auch W3 hell ist: Der Überschuss
# sähe dann "passend" aus und bliebe unentdeckt.
GRUPPEN = [[m] for m in BEWERTET] + [["g_w3", "g_w4"], ["g_w1", "g_w2", "g_w3", "g_w4"], list(INFRAROT)]
PAARE = [(g, m) for g, namen in enumerate(GRUPPEN) for m in namen]   # (Nummer der Gruppe, geprüftes Merkmal)

SPALTEN = ["source_id", "abs_g", "phot_g_mean_mag", "bp_rp", *INFRAROT.values(), "ph_qual", "ruwe", "astrometric_excess_noise",
           "v_tan_kms", "farbguete_c_stern", "phot_g_mean_flux_over_error", "parallax_over_error"]


def _lg(werte: pd.Series) -> np.ndarray:
    """Zehnerlogarithmus; was nicht positiv ist, gilt als nicht gemessen."""
    a = werte.to_numpy(float)
    return np.log10(np.where(a > 0, a, np.nan))


def berechne(df: pd.DataFrame) -> np.ndarray:
    """Sterne -> Tabelle (Sterne x Merkmale). NaN = nicht gemessen; es wird nichts geraten."""
    g = df["phot_g_mean_mag"].to_numpy(float)
    m = {"abs_g": df["abs_g"], "bp_rp": df["bp_rp"], "lg_ruwe": _lg(df["ruwe"]),
         "lg_rauschen": np.log10(1 + df["astrometric_excess_noise"].to_numpy(float)), "lg_tempo": _lg(df["v_tan_kms"]),
         "farbguete": df["farbguete_c_stern"], "g_mag": g, "lg_schaerfe_g": _lg(df["phot_g_mean_flux_over_error"]),
         "lg_schaerfe_parallaxe": _lg(df["parallax_over_error"])}
    guete = df["ph_qual"].fillna("").astype(str).str.ljust(4)
    for name, band in INFRAROT.items():
        farbe = g - df[band].to_numpy(float)
        if band.startswith("w"):   # WISE: "U" und "X" sind nur Obergrenzen, keine Messungen
            farbe = np.where(guete.str[int(band[1]) - 1].isin(["A", "B", "C"]), farbe, np.nan)
        m[name] = farbe
    return np.column_stack([np.asarray(m[n], dtype=np.float32) for n in MERKMALE])
