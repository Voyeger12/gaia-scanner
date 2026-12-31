"""Wie oft liegt zufällig eine Galaxie hinter einem Stern und täuscht einen Infrarot-Überschuss vor?

WISE sieht unscharf (W3: 6,5″, W4: 12″). Liegt im selben Bildpunkt eine ferne, staubige Galaxie, zählt ihr Licht zum Stern.
Genau das fand das James-Webb-Teleskop bei zwei Dyson-Sphären-Kandidaten von Project Hephaistos (siehe literatur.py).

Rechnung:
  1. Wie hell müsste die Galaxie sein, um den Überschuss allein zu erklären? (noetige_helligkeit)
  2. Wie viele so helle rote Quellen gibt es je Quadratgrad? Gezählt in AllWISE, nicht aus einem Modell:
     - Galaxien: Felder um den nördlichen Ekliptikpol. Dort hat WISE rund 75 statt 12 Aufnahmen je Ort, die Zählung reicht
       bis W3 = 13. Das ist nötig: Fast alle in Frage kommenden Galaxien liegen bei W3 = 11,5 bis 13. Bei normaler Belichtung
       täuscht das Rauschen dort fast doppelt so viele Quellen vor (Eddington-Verzerrung).
     - Milchstraßenebene (|b| < 10°): zusätzlich Staubwolken und junge Sterne, örtlich sehr verschieden -> Gitter von 468
       Feldern. Zwischen den Gitterpunkten (10° in l) bleibt eine große Unsicherheit, gemessen durch Vorhersage jedes
       Feldes aus seinen Nachbarn ("ebene" in unsicherheit()).
  3. Wie viele davon liegen im Schnitt so nah am Stern, dass WISE sie nicht trennt? Eine Quelle im Abstand r trägt zur Messung
     am Ort des Sterns nur den Anteil exp(−r²/4σ²) bei und muss darum heller sein. Ab welchem Abstand AllWISE zwei Quellen
     trennt, ist an 81 070 Sternen gemessen ("verschmolzen" in der Datei).
  4. Für EINEN Stern ist das Ergebnis winzig. Geprüft werden aber Zehntausende – darum die Summe über alle Sterne: So viele
     Treffer sind durch Zufall zu erwarten. Das Messrauschen ist dabei eingerechnet (es hebt knappe Fälle über die Schwelle).

Was die Rechnung nicht weiß: Galaxien häufen sich; je Stern gilt der Mittelwert des Himmels. W2 − W3 > 1,5 lässt staubarme
Galaxien weg (sie tragen bei 12 µm wenig bei). Die Bildform ist als Gauß-Kurve angenähert.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from .parallel import verteile

DATEI = Path(__file__).parent / "tabellen" / "hintergrund_dichte.json"
BILDPUNKT_FWHM = {"w3": 6.5, "w4": 12.0}       # Unschärfe in Bogensekunden (AllWISE Explanatory Supplement)
EBENE_GRAD = 10.0                              # näher an der Milchstraßenebene gilt das örtliche Gitter
_R = np.linspace(0.0, 30.0, 601)               # Abstände für die Summe über den Bildpunkt (″)


@lru_cache(maxsize=1)
def _tabelle() -> dict:
    return json.loads(DATEI.read_text(encoding="utf-8"))


def galaxien_je_quadratgrad(band: str, mag) -> np.ndarray:
    """Galaxien heller als 'mag' je Quadratgrad. Zwischen den Stufen linear in log10; außerhalb mit der Steigung der beiden
    äußersten Stufen (hell: kaum Quellen, schwach: jenseits W3 = 13 – wie viel davon abhängt, sagt unsicherheit())."""
    t = _tabelle()["galaxien"][band]
    stufen, log_n = np.array(t["mag"], float), np.log10(np.array(t["je_quadratgrad"], float))
    m = np.asarray(mag, float)
    wert = np.interp(m, stufen, log_n)
    unten, oben = (log_n[1] - log_n[0]) / (stufen[1] - stufen[0]), (log_n[-1] - log_n[-2]) / (stufen[-1] - stufen[-2])
    return 10.0 ** (wert + np.where(m < stufen[0], (m - stufen[0]) * unten, np.where(m > stufen[-1], (m - stufen[-1]) * oben, 0.0)))


def ebene_je_quadratgrad(band: str, mag, l_grad, b_grad) -> np.ndarray:
    """ALLE roten Quellen (Galaxien + Milchstraße) heller als 'mag' je Quadratgrad nahe der Ebene, örtlich aus dem Gitter.

    Zwischen den Gitterpunkten linear in der Anzahl (nur so stimmt der Erwartungswert; im Logarithmus gemittelt läge er zu
    niedrig), zwischen den Helligkeitsstufen linear in log10. Heller als die erste Stufe: Steigung 0,6 je mag. Schwächer als die
    letzte: nur noch Galaxien kommen dazu (schwächere Staubflecken sind nicht gemessen; gebraucht werden dort fast nur hellere
    Quellen). Zwischen der äußersten Gitterbreite und 10° geht der Wert stufenlos in die reine Galaxienzahl über."""
    m, lo, b = np.broadcast_arrays(*(np.atleast_1d(np.asarray(v, float)) for v in (mag, l_grad, b_grad)))
    return _ebene_bei(band, m, *_ebene_ort(band, lo, b))


def _ebene_ort(band: str, lo: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Der Teil, der nur vom Ort abhängt: log10 der Quellen je Helligkeitsstufe (Form Ort × Stufe) und der Anteil der Ebene (0 bis 1)."""
    g = _tabelle()["ebene"]
    laengen, breiten = np.array(g["l"], float), np.array(g["b"], float)
    werte = np.array(g[band]["je_quadratgrad"], float)                    # [l][b][Stufe]
    i = (lo % 360.0) / (360.0 / len(laengen))                              # l läuft im Kreis
    i0 = np.floor(i).astype(int) % len(laengen); i1 = (i0 + 1) % len(laengen); fi = (i - np.floor(i))[..., None]
    j = np.interp(b, breiten, np.arange(len(breiten)))
    j0 = np.minimum(np.floor(j).astype(int), len(breiten) - 2); fj = (j - j0)[..., None]
    je_stufe = np.log10((werte[i0, j0] * (1 - fi) + werte[i1, j0] * fi) * (1 - fj) + (werte[i0, j0 + 1] * (1 - fi) + werte[i1, j0 + 1] * fi) * fj)
    return je_stufe, np.clip((EBENE_GRAD - np.abs(b)) / (EBENE_GRAD - np.max(np.abs(breiten))), 0.0, 1.0)


def _ebene_bei(band: str, m, je_stufe: np.ndarray, anteil: np.ndarray) -> np.ndarray:
    """Quellen heller als m je Quadratgrad. m: eine Helligkeit für alle Orte (schnell) oder eine je Ort."""
    stufen = np.array(_tabelle()["ebene"][band]["mag"], float)
    k = np.clip(np.searchsorted(stufen, m) - 1, 0, len(stufen) - 2)
    a, z = ((je_stufe[..., k + d] if np.ndim(m) == 0 else np.take_along_axis(je_stufe, (k + d)[..., None], -1)[..., 0]) for d in (0, 1))
    lage = np.clip((m - stufen[k]) / (stufen[k + 1] - stufen[k]), 0.0, 1.0)
    ort = 10.0 ** (a * (1 - lage) + z * lage + np.minimum(m - stufen[0], 0.0) * 0.6)
    gal = galaxien_je_quadratgrad(band, m)
    ort = ort + np.where(m > stufen[-1], gal - galaxien_je_quadratgrad(band, stufen[-1]), 0.0)
    return ort * anteil + gal * (1 - anteil)


def _ringe(band: str) -> tuple[np.ndarray, np.ndarray]:
    """(Verlust in mag, Fläche in Quadratgrad) je schmalem Ring um den Stern."""
    sigma = BILDPUNKT_FWHM[band] / 2.3548
    r = 0.5 * (_R[1:] + _R[:-1])
    v = _tabelle()["verschmolzen"]
    anteil = np.interp(r, v["abstand"], v["anteil"])
    verlust = 2.5 * np.log10(np.e) * r ** 2 / (4.0 * sigma ** 2)
    return verlust, np.pi * (_R[1:] ** 2 - _R[:-1] ** 2) / 3600.0 ** 2 * anteil


@lru_cache(maxsize=4)
def _wirksam(band: str) -> tuple[np.ndarray, np.ndarray]:
    """Mittlere Zahl störender Galaxien je Stern für eine feine Reihe nötiger Helligkeiten (log10), einmal ausgerechnet."""
    m = np.arange(0.0, 22.001, 0.02)
    verlust, flaeche = _ringe(band)
    return m, np.log10(np.array([np.sum(galaxien_je_quadratgrad(band, x - verlust) * flaeche) for x in m]))


def _ebene_je_stern(band: str, noetig, je_stufe: np.ndarray, anteil: np.ndarray) -> np.ndarray:
    """Wie zahl_je_stern für Sterne in der Ebene; der Ort ist schon ausgewertet (_ebene_ort)."""
    verlust, flaeche = _ringe(band)
    # die Verluste in 24 gleich großen Flächenstufen zusammenfassen (sonst 600 Ringe je Stern)
    summe = np.zeros(len(anteil))
    for teil in np.array_split(np.arange(len(flaeche)), 24):
        f = flaeche[teil].sum()
        if f > 0:
            mittel = -2.5 * np.log10(np.sum(flaeche[teil] * 10.0 ** (-0.4 * verlust[teil])) / f)
            summe = summe + f * _ebene_bei(band, noetig - mittel, je_stufe, anteil)
    return summe


def zahl_je_stern(band: str, noetig_mag, l_grad, b_grad) -> np.ndarray:
    """So viele Quellen, die den Überschuss erklären könnten, liegen im Schnitt im Bildpunkt eines Sterns."""
    n, lo, b = np.broadcast_arrays(*(np.atleast_1d(np.asarray(v, float)) for v in (noetig_mag, l_grad, b_grad)))
    stufen, log_zahl = _wirksam(band)
    zahl = 10.0 ** np.interp(n, stufen, log_zahl, left=-30.0)
    ebene = np.isfinite(n) & (np.abs(b) < EBENE_GRAD)
    if ebene.any():
        zahl[ebene] = _ebene_je_stern(band, n[ebene], *_ebene_ort(band, lo[ebene], b[ebene]))
    return np.where(np.isfinite(n), zahl, np.nan)


def zahl_im_feld(band: str, mag, l_grad, b_grad) -> np.ndarray:
    """Für jede Helligkeit in mag: Summe von zahl_je_stern über ALLE Orte. Abseits der Ebene hängt die Zahl nicht vom Ort ab, in der Ebene wird
    der Ort nur einmal ausgewertet."""
    lo, b = np.asarray(l_grad, float), np.asarray(b_grad, float)
    ebene = np.abs(b) < EBENE_GRAD
    stufen, log_zahl = _wirksam(band)
    ort = _ebene_ort(band, lo[ebene], b[ebene]) if ebene.any() else None
    frei = int((~ebene & np.isfinite(b)).sum())

    def summe(m: float) -> float:
        n = frei * 10.0 ** float(np.interp(m, stufen, log_zahl, left=-30.0))
        return n + (float(_ebene_je_stern(band, m, *ort).sum()) if ort is not None else 0.0)
    return np.array(verteile(summe, np.atleast_1d(np.asarray(mag, float))))


def noetige_helligkeit(ohne_galaxie_mag, ueberschuss_mag) -> np.ndarray:
    """Helligkeit (mag) der Quelle, die einen Stern der Helligkeit 'ohne_galaxie_mag' um 'ueberschuss_mag' heller macht.
    Achtung: gemeint ist die ERWARTETE Helligkeit des Sterns, nicht die gemessene (sie enthält die Galaxie schon)."""
    x = np.asarray(ueberschuss_mag, float)
    x = np.where(x > 0, x, np.nan)
    return np.asarray(ohne_galaxie_mag, float) - 2.5 * np.log10(10.0 ** (0.4 * x) - 1.0)


def zufall(band: str, ohne_galaxie_mag, ueberschuss_mag, l_grad, b_grad) -> np.ndarray:
    """Wahrscheinlichkeit, dass bei EINEM Stern zufällig eine Quelle im Bildpunkt liegt, die den Überschuss erklärt."""
    return -np.expm1(-zahl_je_stern(band, noetige_helligkeit(ohne_galaxie_mag, ueberschuss_mag), l_grad, b_grad))


# Stützstellen und Gewichte, um über normalverteiltes Rauschen zu mitteln (Gauß-Hermite)
_KNOTEN, _GEWICHTE = np.polynomial.hermite_e.hermegauss(11)
_GEWICHTE = _GEWICHTE / _GEWICHTE.sum()


def _zusammengefasst(m, s, schritt_mag: float = 0.02, schritt_sigma: float = 0.02):
    """Sterne mit fast gleicher Helligkeit und Streuung zusammenfassen: (mittleres m, mittleres s, Anzahl) je Gruppe.
    Nur für Sterne abseits der Ebene (dort hängt die Rechnung nicht vom Ort ab). Spart bei Millionen Sternen Minuten."""
    k = np.stack([np.floor(m / schritt_mag), np.floor(np.log(s) / schritt_sigma)]).astype(np.int64)
    _, gruppe, anzahl = np.unique(k, axis=1, return_inverse=True, return_counts=True)
    gruppe = gruppe.ravel()
    return np.bincount(gruppe, weights=m) / anzahl, np.bincount(gruppe, weights=s) / anzahl, anzahl.astype(float)


def _ortstabelle(band: str, l_grad, b_grad) -> tuple[np.ndarray, np.ndarray]:
    """Für Sterne in der Ebene: log10 der störenden Quellen je Stern auf einem Raster nötiger Helligkeiten, einmal gerechnet."""
    raster = np.arange(0.0, 18.01, 0.25)
    ort = _ebene_ort(band, np.asarray(l_grad, float), np.asarray(b_grad, float))             # einmal je Stern statt 1 752-mal
    return raster, np.log10(np.stack(verteile(lambda r: _ebene_je_stern(band, r, *ort), raster), axis=1))


def erwartete_faelle(band: str, ohne_galaxie_mag, sigma_mag, l_grad, b_grad, schwelle_sigma: float, ueberschuss_mag) -> np.ndarray:
    """Für jeden Wert x in 'ueberschuss_mag': Bei wie vielen der geprüften Sterne führt eine zufällige Hintergrundquelle zu einem
    Treffer mit gemessenem Überschuss >= x? Gemeldet wird ab schwelle_sigma · sigma_mag (je Stern). Mit Messrauschen:
    gemessen = Galaxie + Rauschen, also Summe über alle Rauschwerte n von P(Galaxie allein >= Schwelle − n)."""
    m, s, lo, b = (np.atleast_1d(np.asarray(v, float)) for v in (ohne_galaxie_mag, sigma_mag, l_grad, b_grad))
    ok = np.isfinite(m) & np.isfinite(s) & np.isfinite(lo) & np.isfinite(b) & (s > 0)
    m, s, lo, b = m[ok], s[ok], lo[ok], b[ok]
    ebene = np.abs(b) < EBENE_GRAD
    frei = _zusammengefasst(m[~ebene], s[~ebene])
    stufen, log_zahl = _wirksam(band)
    raster, tabelle = _ortstabelle(band, lo[ebene], b[ebene]) if ebene.any() else (np.zeros(2), np.zeros((0, 2)))
    zeile = np.arange(len(tabelle))

    def summe(x: float, n: float) -> float:
        aus = 0.0
        for mag, sigma, gewicht, ort in ((frei[0], frei[1], frei[2], False), (m[ebene], s[ebene], 1.0, True)):
            if not len(mag):
                continue
            # Rauschen allein über der Schwelle (grenze − n·σ <= 0) ist kein Galaxien-Fall -> NaN -> zählt nicht
            noetig = noetige_helligkeit(mag, np.maximum(schwelle_sigma * sigma, x) - n * sigma)
            if ort:
                lage = np.clip((np.nan_to_num(noetig) - raster[0]) / (raster[1] - raster[0]), 0.0, len(raster) - 1.001)
                i = lage.astype(int)
                wert = tabelle[zeile, i] * (1 - (lage - i)) + tabelle[zeile, i + 1] * (lage - i)
                wert = np.where(np.isfinite(noetig), wert, -30.0)
            else:
                wert = np.interp(noetig, stufen, log_zahl, left=-30.0)
            aus += float(np.nansum(-np.expm1(-10.0 ** wert) * gewicht))
        return aus
    return np.array(verteile(lambda x: sum(g * summe(x, n) for n, g in zip(_KNOTEN, _GEWICHTE, strict=True)) if np.isfinite(x) else np.nan,
                             np.atleast_1d(np.asarray(ueberschuss_mag, float))))


def unsicherheit(band: str = "w3") -> float:
    """Relativer Fehler der erwarteten Zahl (1 σ). "w3"/"w4": Galaxienzählung (Streuung zwischen den Feldern, Reichweite schwacher
    Quellen) und Trennung naher Quellen; "ebene": örtliche Schwankung EINES Gitterfelds der Milchstraßenebene gegen die Vorhersage aus seinen Nachbarn – für eine
    Summe über viele Felder siehe gitterfeld()."""
    return float(_tabelle()["unsicherheit"][band])


def gitterfeld(l_grad, b_grad) -> np.ndarray:
    """Nummer des nächsten Gitterfelds. Sterne im selben Feld teilen sich dessen Abweichung, verschiedene Felder schwanken
    unabhängig: Der Fehler einer Summe ist die Wurzel aus der Summe der quadrierten Fehler JE FELD."""
    g = _tabelle()["ebene"]
    laengen, breiten = len(g["l"]), np.array(g["b"], float)
    i = np.round((np.asarray(l_grad, float) % 360.0) / (360.0 / laengen)).astype(int) % laengen
    j = np.abs(np.asarray(b_grad, float)[..., None] - breiten).argmin(-1)
    return i * len(breiten) + j


def versatz_rang(wise_abstand, w1_mag, stufe_mag: float = 0.5, min_sterne: int = 100) -> np.ndarray:
    """Anteil gleich heller Sterne, deren WISE-Quelle WEITER vom Stern weg liegt (0,01 = nur 1 % liegen weiter daneben).
    Ein auffälliger Versatz spricht für eine zweite Quelle daneben; ein normaler schließt sie nicht aus, denn den Ort bestimmt
    vor allem das kurzwellige Licht, und das kommt vom Stern."""
    a = pd.to_numeric(pd.Series(np.asarray(wise_abstand)), errors="coerce")
    klasse = np.floor(pd.to_numeric(pd.Series(np.asarray(w1_mag)), errors="coerce") / stufe_mag)
    gruppe = a.where(klasse.notna()).groupby(klasse)
    rang = (gruppe.rank(ascending=False, method="min") - 1) / gruppe.transform("count")
    return rang.where(gruppe.transform("count") >= min_sterne).to_numpy(float)
