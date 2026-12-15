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


def test_zuordnung_rechnet_die_eigenbewegung_zurueck():
    """2 Bogensekunden pro Jahr: In 16 Jahren 32 Bogensekunden – ohne Rückrechnung ginge der Stern verloren."""
    dec = 60.0
    sterne = pd.DataFrame({"ra": [100.0 + 16 * 2.0 / np.cos(np.radians(dec)) / 3600, 200.0, 100.0], "dec": [dec, 10.0, dec],
                           "pmra": [2000.0, 0.0, 0.0], "pmdec": [0.0, np.nan, 0.0], "phot_g_mean_mag": [8.0, 9.0, 17.0]})
    liste = pd.DataFrame({"ra": [100.0, 200.0, 50.0], "dec": [dec, 10.0, 0.0]})
    assert literatur.ordne_zu(sterne, liste).tolist() == [0, 1, -1]          # der schwache Stern am selben Ort zählt nicht


def test_bewertung_stimmt_mit_dem_detektor_ueberein():
    konfig = lade_konfiguration("config.toml")
    d = detektoren.bereite_vor(erzeuge_demo_daten(), konfig["hr_diagramm"])
    b = literatur.infrarot_bewertung(d, konfig["infrarot"])
    echt = detektoren.finde_infrarot_ueberschuss(d, konfig["infrarot"])
    assert len(b) == len(d) and len(echt) > 0
    assert set(b.loc[b["grund"] == "gemeldet", "source_id"]) == set(echt["source_id"])
    z = b.set_index("source_id")["z"]
    assert z.loc[echt["source_id"]].to_numpy() == pytest.approx(echt["staerke_sigma"].to_numpy())


def test_quoten_und_hephaistos():
    n = 6
    d = pd.DataFrame({"source_id": np.arange(n, dtype="int64"), "ra": np.arange(n) * 10.0, "dec": 0.0, "pmra": 0.0, "pmdec": 0.0,
                      "phot_g_mean_mag": 9.0, "distanz_pc": 100.0})
    d.loc[5, "source_id"] = literatur.HEPHAISTOS[0]["dr3"]
    b = pd.DataFrame({"source_id": d["source_id"], "z": [9.0, 1.0, np.nan, 8.0, 7.0, 6.0],
                      "grund": ["gemeldet", "unter der Schwelle", "nicht bewertet", "gemeldet", "gemeldet", "gemeldet"]})
    liste = pd.DataFrame({"klasse": ["prime"] * 3 + ["reserve"], "ra": [0.0, 10.0, 20.0, 333.0], "dec": 0.0})
    e = literatur.vergleiche_cotten_song(d, b, liste)
    p = e["klassen"]["prime"]
    assert (p["im_katalog"], p["bewertet"], p["gefunden"], p["quote_bewertet"]) == (3, 2, 1, 0.5)
    assert e["klassen"]["reserve"]["quote_bewertet"] is None
    assert e["unsere_hellen_treffer"]["treffer"] == 4 and e["unsere_hellen_treffer"]["in_der_liste"] == 1
    h = literatur.bewerte_hephaistos(d, b)
    assert h[0]["grund"] == "gemeldet" and h[0]["dr3"] == "3496509309189181184"
    assert all(k["grund"] == "nicht geladen" for k in h[1:])
