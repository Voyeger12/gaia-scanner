"""Seltenheit im Farben-Helligkeits-Diagramm: Wie viele ähnliche Sterne gibt es, und wie oft steht einer zufällig allein?

Eingabe überall: zwei Spalten (Farbe, Helligkeit) und die Halbachsen einer Ellipse. Reine Rechnung, keine Dateien, kein Netz.
"""

from __future__ import annotations

import numpy as np

from .parallel import verteile

WEITE = 1.5                  # Vergleichsgebiet: so viel mal größer als die Ellipse selbst (geprüft, siehe p_zufaellig_allein)
_GITTER = 180                # Zellen je Einheit von u; 180 · (1/WEITE²) ist eine ganze Zahl
_N_FALTUNG = 40              # bis zu so vielen Nachbarn wird gefaltet, darüber die Umkehrformel


def _sicher_dicht(punkte: np.ndarray, anzahl: int) -> tuple[np.ndarray, np.ndarray]:
    """(steht sicher mit mehr als 'anzahl' anderen im Abstand 1?, so viele sind es mindestens). Gitter mit Zellen der Seite 0,7: Zwei Punkte
    derselben Zelle sind höchstens 0,99 auseinander, alle anderen in der Zelle sind also Nachbarn."""
    zelle = np.floor(punkte / 0.7).astype(np.int64)
    _, nummer, zahl = np.unique(zelle, axis=0, return_inverse=True, return_counts=True)
    mindestens = zahl[nummer.ravel()] - 1
    return mindestens > anzahl, mindestens


def nachbarn_im_diagramm(farbe, hell, farb_radius: float, hell_radius: float, genau_bis: int | None = None) -> np.ndarray:
    """Wie viele ANDERE Sterne liegen im Diagramm in einer Ellipse um jeden Stern?

    Ellipse: (ΔFarbe/farb_radius)² + (ΔHelligkeit/hell_radius)² ≤ 1. Gezählt mit einem k-d-Baum
    (scipy.spatial.cKDTree). Ohne Werte: −1.
    genau_bis: Stehen sicher mehr als so viele dort, genügt eine Untergrenze (> genau_bis) statt der genauen Zahl – das spart bei
    Millionen Sternen den größten Teil der Zeit; alle kleineren Zahlen bleiben genau.
    """
    from scipy.spatial import cKDTree
    f, h = np.asarray(farbe, float), np.asarray(hell, float)
    ok = np.isfinite(f) & np.isfinite(h)
    ergebnis = np.full(len(f), -1, dtype=np.int64)
    if ok.sum() == 0:
        return ergebnis
    punkte = np.column_stack([f[ok] / farb_radius, h[ok] / hell_radius])
    baum = cKDTree(punkte)
    dicht, zahl = _sicher_dicht(punkte, genau_bis) if genau_bis is not None else (np.zeros(len(punkte), bool), np.zeros(len(punkte), np.int64))
    if not dicht.all():
        zahl[~dicht] = baum.query_ball_point(punkte[~dicht], r=1.0, return_length=True, workers=-1) - 1     # sich selbst nicht zählen
    ergebnis[ok] = zahl
    return ergebnis


def _durch_faltung(zahl: np.ndarray, summe: np.ndarray, innen_anteil: float, k: int) -> np.ndarray:
    """P(weniger als k innen | zahl, summe) für kleine Anzahlen: Verteilung der Summe durch Falten. Es werden nur positive Zahlen
    addiert, darum bleibt das Ergebnis auch für sehr unwahrscheinliche Summen genau."""
    from scipy.special import comb
    m = int(round(_GITTER * innen_anteil))
    innen = np.r_[np.ones(m), np.zeros(_GITTER - m)] / _GITTER
    aussen = np.r_[np.zeros(m), np.ones(_GITTER - m)] / _GITTER
    n_max = int(zahl.max())
    potenz = {"innen": [np.ones(1)], "aussen": [np.ones(1)], "ganz": [np.ones(1)]}
    for name, stufe, wie_oft in (("innen", innen, k), ("aussen", aussen, n_max), ("ganz", innen + aussen, n_max)):
        for _ in range(wie_oft):
            potenz[name].append(np.convolve(potenz[name][-1], stufe))
    p = np.ones(len(zahl))                                        # weniger als k Nachbarn insgesamt: sicher
    for n in np.unique(zahl[zahl >= k]).astype(int):
        wahl = zahl == n
        zaehler = np.zeros(len(potenz["ganz"][n]))
        for j in range(k):
            teil = comb(n, j) * np.convolve(potenz["innen"][j], potenz["aussen"][n - j])
            zaehler[:len(teil)] += teil
        stelle = summe[wahl] * _GITTER - n / 2                     # Zelle i steht für die Summe i + n/2 (Zellmitten)
        gitter = np.arange(len(zaehler))
        p[wahl] = np.interp(stelle, gitter, zaehler) / np.interp(stelle, gitter, potenz["ganz"][n])
    return p


def _durch_umkehrung(zahl: np.ndarray, summe: np.ndarray, innen_anteil: float, k: int, knoten: int = 128) -> np.ndarray:
    """Dasselbe für größere Anzahlen: Umkehrung der charakteristischen Funktion. Vorher wird die Verteilung exponentiell so gekippt,
    dass die gemessene Summe ihr Mittelwert ist – das ändert den Quotienten nicht, vermeidet aber winzige Zwischenwerte."""
    from scipy.special import comb
    kipp = np.linspace(-200.0, 200.0, 40_001)
    kipp[20_000] = 1e-9
    mittel = 1.0 / -np.expm1(-kipp) - 1.0 / kipp
    mittel[20_000] = 0.5
    t0 = np.interp(summe / zahl, mittel, kipp)
    flach = np.abs(t0) < 1e-3
    streuung2 = np.where(flach, 1.0 / 12.0, 1.0 / np.where(flach, 1.0, t0) ** 2 - 1.0 / (4.0 * np.sinh(np.where(flach, 1.0, t0) / 2.0) ** 2))
    x, gewicht = np.polynomial.legendre.leggauss(knoten)
    t = (x + 1.0) * 6.0 / np.sqrt(streuung2 * zahl)[:, None]       # bis 12 Streuungen: danach ist der Integrand < 1e-31
    s = t0[:, None] + 1j * t
    schutz = np.maximum(t0, 0.0)[:, None]                          # gemeinsamer Faktor gegen Überlauf, kürzt sich heraus
    innen = (np.exp(s * innen_anteil - schutz) - np.exp(-schutz)) / s
    aussen = (np.exp(s - schutz) - np.exp(s * innen_anteil - schutz)) / s
    t0_sicher = np.where(np.abs(t0) < 1e-9, 1e-9, t0)
    norm = ((np.exp(t0_sicher - schutz[:, 0]) - np.exp(-schutz[:, 0])) / t0_sicher)[:, None]
    phase, n = np.exp(-1j * t * summe[:, None]), zahl[:, None]
    nenner = (np.exp(n * np.log((innen + aussen) / norm)) * phase * gewicht).real.sum(axis=1)
    zaehler = sum(comb(zahl, j)[:, None] * (innen / norm) ** j * np.exp((n - j) * np.log(aussen / norm)) for j in range(k))
    return np.clip((zaehler * phase * gewicht).real.sum(axis=1) / nenner, 0.0, 1.0)


def weniger_als_k_innen(zahl, summe, innen_anteil: float, k: int) -> np.ndarray:
    """Wie wahrscheinlich liegen von 'zahl' Nachbarn weniger als k im inneren Gebiet, wenn die Summe ihrer u bekannt ist?

    u = (Abstand / Radius des großen Gebiets)² liegt zwischen 0 und 1, innen heißt u < innen_anteil. Modell: Dichte ∝ exp(κ u) mit
    UNBEKANNTEM κ (das über die Richtungen gemittelte Dichtegefälle). Anzahl und Summe sind dafür suffizient: Sind sie gegeben,
    hängt die Verteilung der u nicht mehr von κ ab. Es wird also nichts geschätzt und eingesetzt."""
    zahl, summe = np.asarray(zahl, float), np.asarray(summe, float)
    p = np.ones(len(zahl))
    klein = zahl <= _N_FALTUNG
    if klein.any():
        p[klein] = _durch_faltung(zahl[klein], summe[klein], innen_anteil, k)
    gross = np.flatnonzero(~klein)
    for teil in np.array_split(gross, max(1, len(gross) // 4000)):      # in Portionen, sonst reicht der Speicher nicht
        if len(teil):
            p[teil] = _durch_umkehrung(zahl[teil], summe[teil], innen_anteil, k)
    return p


def p_zufaellig_allein(farbe, hell, farb_radius: float, hell_radius: float, k: int, max_zahl: int = 1500) -> np.ndarray:
    """Je Stern: Wahrscheinlichkeit, bei glatter Sternverteilung zufällig weniger als k Nachbarn in der Ellipse zu haben.

    Gerechnet aus Zahl und Abständen der Nachbarn in einer WEITE-mal so großen Ellipse (weniger_als_k_innen). Die Summe über alle
    Sterne ist der Erwartungswert der zufällig einsamen Sterne. Die Rechnung ist exakt, solange die Dichte im großen Gebiet
    einem Gefälle folgt; wie gut das stimmt, ist an 48 künstlichen Hauptreihen gemessen (Vorhersage − gefunden, Stern für Stern):
    k = 2: +7 ± 2 %, k = 4: −3 ± 1 %. Kleinere Gebiete enthalten kaum Information, größere passen schlechter (Weite 2, k = 4: −13 %).
    Früher wurde eine geschätzte Dichte eingesetzt; das ergab je nach Verfahren 58 % zu wenig oder 24 % zu viel. Sterne mit mehr als max_zahl Nachbarn im großen Gebiet stehen sicher nicht allein (p = 0). Ohne Werte: NaN."""
    from scipy.spatial import cKDTree
    f, h = np.asarray(farbe, float), np.asarray(hell, float)
    ok = np.isfinite(f) & np.isfinite(h)
    ergebnis = np.full(len(f), np.nan)
    if not ok.any():
        return ergebnis
    punkte = np.column_stack([f[ok] / farb_radius, h[ok] / hell_radius])
    baum = cKDTree(punkte)
    dicht, zahl = _sicher_dicht(punkte, max_zahl)                 # mehr als max_zahl schon im kleinen Gebiet -> erst recht im großen
    if not dicht.all():
        zahl[~dicht] = baum.query_ball_point(punkte[~dicht], r=WEITE, return_length=True, workers=-1) - 1
    p = np.zeros(len(punkte))
    wenige = np.flatnonzero(zahl <= max_zahl)

    def rechne(teil: np.ndarray) -> np.ndarray:
        nachbarn = baum.query_ball_point(punkte[teil], r=WEITE)
        stern = np.repeat(np.arange(len(teil)), [len(nb) for nb in nachbarn])
        abstand2 = ((punkte[np.concatenate(nachbarn).astype(np.int64)] - punkte[teil][stern]) ** 2).sum(axis=1)
        summe = np.bincount(stern, weights=abstand2, minlength=len(teil))
        return weniger_als_k_innen(zahl[teil], summe / WEITE ** 2, 1.0 / WEITE ** 2, k)
    teile = [wenige[start:start + 5000] for start in range(0, len(wenige), 5000)]
    for teil, ergebnis_teil in zip(teile, verteile(rechne, teile), strict=True):
        p[teil] = ergebnis_teil
    ergebnis[ok] = p
    return ergebnis
