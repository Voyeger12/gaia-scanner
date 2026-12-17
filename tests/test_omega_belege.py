"""Belegformat und Schalterprinzip von Omega, mit künstlichen Sternen."""

import numpy as np
import pytest

from argus import merkmale as M
from argus.pruefaufgaben import heller
from omega import belege as B
from omega import herkunft as H
from omega import schalter
from tests.test_omega_herkunft import _sterne


@pytest.fixture(scope="module")
def sterne():
    s = _sterne(4000, samen=3)
    s.loc[s.index[:50], "ks_msigcom"] = np.nan                       # Ks gemessen, Fehler unbekannt
    s.loc[s.index[50:80], ["j_m", "h_m", "ks_m"]] = np.nan          # keine 2MASS-Quelle
    s["tmass_ph_qual"] = "AAA"
    s.loc[s.index[:50], "tmass_ph_qual"] = "AAU"                    # Ks nur Obergrenze (wie im Katalog: ohne Fehler)
    s.loc[s.index[50:80], "tmass_ph_qual"] = None
    return s


def test_felder_und_zustaende(sterne):
    b = B.aus_sterne(sterne)
    k = b.kanaele
    assert k == list(H.EINGABE) and b.wert.shape == b.fehler.shape == b.zustand.shape == (len(sterne), len(k))
    ks, w3, ruwe = k.index("g_ks"), k.index("g_w3"), k.index("lg_ruwe")
    assert np.isnan(b.fehler[:50, ks]).all() and (b.zustand[:50, ks] == B.GIBT_ES_NICHT).all()     # Obergrenze, keine Messung
    assert (b.guete[:50, ks] == "U").all() and np.isfinite(b.wert[:50, ks]).all()                # der Wert bleibt als Obergrenze
    assert (b.zustand[:50, k.index("g_j")] == B.GEMESSEN).all()
    assert (b.zustand[50:80, ks] == B.GIBT_ES_NICHT).all()
    ohne_w3 = ~sterne["ph_qual"].fillna("").str[2:3].isin(["A", "B", "C"]).to_numpy()
    assert (b.zustand[ohne_w3, w3] == B.GIBT_ES_NICHT).all() and (b.zustand[~ohne_w3, w3] == B.GEMESSEN).all()
    assert set(b.guete[:, w3]) <= {"A", "B", "C", "U", "X", ""}
    luecke = sterne["ruwe"].isna().to_numpy()
    assert (b.zustand[luecke, ruwe] == B.GRUND_UNBEKANNT).all()      # fehlender RUWE: Grund absichtlich nicht weitergegeben
    assert np.isnan(b.fehler[:, ruwe]).all()                          # RUWE hat keinen Fehler im Katalog
    assert (b.epoche[:, k.index("abs_g")] == 2017.5).all() and np.isnan(b.epoche[:, k.index("g_w1")]).all()
    assert B.aus_sterne(sterne, katalog="DR3").epoche[0, k.index("bp_rp")] == 2016.0


def test_verdeckt_und_nicht_abgefragt(sterne):
    b = B.aus_sterne(sterne, verdeckt=["g_w3", "g_w4"], nicht_abgefragt=["g_j"])
    k = b.kanaele
    assert (b.zustand[:, k.index("g_w3")] == B.VERDECKT).all()
    assert np.array_equal(b.wert[:, k.index("g_w3")], M.berechne(sterne)[:, M.MERKMALE.index("g_w3")], equal_nan=True)
    assert (b.zustand[:, k.index("g_j")] == B.NICHT_ABGEFRAGT).all() and np.isnan(b.wert[:, k.index("g_j")]).all()
    x, da, zu, _ = B.fuer_argus1(b)
    assert zu[:, k.index("g_w4")].all() and not zu[:, k.index("g_ks")].any() and not da[:, k.index("g_j")].any()
    with pytest.raises(ValueError):
        B.aus_sterne(sterne, verdeckt=["g_j"], nicht_abgefragt=["g_j"])
    with pytest.raises(ValueError):
        B.aus_sterne(sterne, verdeckt=["gibt_es_nicht"])


# ---------------------------------------------------------------- Schalter: neutrale Stellung = Argus 1.0
def _neutral_messfehler_unbekannt(s):
    x, da, zu, f = B.fuer_argus1(B.aus_sterne(s))
    m, f1 = M.berechne(s), M.messfehler(s)
    breite = len(H.EINGABE)
    assert x.tobytes() == m[:, :breite].tobytes() and x.dtype == m.dtype
    assert f.dtype == np.float32 and f.shape == f1.shape and f.tobytes() == f1.tobytes()
    assert np.array_equal(da, np.isfinite(m[:, :breite])) and not zu.any()


def _neutral_messschaerfe_bei_eingriff(s):
    """Festhalten wie Argus 1.0: alle Messschärfen bitgleich; die Merkmale wie pruefaufgaben.heller bis auf float32-Rundung."""
    e = H.eingriff(s, {"phot_g_mean_mag": -0.5}, fehler=schalter.REGISTER["messschaerfe_bei_eingriff"].neutral)
    for f in H.FEHLERMODELLE:
        assert e.sterne[f.nach].equals(s[f.nach])
    alt = M.berechne(heller(s, ["phot_g_mean_mag", "abs_g"], 0.5))
    neu = M.berechne(e.sterne)
    assert np.allclose(neu, alt, rtol=0, atol=2e-6, equal_nan=True)


def _neutral_obergrenzen_2mass(s):
    x, da, _, _ = B.fuer_argus1(B.aus_sterne(s), {"obergrenzen_2mass": schalter.REGISTER["obergrenzen_2mass"].neutral})
    m = M.berechne(s)[:, :len(H.EINGABE)]
    assert x.tobytes() == m.tobytes() and np.array_equal(da, np.isfinite(m))


def _neutral_score(s):
    """Neutral ist S0: genau die eingefrorene Zusammenfassung argus.schluss.Gruppe.fragen."""
    from types import SimpleNamespace

    from argus import schluss
    from omega import bewertung
    r = np.random.default_rng(7)
    roh = {"wahrsch": r.exponential(1, (500, len(M.PAARE))), "abstand": r.exponential(1, (500, len(M.PAARE)))}
    eich = {"wahrsch": r.exponential(1, (900, len(M.PAARE))), "abstand": r.exponential(1, (900, len(M.PAARE)))}
    a = bewertung.raenge(roh, eich, stellung={"score": schalter.REGISTER["score"].neutral})
    b = schluss.Gruppe.fragen(SimpleNamespace(eich={"team": [eich["wahrsch"], eich["abstand"]]}), "team", [roh["wahrsch"], roh["abstand"]], False)
    assert all(a[f].tobytes() == b[f].tobytes() for f in b) and set(a) == set(b)


NEUTRALPROBEN = {"messfehler_unbekannt": _neutral_messfehler_unbekannt, "messschaerfe_bei_eingriff": _neutral_messschaerfe_bei_eingriff,
                 "obergrenzen_2mass": _neutral_obergrenzen_2mass, "score": _neutral_score}


def test_jeder_schalter_hat_eine_neutralprobe():
    assert set(NEUTRALPROBEN) == set(schalter.REGISTER)


@pytest.mark.parametrize("name", sorted(NEUTRALPROBEN))
def test_neutrale_stellung(sterne, name):
    NEUTRALPROBEN[name](sterne)


def test_obergrenzen_als_luecke(sterne):
    b = B.aus_sterne(sterne)
    ks = b.kanaele.index("g_ks")
    x, da, _, _ = B.fuer_argus1(b, {"obergrenzen_2mass": "keine_messung"})
    assert np.isnan(x[:50, ks]).all() and not da[:50, ks].any() and da[80:, ks].all()
    assert np.array_equal(x[:, b.kanaele.index("g_j")], b.wert[:, b.kanaele.index("g_j")], equal_nan=True)


def test_ohne_tmass_guete_keine_belege(sterne):
    with pytest.raises(ValueError, match="tmass_ph_qual"):
        B.aus_sterne(sterne.drop(columns="tmass_ph_qual"))


def test_andere_stellung_wirkt(sterne):
    *_, f = B.fuer_argus1(B.aus_sterne(sterne), {"messfehler_unbekannt": "eigener_zustand"})
    assert np.isnan(f[:50, B.KANAELE.index(next(k for k in B.KANAELE if k.name == "g_ks"))]).all()


def test_stellungen_pruefen():
    assert schalter.stellung(None, "messfehler_unbekannt") == "wie_null"
    with pytest.raises(ValueError):
        schalter.stellung({"messfehler_unbekannt": "vielleicht"}, "messfehler_unbekannt")
    with pytest.raises(KeyError):
        schalter.stellung({}, "gibt_es_nicht")
    with pytest.raises(KeyError):
        schalter.pruefe_konfiguration({"tippfehler": "x"})
    assert schalter.neutral() == {n: s.neutral for n, s in schalter.REGISTER.items()}
    for s in schalter.REGISTER.values():
        assert s.neutral in s.stellungen
