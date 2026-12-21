"""Modellwelt: Trennung der Wahrheiten, Eingaben nur über die Positivliste, Störungen mit richtigem Vorzeichen (künstliche Eichkurven)."""

import numpy as np
import pytest

from argus import merkmale as M
from omega import herkunft as H
from omega import modellwelt as W


@pytest.fixture(scope="module")
def welt():
    farbe = [[-0.5, 1.0, 4.5], [0.0, 1.0, 3.0]]
    kurven = {"farben": {b: farbe for b in W.BAENDER}, "fehler": {n: [[0.0, 25.0], [-2.0, -1.0]] for n in
                                                                  ("g", "parallax", "pm", "bp", "rp", "ks_m", "w1mpro", "w3mpro", "w4mpro")},
              "erkennung": {b: [[0.0, 10.0, 12.0, 25.0], [1.0, 1.0, 0.0, 0.0]] for b in ("w3mpro", "w4mpro")},
              "verteilungen": {s: list(np.linspace(0.1, 30.0 if s == "ir_nachbar_abstand" else 1.0, 101)) for s in
                               ("ruwe", "astrometric_excess_noise", "farbguete_c_stern", "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude",
                                "ir_nachbar_abstand", "wise_abstand")}}
    kurven["fehler"]["g"] = [[0.0, 25.0], [4.0, 1.0]]
    kurven["fehler"]["bp"] = kurven["fehler"]["rp"] = [[0.0, 25.0], [3.5, 1.0]]
    return W.erzeuge(kurven, 20_000, samen=7)


def test_eingaben_nur_ueber_positivliste(welt):
    e = W.eingaben(welt)
    assert set(e) == set(W.EINGABEN)
    assert not any(k.startswith(("wahr_", "umgebung_", "prozess_", "ursache_")) or k == "spektrum_wahr" for k in e)


def test_wahrheiten_getrennt(welt):
    assert {"wahr_distanz_pc", "wahr_mh", "umgebung_nachbar_abstand", "prozess_dr4_versatz", "prozess_dr3_versatz",
            "prozess_dr4_faktor_angabe", "ursache_dr4", "ursache_dr3"} <= set(welt)
    assert not np.array_equal(welt["prozess_dr4_versatz"], welt["prozess_dr3_versatz"])       # Prozess je Release neu
    phys = welt["wahr_ursache"]
    assert np.array_equal(welt["ursache_dr4"][phys > 0], phys[phys > 0])                       # Physik und Umgebung in beiden gleich
    assert np.array_equal(welt["ursache_dr3"][phys > 0], phys[phys > 0])
    assert 3 not in set(phys.tolist())                                                         # „Fehler zu klein“ ist kein Sternmerkmal


def test_kein_fehler_bei_obergrenze(welt):
    for merkmal in ("g_w3", "g_w4"):
        nicht = ~np.isfinite(welt["m_dr4"][:, H.EINGABE.index(merkmal)])
        assert nicht.any() and (welt["f_dr4"][nicht, M.BEWERTET.index(merkmal)] == 0).all()


def test_staubscheibe_macht_w3_heller(welt):
    i = H.EINGABE.index("g_w3")
    u = welt["wahr_ursache"]
    x = welt["m_dr4"][:, i] - welt["m_dr4"][:, H.EINGABE.index("g_w1")]      # Überschuss W3 gegenüber W1
    assert np.nanmedian(x[u == 1]) > np.nanmedian(x[u == 0]) + 0.2
