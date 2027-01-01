"""Tests für die Monte-Carlo-Rechnung mit Messfehlern (scanner/physik.py) – ohne Internet."""

import sys
from pathlib import Path

import numpy as np
import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from scanner import physik  # noqa: E402
from scanner.demo_daten import _geschwindigkeit_zu_messwerten  # noqa: E402


def stern(**k):
    """Ein Stern mit gut gemessenen Werten (Arrays der Länge 1)."""
    w = {"ra": 100.0, "dec": 30.0, "parallax": 20.0, "parallax_error": 0.02, "parallaxe_nullpunkt": 0.0,
         "pmra": 50.0, "pmdec": -30.0, "pmra_error": 0.02, "pmdec_error": 0.02, "pmra_pmdec_corr": 0.0,
         "parallax_pmra_corr": 0.0, "parallax_pmdec_corr": 0.0, "radial_velocity": np.nan, "rv_fehler": np.nan,
         "distanz_pc": 50.0, "distanz_lo": 49.9, "distanz_hi": 50.1, "distanz_quelle": "parallaxe", "rv_bekannt": False}
    w.update(k)
    return {s: np.atleast_1d(v) for s, v in w.items()}


def test_ziehungen_haben_die_gemessenen_fehler_und_korrelationen():
    w = stern(parallax_error=0.5, pmra_error=2.0, pmdec_error=1.0, pmra_pmdec_corr=0.6, parallax_pmra_corr=-0.4,
              radial_velocity=12.0, rv_fehler=3.0)
    z = physik.ziehe_messwerte(w, 40000, seed=1)
    assert np.std(z["pmra"]) == pytest.approx(2.0, rel=0.03) and np.std(z["pmdec"]) == pytest.approx(1.0, rel=0.03)
    assert np.corrcoef(z["pmra"][0], z["pmdec"][0])[0, 1] == pytest.approx(0.6, abs=0.02)
    plx = 1000.0 / z["d_pc"][0]
    assert np.std(plx) == pytest.approx(0.5, rel=0.03) and np.corrcoef(plx, z["pmra"][0])[0, 1] == pytest.approx(-0.4, abs=0.02)
    assert np.mean(z["rv"]) == pytest.approx(12.0, abs=0.1) and np.std(z["rv"]) == pytest.approx(3.0, rel=0.03)
    assert z["fehler_bekannt"].all()


def test_korrelations_wurzel():
    w = physik.korrelations_wurzel([0.5, 1.0, 0.99, np.nan], [0.2, 0.0, 0.99, 0.3], [-0.3, 0.0, -0.99, 0.0])
    k = w @ w.transpose(0, 2, 1)
    assert np.allclose(k[0], [[1, 0.5, 0.2], [0.5, 1, -0.3], [0.2, -0.3, 1]]) and np.allclose(np.triu(w, 1), 0)
    assert np.allclose(k[1], [[1, 1, 0], [1, 1, 0], [0, 0, 1]], atol=1e-4)          # genau 1 ist erlaubt
    # Unmögliche Angaben: eine zulässige Matrix mit vollen Streuungen, Vorzeichen bleiben
    assert np.allclose(np.diagonal(k, axis1=1, axis2=2), 1) and np.linalg.eigvalsh(k[2]).min() > -1e-12
    assert np.sign(k[2][[0, 0, 1], [1, 2, 2]]).tolist() == [1, 1, -1] and 0.4 < k[2][0, 1] < 0.6
    assert np.allclose(k[3], [[1, 0, 0.3], [0, 1, 0], [0.3, 0, 1]])                 # fehlende Angabe: keine Korrelation


def test_stuetzpunkte_sind_gleichmaessig_und_je_paar_unabhaengig():
    eins, zwei = physik.stuetzpunkte(1000), physik.stuetzpunkte(1024, 2)
    assert eins.shape == (1, 1024, 4) and zwei.shape == (2, 1024, 4) and physik.stuetzpunkte(1000) is eins
    flach = np.concatenate([zwei[0], zwei[1]], axis=1)
    assert np.abs(flach.mean(axis=0)).max() < 0.01 and np.abs(np.cov(flach.T) - np.eye(8)).max() < 0.05
    with pytest.raises(ValueError, match="read-only"):                              # sie werden geteilt
        eins[0, 0, 0] = 1.0


def test_paar_wahrscheinlichkeit_enthaelt_die_fehler_beider_sterne():
    """Beide gleich ungenau und gleich schnell: Der Unterschied quer streut in jeder Richtung mit √2·σ, also P(Δv ≤ g) = 1 − exp(−g²/4σ²)."""
    ref = stern(pmra_error=4.0, pmdec_error=4.0, parallax_error=1e-6)
    ref["richtung"] = _richtung(100.0, 30.0)[0]
    nachbar = {k: np.repeat(v, 3) for k, v in stern(pmra_error=4.0, pmdec_error=4.0, parallax_error=1e-6).items()}
    nachbar["richtung"] = np.repeat(_richtung(100.0, 30.0), 3, axis=0)
    sigma = 4.0 * 4.740470463 * 0.05
    for grenze in (0.5, 1.5, 3.0):
        p = physik.mitbewegung_wahrscheinlichkeit(ref, nachbar, grenze, 4096)      # geprüft wird die Formel, nicht die Feinheit der App (1024)
        assert p == pytest.approx(1 - np.exp(-grenze ** 2 / (4 * sigma ** 2)), abs=0.01) and len(set(p)) == 1


def test_ohne_fehlerangaben_keine_streuung_und_nullpunkt_wird_abgezogen():
    w = stern(pmra_error=np.nan, pmdec_error=np.nan, parallax_error=np.nan, parallaxe_nullpunkt=-0.017)
    z = physik.ziehe_messwerte(w, 50)
    assert np.ptp(z["pmra"]) < 1e-4 and not z["fehler_bekannt"][0]
    assert z["d_pc"][0, 0] == pytest.approx(1000.0 / 20.017, rel=1e-6)
    assert np.isnan(z["rv"]).all()                                  # keine Radialgeschwindigkeit -> bleibt unbekannt


def test_bailer_jones_entfernung_streut_mit_der_halben_spanne():
    z = physik.ziehe_messwerte(stern(distanz_quelle="bailer_jones", distanz_pc=800.0, distanz_lo=700.0, distanz_hi=900.0), 20000)
    assert np.mean(z["d_pc"]) == pytest.approx(800.0, rel=0.01) and np.std(z["d_pc"]) == pytest.approx(100.0, rel=0.03)


def _richtung(ra, dec):
    from scanner.physik import ICRS_ZU_GALAKTISCH
    a, d = np.radians(ra), np.radians(dec)
    return (ICRS_ZU_GALAKTISCH @ np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])).reshape(1, 3)


def _nachbar_mit(v_gal, dv_ost_kms, fehler):
    """Nachbar 1° neben dem Bezugsstern, gleiche Entfernung, Bewegung = v_gal + dv nach Osten."""
    ra, dec = 101.0, 30.0
    pmra, pmdec, _ = _geschwindigkeit_zu_messwerten(np.array([ra]), np.array([dec]), 50.0, v_gal.reshape(3, 1))
    w = stern(ra=ra, dec=dec, pmra=pmra + dv_ost_kms / (physik.KMS_PRO_AE_PRO_JAHR * 0.05), pmdec=pmdec,
              pmra_error=fehler, pmdec_error=fehler)
    w["richtung"] = _richtung(ra, dec)
    return w


def test_mitbewegung_wahrscheinlichkeit():
    ref = stern()
    ref["richtung"] = _richtung(100.0, 30.0)[0]
    vx, vy, vz = physik.raumgeschwindigkeit_galaktisch(100.0, 30.0, 50.0, -30.0, np.nan, 20.0)
    v = np.array([float(vx), float(vy), float(vz)])
    # Ohne Radialgeschwindigkeit wird nur quer verglichen; der Nachbar bekommt die perspektivisch passende Bewegung.
    gleich = physik.mitbewegung_wahrscheinlichkeit(ref, _nachbar_mit(v, 0.0, 0.02), max_dv=3.0, n=200)
    weit = physik.mitbewegung_wahrscheinlichkeit(ref, _nachbar_mit(v, 10.0, 0.02), max_dv=3.0, n=200)
    grenze = physik.mitbewegung_wahrscheinlichkeit(ref, _nachbar_mit(v, 3.0, 2.0), max_dv=3.0, n=2000)
    assert gleich[0] == pytest.approx(1.0) and weit[0] == pytest.approx(0.0)
    assert 0.35 < grenze[0] < 0.65                                   # genau an der Grenze: etwa jede zweite Ziehung


def test_bindung_wahrscheinlichkeit_eines_engen_paares():
    """Paar 20" auseinander bei 50 pc (1000 AE): Bahnbewegung 0,5 km/s < Fluchtgeschwindigkeit ~1,3 km/s."""
    ref = stern()
    kf = physik.KMS_PRO_AE_PRO_JAHR * 50.0 / 1000.0
    nachbar = stern(ra=100.0 + 20 / 3600 / np.cos(np.radians(30)), pmra=50.0 + 0.5 / kf)
    p = physik.bindung_wahrscheinlichkeit(ref, nachbar, 1.0, np.array([1.0]), n=200)
    assert p[0] > 0.95
    unsicher = stern(ra=nachbar["ra"][0], pmra=50.0 + 0.5 / kf, pmra_error=3.0, pmdec_error=3.0)   # 3 mas/Jahr = 0,7 km/s
    assert 0.2 < physik.bindung_wahrscheinlichkeit(ref, unsicher, 1.0, np.array([1.0]), n=400)[0] < 0.95


def test_mitbeweger_und_bahn_im_dienst_mit_messfehlern(tmp_path):
    """Ganzer Weg im Galaxis-Dienst: Kachel mit Fehlerspalten -> Wahrscheinlichkeiten und Bahnfächer."""
    sys.path.insert(0, str(PROJEKT / "tests"))
    from test_galaxis import als_ausgewertet, bj_kachel, konfig_mit_tmp, schicht
    from scanner.katalog import bereite_kachel_auf
    from scanner.konfiguration import lade_konfiguration
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    g = GalaxisDienst(k)
    roh = bj_kachel(60, seed=4).reset_index(drop=True)
    roh["parallax_error"] = 0.05
    for s, wert in (("pmra_error", 0.05), ("pmdec_error", 0.05), ("radial_velocity_error", 0.5), ("pmra_pmdec_corr", 0.1),
                    ("parallax_pmra_corr", -0.1), ("parallax_pmdec_corr", 0.0)):
        roh[s] = wert
    g.kataloge["dr3"].speichere_kachel("nah", 0, bereite_kachel_auf(roh, schicht(k, "nah"), 8178.0))
    als_ausgewertet(g.kataloge["dr3"])
    sid = int(roh["source_id"].iloc[0])
    r = g.mitbeweger("dr3", sid, 50.0, 15.0)
    assert r["monte_carlo"] == k["mitbeweger"]["monte_carlo"] and r["treffer"]
    assert all(0.0 <= t["wahrscheinlichkeit"] <= 1.0 and 0.0 <= t["p_gebunden"] <= 1.0 for t in r["treffer"])
    assert r["wahrscheinlich"] == sum(t["wahrscheinlichkeit"] >= 0.9 for t in r["treffer"])
    zeile = g.kataloge["dr3"].stern(sid)
    w = {s: (None if isinstance(v, float) and np.isnan(v) else v) for s, v in zeile.items()}
    f = g._bahn_faecher(w, {"monte_carlo": 3, "zeitraum_myr": 5.0, "monte_carlo_schritte": 11, "potential": "McMillan17",
                            "sonne_pekuliar_kms": [11.1, 12.24, 7.25], "z_sonne_pc": 20.8})
    assert f["monte_carlo"] == 3 and len(f["faecher"]) == 3 and len(f["faecher"][0]) == 11
    lo, mitte, hi = f["streuung"]["rperi_kpc"]
    assert lo <= mitte <= hi
    # Statistik aus allen Ziehungen, in der Karte nur so viele wie eingestellt
    f2 = g._bahn_faecher(w, {"monte_carlo": 4, "monte_carlo_anzeige": 2, "zeitraum_myr": 5.0, "monte_carlo_schritte": 11,
                             "potential": "McMillan17", "sonne_pekuliar_kms": [11.1, 12.24, 7.25], "z_sonne_pc": 20.8})
    assert f2["monte_carlo"] == 4 and len(f2["faecher"]) == 2


def test_galpy_rechnet_mit_c_teil():
    """E13: galpys schneller C-Integrator muss laden (Windows: braucht das Paket mkl, siehe requirements.txt).
    Fällt er weg, rechnet galpy ~30-mal langsamer – das soll ein Test bemerken, nicht erst ein Nutzer."""
    assert physik.galpy_mit_c()


def test_schiefe_entfernungsangabe_bleibt_schief():
    """Bailer-Jones gibt nach oben und unten verschiedene Fehler an (300 +90 −40 pc). Die Ziehungen müssen genau diese Grenzen
    haben; vorher wurden beide Seiten gemittelt (±65)."""
    w = {"parallax": [3.0], "parallax_error": [0.5], "pmra": [1.0], "pmdec": [1.0], "distanz_quelle": ["bailer_jones"],
         "distanz_pc": [300.0], "distanz_lo": [260.0], "distanz_hi": [390.0]}
    z = physik.ziehe_messwerte(w, 100_000)
    assert np.percentile(z["d_pc"][0], [15.865, 50, 84.135]) == pytest.approx([260, 300, 390], abs=2.0)


KAPTEYN = {"ra": 77.9599, "dec": -45.0438, "distanz_pc": 3.934423, "distanz_lo": 3.934293, "distanz_hi": 3.934552, "distanz_quelle": "parallaxe", "parallax": 254.103383,
           "parallax_error": 0.007723, "parallaxe_nullpunkt": -0.063518, "pmra": 6490.24875, "pmra_error": 0.004697, "pmdec": -5707.24734, "pmdec_error": 0.005113,
           "radial_velocity": 244.941132, "rv_fehler": 0.127774}


@pytest.mark.skipif(not physik.galpy_mit_c(), reason="ohne galpys C-Teil dauert das Minuten")
def test_wendepunkte_haengen_nicht_von_der_abtastung_ab():
    """Anlass (17.12.2026): Kapteyns Stern, 0,81 kpc bei einer Spanne von 0,84 bis 0,85 kpc. Der kleinste abgetastete Abstand ist immer zu groß."""
    w = [KAPTEYN[k] for k in ("ra", "dec", "distanz_pc", "pmra", "pmdec", "radial_velocity")]
    fein, grob = (physik.integriere_bahn(*w, 500.0, n, "McMillan17", (11.1, 12.24, 7.25), 20.8) for n in (40_001, 1001))
    for k, genau in (("rperi_kpc", 3e-4), ("rapo_kpc", 3e-4), ("zmax_kpc", 3e-4), ("exzentrizitaet", 1e-4)):
        assert grob[k] == pytest.approx(fein[k], abs=genau), k


@pytest.mark.skipif(not physik.galpy_mit_c(), reason="ohne galpys C-Teil dauert das Minuten")
def test_hauptbahn_liegt_in_der_spanne_ihrer_messfehler():
    from webapp.galaxis_werkzeuge import WerkzeugMixin
    e = {"monte_carlo": 60, "monte_carlo_anzeige": 2, "zeitraum_myr": 500.0, "schritte": 1001, "monte_carlo_schritte": 201, "potential": "McMillan17", "sonne_pekuliar_kms": [11.1, 12.24, 7.25], "z_sonne_pc": 20.8}
    haupt = physik.integriere_bahn(*(KAPTEYN[k] for k in ("ra", "dec", "distanz_pc", "pmra", "pmdec", "radial_velocity")), 500.0, 1001, "McMillan17", e["sonne_pekuliar_kms"], 20.8)
    f = WerkzeugMixin._bahn_faecher(None, KAPTEYN, e)
    for k, (lo, mitte, hi) in f["streuung"].items():
        assert abs(haupt[k] - mitte) <= 1.5 * max(hi - lo, 1e-4), (k, haupt[k], lo, mitte, hi)
    assert [len(b) for b in f["faecher"]] == [201, 201]                  # in der Karte reicht die gröbere Linie
