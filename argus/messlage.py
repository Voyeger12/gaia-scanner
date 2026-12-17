"""Vergleichbare Sterne: gleiche Messlage. Sonst gelten Sterne als selten, bloß weil ihnen Messwerte fehlen."""

import numpy as np

from argus.merkmale import BEWERTET, MERKMALE

MINDESTENS = 1000   # kleinere Klassen geben keinen brauchbaren Rang (feinster Schritt 0,1 %)


def messlage(m: np.ndarray) -> np.ndarray:
    """Klasse je Stern: welche Messungen fehlen, wie schwach er ist und ob dicht daneben eine zweite Quelle steht."""
    fehlt = [np.isnan(m[:, BEWERTET.index(x)]) for x in ("bp_rp", "g_ks", "g_w1", "lg_ruwe", "g_w3")]
    g = m[:, MERKMALE.index("g_mag")]
    nachbar = np.nan_to_num(m[:, MERKMALE.index("nachbar")], nan=99) < 5
    klasse = sum(f.astype(int) << i for i, f in enumerate(fehlt))
    return klasse * 12 + np.digitize(g, [10, 13, 16, 18, 19.5]) * 2 + nachbar


def rang_in_klasse(werte: np.ndarray, klasse: np.ndarray) -> np.ndarray:
    """Anteil der Sterne gleicher Messlage, die mindestens so einsam sind (klein = selten). NaN: zu wenige zum Vergleichen."""
    aus = np.full(len(werte), np.nan)
    reihe = np.lexsort((werte, klasse))
    k = klasse[reihe]
    grenzen = np.flatnonzero(np.r_[True, k[1:] != k[:-1], True])
    for a, b in zip(grenzen[:-1], grenzen[1:]):
        if b - a >= MINDESTENS:
            w = werte[reihe[a:b]]
            aus[reihe[a:b]] = (b - a - np.searchsorted(w, w, "left")) / (b - a)
    return aus
