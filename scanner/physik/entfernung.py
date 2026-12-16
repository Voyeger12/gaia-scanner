"""Entfernung aus der Parallaxe: Vorwissen, Nullpunkt, Ziehungen innerhalb der Fehler."""

from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from .grundlagen import distanz_pc


# Skalenlänge des Entfernungs-Vorwissens: Sterndichte fällt exponentiell mit der Entfernung
# (Astraatmadja & Bailer-Jones 2016: L = 1,35 kpc). Für nahe Sterne ist der genaue Wert fast egal.
ENTFERNUNG_SKALENLAENGE_PC = 1350.0
PORTION = 5000                              # Sterne je Rechenschritt (je 400 Stützstellen)


def _entfernungs_verteilung(plx: np.ndarray, fehler: np.ndarray, skala_pc: float,
                            punkte: int = 400) -> tuple[np.ndarray, np.ndarray]:
    """Gitter ln(r) und aufsummierte A-posteriori-Verteilung je Stern (beide Form: Sterne × punkte)."""
    grenze = 30.0 * skala_pc
    nah = np.minimum(1000.0 / np.maximum(plx + 8 * fehler, fehler), 0.01 * skala_pc * np.where(plx > 0, np.inf, 1.0))
    fern = np.where(plx - 8 * fehler > 1000.0 / grenze, 1000.0 / np.maximum(plx - 8 * fehler, 1e-12), grenze)
    fern = np.maximum(fern, nah * 1.0001)
    ln_r = np.log(nah)[:, None] + (np.log(fern) - np.log(nah))[:, None] * np.linspace(0.0, 1.0, punkte)
    r = np.exp(ln_r)
    # Messung (Gauß in der Parallaxe) × Vorwissen r² e^(−r/L) × r (weil das Gitter in ln r läuft)
    ln_p = -0.5 * ((plx[:, None] - 1000.0 / r) / fehler[:, None]) ** 2 + 3.0 * ln_r - r / skala_pc
    p = np.exp(ln_p - ln_p.max(axis=1, keepdims=True))
    summe = np.concatenate([np.zeros((len(plx), 1)), np.cumsum((p[:, 1:] + p[:, :-1]) / 2.0, axis=1)], axis=1)
    return ln_r, summe / summe[:, -1:]


def entfernung_posterior(parallaxe_mas, fehler_mas, anteile=(0.5, 0.16, 0.84),
                         skala_pc: float = ENTFERNUNG_SKALENLAENGE_PC) -> np.ndarray:
    """Entfernung (pc) aus Parallaxe UND Vorwissen statt 1000/Parallaxe (Bailer-Jones 2015; 2021).

    1000/Parallaxe ist ab etwa 10 % Fehler verzerrt: Eine Kugelschale weiter außen enthält mehr Sterne als eine
    weiter innen, also ist ein gemessener Stern eher etwas weiter weg als es die Messung allein sagt.
    Vorwissen: P(r) ∝ r² · exp(−r/L). Bei genauer Messung kommt praktisch 1000/Parallaxe heraus, deshalb gilt
    EIN Verfahren für alle Sterne (keine Schwelle). Die Parallaxe muss schon vom Nullpunkt befreit sein.

    anteile: gewünschte Anteile der Verteilung, Standard Median und 16 %/84 % (wie Bailer-Jones et al. 2021).
    Rückgabe: Form (Sterne, Anteile). Ohne Fehlerangabe: 1000/Parallaxe (NaN, wenn die nicht positiv ist).
    """
    plx = np.atleast_1d(np.asarray(parallaxe_mas, float)).reshape(-1)
    fehler = np.broadcast_to(np.asarray(fehler_mas, float).reshape(-1), plx.shape)
    anteile = np.asarray(anteile, float)
    aus = np.repeat(distanz_pc(plx)[:, None], len(anteile), axis=1)
    # sehr kleine Fehler: Gitter unnötig; jenseits der Gittergrenze (40 kpc) bleibt es bei 1000/Parallaxe
    nutzbar = np.flatnonzero(np.isfinite(plx) & np.isfinite(fehler) & (fehler > 0)
                             & ~(plx - 8 * np.nan_to_num(fehler) > 1e5))

    def rechne(i: np.ndarray) -> None:
        ln_r, summe = _entfernungs_verteilung(plx[i], fehler[i], skala_pc)
        zeile = np.arange(len(i))
        for k, anteil in enumerate(anteile):
            j = np.clip((summe < anteil).sum(axis=1), 1, summe.shape[1] - 1)
            s0, s1 = summe[zeile, j - 1], summe[zeile, j]
            f = np.clip((anteil - s0) / np.maximum(s1 - s0, 1e-300), 0.0, 1.0)
            aus[i, k] = np.exp(ln_r[zeile, j - 1] + f * (ln_r[zeile, j] - ln_r[zeile, j - 1]))

    # In Portionen, sonst reicht der Speicher nicht; auf mehreren Kernen (numpy gibt sie frei). Jede Portion schreibt nur ihre Zeilen
    teile = [nutzbar[s:s + PORTION] for s in range(0, len(nutzbar), PORTION)]
    if len(teile) > 1:
        with ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
            list(pool.map(rechne, teile))
    elif teile:
        rechne(teile[0])
    return aus


def wirksame_parallaxe(parallaxe_mas, fehler_mas) -> np.ndarray:
    """1000 / (Median der Entfernung): damit rechnen Helligkeit und Tempo mit derselben Entfernung wie die Karte."""
    return 1000.0 / entfernung_posterior(parallaxe_mas, fehler_mas, (0.5,))[:, 0]


def ziehe_entfernungen(parallaxe_mas, fehler_mas, z: np.ndarray,
                       skala_pc: float = ENTFERNUNG_SKALENLAENGE_PC) -> np.ndarray:
    """Mögliche wahre Entfernungen je Stern. z: Standardnormal-Zahlen (Sterne, n); großes z = große Parallaxe,
    also kleine Entfernung. Ohne Fehlerangabe immer 1000/Parallaxe."""
    from scipy.special import ndtr
    plx = np.asarray(parallaxe_mas, float).reshape(-1)
    fehler = np.asarray(fehler_mas, float).reshape(-1)
    z = np.asarray(z, float)
    aus = np.repeat(distanz_pc(plx)[:, None], z.shape[1], axis=1)
    nutzbar = np.flatnonzero(np.isfinite(plx) & np.isfinite(fehler) & (fehler > 0))
    for start in range(0, len(nutzbar), 20_000):
        i = nutzbar[start:start + 20_000]
        ln_r, summe = _entfernungs_verteilung(plx[i], fehler[i], skala_pc)
        for zeile, stern in enumerate(i):
            aus[stern] = np.exp(np.interp(ndtr(-z[stern]), summe[zeile], ln_r[zeile]))
    return aus


# ---------------------------------------------------------------- Parallaxen-Nullpunkt je Stern
def nullpunkt_je_stern(g_mag, nu_eff, pseudocolour, ecl_lat, params_solved, pauschal_mas: float) -> np.ndarray:
    """Parallaxen-Nullpunkt (mas) je Stern nach Lindegren et al. (2021, A&A 649, A4) – offizielles Paket
    gaiadr3-zeropoint. Hängt von Helligkeit, Farbe (nu_eff bzw. pseudocolour) und ekliptischer Breite ab.
    Außerhalb des Gültigkeitsbereichs (6 < G < 21, Farben in den Grenzen der Kalibrierung) oder ohne Werte:
    der Pauschalwert. Korrigiert wird wie überall: Parallaxe_korrigiert = Parallaxe − Nullpunkt."""
    from zero_point import zpt
    g = np.asarray(g_mag, float)
    ergebnis = np.full(len(g), float(pauschal_mas))
    p = np.asarray(params_solved, float)
    ok = np.isfinite(g) & np.isfinite(np.asarray(ecl_lat, float)) & np.isin(p, [31, 95])
    if ok.any():
        zpt.load_tables()
        werte = zpt.get_zpt(g[ok], np.asarray(nu_eff, float)[ok], np.asarray(pseudocolour, float)[ok],
                            np.asarray(ecl_lat, float)[ok], p[ok].astype(int), _warnings=False)
        ergebnis[ok] = np.where(np.isfinite(werte), werte, float(pauschal_mas))
    return ergebnis
