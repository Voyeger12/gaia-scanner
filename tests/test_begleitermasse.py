"""Begleiter: Planet, Stern, Sternpaar oder dunkel? Geprüft an Doppelsternen mit bekannter Wahrheit.

Die Bahn des Lichtschwerpunkts wird hier aus den Bewegungen beider Körper gerechnet (Schwerpunktsatz und Keplers Gesetz mit astropy-
Konstanten), nicht mit den Formeln aus begleitermasse.py."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from astropy import constants as const
from astropy import units as u

from scanner import isochronen
from scanner.detektoren import begleiter_art, begleitermasse as bm, wackeln_mas
from scanner.konfiguration import lade_konfiguration

K = lade_konfiguration(Path(__file__).resolve().parent.parent / "konfiguration" / "config.toml")["ruwe"]


def doppelstern(m1, m2, licht1, licht2, periode_tage=400.0, parallaxe=8.0, fehler=0.01):
    """Katalogzeile eines Paars: große Halbachse aus Keplers Gesetz, dann Abstand Lichtschwerpunkt – Massenschwerpunkt."""
    a = (const.G * (m1 + m2) * u.Msun * (periode_tage * u.day) ** 2 / (4 * np.pi ** 2)) ** (1 / 3)
    r1, r2 = -a * m2 / (m1 + m2), a * m1 / (m1 + m2)                       # Lage beider Körper zum gemeinsamen Schwerpunkt
    licht = (r1 * licht1 + r2 * licht2) / (licht1 + licht2)
    a0 = abs((licht / (1000.0 / parallaxe * u.pc)).to(u.mas, equivalencies=u.dimensionless_angles()).value)
    return {"nss_a0_mas": a0, "nss_periode": periode_tage, "parallax": parallaxe, "parallax_error": parallaxe * fehler / 10, "nss_signifikanz": 1 / fehler,
            "m1": m1, "m1_lo": m1 * 0.97, "m1_hi": m1 * 1.03, "m2_lo": m2 * 0.9, "m2": np.nan, "m2_hi": m2 * 1.1,
            "abs_g": -2.5 * np.log10(licht1 + licht2)}


def leuchtkraft(m):
    return 10 ** (-0.4 * np.interp(-np.asarray(m, float), -_M, _G))


# Typische Hauptreihe (gemessene Gaia-Massen, physik/massen.py) – eine ANDERE Beziehung als die Grenze aus den PARSEC-Modellen
from scanner.physik.massen import HAUPTREIHE_M_G as _G, HAUPTREIHE_MASSE as _M  # noqa: E402


def test_bahnmass_stimmt_mit_der_echten_bewegung_ueberein():
    for m1, m2, l2 in ((1.0, 0.6, 0.0), (0.8, 0.5, 0.1), (1.3, 1.3, 1.0), (0.5, 0.02, 0.0), (1.0, 1.5, 0.3)):
        z = doppelstern(m1, m2, 1.0, l2)
        gemessen = bm.bahnmass_gemessen(z["nss_a0_mas"], z["parallax"], z["nss_periode"], m1)
        # 2·10⁻⁵: Das Jahr aus Sonnenmasse und G (Gauß-Jahr) ist nicht genau 365,25 Tage
        assert gemessen == pytest.approx(bm.bahnmass(m2 / m1, l2), rel=3e-5, abs=1e-9)
        if l2 == 0:
            assert bm.masse_ohne_licht([gemessen], [m1])[0] == pytest.approx(m2, rel=1e-4)


def test_masse_ohne_licht_ueber_den_ganzen_bereich():
    q = np.geomspace(1e-3, 50, 200)
    assert bm.masse_ohne_licht(q / (1 + q) ** (2 / 3), np.full(200, 2.0)) == pytest.approx(2 * q, rel=1e-9)
    assert np.isnan(bm.masse_ohne_licht([0.0, np.nan], [1.0, 1.0])).all()


def test_grenze_wird_von_keinem_leuchtenden_begleiter_ueberschritten():
    """Begleiter mit dem Licht der schwächsten Modelle, jedes Massenverhältnis: nie über der Grenze, aber bis an sie heran."""
    m1, hell1 = 0.9, isochronen.schwaechste_helligkeit(0.9) - 0.8
    l1 = 10 ** (-0.4 * hell1)
    for sterne in (1, 2):
        m2 = np.linspace(0.05, 0.9 * sterne, 3000)
        l2 = sterne * 10 ** (-0.4 * isochronen.schwaechste_helligkeit(m2 / sterne))
        l2_anteil = l2 / l1
        erreicht = np.abs(m2 / (m1 + m2) - l2 / (l1 + l2)) * ((m1 + m2) / m1) ** (1 / 3)      # Schwerpunkt minus Lichtschwerpunkt, in Einheiten von a
        # Die Grenze hängt von der Gesamthelligkeit ab: für jedes Paar einzeln nachrechnen
        grenze = bm.groesstes_bahnmass(np.full(3000, m1), -2.5 * np.log10(l1 + l2), sterne)
        erlaubt = l2_anteil <= sterne
        assert (erreicht[erlaubt] <= grenze[erlaubt] * (1 + 2e-4)).all()
        assert (erreicht[erlaubt] / grenze[erlaubt]).max() > 0.999


def test_paar_gleicher_sterne_leuchtet_am_wenigsten():
    """Voraussetzung der Paar-Grenze: Teilt man dieselbe Masse ungleich auf, leuchtet das Paar mindestens so hell."""
    for gesamt in (0.5, 0.8, 1.2, 1.6):
        anteil = np.linspace(0.5, (gesamt - 0.1) / gesamt, 50)
        licht = sum(10 ** (-0.4 * isochronen.schwaechste_helligkeit(gesamt * a)) for a in (anteil, 1 - anteil))
        assert licht.min() >= licht[0] * 0.97


def _tabelle(zeilen):
    df = pd.DataFrame(zeilen)
    df["ist_weisser_zwerg"] = False
    return df


def test_arten_mit_bekannter_wahrheit():
    l1 = leuchtkraft(1.0)
    faelle = {
        "dunkel": doppelstern(0.6, 0.7, leuchtkraft(0.6), 0.0),                        # Weißer Zwerg um einen roten Zwerg
        "kompakt": doppelstern(1.0, 8.9, l1, 0.0),                                     # wie Gaia BH2
        "paar": doppelstern(1.0, 0.8, l1, 2 * leuchtkraft(0.4)),                       # zwei rote Zwerge
        "stern": doppelstern(1.0, 0.6, l1, leuchtkraft(0.6)),
        "brauner_zwerg": {**doppelstern(1.0, 0.05, l1, 0.0), "m2_hi": 0.055},
        "planet": {**doppelstern(1.0, 0.005, l1, 0.0), "m2_hi": 0.006}}
    # Derselbe Weiße Zwerg um einen sonnenähnlichen Stern ließe sich auch mit einem Sternpaar erklären: nicht beweisbar, also nur „paar“
    nicht_beweisbar = _tabelle([doppelstern(1.0, 0.7, l1, 0.0)])
    assert begleiter_art(nicht_beweisbar, nicht_beweisbar["abs_g"], K)["begleiter_art"].tolist() == ["paar"]
    df = _tabelle([*faelle.values(), {**faelle["dunkel"], "nss_signifikanz": 2.0},      # ungenau gemessen: keine Behauptung
                   {**faelle["dunkel"], "m1_lo": np.nan}, {"m1": np.nan, "abs_g": 5.0}])
    t = begleiter_art(df, df["abs_g"], K)
    assert t["begleiter_art"].fillna("–").tolist() == [*faelle, "stern", "stern", "–"]
    assert (t["begleiter_falsch"].notna() == t["begleiter_art"].isin(["dunkel", "kompakt", "paar"])).all()
    assert t["begleiter_falsch"].max() < K["dunkel_max_falsch"]
    for typ, erlaubt in (("Orbital", True), ("AstroSpectroSB1", True), ("OrbitalPoorlyConstrained", False), ("VIMO", False)):
        assert (begleiter_art(df.assign(nss_typ=typ), df["abs_g"], K)["begleiter_art"][0] == "dunkel") is erlaubt, typ
    wz = begleiter_art(df.assign(ist_weisser_zwerg=True), df["abs_g"], K)
    assert not wz["begleiter_art"].isin(["dunkel", "kompakt", "paar"]).any()             # andere Masse-Helligkeits-Beziehung


def test_kompakt_erst_wenn_auch_der_messfehler_keinen_weissen_zwerg_zulaesst():
    l1 = leuchtkraft(1.0)
    df = _tabelle([doppelstern(1.0, m, l1, 0.0, fehler=f) for m, f in ((1.45, 0.02), (1.9, 0.02), (1.9, 0.1), (1.3, 0.001))])
    assert begleiter_art(df, df["abs_g"], K)["begleiter_art"].tolist() == ["dunkel", "kompakt", "dunkel", "dunkel"]


def test_messfehler_machen_aus_sternen_keine_dunklen_begleiter():
    """20 000 Paare genau AUF der Grenze (ungünstigster Fall) mit Messfehlern: höchstens der erlaubte Anteil wird „dunkel“."""
    rng = np.random.default_rng(8)
    n, m1 = 20_000, 0.9
    hell = np.full(n, isochronen.schwaechste_helligkeit(m1) - 0.8)
    a = bm.groesstes_bahnmass(np.full(n, m1), hell, 2) * np.exp(rng.normal(0, 0.05, n))
    df = pd.DataFrame({"nss_a0_mas": a * 10.0 * m1 ** (1 / 3), "nss_periode": bm.JAHR_TAGE, "parallax": 10.0, "parallax_error": 1e-6, "nss_signifikanz": 20.0,
                       "m1": m1, "m1_lo": m1, "m1_hi": m1, "m2_lo": 0.3})
    z = bm.abstand_zur_grenze(df, hell, 2)
    assert abs(z.mean()) < 0.03 and z.std() == pytest.approx(1.0, abs=0.02)             # die angegebene Sicherheit stimmt
    assert (begleiter_art(df, hell, K)["begleiter_art"] == "dunkel").sum() <= 2


def test_fehler_der_masse_und_parallaxe_zaehlen_mit():
    z0 = {**doppelstern(0.6, 0.7, leuchtkraft(0.6), 0.0), "m1_lo": 0.6, "m1_hi": 0.6, "parallax_error": 0.0}      # nur der Bahnfehler: 1 %
    df = _tabelle([z0, {**z0, "nss_signifikanz": 10.0}, {**z0, "parallax_error": 0.8}, {**z0, "m1_lo": 0.5, "m1_hi": 0.7}])
    z = bm.abstand_zur_grenze(df, df["abs_g"], 2)
    ln = np.log(bm.bahnmass(0.7 / 0.6, 0.0) / bm.groesstes_bahnmass([0.6], df["abs_g"][:1], 2)[0])
    assert z[0] == pytest.approx(ln / 0.01, rel=1e-3) and z[1] == pytest.approx(ln / 0.1, rel=1e-3)
    assert z[2] == pytest.approx(ln / np.hypot(0.01, 0.1), rel=1e-3)                     # Parallaxe auf 10 % genau
    oben, unten = (np.log(bm.bahnmass_gemessen(z0["nss_a0_mas"], 8.0, 400.0, m) / bm.groesstes_bahnmass([m], df["abs_g"][:1], 2)[0]) for m in (0.7, 0.5))
    assert z[3] == pytest.approx(ln / np.hypot(0.01, (unten - oben) / 2), rel=1e-3) and z[3] < 0.5 * z[0]


def test_schwaechste_helligkeit_gegen_gemessene_massen():
    """Die Grenze muss dunkler sein als der typische Stern – sonst gälten normale Begleiter als dunkel."""
    m = np.linspace(0.1, 1.7, 60)
    typisch = np.interp(-m, -_M, _G)
    grenze = isochronen.schwaechste_helligkeit(m)
    assert (grenze > typisch).all() and (grenze - typisch).max() < 1.5
    assert np.isinf(isochronen.schwaechste_helligkeit(0.05)) and isochronen.schwaechste_helligkeit(5.0) == isochronen.schwaechste_helligkeit(1.775)


def test_wackeln_wird_gemessen_nicht_geschaetzt():
    df = pd.DataFrame({"ruwe": [3.0, 3.0], "phot_g_mean_mag": 12.0, "parallax_error": 0.05, "astrometric_excess_noise": [0.7, np.nan]})
    w = wackeln_mas(df)
    assert w[0] == 0.7 and np.isnan(w[1])                                              # fehlt der Messwert, wird nichts erfunden
    ohne = wackeln_mas(df.drop(columns="astrometric_excess_noise"))
    assert (ohne > 0).all() and ohne[0] == ohne[1]


def test_massengrenzen():
    """13 Jupitermassen (astropy) trennen Planet und Braunen Zwerg, 0,08 Sonnenmassen Braunen Zwerg und Stern. Genau auf der Grenze gilt
    das Schwerere; ohne bekannte Masse gibt es keine Aussage."""
    assert bm.PLANET_MAX == pytest.approx((13 * const.M_jup / const.M_sun).value, rel=2e-3)
    df = pd.DataFrame({"m1": [1.0] * 5 + [np.nan, 1.0], "m2_hi": [0.0123, 0.0124, 0.0799, 0.08, np.nan, 0.001, 0.001], "m2_lo": [0.001] * 6 + [np.nan], "m2": np.nan,
                       "parallax": 10.0, "parallax_error": 0.01})
    t = begleiter_art(df, np.full(7, 5.0), K)["begleiter_art"]
    assert t.fillna("–").tolist() == ["planet", "brauner_zwerg", "brauner_zwerg", "stern", "stern", "–", "–"]
    nur_m2 = begleiter_art(df.assign(m2=0.01, m2_lo=np.nan), np.full(7, 5.0), K)["begleiter_art"]
    assert nur_m2[0] == "planet"


def test_kompakt_grenze_genau():
    """Chandrasekhar-Grenze 1,4 Sonnenmassen, zwei Messfehler Abstand: von Hand über die Bahngröße gerechnet."""
    for m2, soll in ((1.40, "dunkel"), (1.44, "dunkel"), (1.455, "kompakt"), (1.49, "kompakt")):
        z = {**doppelstern(0.7, m2, leuchtkraft(0.7), 0.0, fehler=0.01), "m1_lo": 0.7, "m1_hi": 0.7}
        df = _tabelle([z])
        a = bm.bahnmass(m2 / 0.7, 0.0) * 0.98                                   # 2 σ kleiner
        q = np.roots([1.0, -a ** 3, -2 * a ** 3, -a ** 3])
        assert (0.7 * q[np.isreal(q)].real.max() > 1.4) == (soll == "kompakt")
        assert begleiter_art(df, df["abs_g"], K)["begleiter_art"].tolist() == [soll], m2


def test_grenze_ohne_angaben_ist_leer():
    g = bm.groesstes_bahnmass([1.0, np.nan, 1.0], [5.0, 5.0, np.nan], 1)
    assert np.isfinite(g[0]) and np.isnan(g[1:]).all()
    # Lichtschwacher Hauptstern: Schwere Begleiter wären heller als das ganze System, das Maximum kommt dann von den leichten
    assert bm.groesstes_bahnmass([1.0], [9.0], 1)[0] < bm.groesstes_bahnmass([1.0], [5.0], 1)[0]


def test_schlecht_passende_bahn_beweist_nichts():
    z = doppelstern(0.6, 0.7, leuchtkraft(0.6), 0.0)
    df = _tabelle([{**z, "nss_gof": g} for g in (-1.0, 5.0, 5.1, np.nan)])
    assert begleiter_art(df, df["abs_g"], K)["begleiter_art"].tolist() == ["dunkel", "dunkel", "stern", "dunkel"]


def test_bekannter_weisser_zwerg_g_203_47():
    """G 203-47 in 7,5 pc: roter Zwerg mit einem Weißen Zwerg, den Delfosse et al. (1999, A&A 344, 897)
    an der Pendelbewegung erkannt haben. Werte aus Gaia DR4; ein leuchtender Begleiter käme nur auf halb so große Bahnen."""
    df = pd.DataFrame({"nss_a0_mas": [9.711723], "nss_periode": 14.909774, "nss_signifikanz": 515.4, "parallax": 132.443391, "parallax_error": 0.015842, "m1": 0.272915,
                       "m1_lo": 0.262279, "m1_hi": 0.283576, "m2": 0.596, "m2_lo": 0.58, "m2_hi": 0.61, "nss_typ": "OrbitalAlternative"})
    t = begleiter_art(df, np.array([11.0858]), K)
    assert t["begleiter_art"].tolist() == ["dunkel"] and t["begleiter_falsch"][0] < 1e-50
    a = bm.bahnmass_gemessen(9.711723, 132.443391, 14.909774, 0.272915)
    assert 0.5 < bm.masse_ohne_licht([a], [0.272915])[0] < 0.6 and a > 1.9 * bm.groesstes_bahnmass([0.272915], [11.0858], 2)[0]


def test_seltene_begleiter_stehen_oben():
    from scanner.detektoren import finde_unsichtbare_begleiter
    rng = np.random.default_rng(3)
    n = 3000
    farbe = rng.uniform(1.4, 2.2, n)
    df = pd.DataFrame({"source_id": np.arange(n), "bp_rp": farbe, "abs_g": 3 + 2.8 * farbe, "phot_g_mean_mag": 13.0, "ruwe": rng.normal(1, 0.02, n), "distanz_pc": 125.0,
                       "parallax": 8.0, "parallax_error": 0.01, "l": 0.0, "b": 0.0, "ist_weisser_zwerg": False, "astrometry_origin": "nss_two_body_orbit"})
    df.loc[3:, "astrometry_origin"] = "all_source_astrometry"
    df.loc[3, "ruwe"] = 9.0
    for i, (m2, licht) in enumerate(((0.45, leuchtkraft(0.45)), (0.7, 0.0), (0.005, 0.0))):
        z = doppelstern(0.6, m2, leuchtkraft(0.6), licht)
        for s in ("nss_a0_mas", "nss_periode", "nss_signifikanz", "m1", "m1_lo", "m1_hi", "m2_lo", "m2_hi"):
            df.loc[i, s] = z[s]
        df.loc[i, ["abs_g", "bp_rp"]] = [z["abs_g"], (z["abs_g"] - 3) / 2.8]
    t = finde_unsichtbare_begleiter(df, K)
    assert t["source_id"].tolist() == [1, 2, 0, 3] and t["begleiter_art"].fillna("–").tolist() == ["dunkel", "planet", "stern", "–"]
    assert t.attrs["fehlalarme"]["arten"] == {"kompakt": 0, "dunkel": 1, "paar": 0, "planet": 1, "brauner_zwerg": 0, "stern": 1}
