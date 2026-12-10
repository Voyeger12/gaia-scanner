"""Staub in Gaia-Helligkeiten umrechnen – mit der Extinktionskurve, auf der die Staubkarte beruht.

Die 3D-Staubkarte (Edenhofer et al. 2024) gibt den Staub in der Einheit „E“ von Zhang, Green & Rix (2023, MNRAS
524, 1855) an. Wie viel Licht in einem Gaia-Band fehlt, hängt von der Extinktionskurve A_λ/E UND vom Spektrum des
Sterns ab (ein roter Stern hat sein Licht im G-Band weiter im Roten, wo Staub weniger schluckt). Deshalb:

    A_X / E = −2,5 · log10( ∫ F_λ · T_X(λ) · 10^(−0,4 · k(λ) · E) · λ dλ  /  ∫ F_λ · T_X(λ) · λ dλ ) / E

mit k(λ) = Kurve von Zhang, Green & Rix (2023, Zenodo 10.5281/zenodo.7692680), T_X = Gaia-DR3-Durchlasskurven
(Riello et al. 2021, über den SVO Filter Profile Service), F_λ = Planck-Spektrum, λ-Gewicht wegen Photonenzählung.
Die Koeffizienten werden als Funktion der (synthetischen, staubfreien) Farbe BP−RP tabelliert. Der Planck-Strahler
ist eine Näherung für das Sternspektrum; der Einfluss davon ist zweiter Ordnung (die Abhängigkeit von der Farbe
selbst ist erfasst). Unterhalb von 392 nm endet die Kurve – dort (nur der blaueste Rand von BP) wird sie linear in
1/λ fortgesetzt.

Aufruf (einmalig, Ergebnis liegt im Repository): python -m scanner.extinktion
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

KURVE_URL = "https://zenodo.org/records/7811871/files/extinction_curve.txt?download=1"
FILTER_URL = "https://svo2.cab.inta-csic.es/theory/fps/getdata.php?format=ascii&id=GAIA/GAIA3.{band}"
FILTER = {"G": "G", "BP": "Gbp", "RP": "Grp"}
TABELLE = Path(__file__).with_name("extinktion_zgr23.json")

H, C, KB = 6.62607015e-34, 2.99792458e8, 1.380649e-23
_integral = getattr(np, "trapezoid", None) or getattr(np, "trapz")   # numpy < 2: trapz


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


def band_koeffizient(lam_nm, durchlass, kurve, teff: float, e: float = 0.1) -> float:
    """A_X / E für ein Band und einen Planck-Strahler der Temperatur teff."""
    f = planck(lam_nm, teff) * durchlass * lam_nm
    k = kurve_bei(lam_nm, kurve)
    return float(-2.5 * np.log10(_integral(f * 10 ** (-0.4 * k * e), lam_nm) / _integral(f, lam_nm)) / e)


def synthetische_farbe(filter_: dict, teff: float) -> float:
    """BP − RP eines Planck-Strahlers (bis auf eine feste Nullpunkt-Verschiebung, siehe tabelliere)."""
    def fluss(band):
        lam, t = filter_[band]
        return _integral(planck(lam, teff) * t * lam, lam)
    return float(-2.5 * np.log10(fluss("BP") / fluss("RP")))


def tabelliere(kurve: np.ndarray, filter_: dict, teff=None) -> dict:
    """Tabelle Farbe -> (A_G, A_BP, A_RP) / E. Die synthetische Farbe wird so verschoben, dass ein
    Planck-Strahler von 9 550 K (Vega-ähnlich) BP−RP = 0 hat (Gaia-Magnituden sind auf Vega bezogen)."""
    teff = np.geomspace(1200, 30000, 160) if teff is None else np.asarray(teff, float)
    null = synthetische_farbe(filter_, 9550.0)
    farbe = np.array([synthetische_farbe(filter_, t) - null for t in teff])
    werte = {b: np.array([band_koeffizient(filter_[b][0], filter_[b][1], kurve, t) for t in teff]) for b in filter_}
    reihen = np.argsort(farbe)
    return {"farbe_bp_rp0": farbe[reihen].round(5).tolist(), "teff_k": teff[reihen].round(1).tolist(),
            **{f"a_{b.lower()}_je_e": werte[b][reihen].round(5).tolist() for b in filter_}}


@lru_cache(maxsize=1)
def lade_tabelle(pfad: str = str(TABELLE)) -> dict | None:
    p = Path(pfad)
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


def koeffizienten(farbe0, tabelle: dict | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(A_G/E, E(BP−RP)/E) je Stern aus seiner staubfreien Farbe; außerhalb der Tabelle der Randwert,
    ohne Farbe der Wert bei BP−RP = 1 (sonnenähnlich)."""
    tab = tabelle or lade_tabelle()
    if tab is None:
        raise FileNotFoundError("scanner/extinktion_zgr23.json fehlt – python -m scanner.extinktion")
    f = np.asarray(farbe0, float)
    f = np.where(np.isfinite(f), f, 1.0)
    x = np.asarray(tab["farbe_bp_rp0"])
    a_g = np.interp(f, x, tab["a_g_je_e"])
    e_farbe = np.interp(f, x, np.asarray(tab["a_bp_je_e"]) - np.asarray(tab["a_rp_je_e"]))
    return a_g, e_farbe


def _lies_zahlen(text: str) -> np.ndarray:
    zeilen = []
    for z in text.splitlines():
        teile = z.replace(",", " ").split()
        try:
            zeilen.append([float(teile[0]), float(teile[1])])
        except (ValueError, IndexError):
            continue                                    # Kopfzeilen
    return np.array(zeilen)


def main() -> None:
    from . import archiv
    kurve = _lies_zahlen(archiv.lade_text(KURVE_URL))
    filter_ = {}
    for band, svo in FILTER.items():
        d = _lies_zahlen(archiv.lade_text(FILTER_URL.format(band=svo)))
        filter_[band] = (d[:, 0] / 10.0, d[:, 1])        # Å -> nm
    tab = tabelliere(kurve, filter_)
    tab["quellen"] = {"kurve": "Zhang, Green & Rix 2023, MNRAS 524, 1855; " + KURVE_URL,
                      "filter": "Gaia DR3 (Riello et al. 2021) via SVO Filter Profile Service",
                      "kurve_nm": [float(kurve[0, 0]), float(kurve[-1, 0])]}
    TABELLE.write_text(json.dumps(tab, indent=1), encoding="utf-8")
    i = int(np.argmin(np.abs(np.asarray(tab["farbe_bp_rp0"]) - 1.0)))
    print(f"Gespeichert: {TABELLE}  (bei BP-RP = 1: A_G/E = {tab['a_g_je_e'][i]:.3f}, "
          f"E(BP-RP)/E = {tab['a_bp_je_e'][i] - tab['a_rp_je_e'][i]:.3f}; Kurve {kurve[0, 0]:.0f}-{kurve[-1, 0]:.0f} nm)")


if __name__ == "__main__":
    main()
