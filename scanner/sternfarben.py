"""Erwartete Infrarotfarbe der Sternoberfläche aus der Farbtabelle von Pecaut & Mamajek (2013).

Unabhängige Gegenprobe zum Infrarot-Detektor: Der Detektor vergleicht einen Stern mit Sternen GLEICHER Farbe
(empirisch). Diese Tabelle sagt, welche Ks−W3- bzw. Ks−W4-Farbe die nackte Sternoberfläche (Photosphäre) eines
Hauptreihensterns dieser Farbe hat – gemessen an gut untersuchten Sternen, unabhängig von unserer Stichprobe.

Quelle: E. Mamajek, „A Modern Mean Dwarf Stellar Color and Effective Temperature Sequence“, Version 2022.04.16
(Pecaut & Mamajek 2013, ApJS 208, 9), https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt
Spalten Bp-Rp, Ks-W1, W1-W3, W1-W4 (Zeilen B9V–K5V). Ks−W3 = (Ks−W1) + (W1−W3).
Die Tabelle hat W1−W3/W1−W4 nur bis K5V (BP−RP = 1,43). Für M-Zwerge (bis BP−RP ≈ 4,2) kommen die Farben aus
synthetischer Photometrie von BT-Settl-Modellspektren (Allard et al. 2012; Spektren und Filterkurven vom SVO) –
nur die ÄNDERUNG mit der Temperatur stammt aus dem Modell, der Nullpunkt ist am K5V-Wert der Tabelle
angeschlossen, und die BP−RP-Farbe je Temperatur kommt aus der gemessenen Tabelle. Erzeugen (einmalig):
python -m scanner.sternfarben. Noch rötere Sterne (späte M, Braune Zwerge): keine Gegenprobe (NaN).
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

# B9V … K5V: (BP−RP, Ks−W1, W1−W3, W1−W4)
_TABELLE = np.array([
    (-0.120, 0.038, -0.104, -0.054), (-0.087, 0.040, -0.091, -0.043), (-0.037, 0.042, -0.074, -0.022),
    (0.005, 0.043, -0.068, -0.023), (0.068, 0.044, -0.067, -0.029), (0.110, 0.045, -0.066, -0.029),
    (0.166, 0.046, -0.059, -0.021), (0.194, 0.046, -0.058, -0.021), (0.222, 0.046, -0.057, -0.018),
    (0.263, 0.047, -0.056, -0.017), (0.320, 0.048, -0.055, -0.009), (0.327, 0.048, -0.055, -0.007),
    (0.377, 0.049, -0.050, 0.003), (0.434, 0.050, -0.047, 0.009), (0.490, 0.051, -0.046, 0.011),
    (0.518, 0.051, -0.046, 0.008), (0.546, 0.052, -0.046, 0.000), (0.587, 0.052, -0.045, -0.004),
    (0.640, 0.054, -0.045, -0.012), (0.670, 0.055, -0.045, -0.013), (0.694, 0.056, -0.044, -0.016),
    (0.719, 0.057, -0.044, -0.014), (0.767, 0.057, -0.043, -0.012), (0.784, 0.058, -0.043, -0.010),
    (0.803, 0.060, -0.042, -0.010), (0.823, 0.061, -0.040, -0.016), (0.832, 0.061, -0.040, -0.014),
    (0.841, 0.062, -0.041, -0.014), (0.850, 0.062, -0.041, -0.014), (0.869, 0.063, -0.040, -0.012),
    (0.880, 0.064, -0.040, -0.013), (0.900, 0.065, -0.039, -0.018), (0.950, 0.067, -0.038, -0.018),
    (0.983, 0.070, -0.037, -0.015), (1.01, 0.071, -0.038, -0.013), (1.10, 0.073, -0.037, -0.009),
    (1.21, 0.079, -0.031, -0.008), (1.34, 0.087, -0.030, 0.009), (1.43, 0.092, -0.029, 0.019),
])


# Pecaut & Mamajek (Version 2022.04.16): Teff -> BP−RP für K5V … M6V (für die Modellfarben roter Zwerge)
_TEFF_BP_RP = np.array([(4440, 1.43), (4300, 1.53), (4100, 1.70), (3990, 1.73), (3930, 1.79), (3850, 1.84),
                        (3770, 1.97), (3660, 2.09), (3620, 2.13), (3560, 2.23), (3470, 2.39), (3430, 2.50),
                        (3270, 2.78), (3210, 2.94), (3110, 3.16), (3060, 3.35), (2930, 3.71), (2810, 4.16)])
MODELL_TABELLE = Path(__file__).parent / "tabellen" / "sternfarben_btsettl.json"
MODELL_TEFF = (4500, 4400, 4000, 3800, 3600, 3400, 3200, 3000, 2800)  # K, log g = 5, [M/H] = 0 (4500: nur Anschluss)


@lru_cache(maxsize=1)
def lade_modellfarben(pfad: str = str(MODELL_TABELLE)) -> dict | None:
    datei = Path(pfad)
    return json.loads(datei.read_text(encoding="utf-8")) if datei.is_file() else None


def photosphaere(bp_rp0, band: str = "w3", modelle: dict | None = None) -> np.ndarray:
    """Erwartete Ks−W3 (band="w3") bzw. Ks−W4 (band="w4") der Sternoberfläche.

    B9V–K5V: gemessene Farbtabelle (Pecaut & Mamajek). Röter (M-Zwerge, bis BP−RP ≈ 4): synthetische Farben
    aus BT-Settl-Modellspektren (siehe main), am K5V-Wert der Tabelle angeschlossen. Sonst NaN."""
    f = np.asarray(bp_rp0, float)
    x, ks_w1 = _TABELLE[:, 0], _TABELLE[:, 1]
    w1_wx = _TABELLE[:, 2] if band == "w3" else _TABELLE[:, 3]
    werte = np.where(np.isfinite(f) & (f >= x[0]) & (f <= x[-1]), np.interp(f, x, ks_w1 + w1_wx), np.nan)
    m = modelle if modelle is not None else lade_modellfarben()
    if m:
        mx, my = np.asarray(m["bp_rp"]), np.asarray(m[f"ks_{band}"])
        rot = np.isfinite(f) & (f > x[-1]) & (f <= mx.max())
        werte = np.where(rot, np.interp(f, mx, my), werte)
    return werte


def ohne_ueberschuss(start_mag, bp_rp0, nah_ir: str, band: str) -> np.ndarray:
    """Helligkeit der nackten Sternoberfläche in W3/W4, vorhergesagt aus Ks (nah_ir="ks") oder W1 – also ohne die W3/W4-Messung selbst.
    Außerhalb der Tabellen gilt die Randfarbe. Für W1 reicht die Tabelle bis K5V; rote Zwerge sind in W1−W3 etwas röter, ihre Helligkeit
    wird dort also leicht unterschätzt (vorsichtige Richtung)."""
    f = np.asarray(bp_rp0, float)
    if nah_ir == "w1":
        farbe = np.interp(f, _TABELLE[:, 0], _TABELLE[:, 2] if band == "w3" else _TABELLE[:, 3])
    else:
        m = lade_modellfarben()
        farbe = photosphaere(np.clip(f, _TABELLE[0, 0], max(m["bp_rp"]) if m else _TABELLE[-1, 0]), band)
    return np.asarray(start_mag, float) - np.where(np.isfinite(f), farbe, np.nan)


def ueber_photosphaere(ks_wx, bp_rp0, fehler, band: str = "w3", n_sigma: float = 3.0) -> tuple[np.ndarray, np.ndarray]:
    """(Überschuss über die Tabellen-Photosphäre in mag, bestätigt?). Bestätigt, wenn der Überschuss mehr als
    n_sigma Messfehler beträgt; ohne Tabellenwert oder Fehler: NaN bzw. False."""
    ueber = np.asarray(ks_wx, float) - photosphaere(bp_rp0, band)
    f = np.asarray(fehler, float)
    bestaetigt = np.isfinite(ueber) & np.isfinite(f) & (f > 0) & (ueber > n_sigma * f)
    return ueber, bestaetigt


# ---------------------------------------------------------------- Modellfarben erzeugen (einmalig, Internet)
SSAP = "https://svo2.cab.inta-csic.es/theory/newov2/ssap.php"
FILTER_URL = "https://svo2.cab.inta-csic.es/theory/fps/getdata.php?format=ascii&id={id}"
FILTER = {"ks": "2MASS/2MASS.Ks", "w3": "WISE/WISE.W3", "w4": "WISE/WISE.W4"}


def lade_spektrum(teff: float, logg: float = 5.0, modell: str = "bt-settl-cifist") -> tuple[np.ndarray, np.ndarray]:
    """BT-Settl-Spektrum (Allard et al. 2012) vom SVO-Theorieserver (Standard-SSA-Abfrage), [M/H] = 0.
    Rückgabe: Wellenlänge (Å, aufsteigend, > 0) und Fluss (erg/s/cm²/Å). Zeilen mit Wellenlänge 0 werden verworfen."""
    import requests
    abfrage: dict[str, str | float] = {"model": modell, "REQUEST": "queryData", "teff_min": teff, "teff_max": teff,
                                       "logg_min": logg, "logg_max": logg, "meta_min": 0, "meta_max": 0}
    antwort = requests.get(SSAP, params=abfrage, timeout=120)
    antwort.raise_for_status()
    # je Zeile: Teff, log g, [M/H], [alpha/Fe], …; nur das sonnenähnliche Gemisch (beide 0)
    zeilen = [(re.findall(r"<TD[^>]*>(?:<!\[CDATA\[)?\s*(-?[\d.]+)", z), re.findall(r"fid=(\d+)", z)) for z in re.findall(r"<TR>(.*?)</TR>", antwort.text, re.S)]
    fid = [f[0] for w, f in zeilen if f and [float(x) for x in w[:4]] == [float(teff), float(logg), 0.0, 0.0]]
    if not fid:
        raise RuntimeError(f"Kein BT-Settl-Spektrum für {teff} K, log g = {logg} gefunden")
    werte: list[tuple[float, float]] = []
    rest = ""
    muster = re.compile(r"<TD>([^<]+)</TD><TD>([^<]+)</TD>")
    with requests.get(SSAP, params={"model": modell, "fid": fid[0]}, timeout=600, stream=True) as r:
        r.raise_for_status()
        for stueck in r.iter_content(1 << 20, decode_unicode=False):
            text = rest + stueck.decode("utf-8", errors="ignore")
            ende = text.rfind("</TR>")
            if ende < 0:
                rest = text
                continue
            werte += [(float(a), float(b)) for a, b in muster.findall(text[:ende])]
            rest = text[ende:]
    lam, fluss = np.array(werte).T
    gut = lam > 0
    reihen = np.argsort(lam[gut])
    return lam[gut][reihen], fluss[gut][reihen]


def synthetische_farben(lam, fluss, filter_: dict) -> dict[str, float]:
    """Mittlerer Photonenfluss je Band (λ-gewichtet) -> instrumentelle Magnituden (Nullpunkt beliebig, er fällt
    beim Anschluss an die Farbtabelle heraus)."""
    integral = getattr(np, "trapezoid", None) or getattr(np, "trapz")   # noqa: B009 – wie in extinktion.py
    mag = {}
    for band, (fl, tr) in filter_.items():
        f = np.interp(fl, lam, fluss)
        mag[band] = -2.5 * np.log10(integral(f * tr * fl, fl) / integral(tr * fl, fl))
    return mag


def main() -> None:
    from . import archiv
    filter_ = {}
    for band, kennung in FILTER.items():
        d = np.array([[float(z.split()[0]), float(z.split()[1])] for z in archiv.lade_text(FILTER_URL.format(id=kennung)).splitlines()
                      if z.strip() and not z.startswith("#")])
        filter_[band] = (d[:, 0], d[:, 1])
    farben = []
    for t_modell in MODELL_TEFF:
        lam, fluss = lade_spektrum(t_modell)
        m = synthetische_farben(lam, fluss, filter_)
        farben.append((t_modell, m["ks"] - m["w3"], m["ks"] - m["w4"]))
        print(f"{t_modell} K: Ks-W3 (instr.) {farben[-1][1]:.3f}, Ks-W4 {farben[-1][2]:.3f}, Spektrum bis {lam.max() / 1e4:.1f} um")
    teff, w3, w4 = (np.array(s) for s in zip(*farben, strict=True))
    # Anschluss an K5V (4440 K) der Farbtabelle: Modellwert bei 4440 K (interpoliert) = Tabellenwert
    k5_w3, k5_w4 = float(photosphaere([1.43], "w3", modelle={})[0]), float(photosphaere([1.43], "w4", modelle={})[0])
    reihen = np.argsort(teff)
    w3_k5, w4_k5 = np.interp(4440, teff[reihen], w3[reihen]), np.interp(4440, teff[reihen], w4[reihen])
    behalten = teff <= 4440                     # die Tabelle beginnt bei K5V (4440 K); 4500 K diente nur dem Anschluss
    teff, w3, w4 = teff[behalten], w3[behalten], w4[behalten]
    bp_rp = np.interp(teff, _TEFF_BP_RP[::-1, 0], _TEFF_BP_RP[::-1, 1])
    reihen = np.argsort(bp_rp)
    MODELL_TABELLE.write_text(json.dumps({
        "quelle": "BT-Settl-CIFIST (Allard et al. 2012) via SVO, log g = 5, [M/H] = 0; Filter SVO FPS; "
                  "BP−RP je Teff aus Pecaut & Mamajek (2022.04.16); Nullpunkt an K5V der Tabelle angeschlossen",
        "teff": teff[reihen].tolist(), "bp_rp": bp_rp[reihen].round(3).tolist(),
        "ks_w3": (w3[reihen] - w3_k5 + k5_w3).round(4).tolist(), "ks_w4": (w4[reihen] - w4_k5 + k5_w4).round(4).tolist()},
        indent=1), encoding="utf-8")
    print(f"Gespeichert: {MODELL_TABELLE.name}")


if __name__ == "__main__":
    main()
