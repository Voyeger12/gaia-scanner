"""Sternmassen und Prüfung, ob zwei Sterne aneinander gebunden sind."""

from __future__ import annotations

import numpy as np

from .grundlagen import AE_PRO_PC, KM_PRO_AE, KMS_PRO_AE_PRO_JAHR
from .position import _icrs_achsen


# ---------------------------------------------------------------- Gravitativ gebunden? (weite Doppelsterne)
# Gravitationskonstante in pc · (km/s)² / Sonnenmasse, aus GM der Sonne (IAU 2015 B3: 1,3271244 · 10¹¹ km³/s²)
G_PC_KMS2_PRO_MSONNE = 1.3271244e11 / (KM_PRO_AE * AE_PRO_PC)                # 4,30091727… · 10⁻³
# Masse auf der Hauptreihe aus der absoluten Helligkeit M_G: Median von Gaias eigenen Hauptstern-Massen (nss_masses.m1) an 78 000
# Hauptreihensternen in DR4 (gemessen 16.12.2026). Streuung 7 % (M_G = 5 bis 8) bis 15 % (M_G = 11). Die frühere Tabelle nach Pecaut &
# Mamajek (2013) lag bei roten Zwergen (M_G = 10,5 bis 13) 10–17 % zu hoch.
HAUPTREIHE_M_G = np.arange(0.0, 16.1, 0.5)
HAUPTREIHE_MASSE = np.array([2.886, 2.402, 2.075, 1.859, 1.633, 1.453, 1.299, 1.163, 1.069, 1.015, 0.971, 0.906, 0.837, 0.780, 0.724, 0.678, 0.633,
                             0.582, 0.519, 0.449, 0.382, 0.320, 0.273, 0.227, 0.184, 0.154, 0.131, 0.114, 0.107, 0.100, 0.093, 0.088, 0.083])
MASSE_WEISSER_ZWERG = 0.6                  # typische Masse eines Weißen Zwergs
# Mann et al. (2019, ApJ 871, 63, Tab. 6, n = 5; an Massen aus Doppelsternbahnen geeicht): log10 M = Σ aᵢ (M_Ks − 7,5)ⁱ, Fehler 2,1–2,5 %
_MANN = (-0.642, -0.208, -8.43e-4, 7.87e-3, 1.42e-4, -2.13e-4)
MANN_BEREICH = (4.5, 10.5)                 # M_Ks; von den Autoren empfohlen
# Die Formel gilt nur für rote Zwerge. Am hellen Ende (M_Ks = 4,5) sind 99,9 % von ihnen schwächer als M_G = 6,4 (gemessen an 35 069
# Sternen). Ist ein Stern heller oder blauer, gehört die Ks-Messung zu einem anderen Stern oder er ist zu metallarm für die Formel.
ROTER_ZWERG_MIN_M_G, ROTER_ZWERG_MIN_BP_RP = 6.4, 1.3


def masse_aus_ks(abs_ks) -> np.ndarray:
    """Masse eines roten Zwergs (Sonnenmassen) aus der absoluten Ks-Helligkeit; außerhalb von MANN_BEREICH NaN."""
    m = np.asarray(abs_ks, float)
    x = m - 7.5
    return np.where((m >= MANN_BEREICH[0]) & (m <= MANN_BEREICH[1]), 10.0 ** sum(a * x ** i for i, a in enumerate(_MANN)), np.nan)


def masse_aus_helligkeit(abs_g, bp_rp, wd_steigung: float, wd_achsenabschnitt: float, abs_ks=None, gaia_masse=None) -> np.ndarray:
    """Sternmasse (Sonnenmassen), die genaueste verfügbare: Gaias Masse (bei Doppelsternen die des ganzen Systems), rote Zwerge über
    M_Ks (Mann et al. 2019), sonst Hauptreihen-Tabelle über M_G; Weiße Zwerge 0,6. Unbekannt -> 1,0."""
    g = np.asarray(abs_g, float)
    m = np.interp(g, HAUPTREIHE_M_G, HAUPTREIHE_MASSE)
    if abs_ks is not None:
        aus_ks = masse_aus_ks(abs_ks)
        roter_zwerg = (g >= ROTER_ZWERG_MIN_M_G) & (np.asarray(bp_rp, float) >= ROTER_ZWERG_MIN_BP_RP)
        m = np.where(np.isfinite(aus_ks) & roter_zwerg, aus_ks, m)
    weisser_zwerg = g > wd_steigung * np.asarray(bp_rp, float) + wd_achsenabschnitt
    m = np.where(~np.isfinite(g), 1.0, np.where(weisser_zwerg, MASSE_WEISSER_ZWERG, m))
    if gaia_masse is not None:
        gm = np.asarray(gaia_masse, float)
        m = np.where(np.isfinite(gm) & (gm > 0), gm, m)
    return m


def gebunden_pruefung(ref: dict, nachbarn: dict, masse_ref: float, masse_nachbarn) -> dict:
    """Sind Nachbarn mit dem Bezugsstern gravitativ gebunden? (Verfahren wie El-Badry et al. 2021)

    ref / nachbarn: ra, dec (Grad), pmra, pmdec (mas/Jahr), parallax, parallax_error (mas, korrigiert);
    ref zusätzlich distanz_pc und radial_velocity (darf fehlen). Drei Bedingungen:
      1. Parallaxen gleich (|Δϖ| < 3σ) – beide Sterne gleich weit weg
      2. Tempo-Unterschied quer zur Blickrichtung < Fluchtgeschwindigkeit √(2 G M / s).
         Gerechnet bei GEMEINSAMER Entfernung (sonst vergrößert der Parallaxenfehler den Unterschied
         künstlich) und mit Perspektive: Was müsste der Nachbar zeigen, wenn er sich exakt wie der
         Bezugsstern bewegte? Die Abweichung davon ist die Bahnbewegung.
      3. Projizierter Abstand s < Gezeitenradius ~1,7 pc · (M/2 M☉)^(1/3) (Jiang & Tremaine 2010)
    Ohne Radialgeschwindigkeit des Bezugssterns fehlt ein Teil der Perspektiven-Korrektur (Hinweis).
    """
    d_pc = float(ref["distanz_pc"])
    r1, o1, n1 = _icrs_achsen(ref["ra"], ref["dec"])
    rv = ref.get("radial_velocity")
    rv = 0.0 if rv is None or not np.isfinite(rv) else float(rv)
    k = KMS_PRO_AE_PRO_JAHR * d_pc / 1000.0                          # mas/Jahr -> km/s bei Entfernung d
    v_ref = rv * r1 + k * float(ref["pmra"]) * o1 + k * float(ref["pmdec"]) * n1     # 3D-Bewegung (ICRS)
    r2, o2, n2 = _icrs_achsen(nachbarn["ra"], nachbarn["dec"])
    erwartet_ost, erwartet_nord = o2 @ v_ref, n2 @ v_ref              # so sähe "gleiche Bewegung" dort aus
    dv = np.hypot(k * np.asarray(nachbarn["pmra"], float) - erwartet_ost,
                  k * np.asarray(nachbarn["pmdec"], float) - erwartet_nord)
    winkel = np.arctan2(np.linalg.norm(np.cross(r2, r1), axis=-1), r2 @ r1)      # auch bei winzigen Winkeln genau (arccos nicht)
    s = winkel * d_pc                                                # projizierter Abstand (pc)
    m_ges = float(masse_ref) + np.asarray(masse_nachbarn, float)
    with np.errstate(divide="ignore"):
        v_flucht = np.sqrt(2.0 * G_PC_KMS2_PRO_MSONNE * m_ges / np.maximum(s, 1e-9))
    fehler = np.hypot(float(ref["parallax_error"]), np.asarray(nachbarn["parallax_error"], float))
    plx_gleich = np.abs(np.asarray(nachbarn["parallax"], float) - float(ref["parallax"])) < 3.0 * fehler
    gezeiten = 1.7 * (m_ges / 2.0) ** (1.0 / 3.0)
    return {"s_pc": s, "dv_quer_kms": dv, "v_flucht_kms": v_flucht, "parallaxe_gleich": plx_gleich,
            "gezeitenradius_pc": gezeiten,
            "gebunden": plx_gleich & (dv < v_flucht) & (s < gezeiten)}
