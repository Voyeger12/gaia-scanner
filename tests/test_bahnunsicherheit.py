"""Unsicherheit der kosmischen Zeitachse (scanner/bahnunsicherheit.py)."""

import json

import numpy as np
import pandas as pd
import pytest

from scanner import bahnunsicherheit as bu, physik
from scanner.konfiguration import lade_konfiguration

K = lade_konfiguration()
SONNE, HOEHE = K["geschwindigkeit"]["sonne_pekuliar_kms"], float(K["galaxis"]["z_sonne_pc"])


def _stern(ra, dec, d, pmra, pmdec, rv, **mehr):
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    g = SkyCoord(ra * u.deg, dec * u.deg).galactic
    xyz = physik.galaktisch_kartesisch(g.l.deg, g.b.deg, d)
    v = physik.raumgeschwindigkeit_galaktisch(ra, dec, pmra, pmdec, rv, 1000.0 / d)
    return {"ra": ra, "dec": dec, "parallax": 1000.0 / d, "pmra": pmra, "pmdec": pmdec, "radial_velocity": rv, "distanz_pc": d, "distanz_lo": d, "distanz_hi": d,
            **dict(zip("xyz", map(float, xyz), strict=True)), **dict(zip(("vx", "vy", "vz"), map(float, v), strict=True)), "parallax_error": 1e-6, "parallaxe_nullpunkt": 0.0,
            "pmra_error": 1e-9, "pmdec_error": 1e-9, "pmra_pmdec_corr": 0.0, "parallax_pmra_corr": 0.0, "parallax_pmdec_corr": 0.0, "rv_fehler": 1e-9, **mehr}


def test_bahnen_wie_bei_bahn_berechnen():
    """Abstand zweier Sterne nach 100 und 600 Mio. Jahren, verglichen mit der Einzelbahn-Rechnung der App (galpy aus Himmelskoordinaten)."""
    werte = ((120.0, -40.0, 200.0, -15.0, 10.0, -30.0), (200.0, 60.0, 120.0, 40.0, -60.0, 60.0), (45.0, 10.0, 60.0, -400.0, -900.0, -300.0))
    s = pd.DataFrame([_stern(*w) for w in werte])
    o = bu.orte(s[["x", "y", "z"]].to_numpy(), s[["vx", "vy", "vz"]].to_numpy(), SONNE, HOEHE)
    einzeln = [physik.integriere_bahn(*w, 1000.0, 20_001, "McMillan17", SONNE, HOEHE) for w in werte]
    for t in (100.0, 600.0):
        i, k = int(np.argmin(np.abs(einzeln[0]["t_myr"] - t))), bu.ZEITEN_MYR.index(t)
        for eins, zwei in ((0, 1), (0, 2)):
            soll = np.linalg.norm([einzeln[eins][a][i] - einzeln[zwei][a][i] for a in "xyz"])
            assert 1000 * np.linalg.norm(o[eins, k] - o[zwei, k]) == pytest.approx(soll, rel=1e-5), (t, zwei)


def test_unsicherheit_folgt_den_messfehlern():
    """Ohne Fehler keine Streuung. Bei 1 km/s Fehler der Radialgeschwindigkeit nach 1 Mio. Jahren: Median von |Normalverteilung| = 0,674 · 1,02 pc."""
    genau = pd.DataFrame([_stern(10.0, 20.0, 100.0, 5.0, -5.0, 3.0)] * 3)
    assert max(bu.unsicherheit(genau, K, 3)) < 0.1
    ungenau = pd.DataFrame([_stern(10.0, 20.0, 100.0, 5.0, -5.0, 3.0, rv_fehler=1.0)] * 40)
    u = bu.unsicherheit(ungenau, K, 10)
    pc_je_myr = 3.15576e13 / 3.0856775814913673e13
    assert u[0] == pytest.approx(0.6745 * pc_je_myr, rel=0.15) and u[2] == pytest.approx(10 * u[0], rel=0.1) and u[-1] > u[0]


def test_veroeffentlichte_tabelle_ist_stimmig():
    t = json.loads(bu.ZIEL.read_text(encoding="utf-8"))
    assert t["zeit_myr"] == list(bu.ZEITEN_MYR) and t["sterne"] >= 300 and t["ziehungen"] >= 10
    for name in ("mit_rv_pc", "ohne_rv_pc"):
        assert len(t[name]) == len(bu.ZEITEN_MYR) and (np.diff(t[name]) > 0).all()
    assert all(o > 5 * m for m, o in zip(t["mit_rv_pc"], t["ohne_rv_pc"], strict=True))
