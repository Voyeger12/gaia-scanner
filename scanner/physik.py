"""Reine Rechenfunktionen (keine Ein-/Ausgabe) – dadurch leicht zu testen.

Einheiten in Gaia:
  parallax       -> Millibogensekunden (mas)
  pmra / pmdec   -> Millibogensekunden pro Jahr (mas/yr)
  Helligkeiten   -> Magnituden (mag); KLEINERE Zahl = HELLER
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# Umrechnungsfaktor: 1 AE/Jahr = 4.74047 km/s
KMS_PRO_AE_PRO_JAHR = 4.74047

# Faktor, der die MAD (median absolute deviation) in eine Standardabweichung
# umrechnet, falls die Daten normalverteilt sind.
MAD_ZU_SIGMA = 1.4826


def distanz_pc(parallaxe_mas):
    """Entfernung in Parsec = 1000 / Parallaxe[mas]."""
    parallaxe_mas = np.asarray(parallaxe_mas, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(parallaxe_mas > 0, 1000.0 / parallaxe_mas, np.nan)


def absolute_helligkeit(scheinbare_mag, parallaxe_mas):
    """Absolute Helligkeit M = m + 5*log10(Parallaxe[mas] / 100).

    Das ist die Helligkeit, die der Stern in 10 pc Entfernung hätte.
    Nur so kann man Sterne in unterschiedlicher Entfernung fair vergleichen.
    """
    m = np.asarray(scheinbare_mag, dtype=float)
    p = np.asarray(parallaxe_mas, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(p > 0, m + 5.0 * np.log10(p / 100.0), np.nan)


def tangentialgeschwindigkeit(pmra, pmdec, parallaxe_mas):
    """Geschwindigkeit quer zur Sichtlinie in km/s: v = 4.74 * µ / Parallaxe."""
    pm_gesamt = np.hypot(np.asarray(pmra, float), np.asarray(pmdec, float))
    p = np.asarray(parallaxe_mas, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(p > 0, KMS_PRO_AE_PRO_JAHR * pm_gesamt / p, np.nan)


# 1 km/s in Parsec pro Jahr (für die Zeitreise-Animation):
# 1 pc = 3.0857e13 km, 1 Jahr = 3.15576e7 s  ->  1 km/s = 1.0227e-6 pc/Jahr
PC_PRO_JAHR_PRO_KMS = 1.0227e-6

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


def robuste_statistik(werte) -> tuple[float, float]:
    """Median und robuste Standardabweichung (über die MAD).

    Robust heißt: Einzelne extreme Ausreißer verfälschen das Ergebnis kaum –
    wichtig, weil wir ja gerade nach Ausreißern suchen.
    """
    werte = np.asarray(werte, dtype=float)
    werte = werte[np.isfinite(werte)]
    if werte.size == 0:
        return np.nan, np.nan
    median = float(np.median(werte))
    mad = float(np.median(np.abs(werte - median)))
    return median, MAD_ZU_SIGMA * mad


def z_werte_in_farbklassen(
    farbe: pd.Series,
    wert: pd.Series,
    bin_breite: float,
    min_sterne: int,
    min_sigma: float = 0.02,
) -> pd.Series:
    """Berechnet für jeden Stern, wie ungewöhnlich 'wert' für seine Farbe ist.

    Vorgehen:
      1. Sterne nach Farbe (BP-RP) in Klassen der Breite 'bin_breite' sortieren.
      2. Pro Klasse Median und robuste Streuung von 'wert' bestimmen.
      3. z = (wert - median) / streuung  ->  "wie viele Sigma daneben?"

    Klassen mit weniger als 'min_sterne' Sternen bekommen z = NaN, weil dort
    keine verlässliche Statistik möglich ist.
    'min_sigma' verhindert Division durch (fast) null bei sehr engen Verteilungen.
    """
    if bin_breite <= 0:
        raise ValueError("bin_breite muss größer als 0 sein.")

    z = pd.Series(np.nan, index=wert.index, dtype=float)
    gueltig = farbe.notna() & wert.notna() & np.isfinite(farbe) & np.isfinite(wert)
    if not gueltig.any():
        return z

    klassen = np.floor(farbe[gueltig] / bin_breite).astype(int)
    for _, idx in wert[gueltig].groupby(klassen).groups.items():
        werte_klasse = wert.loc[idx]
        if len(werte_klasse) < min_sterne:
            continue
        median, sigma = robuste_statistik(werte_klasse)
        sigma = max(sigma, min_sigma)
        z.loc[idx] = (werte_klasse - median) / sigma
    return z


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


# =====================================================================
#  Bahnmodell für die kosmische Zeitachse (Epizykel-Näherung)
# =====================================================================
# Über Millionen Jahre laufen Sterne NICHT geradeaus, sondern um das galaktische
# Zentrum. Standardmodell der Galaxiendynamik für Scheibensterne (Binney & Tremaine,
# "Galactic Dynamics", Kap. 3.2.3): Jeder Stern hat eine Kreisbahn ("Führungszentrum")
# mit Radius Rg und pendelt darum
#   - radial (nach innen/außen) mit der Epizykelfrequenz kappa,
#   - vertikal (durch die Scheibe) mit der Frequenz nu.
# Annahmen: achsensymmetrische Galaxis (KEINE Spiralarme, KEIN Balken), kleine Abweichungen.
# Rotationskurve: leicht fallend, v(R) = v0 + Steigung · (R − R0) (Eilers et al. 2019: −1,7 km/s/kpc).
# Für Halo-Sterne und Sterne im Zentrum ist das ungenau -> dort nur Kreisbahn.
#
# Mittelebene: Die galaktische Ebene b = 0 geht durch die SONNE. Die Sonne steht aber ~21 pc
# ÜBER der wahren Mittelebene, Sgr A* liegt ~7 pc unter b = 0. Die Mittelebene ist darum leicht
# gekippt (~0,1°): sie geht durch Sgr A* und durch den Punkt 21 pc unter der Sonne.

PC_PRO_MYR_PRO_KMS = 1.0227    # 1 km/s = 1,0227 pc pro Million Jahre


def kreisgeschwindigkeit(R, v0_kms: float, r0_pc: float, steigung_kms_pro_pc: float = 0.0):
    """Geschwindigkeit einer Kreisbahn im Abstand R vom Zentrum (km/s), nie unter 20 % von v0."""
    return np.maximum(v0_kms + steigung_kms_pro_pc * (np.asarray(R, float) - r0_pc), 0.2 * v0_kms)


def fuehrungsradius(lz_kms_pc, v0_kms: float, r0_pc: float, steigung_kms_pro_pc: float = 0.0):
    """Radius der Kreisbahn mit gleichem Drehimpuls: löst R · v(R) = |Lz| (Lz in km/s · pc).

    Mit v(R) = v0 + s (R − R0) ist das eine quadratische Gleichung s R² + (v0 − s R0) R − |Lz| = 0.
    """
    L = np.abs(np.asarray(lz_kms_pc, float))
    s = float(steigung_kms_pro_pc)
    if s == 0.0:
        return L / v0_kms
    c = v0_kms - s * r0_pc
    diskriminante = c * c + 4.0 * s * L
    with np.errstate(invalid="ignore"):
        rg = (-c + np.sqrt(np.maximum(diskriminante, 0.0))) / (2.0 * s)
    # Jenseits des Gültigkeitsbereichs (riesiger Drehimpuls): mit der Mindestgeschwindigkeit rechnen
    return np.where(diskriminante > 0, rg, L / (0.2 * v0_kms))


def mittelebene_z(x, sgra, z_sonne_pc: float):
    """Höhe der galaktischen Mittelebene (Kartenkoordinaten) an der Stelle x.

    Geht durch Sgr A* (bei x = sgra.x) und liegt bei x = 0 (Sonne) z_sonne_pc unter der Sonne.
    """
    return -z_sonne_pc + np.asarray(x, float) * (sgra[2] + z_sonne_pc) / sgra[0]


def epizykel_parameter(x, y, z, vx, vy, vz, sgra, v_sonne_kms, v_kreis_kms: float,
                       nu_sonne_pro_myr: float, r0_pc: float, skalenlaenge_pc: float,
                       steigung_kms_pro_pc: float = 0.0, z_sonne_pc: float | None = None) -> dict:
    """Berechnet aus heutiger Position + Geschwindigkeit die Bahnparameter jedes Sterns.

    x, y, z     : sonnenzentriert (pc), wie in der Karte
    vx, vy, vz  : Geschwindigkeit relativ zur Sonne (km/s); NaN -> 0
    sgra        : Position des galaktischen Zentrums (pc), sonnenzentriert
    v_sonne_kms : Geschwindigkeit der Sonne um das Zentrum (km/s, gleiche Achsen)
    v_kreis_kms : Kreisgeschwindigkeit bei der Sonne (Abstand r0_pc)
    steigung_kms_pro_pc : Änderung der Kreisgeschwindigkeit nach außen (0 = flache Kurve)
    z_sonne_pc  : Höhe der Sonne über der Mittelebene (None = Ebene waagrecht durch Sgr A*)
    """
    X = np.asarray(x, float) - sgra[0]
    Y = np.asarray(y, float) - sgra[1]
    z_mitte = sgra[2] if z_sonne_pc is None else mittelebene_z(x, sgra, z_sonne_pc)
    Z = np.asarray(z, float) - z_mitte
    # galaktozentrische Geschwindigkeit in pc/Myr = eigene (relativ zur Sonne) + die der Sonne
    vX = (np.nan_to_num(np.asarray(vx, float)) + v_sonne_kms[0]) * PC_PRO_MYR_PRO_KMS
    vY = (np.nan_to_num(np.asarray(vy, float)) + v_sonne_kms[1]) * PC_PRO_MYR_PRO_KMS
    vZ = (np.nan_to_num(np.asarray(vz, float)) + v_sonne_kms[2]) * PC_PRO_MYR_PRO_KMS

    def frequenzen(radius):
        """Winkelgeschwindigkeit Omega und Epizykelfrequenz kappa (1/Myr) auf einer Kreisbahn.

        kappa² = 2 Omega² (1 + dlnv/dlnR); flache Kurve -> kappa = sqrt(2) Omega.
        """
        v = kreisgeschwindigkeit(radius, v_kreis_kms, r0_pc, steigung_kms_pro_pc)
        omega = v * PC_PRO_MYR_PRO_KMS / radius
        beta = np.clip(steigung_kms_pro_pc * radius / v, -0.5, 1.0)
        return omega, omega * np.sqrt(2.0 * (1.0 + beta))

    R = np.maximum(np.hypot(X, Y), 1e-6)
    phi = np.arctan2(Y, X)
    vR = (X * vX + Y * vY) / R
    Lz = X * vY - Y * vX                        # Drehimpuls (Vorzeichen = Drehsinn), pc²/Myr
    s = np.where(Lz >= 0, 1.0, -1.0)
    Rg = np.maximum(fuehrungsradius(Lz / PC_PRO_MYR_PRO_KMS, v_kreis_kms, r0_pc, steigung_kms_pro_pc), 50.0)
    omega, kappa = frequenzen(Rg)
    a, b = R - Rg, vR / kappa

    # Gültigkeit: kleine Abweichung und nicht im Zentrum -> sonst nur Kreisbahn
    gueltig = (np.abs(a) < 0.5 * Rg) & (Rg > 1000.0) & (np.hypot(a, b) < 0.5 * Rg)
    a = np.where(gueltig, a, 0.0)
    b = np.where(gueltig, b, 0.0)
    Rg = np.where(gueltig, Rg, R)
    omega, kappa = frequenzen(Rg)
    gamma = 2.0 * omega / kappa                 # Verhältnis tangentiale/radiale Auslenkung
    y0 = gamma * b
    phig0 = phi - s * y0 / Rg                   # Winkel des Führungszentrums bei t = 0

    # Vertikale Frequenz: nimmt nach außen ab (Scheibe wird dünner)
    nu = np.clip(nu_sonne_pro_myr * np.exp(-(Rg - r0_pc) / (2 * skalenlaenge_pc)), 0.02, 0.5)
    return {"rg": Rg, "phig0": phig0, "s_omega": s * omega, "kappa": kappa, "gamma": gamma, "a": a, "b": b,
            "z0": Z, "zv": vZ / nu, "nu": nu, "gueltig": gueltig, "z_sonne": z_sonne_pc}


def epizykel_position(p: dict, t_myr: float, sgra) -> tuple:
    """Position (sonnenzentrierte Kartenkoordinaten, pc) zur Zeit t (Millionen Jahre)."""
    kt = p["kappa"] * t_myr
    gamma = p.get("gamma", np.sqrt(2.0))
    xr = p["a"] * np.cos(kt) + p["b"] * np.sin(kt)                  # radiale Abweichung
    yr = -gamma * (p["a"] * np.sin(kt) - p["b"] * np.cos(kt))      # tangentiale Abweichung
    R = p["rg"] + xr
    phi = p["phig0"] + p["s_omega"] * t_myr + np.sign(p["s_omega"]) * yr / p["rg"]
    z = p["z0"] * np.cos(p["nu"] * t_myr) + p["zv"] * np.sin(p["nu"] * t_myr)
    x_neu = R * np.cos(phi) + sgra[0]
    z_mitte = sgra[2] if p.get("z_sonne") is None else mittelebene_z(x_neu, sgra, p["z_sonne"])
    return x_neu, R * np.sin(phi) + sgra[1], z + z_mitte


# ---------------------------------------------------------------- Positionsabgleich
MAS_PRO_GRAD = 3.6e6


def position_zur_epoche(ra_grad, dec_grad, pmra_mas, pmdec_mas, dt_jahre):
    """Himmelsposition dt Jahre später (negativ = früher), geradlinig mit der Eigenbewegung.

    pmra ist bei Gaia schon mit cos(dec) multipliziert (μα*) – darum hier wieder teilen.
    Für Zeiträume von Jahrzehnten ist die geradlinige Näherung weit genauer als 0,1".
    Fehlende Eigenbewegung (NaN) -> Position bleibt unverändert.
    """
    ra = np.asarray(ra_grad, float)
    dec = np.asarray(dec_grad, float)
    pmra = np.nan_to_num(np.asarray(pmra_mas, float))
    pmdec = np.nan_to_num(np.asarray(pmdec_mas, float))
    cos_dec = np.maximum(np.cos(np.radians(dec)), 1e-9)
    neu_dec = dec + pmdec * dt_jahre / MAS_PRO_GRAD
    neu_ra = (ra + pmra * dt_jahre / (MAS_PRO_GRAD * cos_dec)) % 360.0
    return neu_ra, neu_dec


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


# ---------------------------------------------------------------- Mitbeweger
def _querkomponente(v: np.ndarray, richtung: np.ndarray) -> np.ndarray:
    """Anteil der Geschwindigkeit quer zur Blickrichtung (Radialanteil abziehen)."""
    return v - np.sum(v * richtung, axis=-1, keepdims=True) * richtung


def geschwindigkeitsabstand(pos: np.ndarray, vel: np.ndarray, rv_bekannt: np.ndarray,
                            v_ref: np.ndarray, ref_rv_bekannt: bool) -> tuple[np.ndarray, np.ndarray]:
    """Wie stark weicht jeder Stern von der Bewegung eines Bezugssterns ab (km/s)?

    pos, vel : (n, 3) sonnenzentriert; vel enthält ohne Radialgeschwindigkeit nur die Querbewegung
    v_ref    : Geschwindigkeit des Bezugssterns
    Rückgabe : (Abstand, sicher) – sicher = beide Radialgeschwindigkeiten bekannt, voller 3D-Vergleich.

    Fehlt eine Radialgeschwindigkeit, wird nur quer zur Blickrichtung verglichen: Man legt die
    Bezugsbewegung auf die Himmelsebene des anderen Sterns (Perspektive!) und vergleicht dort.
    """
    pos = np.atleast_2d(np.asarray(pos, float))
    vel = np.nan_to_num(np.atleast_2d(np.asarray(vel, float)))
    v_ref = np.nan_to_num(np.asarray(v_ref, float))
    richtung = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-12)
    sicher = np.asarray(rv_bekannt, bool) & bool(ref_rv_bekannt)
    voll = np.linalg.norm(vel - v_ref, axis=1)
    quer = np.linalg.norm(_querkomponente(vel, richtung) - _querkomponente(np.broadcast_to(v_ref, vel.shape), richtung), axis=1)
    return np.where(sicher, voll, quer), sicher


def zufalls_mitbeweger(pos, vel, rv_bekannt, v_ref, ref_rv_bekannt: bool, max_dv: float) -> float:
    """Kontrollprobe: Wie viele Sterne träfen eine ERFUNDENE Bewegung zufällig?

    Dieselbe Suche mit einer um 4·max_dv verschobenen Bezugsgeschwindigkeit (sechs Richtungen),
    Mittelwert. Sind die echten Treffer nicht deutlich mehr, ist die "Gruppe" wahrscheinlich Zufall.
    """
    zahlen = []
    for achse in range(3):
        for vorzeichen in (-1.0, 1.0):
            verschoben = np.nan_to_num(np.asarray(v_ref, float)).copy()
            verschoben[achse] += vorzeichen * 4.0 * max_dv
            abstand, _ = geschwindigkeitsabstand(pos, vel, rv_bekannt, verschoben, ref_rv_bekannt)
            zahlen.append(int((abstand <= max_dv).sum()))
    return float(np.mean(zahlen))
