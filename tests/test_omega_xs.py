"""Omega-XS: Neutralstellung, geschlossene Tore, Spur, Anfragen, ACT-Mischung, Informations- und Gradientenfluss.

Braucht PyTorch; ohne PyTorch (CI, .venv) wird übersprungen. Dieselben Prüfungen laufen mit `python -m omega.xs_pruefung` in .venv-ki.
"""

import pytest

pytest.importorskip("torch")

from omega import xs_pruefung as P  # noqa: E402


def test_neutral_bitgleich_mit_einfachster_form():
    assert P.pruefe_neutral()["neutral_bitgleich"]


def test_geschlossene_tore():
    assert all(P.pruefe_geschlossene_tore()["geschlossenes_tor_bitgleich"].values())


def test_spur_veraendert_nichts():
    assert P.pruefe_spur()["spur_bitgleich"]


def test_anfragen_nie_nach_verdeckten_pruefmerkmalen():
    r = P.pruefe_anfragen()
    assert r["anfragen_nie_verdeckt"] and r["nur_verdeckte_ergibt_keine_anfrage"] and r["imaginiert_nur_in_der_spur"]


def test_act_mischung_normiert_und_richtig():
    assert all(P.pruefe_mischung().values())


def test_informations_und_gradientenfluss():
    r = P.pruefe_fluss()
    assert r["informationsfluss"] and r["module_ohne_gradient"] == []


def test_nicht_abgefragte_werte_bleiben_unsichtbar():
    """Regression 21.12.2026: Belege und Physik-Pfad sahen nicht abgefragte Werte schon vor der Anfrage."""
    assert all(P.pruefe_nicht_abgefragt_unsichtbar().values())


def test_l3_wird_mit_dem_fehler_des_dr3_ziels_verbreitert():
    """Regression 21.12.2026: verdeckte Kanäle mit Ziel DR3 bekommen den DR3-Fehler, alles andere den Fehler der Eingabe."""
    import numpy as np
    from omega.xs_lauf import fehler_der_ziele
    f4, f3 = np.full((2, 3), 1.0), np.full((2, 3), 2.0)
    zu = np.array([[True, False, False], [True, False, False]])
    f = fehler_der_ziele(f4, f3, zu, np.array([1, 0]))
    assert f.tolist() == [[2.0, 1.0, 1.0], [1.0, 1.0, 1.0]]


def test_fundament_korrekturen():
    """Regression 21.12.2026: Anfragen dauerhaft, Straight-Through nur über den gewählten Kanal, Gedächtnis mit aktuellem Encoder,
    abs_g = G − µ ohne freien Rest, nichts nach dem letzten Schritt, Abschluss aus dem Zustand nach dem Schritt."""
    r = P.pruefe_fundament()["fundament"]
    assert all(r.values()), r


def test_aktualisierungen_halten_ihre_zusage():
    r = P.pruefe_aktualisierung()["aktualisierung"]
    assert all(v["zusage"] and v["endlich"] and not v["module_ohne_gradient"] for v in r.values()), r


def test_residuen_stabilisierung():
    r = P.pruefe_residuen_stabil()["residuen_stabil"]
    assert all(r.values()), r


def test_stapelgroesse_aendert_keine_kennzahl():
    r = P.pruefe_stapelgroesse()["stapelgroesse"]
    assert all(r.values()), r
