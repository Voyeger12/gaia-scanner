"""Gegenprobe mit veröffentlichten Katalogen (scanner/literatur.py) – ohne Internet."""

import numpy as np
import pandas as pd
import pytest

from scanner import detektoren, literatur
from scanner.demo_daten import erzeuge_demo_daten
from scanner.konfiguration import lade_konfiguration


def test_sexagesimal_mit_negativem_null_grad():
    """Bei "-00 30 00" steckt das Vorzeichen nur im Text – als Zahl ginge es verloren."""
    assert literatur._grad(pd.Series(["-00 30 00", "+57 52 20.5", "12.5", "", "-"]), 1.0)[:3] == pytest.approx([-0.5, 57.872361, 12.5])
    assert literatur._grad(pd.Series(["06 00 00"]), 15.0)[0] == pytest.approx(90.0)
    assert np.isnan(literatur._grad(pd.Series(["", "-"]), 1.0)).all()


@pytest.mark.parametrize("epoche", [2017.5, 2016.0])
def test_zuordnung_rechnet_die_eigenbewegung_zurueck(epoche):
    """2 Bogensekunden pro Jahr: In 17,5 Jahren (DR4) 35 Bogensekunden – ohne Rückrechnung ginge der Stern verloren."""
    jahre = epoche - 2000.0
    dec = 60.0
    sterne = pd.DataFrame({"ra": [100.0 + jahre * 2.0 / np.cos(np.radians(dec)) / 3600, 200.0, 100.0], "dec": [dec, 10.0, dec],
                           "pmra": [2000.0, 0.0, 0.0], "pmdec": [0.0, np.nan, 0.0], "phot_g_mean_mag": [8.0, 9.0, 17.0]})
    liste = pd.DataFrame({"ra": [100.0, 200.0, 50.0], "dec": [dec, 10.0, 0.0]})
    assert literatur.ordne_zu(sterne, liste, epoche).tolist() == [0, 1, -1]  # der schwache Stern am selben Ort zählt nicht
    assert literatur.ordne_zu(sterne, liste, epoche - 1.75)[0] == -1         # falsche Epoche: 3,5 Bogensekunden daneben


def test_bewertung_stimmt_mit_dem_detektor_ueberein():
    konfig = lade_konfiguration("config.toml")
    d = detektoren.bereite_vor(erzeuge_demo_daten(), konfig["hr_diagramm"])
    b = literatur.infrarot_bewertung(d, konfig["infrarot"])
    offen: list = []
    echt = detektoren.finde_infrarot_ueberschuss(d, konfig["infrarot"], offen_aus=offen)
    assert len(b) == len(d) and len(echt) > 0
    assert set(b.loc[b["grund"] == "belegt", "source_id"]) == set(echt["source_id"])
    assert set(b.loc[b["grund"].str.startswith("offen"), "source_id"]) == set(offen[0]["source_id"])
    z = b.set_index("source_id")["z"]
    assert z.loc[echt["source_id"]].to_numpy() == pytest.approx(echt["staerke_sigma"].to_numpy())


def test_quoten_und_hephaistos():
    n = 6
    d = pd.DataFrame({"source_id": np.arange(n, dtype="int64"), "ra": np.arange(n) * 10.0, "dec": 0.0, "pmra": 0.0, "pmdec": 0.0,
                      "phot_g_mean_mag": 9.0, "distanz_pc": 100.0})
    d.loc[5, "source_id"] = literatur.HEPHAISTOS[0]["dr3"]
    b = pd.DataFrame({"source_id": d["source_id"], "z": [9.0, 1.0, np.nan, 8.0, 7.0, 6.0],
                      "grund": ["belegt", "unter der Schwelle", "nicht bewertet", "belegt", "belegt", "offen: Nachbarstern"]})
    liste = pd.DataFrame({"klasse": ["prime"] * 3 + ["reserve"], "ra": [0.0, 10.0, 20.0, 333.0], "dec": 0.0})
    e = literatur.vergleiche_cotten_song(d, b, liste, 2017.5)
    p = e["klassen"]["prime"]
    assert (p["im_katalog"], p["bewertet"], p["gefunden"], p["quote_bewertet"], p["offen"], p["mit_ueberschuss"], p["ohne_ueberschuss_in_wise"]) == (3, 2, 1, 0.5, 0, 1, 1)
    assert e["klassen"]["reserve"]["quote_bewertet"] is None
    assert e["unsere_hellen_treffer"]["treffer"] == 3 and e["unsere_hellen_treffer"]["in_der_liste"] == 1
    h = literatur.bewerte_hephaistos(d, b)
    assert h[0]["grund"] == "offen: Nachbarstern" and h[0]["dr3"] == "3496509309189181184"
    assert all(k["grund"] == "nicht geladen" for k in h[1:])


def test_hephaistos_sterne_auf_dem_weg_einer_dr4_kachel(tmp_path, monkeypatch):
    """Die sieben Kandidaten müssen dieselben Schritte durchlaufen wie eine Kachel – sonst vergliche man zwei Verfahren."""
    from scanner import archiv
    from tests.test_galaxis import SimuliertesArchiv, bj_kachel
    k = lade_konfiguration("config.toml")
    nah = next(s for s in k["galaxis"]["schichten"] if s.get("mit_wise"))
    nummern = {h["dr3"]: h["dr3"] + 5 for h in literatur.HEPHAISTOS}
    monkeypatch.setattr(archiv, "finde_dr4_nummer", lambda alt, bruecke: nummern[alt])
    abfragen = []

    def ein_stern(nr):
        df = bj_kachel(1, seed=nr)
        df["source_id"] = list(nummern.values())[nr - 1]
        return df
    sim = SimuliertesArchiv(ein_stern).einbauen(monkeypatch)
    echt = sim.lade_kachel
    monkeypatch.setattr(archiv, "lade_kachel", lambda adql, **kw: (abfragen.append(adql), echt(adql, **kw))[1])
    df = literatur.lade_hephaistos(k, nah, tmp_path / "h.parquet")
    assert df["source_id"].tolist() == list(nummern.values()) and df["dr3_source_id"].tolist() == list(nummern)
    erste = next(iter(nummern.values()))
    assert any(f"BETWEEN {erste} AND {erste}" in a and "gaiadr4.gaia_source" in a for a in abfragen)
    assert not any("parallax > 4" in a for a in abfragen)                     # E, F, G liegen jenseits von 250 pc
    # Bricht das Archiv beim 4. Stern ab, bleiben die ersten drei gespeichert; der nächste Aufruf lädt nur den Rest
    ablauf = {"nr": 0}

    def bricht_ab(alt, bruecke):
        ablauf["nr"] += 1
        if ablauf["nr"] == 4:
            raise RuntimeError("Error 500")
        return nummern[alt]
    monkeypatch.setattr(archiv, "finde_dr4_nummer", bricht_ab)
    sim.kacheln = 0
    with pytest.raises(RuntimeError, match="500"):
        literatur.lade_hephaistos(k, nah, tmp_path / "b.parquet")
    zweiter = literatur.lade_hephaistos(k, nah, tmp_path / "b.parquet")
    assert sim.kacheln == 7 and zweiter["source_id"].tolist() == list(nummern.values())
    monkeypatch.setattr(archiv, "finde_dr4_nummer", lambda alt, bruecke: None)
    with pytest.raises(RuntimeError, match="nicht eindeutig"):                # fehlt einer, fällt es auf
        literatur.lade_hephaistos(k, nah, tmp_path / "neu.parquet")
