"""Grundlage der kosmischen Zeitachse: Stimmen die mitgelieferten Dateien mit galpy überein?

Die Bahnrechnung selbst prüft webapp/frontend/src/bahnfeld.test.ts gegen dieselben Vergleichsbahnen.
"""

import json

import numpy as np
import pytest

from scanner import kraftfeld, physik
from tests import bahnreferenz


@pytest.fixture(scope="module")
def tabelle():
    return kraftfeld.lies()


@pytest.fixture(scope="module")
def milchstrasse():
    physik._galpy_c_vorbereiten()
    from galpy.potential import mwpotentials
    return mwpotentials.McMillan17


def test_tabelle_ist_das_potential_von_galpy(tabelle, milchstrasse):
    """Zufällige Gitterpunkte neu ausrechnen – mit galpys eigenen Einheiten (astropy), nicht mit denen des Moduls."""
    import astropy.units as u
    from galpy.potential import evaluateRforces, evaluatezforces
    kopf, feld = tabelle
    rng = np.random.default_rng(7)
    radien = kraftfeld.achse(kopf["nr"], kopf["skala_r"], kopf["max_pc"])
    hoehen = kraftfeld.achse(kopf["nz"], kopf["skala_z"], kopf["max_pc"])
    for i, j in zip(rng.integers(1, kopf["nr"], 25), rng.integers(1, kopf["nz"], 25), strict=True):
        ort = (radien[i] * u.pc, hoehen[j] * u.pc)
        soll = [f(milchstrasse, *ort, use_physical=True, quantity=True).to_value(u.pc / u.Myr**2) for f in (evaluateRforces, evaluatezforces)]
        assert feld[j, i] == pytest.approx(soll, rel=1e-5), f"R = {radien[i]:.0f} pc, z = {hoehen[j]:.0f} pc"


def test_symmetrie_und_richtung(tabelle):
    _, feld = tabelle
    assert (feld[:, 0, 0] == 0).all() and (feld[0, :, 1] == 0).all()           # auf der Achse und in der Ebene
    assert (feld[:, 1:, 0] < 0).all() and (feld[1:, :, 1] < 0).all()           # sonst überall zum Zentrum und zur Scheibe


def test_kreisgeschwindigkeit_bei_der_sonne(tabelle):
    """v² = R · |a_R|: Am Ort der Sonne muss die veröffentlichte Kreisgeschwindigkeit von McMillan (2017) herauskommen."""
    kopf, feld = tabelle
    radien = kraftfeld.achse(kopf["nr"], kopf["skala_r"], kopf["max_pc"])
    v = np.sqrt(radien * -feld[0, :, 0].astype(float)) / physik.PC_PRO_MYR_PRO_KMS
    assert np.interp(kopf["r0_pc"], radien, v) == pytest.approx(233.1, abs=0.1)
    assert (kopf["r0_pc"], kopf["v0_kms"]) == (8210.0, 233.1)


def test_vergleichsbahnen_der_oberflaeche_sind_aktuell():
    """Ändert sich galpy, die Sonne in config.toml oder die Umrechnung, müssen die Vergleichsbahnen neu erzeugt werden."""
    datei = json.loads(bahnreferenz.DATEI.read_text(encoding="utf-8"))
    hoehe, pekuliar = bahnreferenz.sonnenlage()
    assert datei["sonne"] == {"hoehePc": hoehe, "pekuliarKms": pekuliar}
    assert [tuple(s["messwerte"]) for s in datei["sterne"]] == bahnreferenz.STERNE
    for stern in (datei["sterne"][1], datei["sterne"][5]):                     # Scheibe und Halo
        neu = bahnreferenz.rechne(stern["messwerte"])
        assert stern["start"] == pytest.approx(neu["start"], abs=1e-6)
        assert np.allclose(stern["orte"], neu["orte"], rtol=0, atol=0.02)
        assert [o[0] for o in stern["orte"]] == bahnreferenz.ZEITEN


def test_beschaedigte_datei_faellt_auf(tmp_path, tabelle):
    kopf, feld = tabelle
    ziel = tmp_path / "feld.bin"
    kraftfeld.schreibe(kopf, feld, ziel)
    assert ziel.read_bytes() == kraftfeld.DATEI.read_bytes()                   # Schreiben und Lesen passen zusammen
    ziel.write_bytes(ziel.read_bytes()[:-8])
    with pytest.raises(ValueError):
        kraftfeld.lies(ziel)
