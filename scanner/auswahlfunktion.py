"""Gaias Auswahlfunktion: Mit welcher Wahrscheinlichkeit steht ein Stern dieser Helligkeit an dieser Stelle des
Himmels überhaupt im Gaia-DR3-Katalog? – nach Cantat-Gaudin et al. (2023, A&A 669, A55).

Wozu: Aus Trefferzahlen werden erst dann Häufigkeiten („x % aller Sterne …“), wenn man weiß, welche Sterne Gaia
gar nicht erfasst hat. Lichtschwache Sterne in dichten Feldern fehlen häufiger; jeder erfasste Stern zählt dann
mit dem Gewicht 1/Vollständigkeit (stellvertretend für die übersehenen ähnlichen Sterne).

Modell: Je Himmelszelle die Helligkeit M10 (Median der Sterne mit wenigen Messungen); daraus eine S-Kurve in G
f(G) = 1 − (½ (tanh((G − G0)/s) + 1))^k, mit G0, s und k linear in M10 (oberhalb M10 = 20,52 mit anderer Steigung).
Konstanten und Formel wie im Paket gaiaunlimited (DR3SelectionFunctionTCG, surveyTCG.py) – hier ohne healpy
nachgebaut. Karte: Zenodo 21444145, Datei allsky_uniq_10.fits (Mehrstufen-HEALPix, NESTED, Spalten UNIQ, M10).

Einmal laden (36 MB, Internet): python -m scanner.auswahlfunktion   -> daten/auswahlfunktion_m10.npz
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

URL = "https://zenodo.org/records/21444145/files/allsky_uniq_10.fits"

# Ausgleichswerte von Cantat-Gaudin et al. (2023), wie in gaiaunlimited (surveyTCG.py)
_AX, _BX, _CX = 0.9848761394197864, 0.6473155510230146, 0.6929084598209412
_AY, _BY, _CY = -0.003935382139847386, 0.2230529402297744, -0.09331877468160235
_AZ, _BZ, _CZ = 0.006144107896473064, 0.03681705933744438, 0.35140564525722895
_GRENZE = 20.519369625540833


def vollstaendigkeit_aus_m10(m10, g) -> np.ndarray:
    """Erfassungswahrscheinlichkeit (0…1) für Helligkeit G in einer Zelle mit M10. NaN, wo M10 unbekannt."""
    m10 = np.atleast_1d(np.asarray(m10, float))
    g = np.atleast_1d(np.asarray(g, float))
    m = np.nan_to_num(m10)
    hoch = m > _GRENZE
    g0 = np.where(hoch, _CX * m + (_AX - _CX) * _GRENZE + _BX, _AX * m + _BX)
    s = np.where(hoch, _CY * m + (_AY - _CY) * _GRENZE + _BY, _AY * m + _BY)
    k = np.where(hoch, _CZ * m + (_AZ - _CZ) * _GRENZE + _BZ, _AZ * m + _BZ)
    f = 1.0 - (0.5 * (np.tanh((g - g0) / s) + 1.0)) ** k
    return np.where(np.isfinite(m10), f, np.nan)


@lru_cache(maxsize=2)
def lade(pfad: str) -> dict | None:
    """Gespeicherte Karte: je Stufe die sortierten Zellnummern und M10 (oder None, wenn nicht erzeugt)."""
    p = Path(pfad)
    if not p.is_file():
        return None
    with np.load(p) as d:
        return {"uniq": d["uniq"], "m10": d["m10"]}


def m10_am_ort(karte: dict, ra_grad, dec_grad) -> np.ndarray:
    """M10 der Zelle, in der jeder Stern liegt (Mehrstufen-Karte: feinste vorhandene Zelle, die ihn enthält)."""
    import astropy.units as u
    from astropy_healpix import HEALPix

    ra, dec = np.asarray(ra_grad, float), np.asarray(dec_grad, float)
    ergebnis = np.full(ra.shape, np.nan)
    ok = np.isfinite(ra) & np.isfinite(dec)
    if not ok.any():
        return ergebnis
    uniq = karte["uniq"].astype(np.int64)
    stufe = (np.floor(np.log2(uniq // 4) / 2)).astype(int)          # UNIQ = 4·4^Stufe + Zelle
    max_stufe = int(stufe.max())
    fein = HEALPix(nside=2 ** max_stufe, order="nested").lonlat_to_healpix(ra[ok] * u.deg, dec[ok] * u.deg).astype(np.int64)
    werte = np.full(ok.sum(), np.nan)
    reihen = np.argsort(uniq)
    u_sort, m_sort = uniq[reihen], karte["m10"][reihen]
    for s in sorted(set(stufe.tolist())):                             # gröbere Stufen zuerst, feinere überschreiben
        gesucht = 4 * 4 ** s + (fein >> (2 * (max_stufe - s)))
        i = np.clip(np.searchsorted(u_sort, gesucht), 0, len(u_sort) - 1)
        da = u_sort[i] == gesucht
        werte[da] = m_sort[i[da]]
    # Lücken (~3 % des Himmels): sehr dünn besetzte Gebiete, für die das Modell zu wenige Sterne hatte. Dort gilt
    # der Median der gröbsten Zellen – die sind grob, WEIL dort wenige Sterne stehen (ähnliche Gegenden).
    if np.isnan(werte).any():
        werte[np.isnan(werte)] = float(np.median(karte["m10"][stufe == stufe.min()]))
    ergebnis[ok] = werte
    return ergebnis


def vollstaendigkeit(karte: dict | None, ra_grad, dec_grad, g) -> np.ndarray:
    """Erfassungswahrscheinlichkeit je Stern; ohne Karte überall 1 (= keine Korrektur)."""
    if karte is None:
        return np.ones(np.shape(np.asarray(g, float)))
    return vollstaendigkeit_aus_m10(m10_am_ort(karte, ra_grad, dec_grad), g)


def gewichteter_anteil(treffer, vollst, min_vollstaendigkeit: float = 0.05) -> float:
    """Anteil der Treffer an allen bewerteten Sternen, jeder mit Gewicht 1/Vollständigkeit (Untergrenze
    min_vollstaendigkeit, damit einzelne kaum erfasste Sterne nicht alles bestimmen)."""
    w = 1.0 / np.clip(np.nan_to_num(np.asarray(vollst, float), nan=1.0), min_vollstaendigkeit, 1.0)
    t = np.asarray(treffer, bool)
    return float(w[t].sum() / w.sum()) if w.sum() > 0 else float("nan")


def main() -> None:
    import argparse

    import io

    import requests
    from astropy.table import Table

    from .konfiguration import STANDARD_KONFIG, lade_konfiguration
    p = argparse.ArgumentParser(description="Gaia-Auswahlfunktion (Cantat-Gaudin et al. 2023) einmal laden")
    p.add_argument("--konfig", default=str(STANDARD_KONFIG))
    a = p.parse_args()
    ziel = Path(lade_konfiguration(a.konfig)["galaxis"]["auswahlfunktion"])
    antwort = requests.get(URL, timeout=600)
    antwort.raise_for_status()
    tab = Table.read(io.BytesIO(antwort.content), format="fits")
    ziel.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(ziel, uniq=np.asarray(tab["UNIQ"], np.int64), m10=np.asarray(tab["M10"], np.float32))
    print(f"Gespeichert: {ziel} ({len(tab)} Zellen)")


if __name__ == "__main__":
    main()
