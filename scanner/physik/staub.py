"""3D-Staubkarte (Edenhofer et al. 2024) verkleinern und entlang einer Blickrichtung aufsummieren."""

from __future__ import annotations

import numpy as np



# ---------------------------------------------------------------- 3D-Staubkarte (Edenhofer et al. 2024)
# Die Karte gibt die Staubdichte je Himmelspixel (HEALPix) und Entfernungsschicht an. Für einen Stern zählt
# der Staub ZWISCHEN uns und ihm: aufsummiert entlang der Sichtlinie bis zu seiner Entfernung. Einheit "E" nach
# Zhang, Green & Rix (2023), etwa E(B−V); in Gaia-Größen mit Casagrande & VandenBerg (2018): A_G ≈ 2,740·E,
# E(BP−RP) ≈ (3,374 − 2,035)·E = 1,339·E (siehe config.toml [hr_diagramm], an unseren Sternen geprüft).

def verkleinere_nest(karte: np.ndarray, stufen: int) -> np.ndarray:
    """HEALPix in NEST-Reihenfolge um 'stufen' Auflösungsstufen vergröbern (je Stufe 4 Pixel -> 1, Mittelwert).
    In NEST liegen die 4 Unterpixel eines Pixels direkt hintereinander – darum genügt reshape."""
    return np.asarray(karte, np.float32).reshape(-1, 4 ** int(stufen)).mean(axis=1) if stufen else np.asarray(karte, np.float32)


def baue_staubkarte(teile, nside_ziel: int) -> dict:
    """Aus archiv.lade_staubkarte_teile: aufsummierte Extinktion E bis zu jeder Schichtgrenze.
    Rückgabe: grenzen (pc, n+1), kumuliert (n+1, Pixel) – Zeile 0 = Staub innerhalb der innersten Grenze."""
    teile = iter(teile)
    kopf = next(teile)
    stufen = int(round(np.log2(kopf["nside"] / nside_ziel)))
    grenzen = np.asarray(kopf["grenzen"], float)
    kumuliert = [verkleinere_nest(kopf["innen"], stufen)]
    for k, dichte in enumerate(teile):
        kumuliert.append(kumuliert[-1] + verkleinere_nest(dichte, stufen) * np.float32(grenzen[k + 1] - grenzen[k]))
    return {"grenzen": grenzen[: len(kumuliert)], "kumuliert": np.stack(kumuliert).astype(np.float32), "nside": int(nside_ziel)}


def staub_entlang(karte: dict, l_grad, b_grad, distanz_pc) -> np.ndarray:
    """Extinktion E zwischen Sonne und Stern (galaktische l, b in Grad, Entfernung in pc).
    Innerhalb der innersten Grenze gleichmäßig verteilt angenommen; jenseits des Kartenrands NaN."""
    import astropy.units as u
    from astropy_healpix import HEALPix

    l, b, d = (np.asarray(x, float) for x in (l_grad, b_grad, distanz_pc))
    ergebnis = np.full(l.shape, np.nan)
    ok = np.isfinite(l) & np.isfinite(b) & np.isfinite(d) & (d > 0)
    if not ok.any():
        return ergebnis
    pix = HEALPix(nside=int(karte["nside"]), order="nested").lonlat_to_healpix(l[ok] * u.deg, b[ok] * u.deg)
    grenzen, kum = np.asarray(karte["grenzen"], float), karte["kumuliert"]
    dd = d[ok]
    i = np.clip(np.searchsorted(grenzen, dd) - 1, 0, len(grenzen) - 2)
    t = np.clip((dd - grenzen[i]) / (grenzen[i + 1] - grenzen[i]), 0.0, 1.0)
    innen = dd < grenzen[0]
    # nur die beiden Nachbar-Grenzen je Stern lesen (nicht alle ~500 Schichten für jeden Stern)
    unten, oben = kum[i, pix].astype(float), kum[i + 1, pix].astype(float)
    wert = unten * (1 - t) + oben * t
    wert = np.where(innen, kum[0, pix].astype(float) * dd / grenzen[0], wert)
    ergebnis[ok] = np.where(dd > grenzen[-1], np.nan, wert)
    return ergebnis
