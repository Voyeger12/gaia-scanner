"""Erzeugt künstliche, aber realistisch aufgebaute Testdaten.

Zweck: Das komplette Programm lässt sich OHNE Internet ausprobieren und testen.
Es werden absichtlich einige "Anomalien" eingebaut, damit man sieht, ob die
Detektoren sie finden. Diese Daten sind NICHT echt!
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .physik import KMS_PRO_AE_PRO_JAHR

# Grobe Hauptreihe: Farbe BP-RP -> absolute Helligkeit M_G
# Hauptreihe und Farbverteilung nach echten Gaia-DR4-Sternen (gemessen 16.12.2026): Median der absoluten Helligkeit je Farbe aus
# der sauberen Stichprobe (752 000 Sterne näher als 250 pc), Häufigkeit der Farben aus 6 801 Sternen näher als 40 pc. Vorher waren rote
# Zwerge bis zu 1,5 mag zu dunkel und viel zu zahlreich; der HR-Detektor meldete darum 11 % der Demo-Sterne.
_HR_FARBE = np.array([0.14, 0.41, 0.67, 0.86, 1.12, 1.37, 1.63, 1.88, 2.14, 2.39, 2.63, 2.86, 3.09, 3.33, 3.59, 3.84, 4.09, 4.33])
_HR_MAG = np.array([1.65, 2.45, 3.69, 4.94, 6.02, 6.81, 7.50, 8.19, 8.91, 9.72, 10.48, 11.17, 11.78, 12.41, 12.97, 13.47, 13.91, 14.27])
# Streuung um den Median (mag): nach oben größer, weil dort unaufgelöste Doppelsterne und junge Sterne stehen
_STREU_FARBE = np.array([0.25, 0.75, 1.25, 1.75, 2.25, 2.75, 3.25, 3.85])
_STREU_HELLER = np.array([0.62, 0.49, 0.19, 0.18, 0.34, 0.47, 0.54, 0.89])
_STREU_DUNKLER = np.array([0.29, 0.23, 0.15, 0.23, 0.47, 0.44, 0.32, 0.20])
_FARB_GRENZEN = np.arange(0.0, 4.26, 0.25)
_FARB_ANTEIL = np.array([0.0015, 0.0063, 0.0320, 0.0586, 0.0422, 0.0349, 0.0313, 0.0397, 0.0637, 0.1057, 0.1403, 0.1350, 0.0998,
                         0.0589, 0.0430, 0.0236, 0.0244])

# So viele Sterne jeder Sorte werden eingeschleust (Tests prüfen diese Zahlen).
ANZAHL_IR_ANOMALIEN = 5
ANZAHL_VERDUNKELTE = 3
ANZAHL_SCHNELLE = 4
HAUFEN_GROESSE = 150


def _wise_qualitaet(mag: np.ndarray, grenze_a: float, grenze_b: float) -> np.ndarray:
    return np.where(mag < grenze_a, "A", np.where(mag < grenze_b, "B", "U"))


def _demo_vertrauen(n: int, seed: int, geschuetzt=(), anteil_schlecht: float = 0.03) -> np.ndarray:
    """Künstliche Vertrauenswerte: fast alle solide, wenige unglaubwürdig (eigener Zufallsgenerator,
    damit sich an den übrigen Demo-Werten nichts ändert)."""
    zufall = np.random.default_rng(seed + 1000)
    wert = zufall.uniform(0.9, 1.0, n)
    schlecht = zufall.random(n) < anteil_schlecht
    wert[schlecht] = zufall.uniform(0.0, 0.4, int(schlecht.sum()))
    wert[np.asarray(geschuetzt, dtype=int)] = 0.99          # eingebaute Anomalien bleiben prüfbar
    return wert


def erzeuge_demo_daten(max_distanz_pc: float = 50.0, dichte_pro_pc3: float = 0.06,
                       seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    volumen = 4.0 / 3.0 * np.pi * max_distanz_pc ** 3
    n = int(dichte_pro_pc3 * volumen)

    # Gleichmäßig im Kugelvolumen verteilt: r ~ R * u^(1/3)
    d = max_distanz_pc * rng.random(n) ** (1 / 3)
    d = np.clip(d, 1.0, None)
    l = rng.uniform(0, 360, n)
    b = np.degrees(np.arcsin(rng.uniform(-1, 1, n)))  # gleichmäßig auf der Kugel

    # Ein Sternhaufen / Bewegungsgruppe als Überdichte
    l[:HAUFEN_GROESSE] = rng.normal(100.0, 3.0, HAUFEN_GROESSE) % 360
    b[:HAUFEN_GROESSE] = np.clip(rng.normal(45.0, 3.0, HAUFEN_GROESSE), -89, 89)
    d[:HAUFEN_GROESSE] = rng.normal(25.0, 1.5, HAUFEN_GROESSE)

    # Farben: rote Zwerge sind am häufigsten
    bp_rp = np.interp(rng.random(n), np.r_[0.0, np.cumsum(_FARB_ANTEIL) / _FARB_ANTEIL.sum()], _FARB_GRENZEN)
    # Nach unten endet die echte Verteilung schärfer als eine Normalverteilung (99,9 % liegen innerhalb von ~2,5 Streuungen:
    # darunter kommen nur noch sehr metallarme Sterne) -> oberhalb von 2,5 neu ziehen
    z = rng.normal(0, 1, n)
    while (weit := z > 2.5).any():
        z[weit] = rng.normal(0, 1, int(weit.sum()))
    streuung = np.where(z < 0, np.interp(bp_rp, _STREU_FARBE, _STREU_HELLER), np.interp(bp_rp, _STREU_FARBE, _STREU_DUNKLER))
    abs_g = np.interp(bp_rp, _HR_FARBE, _HR_MAG) + z * streuung

    # ~6 % Weiße Zwerge
    wd = rng.random(n) < 0.06
    wd[:HAUFEN_GROESSE] = False
    bp_rp[wd] = rng.uniform(-0.3, 1.2, wd.sum())
    abs_g[wd] = 11.0 + 3.0 * bp_rp[wd] + rng.normal(0, 0.3, wd.sum())

    parallax = 1000.0 / d
    g = abs_g + 5 * np.log10(d) - 5

    # Bewegung: Scheibensterne ~ 30 km/s Streuung pro Richtung
    v1, v2 = rng.normal(0, 30, n), rng.normal(0, 30, n)
    pmra = v1 * parallax / KMS_PRO_AE_PRO_JAHR
    pmdec = v2 * parallax / KMS_PRO_AE_PRO_JAHR

    ruwe = rng.lognormal(0.0, 0.08, n)
    doppel = rng.random(n) < 0.08
    ruwe[doppel] = rng.uniform(1.5, 6.0, doppel.sum())

    # WISE: W1 aus G und Farbe, W3/W4 fast gleich W1 (Photosphäre)
    w1 = g - (0.3 + 1.2 * bp_rp) + rng.normal(0, 0.03, n)
    w2 = w1 + rng.normal(0, 0.03, n)
    w3 = w1 - (0.03 + 0.04 * bp_rp) + rng.normal(0, 0.05, n)
    w4 = w1 - (0.05 + 0.04 * bp_rp) + rng.normal(0, 0.10, n)
    # 2MASS (Nahinfrarot): Ks liegt bei Sternoberflächen knapp über W1, J/H etwas heller im Blauen
    ks = w1 + 0.05 + 0.03 * bp_rp + rng.normal(0, 0.03, n)
    h = ks + 0.08 + 0.06 * bp_rp + rng.normal(0, 0.03, n)
    j = h + 0.25 + 0.15 * bp_rp + rng.normal(0, 0.03, n)

    # ---- Eingebaute Anomalien (Indizes hinter dem Haufen, keine Weißen Zwerge)
    frei = np.where(~wd)[0]
    # nur Sterne, die WISE nicht überbelichten (W1 > 8.5) und gut messbar sind
    frei = frei[(frei >= HAUFEN_GROESSE) & (bp_rp[frei] < 2.5) & (w1[frei] > 8.5)]
    # Die NÄCHSTEN geeigneten Sterne nehmen (gut gemessen). Früher galt eine feste Grenze
    # "< 20 pc" – bei dünn besetzten Demo-Daten gab es dort zu wenige Sterne, und die
    # Anomalie-Gruppen überschnitten sich (ein Stern wurde zweimal "verändert").
    frei = frei[np.argsort(d[frei])][:max(60, ANZAHL_IR_ANOMALIEN + ANZAHL_VERDUNKELTE + ANZAHL_SCHNELLE)]
    # (Bei winzigen Test-Datensätzen gibt es ggf. weniger Anomalien – das ist in Ordnung.)
    # Abwärme-Sterne: hell genug, dass WISE sie auch ohne Überschuss sähe (sonst bliebe die Herkunft des Lichts offen)
    hell_genug = np.where(~wd & (np.arange(len(wd)) >= HAUFEN_GROESSE) & (bp_rp < 2.5) & (w1 > 8.5) & (w1 < 10.8))[0]
    i_ir = hell_genug[np.argsort(d[hell_genug], kind="stable")][:ANZAHL_IR_ANOMALIEN]
    frei = np.r_[i_ir, frei[~np.isin(frei, i_ir)]]
    w3[i_ir] -= 1.5                 # heller im Infrarot = Abwärme
    w4[i_ir] -= 3.0
    i_dunkel = frei[ANZAHL_IR_ANOMALIEN:ANZAHL_IR_ANOMALIEN + ANZAHL_VERDUNKELTE]
    # Sternlicht teilweise verdeckt: 4 mag, damit auch der metallärmste erlaubte Stern nicht so dunkel wäre (bei 3 mag blieben teils nur 0,3 mag)
    for helligkeit in (g, w1, w2, j, h, ks):
        helligkeit[i_dunkel] += 4.0
    i_schnell = frei[-ANZAHL_SCHNELLE:]
    pmra[i_schnell] = 600.0 * parallax[i_schnell] / KMS_PRO_AE_PRO_JAHR

    ph_qual = np.char.add(np.char.add(_wise_qualitaet(w1, 14, 16), _wise_qualitaet(w2, 13.5, 15.5)),
                          np.char.add(_wise_qualitaet(w3, 10.5, 11.5), _wise_qualitaet(w4, 7.0, 8.0)))
    cc_flags = np.where(rng.random(n) < 0.03, "D000", "0000")
    # Eingebaute Anomalien bekommen IMMER saubere Flags. Sonst könnte der Zufall
    # einem Test-Stern ein Artefakt-Flag geben und der Detektor würde ihn (zu Recht)
    # ignorieren – der Test wäre dann vom Zufall abhängig.
    eingebaut = np.r_[i_ir, i_dunkel, i_schnell]
    cc_flags[eingebaut] = "0000"
    ruwe[eingebaut] = np.minimum(ruwe[eingebaut], 1.1)       # ebenso: zufällige Doppelsterne gehören nicht in die saubere HR-Stichprobe

    # Galaktische -> äquatoriale Koordinaten (nur für die Vollständigkeit)
    try:
        from astropy import units as u
        from astropy.coordinates import SkyCoord
        himmel = SkyCoord(l=l * u.deg, b=b * u.deg, frame="galactic").icrs
        ra, dec = himmel.ra.deg, himmel.dec.deg
    except ImportError:  # pragma: no cover
        ra, dec = np.full(n, np.nan), np.full(n, np.nan)

    return pd.DataFrame({
        "source_id": np.arange(1, n + 1, dtype="int64") * 1000 + 7,
        "ra": ra, "dec": dec, "l": l, "b": b,
        "parallax": parallax,
        "parallax_over_error": (guete := rng.uniform(20, 2000, n)),
        "parallax_error": parallax / guete,
        "pmra": pmra, "pmdec": pmdec,
        "radial_velocity": np.where(rng.random(n) < 0.3, rng.normal(0, 30, n), np.nan),
        "phot_g_mean_mag": g, "bp_rp": bp_rp, "ruwe": ruwe,
        "w1mpro": w1, "w2mpro": w2, "w3mpro": w3, "w4mpro": w4,
        "ph_qual": ph_qual.astype(object), "cc_flags": cc_flags.astype(object),
        "j_m": j, "h_m": h, "ks_m": ks,
        "fidelity": _demo_vertrauen(n, seed, geschuetzt=np.r_[i_ir, i_dunkel, i_schnell]),
        # 2MASS-Qualität: A bis ~14,3 mag (Ks), darüber nur noch Obergrenzen (U)
        "tmass_ph_qual": np.where(ks < 14.3, "AAA", "AAU").astype(object),
    })


# =====================================================================
#  Demo-Galaxis (künstlich!) für den Galaxis-Modus ohne Archivzugang
# =====================================================================
def _galaktisch_zu_aequatorial(l_grad, b_grad):
    """Umkehrung der Drehung ICRS -> galaktisch (Matrix transponiert)."""
    from .physik import ICRS_ZU_GALAKTISCH
    l, b = np.radians(l_grad), np.radians(b_grad)
    r = ICRS_ZU_GALAKTISCH.T @ np.array([np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.sin(b)])
    ra = np.degrees(np.arctan2(r[1], r[0])) % 360
    dec = np.degrees(np.arcsin(np.clip(r[2], -1, 1)))
    return ra, dec


def _geschwindigkeit_zu_messwerten(ra, dec, d_pc, v_gal):
    """3D-Geschwindigkeit (galaktisch, km/s) -> pmra, pmdec [mas/Jahr], Radialgeschw. [km/s].

    Genau die Umkehrung von physik.raumgeschwindigkeit_galaktisch."""
    from .physik import ICRS_ZU_GALAKTISCH, KMS_PRO_AE_PRO_JAHR
    a, d = np.radians(ra), np.radians(dec)
    v = ICRS_ZU_GALAKTISCH.T @ v_gal
    r_hat = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    ost = np.array([-np.sin(a), np.cos(a), np.zeros_like(a)])
    nord = np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)])
    parallaxe = 1000.0 / d_pc
    pmra = (v * ost).sum(0) * parallaxe / KMS_PRO_AE_PRO_JAHR
    pmdec = (v * nord).sum(0) * parallaxe / KMS_PRO_AE_PRO_JAHR
    return pmra, pmdec, (v * r_hat).sum(0)


def erzeuge_demo_galaxis(r0_pc: float = 8178.0, z_sonne_pc: float = 20.8,
                         anzahl_kandidaten: int = 1_500_000, seed: int = 11) -> pd.DataFrame:
    """Künstliche Milchstraße, 'beobachtet' wie von Gaia (Helligkeitsgrenze + Staub).

    Modell (stark vereinfacht, nur für die Demo!):
      - Scheibe: exponentiell (Skalenlänge 2,6 kpc, Skalenhöhe 300 pc), 4 Spiralarme
      - Balken im Zentrum: 4,5 × 1,5 × 1 kpc, 27° zur Linie Sonne–Zentrum
      - Drehung: flache Rotationskurve 230 km/s, Sonne bewegt sich mit 245 km/s
    Rückgabe: Spalten wie eine Archiv-Kachel der Schicht 'fern' (mit r_med_geo).
    """
    rng = np.random.default_rng(seed)
    n = anzahl_kandidaten
    balken = rng.random(n) < 0.15

    # --- Scheibe mit Spiralarmen (Arme durch "Zurückweisen" verstärkt)
    R = rng.gamma(2.0, 2600.0, n)                      # Flächendichte ~ R·exp(-R/h)
    phi = rng.uniform(0, 2 * np.pi, n)
    steigung = np.tan(np.radians(12.0))                # Steigungswinkel der Arme
    arm_phase = 4 * (phi - np.log(np.maximum(R, 1.0) / 3000.0) / steigung)
    behalten = (rng.random(n) < 0.35 + 0.65 * (0.5 + 0.5 * np.cos(arm_phase)) ** 4) & (R < 18000)
    X, Y = R * np.cos(phi), R * np.sin(phi)
    Z = rng.laplace(0, 300.0, n)

    # --- Balken
    nb = balken.sum()
    bx, by, bz = rng.normal(0, 1500, nb), rng.normal(0, 500, nb), rng.normal(0, 330, nb)
    w = np.radians(27.0)
    X[balken] = bx * np.cos(w) - by * np.sin(w)
    Y[balken] = bx * np.sin(w) + by * np.cos(w)
    Z[balken] = bz
    behalten |= balken
    X, Y, Z, R = X[behalten], Y[behalten], Z[behalten], np.hypot(X[behalten], Y[behalten])
    n = len(X)

    # Galaktozentrisch -> sonnenzentriert (Sonne bei X = -R0, x zeigt zum Zentrum)
    x, y, z = X + r0_pc, Y, Z - z_sonne_pc
    d = np.sqrt(x * x + y * y + z * z)
    l = np.degrees(np.arctan2(y, x)) % 360
    b = np.degrees(np.arcsin(z / d))

    # --- Helligkeit: 12 % Riesen, Rest Hauptreihe; Staub dämpft in der Ebene
    riese = rng.random(n) < 0.12
    M = np.where(riese, rng.normal(0.7, 0.8, n), rng.uniform(1.0, 9.0, n))
    staub = 0.9 * (d / 1000.0) * np.exp(-np.abs(z) / 150.0)  # mag, grob
    G = M + 5 * np.log10(d) - 5 + staub
    sichtbar = (G < 20.7) & (d > 30)
    sel = np.where(sichtbar)[0]
    if len(sel) > 200_000:                              # Stichprobe wie random_index
        sel = rng.choice(sel, 200_000, replace=False)

    x, y, z, d, l, b, G, M, R, riese = (np.asarray(v)[sel] for v in (x, y, z, d, l, b, G, M, R, riese))
    phi_s = np.arctan2(Y[sel], X[sel])
    bp_rp = np.where(riese, rng.normal(1.25, 0.15, len(sel)), np.clip(0.05 + 0.29 * M + rng.normal(0, 0.08, len(sel)), -0.2, 3.5))
    bp_rp = bp_rp + staub[sel] * 0.45                   # Rötung durch Staub

    # --- Geschwindigkeit: Rotation um das Zentrum minus Sonnenbewegung (+ etwas Streuung)
    v_rot = 230.0 * np.clip(R / 1500.0, 0, 1)           # innen: langsamer (Balken)
    # Drehsinn: Die Sonne (bei phi = 180°) muss sich in +y-Richtung (l = 90°) bewegen
    v_gc = np.array([v_rot * np.sin(phi_s), -v_rot * np.cos(phi_s), np.zeros(len(sel))])
    v_gc += rng.normal(0, 25, v_gc.shape)
    v_sonne = np.array([[11.1], [245.0], [7.3]])        # Schönrich et al. 2010 + Kreisbahn
    v_rel = v_gc - v_sonne                              # Bewegung relativ zur Sonne

    ra, dec = _galaktisch_zu_aequatorial(l, b)
    pmra, pmdec, rv = _geschwindigkeit_zu_messwerten(ra, dec, d, v_rel)

    fehler = 0.02 * 10 ** (0.2 * np.clip(G - 15, -3, 6))   # Parallaxenfehler [mas] wächst mit G
    parallaxe = 1000.0 / d + rng.normal(0, fehler)
    r_med = d * np.exp(rng.normal(0, np.clip(fehler * d / 1000.0, 0.01, 0.4)))
    # Zufällige, eindeutige 19-stellige IDs (wie bei Gaia)
    ids = np.unique(rng.integers(10**15, 6 * 10**18, int(len(sel) * 1.01), dtype=np.int64))[:len(sel)]
    rng.shuffle(ids)
    return pd.DataFrame({
        "source_id": ids, "ra": ra, "dec": dec, "l": l, "b": b,
        "parallax": parallaxe, "parallax_error": fehler, "parallax_over_error": parallaxe / fehler,
        "pmra": pmra, "pmdec": pmdec, "radial_velocity": np.where(G < 14, rv, np.nan),
        "phot_g_mean_mag": G, "bp_rp": bp_rp, "ruwe": rng.lognormal(0, 0.1, len(sel)),
        "r_med_geo": r_med, "r_lo_geo": r_med * 0.85, "r_hi_geo": r_med * 1.15,
    })


# Status-Mischung der Demo-TOIs (etwa wie im echten Katalog: viele Kandidaten, einige Fehlalarme)
DEMO_TOI_STATUS = ["PC", "PC", "PC", "PC", "CP", "KP", "APC", "FP", "FP", "FA"]


def erzeuge_demo_toi(sterne: pd.DataFrame, anzahl: int = 20, gaia_epoche: float = 2016.0,
                     toi_epoche: float = 2000.0, seed: int = 11) -> pd.DataFrame:
    """Künstliche TESS-Kandidaten für den Demo-Modus – gleiche Spalten wie die echte TOI-Tabelle.

    Die Positionen werden wie in echt auf die TOI-Epoche (2000) zurückgerechnet, damit der
    Positionsabgleich (mit Eigenbewegung) im Demo-Modus exakt so läuft wie bei echten Daten.
    sterne: braucht ra, dec, pmra, pmdec, parallax.
    """
    from .physik import position_zur_epoche

    rng = np.random.default_rng(seed)
    nah = sterne[(1000.0 / sterne["parallax"]) < 40].dropna(subset=["ra", "dec"])
    wirte = nah.sample(min(anzahl, len(nah)), random_state=seed)
    ra0, dec0 = position_zur_epoche(wirte["ra"], wirte["dec"], wirte["pmra"], wirte["pmdec"],
                                    toi_epoche - gaia_epoche)
    periode = 10 ** rng.uniform(-0.3, 2.0, len(wirte))                    # 0,5 bis 100 Tage
    return pd.DataFrame({
        "toi": [f"DEMO-{nr}.01" for nr in range(1, len(wirte) + 1)],
        "tid": pd.array([pd.NA] * len(wirte), dtype="Int64"),           # keine echte TIC-Nummer
        "tfopwg_disp": [DEMO_TOI_STATUS[i % len(DEMO_TOI_STATUS)] for i in range(len(wirte))],
        "ra": np.asarray(ra0), "dec": np.asarray(dec0),
        "st_pmra": wirte["pmra"].to_numpy(), "st_pmdec": wirte["pmdec"].to_numpy(),
        "st_dist": (1000.0 / wirte["parallax"]).to_numpy(),
        "pl_orbper": periode,
        "pl_rade": 10 ** rng.uniform(-0.1, 1.2, len(wirte)),              # 0,8 bis 16 Erdradien
        "pl_eqt": 278.0 * (periode / 365.25) ** (-1 / 3),                  # grob, Sonne als Stern
    })
