"""Himmelspositionen: Bewegung zwischen Epochen, Abstände, Partnersuche."""

from __future__ import annotations

import numpy as np

from .grundlagen import KMS_PRO_AE_PRO_JAHR


# ---------------------------------------------------------------- Positionsabgleich
MAS_PRO_GRAD = 3.6e6


def position_zur_epoche(ra_grad, dec_grad, pmra_mas, pmdec_mas, dt_jahre, parallaxe_mas=0.0, radialgeschw_kms=0.0):
    """Himmelsposition dt Jahre später (negativ = früher) bei gleichförmiger Bewegung im Raum.

    Exakt gerechnet (Butkevich & Lindegren 2014, A&A 570, A62; ohne Lichtlaufzeit): Der Stern läuft geradlinig im RAUM, sein Weg am
    Himmel ist darum weder in α noch in δ gleichmäßig. u(t) = [r (1 + ζt) + (p μα* + q μδ) t] / |…| mit ζ = v_r ϖ / 4,74 (er kommt
    näher, also wird die Eigenbewegung größer). Die frühere lineare Formel lag bei Barnards Stern nach 20 Jahren 0,26″ daneben.
    pmra ist bei Gaia schon mit cos(dec) multipliziert (μα*). Fehlende Eigenbewegung: Position bleibt; fehlende Parallaxe oder
    Radialgeschwindigkeit: ohne die Änderung durch die Annäherung."""
    ra, dec = np.asarray(ra_grad, float), np.asarray(dec_grad, float)
    a, d = np.radians(ra), np.radians(dec)
    rad = np.radians(1.0 / MAS_PRO_GRAD)
    dt = np.asarray(dt_jahre, float)
    t_ost, t_nord = (np.nan_to_num(np.asarray(m, float)) * rad * dt for m in (pmra_mas, pmdec_mas))
    naeher = 1.0 + np.nan_to_num(np.asarray(radialgeschw_kms, float) * np.asarray(parallaxe_mas, float)) / KMS_PRO_AE_PRO_JAHR * rad * dt
    x = np.cos(d) * np.cos(a) * naeher - np.sin(a) * t_ost - np.sin(d) * np.cos(a) * t_nord
    y = np.cos(d) * np.sin(a) * naeher + np.cos(a) * t_ost - np.sin(d) * np.sin(a) * t_nord
    z = np.sin(d) * naeher + np.cos(d) * t_nord
    ruht = (t_ost == 0) & (t_nord == 0)                                # ohne Bewegung: genau derselbe Wert, kein Rundungsfehler
    return np.where(ruht, ra, np.degrees(np.arctan2(y, x)) % 360.0)[()], np.where(ruht, dec, np.degrees(np.arctan2(z, np.hypot(x, y))))[()]


def winkelabstand_bogensek(ra1, dec1, ra2, dec2):
    """Winkelabstand zweier Himmelspositionen in Bogensekunden (Haversine, numerisch stabil)."""
    ra1, dec1, ra2, dec2 = (np.radians(np.asarray(v, float)) for v in (ra1, dec1, ra2, dec2))
    s = (np.sin((dec2 - dec1) / 2) ** 2
         + np.cos(dec1) * np.cos(dec2) * np.sin((ra2 - ra1) / 2) ** 2)
    return np.degrees(2 * np.arcsin(np.sqrt(np.clip(s, 0.0, 1.0)))) * 3600.0


def partner_im_umkreis(ra, dec, kat_ra, kat_dec, radius_bogensek: float) -> tuple[np.ndarray, np.ndarray]:
    """Alle Katalogeinträge innerhalb radius um EINE Position – (Indizes, Abstände), nach Abstand sortiert.

    Vorfilter über die Deklination (billig), dann der genaue Abstand nur für die wenigen übrigen.
    """
    kat_ra = np.asarray(kat_ra, float)
    kat_dec = np.asarray(kat_dec, float)
    band = np.abs(kat_dec - dec) <= radius_bogensek / 3600.0
    kandidaten = np.flatnonzero(band)
    if not len(kandidaten):
        return kandidaten, np.array([])
    abstand = winkelabstand_bogensek(ra, dec, kat_ra[kandidaten], kat_dec[kandidaten])
    drin = abstand <= radius_bogensek
    reihenfolge = np.argsort(abstand[drin])
    return kandidaten[drin][reihenfolge], abstand[drin][reihenfolge]


def _icrs_achsen(ra_grad, dec_grad):
    """Einheitsvektoren Blickrichtung, Ost, Nord (ICRS) an einer Himmelsposition."""
    a, d = np.radians(np.asarray(ra_grad, float)), np.radians(np.asarray(dec_grad, float))
    r = np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], axis=-1)
    ost = np.stack([-np.sin(a), np.cos(a), np.zeros_like(a)], axis=-1)
    nord = np.stack([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)], axis=-1)
    return r, ost, nord
