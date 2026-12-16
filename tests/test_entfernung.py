"""Entfernung aus Parallaxe + Vorwissen (Bailer-Jones): geprüft an simulierten Sternen mit bekannter Wahrheit."""

import numpy as np
import pandas as pd
import pytest

from scanner import physik
from scanner.katalog import Katalog, bereite_kachel_auf


def _simuliert(rel_fehler: float, n: int = 60_000, seed: int = 1):
    """Sterne genau nach dem Vorwissen r² e^(−r/L) verteilt (= Gamma-Verteilung), Messfehler als Anteil der Parallaxe."""
    rng = np.random.default_rng(seed)
    wahr = rng.gamma(3.0, physik.ENTFERNUNG_SKALENLAENGE_PC, n)
    fehler = np.full(n, rel_fehler * 1000.0 / (3 * physik.ENTFERNUNG_SKALENLAENGE_PC))
    return wahr, 1000.0 / wahr + fehler * rng.standard_normal(n), fehler


def test_genaue_messung_ergibt_eins_durch_parallaxe():
    d = physik.entfernung_posterior([10.0, 100.0], [0.02, 0.02])
    assert d[:, 0] == pytest.approx([100.0, 10.0], rel=1e-4)
    assert d[0, 1] == pytest.approx(1000 / 10.02, rel=1e-3) and d[0, 2] == pytest.approx(1000 / 9.98, rel=1e-3)


def test_zehn_prozent_fehler_verschiebt_nach_aussen():
    """Für f = 10 % und L >> r liegt das Maximum der Verteilung bei r ≈ (1 + 2f²)/ϖ, der Median noch etwas weiter."""
    d = physik.entfernung_posterior([10.0], [1.0])[0]
    assert 102.0 < d[0] < 106.0
    assert d[1] < d[0] < d[2]


@pytest.mark.parametrize("rel_fehler", [0.05, 0.2, 0.5, 1.5])
def test_intervall_enthaelt_die_wahrheit_so_oft_wie_versprochen(rel_fehler):
    wahr, plx, fehler = _simuliert(rel_fehler)
    d = physik.entfernung_posterior(plx, fehler)
    assert np.isfinite(d).all()                                    # auch negative Parallaxen liefern eine Entfernung
    assert np.mean((wahr > d[:, 1]) & (wahr < d[:, 2])) == pytest.approx(0.68, abs=0.01)
    assert np.mean(wahr < d[:, 0]) == pytest.approx(0.5, abs=0.01)


def test_besser_als_kehrwert():
    wahr, plx, fehler = _simuliert(0.3)
    gut = plx > 0
    neu = physik.entfernung_posterior(plx[gut], fehler[gut], (0.5,))[:, 0]
    assert np.sqrt(np.mean((neu - wahr[gut]) ** 2)) < np.sqrt(np.mean((1000 / plx[gut] - wahr[gut]) ** 2))


def test_nahe_sterne_haengen_kaum_von_der_skalenlaenge_ab():
    """Schlechtester Fall der Sonnenumgebung (250 pc, 10 % Fehler): L halbiert oder verdoppelt ändert
    die Entfernung um 0,34 % – rund 30-mal weniger als der Messfehler."""
    d = [physik.entfernung_posterior([4.0], [0.4], (0.5,), skala)[0, 0] for skala in (675.0, 1350.0, 2700.0)]
    assert max(d) / min(d) - 1 < 0.004


def test_ohne_fehler_bleibt_kehrwert():
    d = physik.entfernung_posterior([10.0, 10.0, -1.0, np.nan], [np.nan, 0.0, np.nan, 0.1], (0.5,))[:, 0]
    assert d[:2] == pytest.approx([100.0, 100.0]) and np.isnan(d[2:]).all()


def test_ziehungen_passen_zur_verteilung_und_zur_eigenbewegung():
    """Gezogene Entfernungen haben denselben Median wie die Formel; die Eigenbewegung folgt der Korrelation."""
    w = {"parallax": [5.0], "parallax_error": [0.5], "pmra": [20.0], "pmdec": [0.0], "pmra_error": [0.4], "pmdec_error": [0.4],
         "parallax_pmra_corr": [0.8], "parallax_pmdec_corr": [0.0], "pmra_pmdec_corr": [0.0],
         "distanz_quelle": ["parallaxe"], "distanz_pc": [200.0]}
    z = physik.ziehe_messwerte(w, 40_000)
    soll = physik.entfernung_posterior([5.0], [0.5])[0]
    assert np.percentile(z["d_pc"][0], [50, 16, 84]) == pytest.approx(soll, rel=0.01)
    plx = 1000 / z["d_pc"][0]
    steigung = np.polyfit(plx - 5.0, z["pmra"][0] - 20.0, 1)
    assert steigung == pytest.approx([0.8 * 0.4 / 0.5, 0.0], abs=0.01)      # bedingter Erwartungswert bei bekannter Parallaxe


def test_alte_kachel_wird_erkannt_und_umgerechnet(tmp_path):
    schicht = {"name": "nah", "entfernung": "parallaxe"}
    n = 50
    rng = np.random.default_rng(3)
    roh = pd.DataFrame({"source_id": np.arange(1, n + 1), "ra": rng.uniform(0, 360, n), "dec": rng.uniform(-60, 60, n),
                        "l": rng.uniform(0, 360, n), "b": rng.uniform(-60, 60, n), "parallax": rng.uniform(4, 10, n),
                        "pmra": 5.0, "pmdec": 5.0, "phot_g_mean_mag": 15.0})
    roh["parallax_error"] = roh["parallax"] * 0.09
    neu = bereite_kachel_auf(roh, schicht, 8178.0, -0.017)
    alt = neu.copy()
    alt["distanz_pc"] = 1000.0 / (alt["parallax"] + 0.017)
    for spalte in ("x", "y", "z"):                                        # in sich stimmig, wie eine wirklich früher geladene Kachel
        alt[spalte] = (alt[spalte] * alt["distanz_pc"] / neu["distanz_pc"]).astype("float32")
    assert (alt["x"] / neu["x"]).sub(1).abs().max() > 0.01                # die alten Orte sind wirklich andere
    katalog = Katalog(tmp_path, [schicht])
    katalog.speichere_kachel("nah", 0, alt)
    assert katalog.braucht_entfernung_neu("nah", 0)
    katalog.korrigiere_nullpunkt(schicht, 0, 8178.0, -0.017)
    assert not katalog.braucht_entfernung_neu("nah", 0)
    fertig = pd.read_parquet(katalog.kachel_datei("nah", 0))
    assert fertig["distanz_pc"].to_numpy() == pytest.approx(neu["distanz_pc"].to_numpy())
    assert fertig[["x", "y", "z"]].to_numpy() == pytest.approx(neu[["x", "y", "z"]].to_numpy(), rel=1e-5)
    assert fertig["parallax"].to_numpy() == pytest.approx(roh["parallax"].to_numpy())        # Rohwerte unangetastet
