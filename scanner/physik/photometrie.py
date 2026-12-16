"""Helligkeit und Farbe."""

from __future__ import annotations

import numpy as np
import pandas as pd


def absolute_helligkeit(scheinbare_mag, parallaxe_mas):
    """Absolute Helligkeit M = m + 5*log10(Parallaxe[mas] / 100).

    Das ist die Helligkeit, die der Stern in 10 pc Entfernung hätte.
    Nur so kann man Sterne in unterschiedlicher Entfernung fair vergleichen.
    """
    m = np.asarray(scheinbare_mag, dtype=float)
    p = np.asarray(parallaxe_mas, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(p > 0, m + 5.0 * np.log10(p / 100.0), np.nan)


def hoehe_ueber_hauptreihe(farbe, hell, ausschliessen=None, fenster: int = 801, min_sterne: int = 50) -> np.ndarray:
    """Abstand zum Kamm der Hauptreihe in mag (negativ = HELLER als normal, also darüber).

    Der Kamm ist der gleitende Median der absoluten Helligkeit über die 'fenster' farbähnlichsten Sterne –
    in der Sonnenumgebung sind das fast nur Hauptreihensterne. Ein Doppelstern aus zwei gleichen Sternen
    steht 0,75 mag darüber (doppeltes Licht); ein dunkler Begleiter verschiebt den Stern gar nicht.
    ausschliessen: Sterne, die den Kamm nicht mitbestimmen (z. B. Weiße Zwerge). Ohne Werte: NaN.
    """
    f, h = np.asarray(farbe, float), np.asarray(hell, float)
    nutzen = np.isfinite(f) & np.isfinite(h)
    if ausschliessen is not None:
        nutzen &= ~np.asarray(ausschliessen, bool)
    ergebnis = np.full(len(f), np.nan)
    if nutzen.sum() < min_sterne:
        return ergebnis
    reihenfolge = np.argsort(f[nutzen], kind="stable")
    ff, hh = f[nutzen][reihenfolge], h[nutzen][reihenfolge]
    kamm = pd.Series(hh).rolling(int(min(fenster, len(hh))), center=True, min_periods=1).median().to_numpy()
    gueltig = np.isfinite(f) & np.isfinite(h)
    ergebnis[gueltig] = h[gueltig] - np.interp(f[gueltig], ff, kamm)
    return ergebnis


def farbguete_c_stern(bp_rp_excess_factor, bp_rp, g_mag) -> tuple[np.ndarray, np.ndarray]:
    """Güte der Gaia-Farbe BP−RP nach Riello et al. (2021, A&A 649, A3, Gl. 6 und 18).

    BP und RP messen in einem 3,5 × 2,1″ großen Fenster; Licht von Nachbarn oder Hintergrund landet mit
    darin. Der "excess factor" C vergleicht die Summe BP+RP mit G; C* ist C ohne seinen normalen
    Farbverlauf. |C*| deutlich über σ_C*(G) heißt: Farbe verfälscht – der Stern sitzt im HR-Diagramm
    an der falschen Stelle (typisch: lichtschwache rote Sterne erscheinen "unter der Hauptreihe").
    Rückgabe: (C*, σ_C*). Fehlende Werte -> NaN.
    """
    c = np.asarray(bp_rp_excess_factor, float)
    x = np.asarray(bp_rp, float)
    g = np.asarray(g_mag, float)
    korrektur = np.where(x < 0.5, 1.154360 + 0.033772 * x + 0.032277 * x ** 2,
                         np.where(x < 4.0, 1.162004 + 0.011464 * x + 0.049255 * x ** 2 - 0.005879 * x ** 3,
                                  1.057572 + 0.140537 * x))
    sigma = 0.0059898 + 8.817481e-12 * g ** 7.618399
    return c - korrektur, sigma
