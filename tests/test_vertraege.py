"""Datenübergaben (scanner/vertraege.py): Jeder Vertrag muss genau die Fehler finden, für die es ihn gibt – und echte Daten durchlassen."""

import re

import numpy as np
import pandas as pd
import pytest

from scanner import detektoren, vertraege
from scanner.demo_daten import erzeuge_demo_daten
from scanner.katalog import Katalog, bereite_kachel_auf, jeder_stern_einmal
from scanner.konfiguration import lade_konfiguration
from scanner.vertraege import VertragsFehler
from tests.test_webapp import PROJEKT

SCHICHT = {"name": "nah", "entfernung": "parallaxe", "mit_wise": True}


@pytest.fixture(scope="module")
def konfig():
    return lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")


@pytest.fixture(scope="module")
def roh():
    df = erzeuge_demo_daten(60.0, dichte_pro_pc3=0.004, seed=5)
    return df.assign(parallax_error=df["parallax"] / df["parallax_over_error"]).reset_index(drop=True)


@pytest.fixture(scope="module")
def kachel(roh):
    return bereite_kachel_auf(roh, SCHICHT, 8178.0)


@pytest.fixture(scope="module")
def eingang(roh, konfig):
    return detektoren.bereite_vor(roh, konfig["hr_diagramm"])


def mit(df, spalte, wert, zeile=3):
    """Kopie mit EINEM falschen Wert – so ist klar, dass genau er gefunden wurde."""
    neu = df.copy()
    neu.loc[neu.index[zeile], spalte] = wert
    return neu


def test_richtige_daten_gehen_unveraendert_durch(roh, kachel, eingang):
    for vertrag, df in ((vertraege.KACHEL_ROH, roh), (vertraege.KACHEL, kachel), (vertraege.DETEKTOR_EINGANG, eingang)):
        vorher = df.copy()
        assert vertrag.pruefe(df) is df
        pd.testing.assert_frame_equal(df, vorher)


@pytest.mark.parametrize("spalte, wert, meldung", [
    ("ra", 361.0, "ra enthält 361"), ("dec", -91.0, "dec enthält -91"), ("parallax_error", -0.1, "parallax_error"),
    ("ra", np.nan, "leere Werte"), ("pmra", np.inf, "pmra enthält inf"), ("phot_g_mean_mag", 99.0, "phot_g_mean_mag")])
def test_rohdaten_mit_unmoeglichen_werten(roh, spalte, wert, meldung):
    with pytest.raises(VertragsFehler, match=meldung):
        vertraege.KACHEL_ROH.pruefe(mit(roh, spalte, wert))


def test_gaia_nummer_als_kommazahl_wird_abgelehnt(roh):
    """Der gefährlichste stille Fehler: 19 Stellen passen nicht in eine Kommazahl."""
    nummer = 5401795662560500353
    assert int(float(nummer)) != nummer                                     # genau deshalb
    with pytest.raises(VertragsFehler, match="ganze Zahlen"):
        vertraege.KACHEL_ROH.pruefe(roh.assign(source_id=roh["source_id"].astype(float)))


@pytest.mark.parametrize("aendere, meldung", [
    (lambda d: mit(d, "x", 5000.0), "passt bei 1 Sternen nicht zur Entfernung"),
    (lambda d: mit(d, "distanz_hi", 0.001), "distanz_hi"),
    (lambda d: mit(d, "source_id", d["source_id"].iloc[0]), "kommt mehrfach vor"),
    (lambda d: mit(d, "fidelity", 1.5), "fidelity enthält 1.5"),
    (lambda d: d.drop(columns="zufall"), "Spalten fehlen: zufall"),
    (lambda d: pd.concat([d, d[["x"]]], axis=1), "Spalten doppelt: x")])
def test_katalog_speichert_keine_falsche_kachel(tmp_path, kachel, aendere, meldung):
    k = Katalog(tmp_path, [SCHICHT])
    with pytest.raises(VertragsFehler, match=meldung):
        k.speichere_kachel("nah", 1, aendere(kachel))
    assert k.vorhandene_kacheln("nah") == set()                              # nichts auf der Platte gelandet
    k.speichere_kachel("nah", 1, kachel)
    assert k.vorhandene_kacheln("nah") == {1}


def test_zwei_gleich_gute_2mass_partner_ergeben_einen_stern_ohne_geratene_werte(tmp_path, roh):
    """Wie in fünf echten DR3-Kacheln: derselbe Stern zweimal, nur die 2MASS-Werte verschieden."""
    nummer = roh["source_id"].iloc[7]
    zweite = roh.iloc[[7]].assign(ks_m=3.21)
    doppelt = pd.concat([roh, zweite], ignore_index=True)
    assert roh["ks_m"].notna().iloc[7]
    fertig = bereite_kachel_auf(doppelt, SCHICHT, 8178.0).set_index("source_id")
    soll = bereite_kachel_auf(roh, SCHICHT, 8178.0).set_index("source_id")
    assert fertig.index.is_unique and set(fertig.index) == set(soll.index)
    assert np.isnan(fertig.loc[nummer, "ks_m"]) and fertig.loc[nummer, "j_m"] == soll.loc[nummer, "j_m"]
    pd.testing.assert_frame_equal(fertig.drop(index=nummer), soll.drop(index=nummer))            # alle anderen unberührt
    k = Katalog(tmp_path, [SCHICHT])                                       # alte Kachel mit Doppelten: Nachtragen räumt auf
    alt = pd.concat([soll.reset_index(), soll.loc[[nummer]].reset_index().assign(ks_m=3.21)], ignore_index=True)
    k.kachel_datei("nah", 1).parent.mkdir(parents=True)
    alt.to_parquet(k.kachel_datei("nah", 1), index=False)
    k.trage_nach("nah", 1, pd.DataFrame({"source_id": soll.index, "a_g": 0.25}), "a_g")
    neu = pd.read_parquet(k.kachel_datei("nah", 1))
    assert neu["source_id"].is_unique and len(neu) == len(soll) and (neu["a_g"] == 0.25).all()


def test_ohne_doppelte_bleibt_die_tabelle_dieselbe(roh):
    assert jeder_stern_einmal(roh) is roh


@pytest.mark.parametrize("flags", [64, -1])
def test_unbekannte_flags_werden_nicht_gespeichert(tmp_path, flags):
    k = Katalog(tmp_path, [SCHICHT])
    df = pd.DataFrame({"source_id": np.array([1, 2], "int64"), "flags": np.array([1, flags], "int64")})
    with pytest.raises(VertragsFehler, match="flags"):
        k.speichere_flags(df, {})
    assert not (tmp_path / "flags.parquet").exists() and not (tmp_path / "flags.json").exists()


@pytest.mark.parametrize("ergebnis, meldung", [
    (lambda d: d[["source_id"]].head(3).assign(p_wert_schnell=1.2), "p_wert_schnell"),
    (lambda d: pd.DataFrame({"source_id": np.array([42], "int64")}), "Stern 42 war nicht im Eingang"),
    (lambda d: pd.concat([d[["source_id"]].head(2)] * 2), "mehrfach")])
def test_fehlerhafter_detektor_gilt_als_fehlgeschlagen(monkeypatch, konfig, eingang, ergebnis, meldung):
    """Ein Detektor mit unmöglichem Ergebnis darf keine Treffer liefern, die anderen laufen weiter."""
    monkeypatch.setitem(detektoren.DETEKTOREN, "schnelllaeufer", (lambda df, k: ergebnis(df), "geschwindigkeit"))
    alle = detektoren.fuehre_alle_aus(eingang, konfig)
    assert alle["schnelllaeufer"].empty and meldung in alle["schnelllaeufer"].attrs["fehler"]
    assert "fehler" not in alle["infrarot_ueberschuss"].attrs and len(alle["infrarot_ueberschuss"])


def test_detektoren_bekommen_nur_vollstaendigen_eingang(konfig, eingang):
    with pytest.raises(VertragsFehler, match="Spalten fehlen: abs_g0"):
        detektoren.fuehre_alle_aus(eingang.drop(columns="abs_g0"), konfig)


def test_karte_bekommt_alle_spalten_gleich_lang():
    spalten = {n: (typ, np.zeros(4)) for n, typ in vertraege.STERNE_BINAER.items()}
    assert vertraege.pruefe_sterne_binaer(spalten) is spalten
    with pytest.raises(VertragsFehler, match="flags"):
        vertraege.pruefe_sterne_binaer({**spalten, "flags": ("f4", np.zeros(4))})
    with pytest.raises(VertragsFehler, match="vx"):
        vertraege.pruefe_sterne_binaer({n: w for n, w in spalten.items() if n != "vx"})
    with pytest.raises(VertragsFehler, match="lang"):
        vertraege.pruefe_sterne_binaer({**spalten, "ruwe": ("f4", np.zeros(3))})


def test_server_und_oberflaeche_meinen_dieselben_spalten():
    """api.ts prüft dieselbe Liste beim Empfang. Ändert sich nur eine Seite, fällt es hier auf."""
    text = (PROJEKT / "webapp" / "frontend" / "src" / "binaer.ts").read_text(encoding="utf-8")
    block = re.search(r"STERN_SPALTEN = \{(.*?)\} as const", text, re.S)
    assert block and dict(re.findall(r"(\w+): \"(\w+)\"", block[1])) == vertraege.STERNE_BINAER
