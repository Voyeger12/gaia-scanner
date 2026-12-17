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


def kontextgrenzen(lernsterne: np.ndarray) -> np.ndarray:
    """Bereich der Begleitwerte, den die Lernsterne abdecken (0,01 % bis 99,99 %)."""
    return np.nanquantile(lernsterne[:, len(BEWERTET):], [0.0001, 0.9999], axis=0)


def beurteilbar(m: np.ndarray, grenzen: np.ndarray) -> dict[str, np.ndarray]:
    """Je Frage: Darf Argus hier ein Urteil abgeben? Sonst lautet die Antwort "nicht beurteilbar", nicht "gewöhnlich".

    Voraussetzung für alle: Begleitwerte im gelernten Bereich, BP−RP und mindestens drei Infrarotfarben gemessen. Die
    Entfernung (bis 250 pc) ist schon durch die Auswahl des Katalogs erfüllt."""
    da = lambda *namen: np.isfinite(m[:, [BEWERTET.index(x) for x in namen]])  # noqa: E731
    k = m[:, len(BEWERTET):]
    bekannt = ~((k < grenzen[0]) | (k > grenzen[1])).any(1)
    grund = bekannt & da("bp_rp")[:, 0] & (da("g_j", "g_h", "g_ks", "g_w1", "g_w2").sum(1) >= 3)
    return {"Staub": grund & da("g_w3", "g_w4").any(1), "Infrarot": grund, "Licht": grund & da("abs_g")[:, 0],
            "Bewegung": grund & da("lg_ruwe", "lg_rauschen", "lg_tempo").any(1), "Seltenheit": grund}
