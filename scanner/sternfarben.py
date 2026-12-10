"""Erwartete Infrarotfarbe der Sternoberfläche aus der Farbtabelle von Pecaut & Mamajek (2013).

Unabhängige Gegenprobe zum Infrarot-Detektor: Der Detektor vergleicht einen Stern mit Sternen GLEICHER Farbe
(empirisch). Diese Tabelle sagt, welche Ks−W3- bzw. Ks−W4-Farbe die nackte Sternoberfläche (Photosphäre) eines
Hauptreihensterns dieser Farbe hat – gemessen an gut untersuchten Sternen, unabhängig von unserer Stichprobe.

Quelle: E. Mamajek, „A Modern Mean Dwarf Stellar Color and Effective Temperature Sequence“, Version 2022.04.16
(Pecaut & Mamajek 2013, ApJS 208, 9), https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt
Spalten Bp-Rp, Ks-W1, W1-W3, W1-W4 (Zeilen B9V–K5V). Ks−W3 = (Ks−W1) + (W1−W3).
Grenze: Die Tabelle hat W1−W3/W1−W4 nur bis K5V (BP−RP = 1,43) – für M-Zwerge gibt es dort keine Werte, die
Gegenprobe entfällt für sie (NaN) statt zu raten.
"""

from __future__ import annotations

import numpy as np

# B9V … K5V: (BP−RP, Ks−W1, W1−W3, W1−W4)
_TABELLE = np.array([
    (-0.120, 0.038, -0.104, -0.054), (-0.087, 0.040, -0.091, -0.043), (-0.037, 0.042, -0.074, -0.022),
    (0.005, 0.043, -0.068, -0.023), (0.068, 0.044, -0.067, -0.029), (0.110, 0.045, -0.066, -0.029),
    (0.166, 0.046, -0.059, -0.021), (0.194, 0.046, -0.058, -0.021), (0.222, 0.046, -0.057, -0.018),
    (0.263, 0.047, -0.056, -0.017), (0.320, 0.048, -0.055, -0.009), (0.327, 0.048, -0.055, -0.007),
    (0.377, 0.049, -0.050, 0.003), (0.434, 0.050, -0.047, 0.009), (0.490, 0.051, -0.046, 0.011),
    (0.518, 0.051, -0.046, 0.008), (0.546, 0.052, -0.046, 0.000), (0.587, 0.052, -0.045, -0.004),
    (0.640, 0.054, -0.045, -0.012), (0.670, 0.055, -0.045, -0.013), (0.694, 0.056, -0.044, -0.016),
    (0.719, 0.057, -0.044, -0.014), (0.767, 0.057, -0.043, -0.012), (0.784, 0.058, -0.043, -0.010),
    (0.803, 0.060, -0.042, -0.010), (0.823, 0.061, -0.040, -0.016), (0.832, 0.061, -0.040, -0.014),
    (0.841, 0.062, -0.041, -0.014), (0.850, 0.062, -0.041, -0.014), (0.869, 0.063, -0.040, -0.012),
    (0.880, 0.064, -0.040, -0.013), (0.900, 0.065, -0.039, -0.018), (0.950, 0.067, -0.038, -0.018),
    (0.983, 0.070, -0.037, -0.015), (1.01, 0.071, -0.038, -0.013), (1.10, 0.073, -0.037, -0.009),
    (1.21, 0.079, -0.031, -0.008), (1.34, 0.087, -0.030, 0.009), (1.43, 0.092, -0.029, 0.019),
])


def photosphaere(bp_rp0, band: str = "w3") -> np.ndarray:
    """Erwartete Ks−W3 (band="w3") bzw. Ks−W4 (band="w4") der Sternoberfläche; NaN außerhalb B9V–K5V."""
    f = np.asarray(bp_rp0, float)
    x, ks_w1 = _TABELLE[:, 0], _TABELLE[:, 1]
    w1_wx = _TABELLE[:, 2] if band == "w3" else _TABELLE[:, 3]
    werte = np.interp(f, x, ks_w1 + w1_wx)
    return np.where(np.isfinite(f) & (f >= x[0]) & (f <= x[-1]), werte, np.nan)


def ueber_photosphaere(ks_wx, bp_rp0, fehler, band: str = "w3", n_sigma: float = 3.0) -> tuple[np.ndarray, np.ndarray]:
    """(Überschuss über die Tabellen-Photosphäre in mag, bestätigt?). Bestätigt, wenn der Überschuss mehr als
    n_sigma Messfehler beträgt; ohne Tabellenwert oder Fehler: NaN bzw. False."""
    ueber = np.asarray(ks_wx, float) - photosphaere(bp_rp0, band)
    f = np.asarray(fehler, float)
    bestaetigt = np.isfinite(ueber) & np.isfinite(f) & (f > 0) & (ueber > n_sigma * f)
    return ueber, bestaetigt
