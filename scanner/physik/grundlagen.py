"""Einheiten, Koordinaten und Geschwindigkeiten – braucht nichts aus den anderen Teilen."""

from __future__ import annotations

import numpy as np


# Umrechnungen aus den festgelegten Werten (IAU 2012/2015): 1 AE = 149 597 870,7 km, 1 pc = 648 000/π AE, 1 Jahr = 365,25 Tage
KM_PRO_AE = 149_597_870.7
SEKUNDEN_PRO_JAHR = 365.25 * 86_400.0
AE_PRO_PC = 648_000.0 / np.pi
KMS_PRO_AE_PRO_JAHR = KM_PRO_AE / SEKUNDEN_PRO_JAHR                          # 4,740470463…


def distanz_pc(parallaxe_mas):
    """Entfernung in Parsec = 1000 / Parallaxe[mas]."""
    parallaxe_mas = np.asarray(parallaxe_mas, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(parallaxe_mas > 0, 1000.0 / parallaxe_mas, np.nan)


def tangentialgeschwindigkeit(pmra, pmdec, parallaxe_mas):
    """Geschwindigkeit quer zur Sichtlinie in km/s: v = 4.74 * µ / Parallaxe."""
    pm_gesamt = np.hypot(np.asarray(pmra, float), np.asarray(pmdec, float))
    p = np.asarray(parallaxe_mas, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(p > 0, KMS_PRO_AE_PRO_JAHR * pm_gesamt / p, np.nan)


# Drehmatrix von äquatorialen (ICRS) in galaktische Koordinaten.
# Quelle: Gaia-Dokumentation (Hipparcos-Definition), Abschnitt 4.1.7.
ICRS_ZU_GALAKTISCH = np.array([
    [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
    [+0.4941094278755837, -0.4448296299600112, +0.7469822444972189],
    [-0.8676661490190047, -0.1980763734312015, +0.4559837761750669],
])


def galaktisch_kartesisch(l_grad, b_grad, distanz):
    """Himmelsrichtung + Entfernung -> x, y, z (Sonne im Ursprung).

    x zeigt zum Milchstraßenzentrum (l = 0°), y in Drehrichtung der
    Milchstraße (l = 90°), z zum galaktischen Nordpol (b = +90°).
    """
    l = np.radians(np.asarray(l_grad, dtype=float))
    b = np.radians(np.asarray(b_grad, dtype=float))
    d = np.asarray(distanz, dtype=float)
    return d * np.cos(b) * np.cos(l), d * np.cos(b) * np.sin(l), d * np.sin(b)


def raumgeschwindigkeit_galaktisch(ra_grad, dec_grad, pmra, pmdec, radialgeschw, parallaxe_mas):
    """3D-Geschwindigkeit (vx, vy, vz) in km/s, galaktisch, relativ zur Sonne.

    Zusammengesetzt aus drei Teilen:
      - Radialgeschwindigkeit (auf uns zu / von uns weg)  -> Richtung r̂
      - Eigenbewegung in RA (pmra enthält bei Gaia schon cos(dec)) -> Richtung Osten
      - Eigenbewegung in Dec                               -> Richtung Norden
    Fehlt die Radialgeschwindigkeit (NaN), wird 0 angenommen – dann ist nur die
    Querbewegung enthalten. Das muss in der Anzeige erwähnt werden!
    """
    a = np.radians(np.asarray(ra_grad, dtype=float))
    d = np.radians(np.asarray(dec_grad, dtype=float))
    p = np.asarray(parallaxe_mas, dtype=float)
    vr = np.nan_to_num(np.asarray(radialgeschw, dtype=float), nan=0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        v_ost = KMS_PRO_AE_PRO_JAHR * np.asarray(pmra, dtype=float) / p
        v_nord = KMS_PRO_AE_PRO_JAHR * np.asarray(pmdec, dtype=float) / p

    # Einheitsvektoren im ICRS-System
    r_hat = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    ost = np.array([-np.sin(a), np.cos(a), np.zeros_like(a)])
    nord = np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)])
    v_icrs = vr * r_hat + v_ost * ost + v_nord * nord
    vx, vy, vz = ICRS_ZU_GALAKTISCH @ v_icrs
    return vx, vy, vz


def galaktozentrischer_radius(x_pc, y_pc, r0_pc: float):
    """Abstand eines Sterns von der Drehachse der Milchstraße (in der Ebene), in pc.

    x, y sind sonnenzentriert (x zeigt zum Zentrum). Das Zentrum liegt also bei
    x = r0, y = 0. Die winzige Neigung durch die Höhe der Sonne (~20 pc auf
    8 kpc, < 0,2°) wird hier vernachlässigt – für Filter und Anzeige genau genug.
    """
    x = np.asarray(x_pc, dtype=float)
    y = np.asarray(y_pc, dtype=float)
    return np.hypot(x - r0_pc, y)


def sektor_volumen(l_breite_grad: float, b_unten_grad: float, b_oben_grad: float,
                   r_innen_pc: float, r_aussen_pc: float) -> float:
    """Volumen eines Kugelsektors in pc³.

    V = Δl[rad] * (sin b_oben - sin b_unten) * (r_aussen³ - r_innen³) / 3
    Probe: über die ganze Kugel summiert ergibt das 4/3 * π * r³.
    """
    dl = np.radians(l_breite_grad)
    db = np.sin(np.radians(b_oben_grad)) - np.sin(np.radians(b_unten_grad))
    dr = (r_aussen_pc ** 3 - r_innen_pc ** 3) / 3.0
    return float(dl * db * dr)


PC_PRO_MYR_PRO_KMS = 1e6 * SEKUNDEN_PRO_JAHR / (KM_PRO_AE * AE_PRO_PC)      # 1 km/s = 1,022712165… pc pro Million Jahre
