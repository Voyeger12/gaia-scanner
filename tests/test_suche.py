"""Suche der App: Gaia-Nummer, Objekt, Planet, SIMBAD – jede Stufe und jeder Ausfall, ohne Internet."""

from __future__ import annotations

import numpy as np
import pytest

from scanner import archiv
from webapp.galaxis_suche import SucheMixin

HYADEN = {"typ": "sternhaufen", "name": "Melotte 25", "extra": {}}
OMEGA = {"typ": "kugelsternhaufen", "name": "NGC 5139", "extra": {"Name": "omega Cen"}}
TRAPPIST = {"typ": "planetensystem", "name": "TRAPPIST-1", "extra": {"planeten": ["TRAPPIST-1 b", "TRAPPIST-1 e"]}}


class Kat:
    """Ein Stern 42 mit der alten Nummer 41."""

    def stern(self, nr):
        return {"source_id": nr} if nr == 42 else None

    def zuordnung_dr3(self, nummern):
        return {n: 42 for n in nummern if n == 41}


class Dienst(SucheMixin):
    konfig = {"simbad": {}}

    def _quelle(self, q):
        return q

    def katalog(self, q):
        return Kat()

    def objekte(self):
        return {"objekte": [HYADEN, OMEGA, TRAPPIST]}


@pytest.fixture
def suche(monkeypatch):
    """suche(text, antwort=…): antwort = was SIMBAD sagt (dict, None oder eine Ausnahme). Ohne Angabe darf SIMBAD nicht gefragt werden."""
    def los(text, antwort="verboten", quelle="dr4"):
        def sesame(name, konfig):
            assert antwort != "verboten", f"unnötige Anfrage an SIMBAD: {name}"
            if isinstance(antwort, Exception):
                raise antwort
            return antwort
        monkeypatch.setattr(archiv, "frage_sesame", sesame)
        return Dienst().suche(quelle, text)
    return los


@pytest.mark.parametrize("nummer", ["42", "41", "  42 "])
def test_nummer_neu_oder_alt(suche, nummer):
    assert suche(nummer) == {"gefunden": True, "art": "stern", "source_id": "42"}


@pytest.mark.parametrize("text", ["", "   ", "9" * 20, str(2 ** 63)])
def test_leere_und_zu_lange_eingaben_fragen_nicht_im_internet(suche, text):
    e = suche(text)
    assert not e["gefunden"] and e["meldung"]


@pytest.mark.parametrize("text, objekt", [("melotte 25", HYADEN), ("Melotte_25", HYADEN), ("melotte25", HYADEN), ("OMEGA CEN", OMEGA), ("TRAPPIST-1", TRAPPIST)])
def test_objekte_aus_den_eigenen_katalogen(suche, text, objekt):
    assert suche(text)["objekt"] is objekt


def test_planet_fuehrt_zu_seinem_system(suche):
    e = suche("trappist-1 E")
    assert e["objekt"] is TRAPPIST and e["planet"] == "trappist-1 E"


def test_simbad_kennt_einen_anderen_namen_unseres_objekts(suche):
    e = suche("Hyades", {"hauptname": "NAME Hyades", "namen": ["Cl Melotte   25", "C 0424+157"]})
    assert e["objekt"] is HYADEN and e["name"] == "NAME Hyades"


def test_stern_ueber_seine_alte_nummer_aber_nie_in_der_demo(suche):
    antwort = {"hauptname": "* alf Bei", "dr3_source_id": 41}
    assert suche("Alpha Bei", antwort)["source_id"] == "42"
    assert suche("Alpha Bei", antwort, quelle="demo")["gefunden"] is False          # künstliche Sterne tragen keine echten Nummern


def test_nicht_im_katalog_aber_mit_entfernung(suche):
    """Sgr-A*-Richtung, 0,1 mas = 10 000 pc: fast genau in x-Richtung."""
    e = suche("Weit, weg", {"hauptname": "Weit, weg", "ra": 266.41683, "dec": -29.00781, "parallaxe": 0.1, "objekttyp": "Star"})
    assert e["art"] == "ort" and np.allclose([e["ort"][k] for k in "xyz"], [10_000, -9.7, -8.1], atol=2.0)
    assert "'Weit, weg'" in e["meldung"] and "10.000 pc" in e["meldung"]            # Komma im Namen bleibt, Tausenderpunkt nur in der Zahl


@pytest.mark.parametrize("antwort, text", [
    (None, "kennt"), ({"hauptname": "X"}, "ohne Entfernung"), ({"hauptname": "X", "ra": 1.0, "dec": 1.0, "parallaxe": -0.3}, "ohne Entfernung"),
    (ConnectionError("weg"), "nicht erreichbar")])
def test_jeder_fehlschlag_wird_erklaert(suche, antwort, text):
    e = suche("Irgendwas", antwort)
    assert e["gefunden"] is False and text in e["meldung"]
