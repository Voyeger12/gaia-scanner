"""Staub in Gaia-Helligkeiten umrechnen – mit der Extinktionskurve, auf der die Staubkarte beruht.

Die 3D-Staubkarte (Edenhofer et al. 2024) gibt den Staub in der Einheit „E“ von Zhang, Green & Rix (2023, MNRAS 524, 1855) an. Wie
viel Licht in einem Gaia-Band fehlt, hängt von der Extinktionskurve k(λ) = A_λ/E, vom Spektrum des Sterns UND von der Staubmenge ab
(viel Staub lässt im breiten G-Band nur noch rotes Licht übrig, und das wird weniger geschluckt):

    A_X(E) = −2,5 · log10( ∫ F_λ · T_X(λ) · 10^(−0,4 · k(λ) · E) · λ dλ  /  ∫ F_λ · T_X(λ) · λ dλ )

T_X: Gaia-Durchlasskurven (Riello et al. 2021, über den SVO Filter Profile Service), λ-Gewicht wegen der Photonenzählung.
F_λ: Sternspektren aus BT-Settl-Modellatmosphären (Allard et al. 2012; CIFIST bis 7 000 K, AGSS2009 darüber) vom SVO-Theorieserver,
[M/H] = 0, Schwerkraft der Hauptreihe (LOGG). Vorher stand hier ein idealer Wärmestrahler; was das ausmacht, gibt main() aus.
Tabelliert wird A_X/E auf einem Gitter aus staubfreier Farbe BP−RP und Staubmenge E. Unterhalb von 392 nm endet die Kurve – dort (nur
der blaueste Rand von BP) wird sie linear in 1/λ fortgesetzt.

Aufruf (einmalig, Ergebnis liegt im Repository): python -m scanner.extinktion
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Callable

import numpy as np

KURVE_URL = "https://zenodo.org/records/7811871/files/extinction_curve.txt?download=1"
FILTER_URL = "https://svo2.cab.inta-csic.es/theory/fps/getdata.php?format=ascii&id=GAIA/GAIA3.{band}"
FILTER = {"G": "G", "BP": "Gbp", "RP": "Grp"}
TABELLE = Path(__file__).parent / "tabellen" / "extinktion_zgr23.json"
STAUB_STUFEN = (0.01, 0.1, 0.25, 0.5, 1.0, 2.0)
# Temperatur (K) -> log g auf der Hauptreihe (Pecaut & Mamajek 2013: rote Zwerge um 5, heißer als 5 000 K 4,0 bis 4,5)
LOGG = {**dict.fromkeys((2000, 2200, 2400, 2600, 2800, 3000, 3200, 3400, 3600, 3800, 4000, 4400), 5.0),
        **dict.fromkeys((4800, 5200, 5600, 6000, 6500), 4.5), **dict.fromkeys((7000, 8000, 9000, 10000, 12000, 15000, 20000, 30000), 4.0)}

H, C, KB = 6.62607015e-34, 2.99792458e8, 1.380649e-23
_integral = getattr(np, "trapezoid", None) or getattr(np, "trapz")   # noqa: B009 – numpy < 2; mypy kennt trapz nicht mehr


def planck(lam_nm: np.ndarray, teff: float) -> np.ndarray:
    """Planck-Spektrum F_λ (beliebige Einheit)."""
    lam = lam_nm * 1e-9
    return 1.0 / lam ** 5 / np.expm1(H * C / (lam * KB * teff))


def kurve_bei(lam_nm: np.ndarray, kurve: np.ndarray) -> np.ndarray:
    """k(λ) = A_λ/E an beliebigen Wellenlängen; unter dem Kurvenanfang linear in 1/λ fortgesetzt."""
    lam_k, k = kurve[:, 0], kurve[:, 1]
    werte = np.interp(lam_nm, lam_k, k)
    unten = lam_nm < lam_k[0]
    if unten.any():
        x0, x1 = 1.0 / lam_k[0], 1.0 / lam_k[1]
        steigung = (k[0] - k[1]) / (x0 - x1)
        werte[unten] = k[0] + steigung * (1.0 / lam_nm[unten] - x0)
    return werte


def band_koeffizient(lam_nm, durchlass, kurve, spektrum, e: float = 0.1) -> float:
    """A_X / E für ein Band. spektrum: F_λ an den Stellen lam_nm (beliebige Einheit)."""
    f = np.asarray(spektrum, float) * durchlass * lam_nm
    k = kurve_bei(lam_nm, kurve)
    return float(-2.5 * np.log10(_integral(f * 10 ** (-0.4 * k * e), lam_nm) / _integral(f, lam_nm)) / e)


def synthetische_farbe(filter_: dict, spektrum: Callable[[np.ndarray], np.ndarray]) -> float:
    """BP − RP eines Spektrums F_λ(nm), bis auf eine feste Nullpunkt-Verschiebung (siehe tabelliere)."""
    def fluss(band):
        lam, t = filter_[band]
        return _integral(spektrum(lam) * t * lam, lam)
    return float(-2.5 * np.log10(fluss("BP") / fluss("RP")))


def tabelliere(kurve: np.ndarray, filter_: dict, spektren: dict[float, Callable[[np.ndarray], np.ndarray]], vega: Callable[[np.ndarray], np.ndarray]) -> dict:
    """Tabelle (staubfreie Farbe, Staubmenge E) -> A_X / E für G, BP, RP. Gaia-Magnituden sind auf Vega bezogen: vega ist ein Stern
    mit BP − RP = 0 (Modell mit 9 550 K, log g = 3,95; Castelli & Kurucz 1994)."""
    null = synthetische_farbe(filter_, vega)
    teff = np.array(sorted(spektren))
    farbe = np.array([synthetische_farbe(filter_, spektren[t]) - null for t in teff])
    werte = {b: np.array([[band_koeffizient(lam, t_, kurve, spektren[t](lam), e) for e in STAUB_STUFEN] for t in teff])
             for b, (lam, t_) in filter_.items()}
    # Unter ~2 500 K wird BP − RP mit sinkender Temperatur nicht mehr röter: nur der eindeutige Teil (heiß -> kühl) zählt
    behalten = [len(teff) - 1]
    for i in range(len(teff) - 2, -1, -1):
        if farbe[i] > farbe[behalten[-1]]:
            behalten.append(i)
    return {"farbe_bp_rp0": farbe[behalten].round(5).tolist(), "teff_k": teff[behalten].tolist(), "staub_e": list(STAUB_STUFEN),
            **{f"a_{b.lower()}_je_e": werte[b][behalten].round(5).tolist() for b in filter_}}


@lru_cache(maxsize=1)
def lade_tabelle(pfad: str = str(TABELLE)) -> dict | None:
    p = Path(pfad)
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


def koeffizienten(farbe0, staub_e=0.0, tabelle: dict | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(A_G/E, E(BP−RP)/E) je Stern aus seiner staubfreien Farbe und der Staubmenge E (bilinear in der Tabelle); außerhalb der
    Randwert, ohne Farbe der Wert bei BP−RP = 1 (sonnenähnlich), ohne Staubmenge der Wert für wenig Staub."""
    tab = tabelle or lade_tabelle()
    if tab is None:
        raise FileNotFoundError("scanner/tabellen/extinktion_zgr23.json fehlt – python -m scanner.extinktion")
    f, e = np.broadcast_arrays(np.asarray(farbe0, float), np.asarray(staub_e, float))
    f, e = np.where(np.isfinite(f), f, 1.0), np.where(np.isfinite(e), e, 0.0)
    x, y = np.asarray(tab["farbe_bp_rp0"]), np.asarray(tab["staub_e"])

    def lage(wert, gitter):
        w = np.clip(wert, gitter[0], gitter[-1])
        i = np.clip(np.searchsorted(gitter, w, side="right") - 1, 0, len(gitter) - 2)
        return i, (w - gitter[i]) / (gitter[i + 1] - gitter[i])
    i, u = lage(f, x)
    j, v = lage(e, y)

    def wert(band):
        z = np.asarray(tab[f"a_{band}_je_e"])
        return (z[i, j] * (1 - u) + z[i + 1, j] * u) * (1 - v) + (z[i, j + 1] * (1 - u) + z[i + 1, j + 1] * u) * v
    return wert("g"), wert("bp") - wert("rp")


def entroete(farbe_gemessen, staub_e, tabelle: dict | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(A_G, E(BP−RP)) in mag aus der GEMESSENEN Farbe: gesucht ist die staubfreie Farbe f0 mit f0 + E · r(f0, E) = gemessen.
    Gelöst durch wiederholtes Einsetzen bis auf 10⁻⁶ mag (r ändert sich nur langsam mit der Farbe, darum wird der Fehler je Schritt
    mindestens zehnmal kleiner). Ohne Staubwert: NaN."""
    f, e = np.asarray(farbe_gemessen, float), np.asarray(staub_e, float)
    roetung = 1.2 * e
    for _ in range(30):
        a_je_e, r_je_e = koeffizienten(f - np.nan_to_num(roetung), e, tabelle)
        neu = e * r_je_e
        fertig = np.nanmax(np.abs(neu - roetung), initial=0.0) < 1e-6
        roetung = neu
        if fertig:
            break
    return e * a_je_e, roetung


def _lies_zahlen(text: str) -> np.ndarray:
    zeilen = []
    for z in text.splitlines():
        teile = z.replace(",", " ").split()
        try:
            zeilen.append([float(teile[0]), float(teile[1])])
        except (ValueError, IndexError):
            continue                                    # Kopfzeilen
    return np.array(zeilen)


def _modellspektrum(teff: float, logg: float) -> Callable[[np.ndarray], np.ndarray]:
    """BT-Settl-Spektrum F_λ als Funktion der Wellenlänge in nm, auf 0,5 nm gemittelt (die Filterkurven haben 1–2 nm Raster)."""
    from .sternfarben import lade_spektrum
    modell = "bt-settl-cifist" if teff <= 7000 else "bt-settl"
    lam, fluss = lade_spektrum(teff, logg, modell)
    lam = lam / 10.0                                          # Å -> nm
    grenzen = np.arange(300.0, 1120.0, 0.5)
    ok = (lam >= grenzen[0] - 1) & (lam <= grenzen[-1] + 1)
    lam, fluss = lam[ok], fluss[ok]
    kumuliert = np.r_[0.0, np.cumsum(0.5 * (fluss[1:] + fluss[:-1]) * np.diff(lam))]
    mittel = np.diff(np.interp(grenzen, lam, kumuliert)) / 0.5        # Energie je Intervall bleibt erhalten
    mitten = 0.5 * (grenzen[1:] + grenzen[:-1])
    return lambda nm: np.interp(nm, mitten, mittel)


def main() -> None:
    from . import archiv
    kurve = _lies_zahlen(archiv.lade_text(KURVE_URL))
    filter_ = {}
    for band, svo in FILTER.items():
        d = _lies_zahlen(archiv.lade_text(FILTER_URL.format(band=svo)))
        filter_[band] = (d[:, 0] / 10.0, d[:, 1])        # Å -> nm
    spektren: dict[float, Callable[[np.ndarray], np.ndarray]] = {}
    for teff, logg in LOGG.items():
        spektren[teff] = _modellspektrum(teff, logg)
        print(f"{teff} K geladen", flush=True)
    vega = _modellspektrum(9600, 4.0)
    tab = tabelliere(kurve, filter_, spektren, vega)
    tab["quellen"] = {"kurve": "Zhang, Green & Rix 2023, MNRAS 524, 1855; " + KURVE_URL,
                      "filter": "Gaia DR3 (Riello et al. 2021) via SVO Filter Profile Service",
                      "spektren": "BT-Settl (Allard et al. 2012), CIFIST bis 7000 K, AGSS2009 darüber, [M/H] = 0, via SVO Theoretical Spectra",
                      "kurve_nm": [float(kurve[0, 0]), float(kurve[-1, 0])]}
    def waerme(teff: float) -> Callable[[np.ndarray], np.ndarray]:
        return lambda nm: planck(nm, teff)
    strahler = tabelliere(kurve, filter_, {float(t): waerme(t) for t in LOGG}, waerme(9550.0))      # nur zum Vergleich in der Ausgabe
    TABELLE.write_text(json.dumps(tab, indent=1), encoding="utf-8")
    print("BP-RP   A_G/E   E(BP-RP)/E  | Wärmestrahler: A_G/E  E(BP-RP)/E | bei E = 1: A_G/E")
    for f in (-0.2, 0.0, 0.5, 0.82, 1.5, 2.0, 2.5, 3.0, 3.5):
        (a, r), (pa, pr), (b, _) = (koeffizienten([f], e, x) for e, x in ((0.0, tab), (0.0, strahler), (1.0, tab)))
        print(f"{f:5.2f}  {a[0]:6.3f}  {r[0]:6.3f}      | {pa[0]:6.3f}  {pr[0]:6.3f} | {b[0]:6.3f}")


if __name__ == "__main__":
    main()
