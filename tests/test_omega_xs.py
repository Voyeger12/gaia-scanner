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
