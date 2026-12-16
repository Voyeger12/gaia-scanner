"""Infrarot-Überschuss bei Sternen, deren nackte Oberfläche WISE nicht sicher sieht.

Solche Sterne haben meist gar keine Messung. Haben sie eine, leuchtet etwas mit: Staub am Stern – oder eine fremde Quelle dahinter. Ein
Vergleich mit anderen gemessenen Sternen hilft hier nicht, denn die sind auf dieselbe Weise ausgewählt. Entschieden wird darum über die
Zahl: Wie viele fremde Quellen MINDESTENS dieser Helligkeit liegen zufällig hinter ALLEN schwachen Sternen, auch den nicht gemessenen?
Gemeldet wird nur, wo diese Zahl höchstens den Anteil schwach_max_zufall der gefundenen Fälle ausmacht. Sehr helle Überschüsse – etwa ein stark
verdunkelter Stern mit viel Abwärme – bleiben so erhalten, die vielen knappen nicht."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .. import hintergrund


def zufallsanteil(band: str, fremdlicht_mag, l_grad, b_grad, alle_l, alle_b) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Je Fall (Anteil, erwartete Zahl, gefundene Zahl) ab seiner Helligkeit. fremdlicht_mag: Helligkeit des überschüssigen Lichts.
    alle_l, alle_b: Orte aller schwachen Sterne, ob gemessen oder nicht. Ebene der Milchstraße und übriger Himmel getrennt. Der Anteil ist
    ein q-Wert: der kleinste über alle Schwellen, die den Fall noch einschließen."""
    m, b, alle_l, alle_b = (np.asarray(x, float) for x in (fremdlicht_mag, b_grad, alle_l, alle_b))
    anteil, erwartet, gefunden = (np.full(len(m), np.nan) for _ in range(3))
    nah, alle_nah = np.abs(b) < hintergrund.EBENE_GRAD, np.abs(alle_b) < hintergrund.EBENE_GRAD
    for gebiet, alle in ((nah, alle_nah), (~nah, ~alle_nah)):
        hier = np.flatnonzero(gebiet & np.isfinite(m))
        if not len(hier):
            continue
        reihe = hier[np.argsort(m[hier], kind="stable")]                           # hellste zuerst
        stufen = np.unique(np.linspace(m[reihe[0]], m[reihe[-1]], 60))
        if alle.any():
            n = [float(np.nansum(hintergrund.zahl_je_stern(band, np.full(int(alle.sum()), x), alle_l[alle], alle_b[alle]))) for x in stufen]
        else:
            n = [0.0] * len(stufen)
        erwartet[reihe] = 10.0 ** np.interp(m[reihe], stufen, np.log10(np.maximum(n, 1e-12)))
        gefunden[reihe] = np.searchsorted(m[reihe], m[reihe], side="right")
        fdr = np.minimum(erwartet[reihe] / gefunden[reihe], 1.0)
        anteil[reihe] = np.minimum.accumulate(fdr[::-1])[::-1]
    return anteil, erwartet, gefunden


def bewerte_schwache(farbe: pd.Series, wert: pd.Series, fehler: np.ndarray, gemessen_mag: pd.Series, vergleich: pd.DataFrame, gemessen: np.ndarray,
                     ort: pd.DataFrame, band: str, schwelle: float, max_zufall: float) -> pd.DataFrame | None:
    """Alle Reihen für dieselben schwachen Sterne. vergleich: sichtbare Sterne mit Spalten farbe, erwartung, streuung (aus der normalen
    Bewertung). Rückgabe: Tabelle der gemeldeten Sterne mit z, sigma, erwartet, gefunden – oder None."""
    if not gemessen.any() or not len(vergleich):
        return None
    v = vergleich.sort_values("farbe", kind="stable")
    erwartung = np.interp(farbe.to_numpy(float), v["farbe"], v["erwartung"])
    sigma = np.hypot(np.interp(farbe.to_numpy(float), v["farbe"], v["streuung"]), np.nan_to_num(fehler))
    ueber = wert.to_numpy(float) - erwartung
    kandidat = gemessen & (ueber > schwelle * sigma)
    if not kandidat.any():
        return None
    m = gemessen_mag.to_numpy(float)
    fremd = m - 2.5 * np.log10(-np.expm1(-0.4 * np.log(10.0) * ueber, where=kandidat, out=np.full(len(m), -1.0)))       # Anteil des Überschusses am Licht
    lo, b = ort["l"].to_numpy(float), ort["b"].to_numpy(float)
    anteil, erwartet, gefunden = zufallsanteil(band, fremd[kandidat], lo[kandidat], b[kandidat], lo, b)
    ok = anteil <= max_zufall
    if not ok.any():
        return None
    i = np.flatnonzero(kandidat)[ok]
    return pd.DataFrame({"z": ueber[i] / sigma[i], "sigma": sigma[i], "erwartet": erwartet[ok], "gefunden": gefunden[ok]}, index=farbe.index[i])
