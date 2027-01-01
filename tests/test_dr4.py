"""Gaia DR4: geänderte Spalten, eigene Grenzwerte, Bahnlösungen als Begleiter-Hinweis – und Lichtkurven (DR4)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scanner import archiv, detektoren, lichtkurve
from scanner.katalog import KATALOG_SPALTEN, bereite_kachel_auf
from scanner.konfiguration import lade_konfiguration

PROJEKT = Path(__file__).resolve().parent.parent
K = lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")
DR4 = K
DR3 = lade_konfiguration(PROJEKT / "konfiguration" / "config_dr3.toml")


# ---------------------------------------------------------------- Abfrage
@pytest.mark.parametrize("schicht", K["galaxis"]["schichten"], ids=lambda s: s["name"])
def test_dr4_fragt_keine_spalten_ab_die_es_dort_nicht_gibt(schicht):
    """Anlass: Der DR4-Download brach mit „Unknown column g.phot_bp_rp_excess_factor“ ab."""
    for adql in (archiv.baue_kachel_abfrage(schicht, DR4["abfrage"], K["galaxis"], 1, 2),
                 archiv.baue_ir_fehler_abfrage(schicht, DR4["abfrage"], 1, 2)):
        assert "g.phot_bp_rp_excess_factor" not in adql and "astrometric_params_solved" not in adql
        assert "'DR4') AS farbguete_c_stern" in adql and "g.tentative_parallax_bias" in adql and "g.astrometry_origin" in adql
        assert "g.ecl_lat" in adql                         # der Rest bleibt
    dr3 = archiv.baue_kachel_abfrage(schicht, DR3["abfrage"], K["galaxis"], 1, 2)
    assert "g.phot_bp_rp_excess_factor" in dr3 and "tentative_parallax_bias" not in dr3


def test_dr4_zusatzspalten_kommen_im_katalog_an():
    namen = {archiv.spalten_name(s) for s in DR4["abfrage"]["zusatz_spalten"]}
    assert namen == {"farbguete_c_stern", "tentative_parallax_bias", "astrometry_origin", "astrometric_excess_noise"} <= set(KATALOG_SPALTEN)


def test_gaias_eigener_nullpunkt_wird_abgezogen():
    roh = pd.DataFrame({"source_id": [1, 2], "ra": 10.0, "dec": 5.0, "l": 100.0, "b": 20.0, "parallax": 10.0, "parallax_error": 0.01,
                        "pmra": 1.0, "pmdec": 1.0, "radial_velocity": np.nan, "phot_g_mean_mag": 12.0, "bp_rp": 1.0,
                        "tentative_parallax_bias": [-0.05, np.nan]})
    nah = next(s for s in K["galaxis"]["schichten"] if s["entfernung"] == "parallaxe")
    df = bereite_kachel_auf(roh, nah, 8178.0, -0.056).set_index("source_id")
    assert df["parallaxe_nullpunkt"].tolist() == [-0.05, -0.056]         # fehlt er, gilt der Median
    assert df.loc[1, "distanz_pc"] == pytest.approx(1000 / 10.05, rel=1e-4)


# ---------------------------------------------------------------- Detektoren
def test_fertige_farbguete_gilt_vor_riellos_formel():
    df = pd.DataFrame({"phot_g_mean_mag": [15.0] * 3, "bp_rp": [1.0] * 3, "farbguete_c_stern": [0.01, 0.5, np.nan]})
    assert detektoren.farbe_verfaelscht(df, {"farbguete_sigma": 3.0}).tolist() == [False, True, False]


def _hauptreihe(n=4000):
    rng = np.random.default_rng(1)
    farbe = rng.uniform(0.6, 2.5, n)
    return pd.DataFrame({"source_id": np.arange(n), "bp_rp": farbe, "abs_g": 3 + 3 * farbe + rng.normal(0, 0.05, n),
                         "phot_g_mean_mag": rng.uniform(11, 15, n), "ruwe": rng.normal(1.0, 0.04, n), "distanz_pc": 100.0,
                         "parallax_error": 0.02, "l": 0.0, "b": 0.0, "astrometry_origin": "all_source_astrometry"})


def test_stern_mit_bahnloesung_aber_ohne_ruwe_wird_gemeldet():
    df = _hauptreihe()
    df.loc[0, ["ruwe", "astrometry_origin"]] = [np.nan, "nss_two_body_orbit"]
    df.loc[1, ["ruwe", "astrometry_origin"]] = [np.nan, "gaia_source_environment"]      # ohne RUWE, aber keine Bahn
    df.loc[2, ["ruwe", "astrometry_origin", "abs_g"]] = [np.nan, "nss_two_body_orbit", df.loc[2, "abs_g"] - 0.75]
    t = detektoren.finde_unsichtbare_begleiter(df, K["ruwe"]).set_index("source_id")
    assert bool(t.loc[0, "gaia_bahn"]) and np.isnan(t.loc[0, "ruwe"])
    assert 1 not in t.index and 2 not in t.index                            # 2: der Begleiter leuchtet sichtbar mit
    gesamt, _ = detektoren.gesamt_bewertung({"unsichtbare_begleiter": t.reset_index()})
    assert np.isnan(gesamt.set_index("source_id").loc[0, "q_gesamt"])       # kein p-Wert erfunden


def test_bahnen_aus_dem_spektrum():
    """SB1 (nur ein Stern im Spektrum zu sehen) zählt ab der an APOGEE geprüften Grenze, SB2 (beide zu sehen) nie – auch nicht
    über RUWE oder eine übernommene Bahn: Dieser Begleiter ist nicht unsichtbar."""
    df = _hauptreihe()
    df["nss_typ"], df["nss_signifikanz"], df["nss_periode"] = pd.array([None] * len(df), dtype="string"), np.nan, np.nan
    faelle = [("SB1", 20.0, 10.0, 1.0), ("SB1", 9.0, 10.0, 1.0), ("SB1", 20.0, 400.0, 1.0), ("SB2", 50.0, 10.0, 1.0),
              ("SB2", 50.0, 10.0, 3.0), ("EclipsingSpectroSB1", 20.0, 5.0, 1.0), ("AstroSpectroSB2", 50.0, 300.0, np.nan), ("SB1", 20.0, 10.0, 3.0)]
    for i, (typ, signifikanz, periode, ruwe) in enumerate(faelle):
        df.loc[i, ["nss_typ", "nss_signifikanz", "nss_periode", "ruwe"]] = [typ, signifikanz, periode, ruwe]
    df.loc[6, "astrometry_origin"] = "nss_two_body_orbit"
    t = detektoren.finde_unsichtbare_begleiter(df, K["ruwe"]).set_index("source_id")
    assert {0, 5, 7} <= set(t.index) and not {1, 2, 3, 4, 6} & set(t.index)
    assert t.loc[[0, 5, 7], "gaia_bahn"].all()
    assert np.isnan(t.loc[0, "wackel_mas"]) and t.loc[7, "wackel_mas"] > 0          # Wackeln nur, wo RUWE es zeigt
    ohne = detektoren.finde_unsichtbare_begleiter(df, {**K["ruwe"], "sb1_min_signifikanz": 0}).set_index("source_id")
    assert 0 not in ohne.index and 7 in ohne.index


def test_parallaxenfehler_faktor_wirkt_ueberall(tmp_path):
    """Entfernung im Katalog und in den Detektoren müssen mit demselben Fehler rechnen; gespeichert bleibt der Archivwert."""
    from scanner import physik
    from scanner.katalog import Katalog, bereite_kachel_auf
    from tests.test_galaxis import bj_kachel
    nah = {"name": "nah", "entfernung": "parallaxe"}
    roh = bj_kachel(200)
    roh["parallax_error"] = roh["parallax"] * 0.09
    df = bereite_kachel_auf(roh, nah, 8178.0, fehler_faktor=1.09)
    assert df["parallax_error"].to_numpy() == pytest.approx(roh["parallax_error"].to_numpy())
    soll = physik.entfernung_posterior(roh["parallax"], roh["parallax_error"] * 1.09)
    assert df[["distanz_pc", "distanz_lo", "distanz_hi"]].to_numpy() == pytest.approx(soll)
    d = detektoren.bereite_vor(df, K["hr_diagramm"], 0.0, 1.09)
    assert d["distanz_pc"].to_numpy() == pytest.approx(soll[:, 0])
    assert detektoren.parallaxenfehler(d).to_numpy() == pytest.approx(roh["parallax_error"].to_numpy() * 1.09)
    kat = Katalog(tmp_path, [nah])                                         # alte Kachel (ohne Faktor) wird erkannt und umgerechnet
    kat.speichere_kachel("nah", 0, bereite_kachel_auf(roh, nah, 8178.0))
    assert kat.braucht_entfernung_neu("nah", 0, 1.09) and not kat.braucht_entfernung_neu("nah", 0)
    kat.korrigiere_nullpunkt(nah, 0, 8178.0, 0.0, False, 1.09)
    assert not kat.braucht_entfernung_neu("nah", 0, 1.09)


def test_fehlereichung_findet_den_eingebauten_faktor():
    """Künstliche Doppelsterne mit 1,3-mal zu klein angegebenen Fehlern: Die Messung muss 1,3 ergeben."""
    from scanner import fehlereichung
    rng = np.random.default_rng(4)
    n = 3000
    dec = np.degrees(np.arcsin(rng.uniform(-0.9, 0.9, n)))
    plx, fehler = rng.uniform(5, 20, n), rng.uniform(0.02, 0.1, (2, n))
    mu = rng.uniform(40, 200, (2, n))
    eins = {"ra": rng.uniform(0, 360, n), "dec": dec, "pmra": mu[0], "pmdec": mu[1], "parallaxe_nullpunkt": -0.05, "phot_g_mean_mag": 15.0, "b": 40.0}
    teile = [pd.DataFrame({**eins, "dec": dec + k * 10 / 3600, "parallax": plx - 0.05 + 1.3 * fehler[k] * rng.normal(size=n),
                           "parallax_error": fehler[k]}) for k in (0, 1)]
    p = fehlereichung.doppelstern_paare(pd.concat(teile, ignore_index=True))
    f, e = fehlereichung.faktor(p["z"])
    assert len(p) > 0.95 * n and e < 0.04 and abs(f - 1.3) < 3 * e


def test_dr3_kacheln_behalten_ihre_eigenen_grenzwerte(tmp_path, monkeypatch):
    from tests.test_galaxis import konfig_mit_tmp
    from webapp.galaxis import GalaxisDienst
    g = GalaxisDienst(lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0)))
    assert g.detektor_konfig("dr4")["ruwe"]["max_ipd_harmonisch"] == 0.3
    assert g.detektor_konfig("dr3")["ruwe"]["max_ipd_harmonisch"] == 0.1 != g.konfig["ruwe"]["max_ipd_harmonisch"]
    assert g.detektor_konfig("dr3")["ruwe"]["schwelle"] == g.konfig["ruwe"]["schwelle"]


def _ruhige_sterne(n, rng, g, perioden, mitte):
    return pd.DataFrame({"phot_g_mean_mag": g, "visibility_periods_used": perioden, "ruwe": 1.0, "ipd_frac_multi_peak": 0.0,
                         "ipd_gof_harmonic_amplitude": mitte * np.exp(rng.normal(0, 0.6, n))})


def test_unrundheit_wird_mit_vergleichbaren_sternen_verglichen():
    """Anlass: Über der festen Grenze 0,3 lagen bei G = 11,5–12 34 % völlig normaler Sterne, bei G > 19 nur 1 %."""
    rng = np.random.default_rng(3)
    k = {**K["ruwe"], "max_ipd_mehrgipflig_prozent": 10.0}
    hell, schwach = _ruhige_sterne(20000, rng, 11.7, 28, 0.2), _ruhige_sterne(20000, rng, 18.5, 50, 0.05)
    df = pd.concat([hell, schwach], ignore_index=True)
    raus = detektoren.ruwe_doppelbild(df, k)
    for teil in (raus[:20000], raus[20000:]):                                 # 1 % ± 3 σ des Zählens (200 ± 42)
        assert abs(teil.sum() - 200) < 3 * np.sqrt(200 * 0.99)
    fest = detektoren.ruwe_doppelbild(df, {**k, "ipd_harmonisch_quantil": 0.0})
    assert fest[:20000].mean() > 0.2 and fest[20000:].mean() < 0.01            # so ungleich war es vorher
    # Derselbe Wert 0,25: für den hellen Stern normal, für den schwachen auffällig. Auffällige Sterne setzen den Maßstab nicht
    probe = pd.DataFrame({"phot_g_mean_mag": [11.7, 18.5, 11.7], "visibility_periods_used": [28, 50, 28], "ruwe": [3.0, 3.0, 3.0],
                          "ipd_frac_multi_peak": [0.0, 0.0, 30.0], "ipd_gof_harmonic_amplitude": [0.25, 0.25, 0.01]})
    viele = pd.concat([df, *[probe] * 3000], ignore_index=True)
    assert detektoren.ruwe_doppelbild(viele, k)[-3:].tolist() == [False, True, True]


def test_unrundheit_in_kleinen_klassen():
    rng = np.random.default_rng(4)
    k = K["ruwe"]
    grob = pd.concat([_ruhige_sterne(400, rng, 15.5, p, 0.05) for p in (22, 28, 33, 38, 50)], ignore_index=True)     # je Feinklasse nur 400
    g = detektoren.ipd_harmonisch_grenze(grob, k)
    assert np.unique(g).size == 1 and (grob["ipd_gof_harmonic_amplitude"] > g).mean() == pytest.approx(0.01, abs=0.001)
    assert (detektoren.ipd_harmonisch_grenze(grob.head(400), k) == 0.3).all()      # zu wenige: feste Grenze
    assert (detektoren.ipd_harmonisch_grenze(grob, DR3["ruwe"]) == 0.1).all()       # DR3 bleibt bei seiner Definition


def test_abweichungen_gelten_nur_wo_sie_stehen(tmp_path):
    from scanner.konfiguration import KonfigurationsFehler
    assert DR3["infrarot"] == K["infrarot"] and DR3["galaxis"]["schichten"] == K["galaxis"]["schichten"]
    assert DR3["abfrage"]["max_distanz_pc"] == K["abfrage"]["max_distanz_pc"] and DR3["abfrage"]["gaia_tabelle"] == "gaiadr3.gaia_source"
    (tmp_path / "config.toml").write_text((PROJEKT / "konfiguration" / "config.toml").read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / "x.toml").write_text('basis = "config.toml"\n[ruwee]\nschwelle = 2.0\n', encoding="utf-8")
    with pytest.raises(KonfigurationsFehler, match="ruwee"):                # Tippfehler fällt auf, statt still nichts zu tun
        lade_konfiguration(tmp_path / "x.toml")
    (tmp_path / "y.toml").write_text('basis = "fehlt.toml"\n', encoding="utf-8")
    with pytest.raises(KonfigurationsFehler, match=r"fehlt\.toml"):
        lade_konfiguration(tmp_path / "y.toml")


def test_datenordner_heissen_wie_bisher(tmp_path):
    """Die Umstellung auf DR4 darf keinen Ordner mit Sterndaten verwaisen lassen."""
    from scanner.katalog import release_ordner
    assert [release_ordner("daten/katalog", q).name for q in ("dr4", "demo", "dr3")] == ["katalog_dr4", "katalog_demo", "katalog"]


def test_wackel_groesse_waechst_mit_wurzel_der_messungen():
    a, b = (detektoren.wackel_amplitude_mas([2.0], [13.0], [0.02], f)[0] for f in (1.0, 4.0))
    assert b == pytest.approx(2 * a)


# ---------------------------------------------------------------- Lichtkurve
F12 = 280_000.0


def kurve(n=80, seed=0, streuung=0.002):
    rng = np.random.default_rng(seed)
    # Flüsse in Elektronen je Sekunde, wie sie zu diesen Helligkeiten gehören (G = 12: rund 280 000): Der Zusatzfehler der ESA ist absolut
    f = F12 * (1 + rng.normal(0, streuung, n))
    return pd.DataFrame({"transit_id": range(n), "g_n_obs": 9, "g_obs_time": 1700 + np.arange(n) * 25.0, "g_flux": f, "g_flux_error": 0.001 * F12,
                         "g_mag": 12 - 2.5 * np.log10(f / F12), "bp_obs_time": 0.0, "bp_flux": 0.5 * F12 * (1 + rng.normal(0, streuung, n)),
                         "bp_flux_error": 0.001 * F12, "bp_mag": 12.3, "rp_obs_time": 0.0, "rp_flux": 0.6 * F12 * (1 + rng.normal(0, streuung, n)),
                         "rp_flux_error": 0.001 * F12, "rp_mag": 11.5, "transit_proc_flags": 8756})


def test_ruhiger_stern_hat_keine_einbrueche():
    e = lichtkurve.bewerte(kurve(), K["lichtkurve"])
    assert e["status"] == "ruhig" and e["messungen"] == 80 and len(e["punkte"]) == 80


def test_einbruch_zaehlt_nur_wenn_ihn_auch_bp_und_rp_zeigen():
    """Anlass: In G fehlt ab und zu Licht, ohne dass der Stern dunkler war – BP und RP verraten es."""
    df = kurve()
    df.loc[40, "g_flux"] *= 0.9
    nur_g = lichtkurve.bewerte(df, K["lichtkurve"])
    assert nur_g["status"] == "einzelne" and nur_g["dips"][0]["urteil"] == "widerlegt" and nur_g["bestaetigt"] == 0
    df.loc[40, ["bp_flux", "rp_flux"]] *= 0.9
    e = lichtkurve.bewerte(df, K["lichtkurve"])
    assert e["status"] == "dips" and e["bestaetigt"] == 1 and e["dips"][0]["tiefe"] == pytest.approx(0.1, abs=0.01)
    assert e["dips"][0]["jahr"] == pytest.approx(2010 + 2700 / 365.25)
    df.loc[40, "bp_flux"] = np.nan
    assert lichtkurve.bewerte(df, K["lichtkurve"])["dips"][0]["urteil"] == "offen"


def test_zweiter_durchgang_am_selben_tag_ist_kein_eigener_beleg():
    df = kurve()
    df.loc[41, "g_obs_time"] = df.loc[40, "g_obs_time"] + 0.074            # Gaia kommt nach 106 Minuten wieder vorbei
    df.loc[[40, 41], "g_flux"] *= 0.9
    e = lichtkurve.bewerte(df, K["lichtkurve"])
    assert len(e["dips"]) == 1 and e["dips"][0]["messungen"] == 2 and e["dips"][0]["urteil"] == "widerlegt"


def test_gestoerte_messungen_zaehlen_nicht():
    df = kurve()
    df.loc[10, "g_flux"] *= 0.5; df.loc[10, "transit_proc_flags"] = -32768       # Bit 15 (int16 mit Vorzeichen)
    df.loc[11, "g_flux"] *= 0.5; df.loc[11, "g_n_obs"] = 2
    e = lichtkurve.bewerte(df, K["lichtkurve"])
    assert e["status"] == "ruhig" and e["verworfen"] == 2


def test_aufhellung_ist_kein_einbruch_und_zaehlt_als_gegenprobe():
    df = kurve()
    df.loc[30, ["g_flux", "bp_flux", "rp_flux"]] *= 1.2
    e = lichtkurve.bewerte(df, K["lichtkurve"])
    assert e["status"] == "ruhig" and e["aufhellungen_bestaetigt"] == 1


def test_zu_wenige_messungen_und_leere_antwort():
    assert lichtkurve.bewerte(kurve(10), K["lichtkurve"])["status"] == "zu_wenig"
    assert lichtkurve.bewerte(lichtkurve.lies_csv(""), K["lichtkurve"])["status"] == "zu_wenig"
    with pytest.raises(RuntimeError, match="Format"):
        lichtkurve.lies_csv("a,b\n1,2\n")


def test_enges_doppelsternpaar_schwankt_dauernd():
    df, phase = kurve(), np.linspace(0, 31, 80)
    for s in ("g_flux", "bp_flux", "rp_flux"):
        df[s] *= 1 - 0.3 * np.sin(phase) ** 8                              # breite, häufige Bedeckungen
    df["g_mag"] = 12 - 2.5 * np.log10(df["g_flux"] / F12)
    e = lichtkurve.bewerte(df, {**K["lichtkurve"], "dip_sigma": 1e9})       # nur das zweite Kriterium prüfen
    assert e["status"] == "schwankt" and e["asymmetrie"] > 0.25
    df["g_flux_error"] = 0.1 * F12                                              # gleiche Streuung, aber nur Messfehler
    assert lichtkurve.bewerte(df, {**K["lichtkurve"], "dip_sigma": 1e9})["status"] == "ruhig"


def test_zusatzfehler_der_esa():
    """Werte aus AdditionalErrorsGfov.csv; dazwischen linear, außerhalb der Randwert; je Farbkanal eine eigene Tabelle."""
    z = lichtkurve.zusatzfehler
    assert z("g", 12.25) == pytest.approx(194.4165612792375) and z("g", 12.0) == pytest.approx((523.8249944506883 + 194.4165612792375) / 2)
    assert z("g", 1.0) == z("g", 3.25) and z("g", 25.0) == z("g", 20.75) == pytest.approx(1.8111288420435656)
    assert z("bp", 22.75) == pytest.approx(35.12173503353885) and z("rp", 21.5) == pytest.approx((40.56513487817125 + 48.21502151749953) / 2)      # Lücke in der Tabelle
    assert np.isnan(z("g", float("nan")))


def test_eichung_waehlt_den_kleinsten_genuegenden_faktor():
    from scanner import lichtkurve_eichung as e
    assert e.waehle_faktor([kurve(seed=s) for s in range(4)], K["lichtkurve"]) == 1.5
    wild, phase = kurve(), np.linspace(0, 31, 80)
    for s in ("g_flux", "bp_flux", "rp_flux"):
        wild[s] *= 1 - 0.3 * np.sin(phase) ** 8
    wild["g_mag"] = 12 - 2.5 * np.log10(wild["g_flux"] / F12)
    assert e.waehle_faktor([wild, wild], K["lichtkurve"]) is None and e.waehle_faktor([wild, kurve()], K["lichtkurve"]) == 1.5
    assert e.bereich(0, 20) == (0.0, pytest.approx(0.1684, abs=1e-4)) and e.bereich(10, 10) == (pytest.approx(0.6915, abs=1e-4), 1.0)
    t = pd.read_csv(e.STERNE)                                              # die Auswahl des Plans, exakt und ohne den Kontrollfall
    assert t.groupby("gruppe").size().to_dict() == {"andere": 15, "bedeckung": 25, "ruhig": 40} and t["source_id"].is_unique
    assert t["source_id"].dtype == "int64" and 2081900940499099136 not in set(t["source_id"])


def test_messfehler_haengt_nicht_an_der_einzelnen_messung():
    df = kurve(20, streuung=0.0)
    df.loc[5, "g_mag"] = 15.0                                              # ein Einbruch
    e = lichtkurve.messfehler(df, "g")
    assert np.unique(e).size == 1 and e[0] == pytest.approx(np.hypot(0.001 * F12, lichtkurve.zusatzfehler("g", 12.0)))
    assert np.unique(lichtkurve.messfehler(df, "g", mit_zusatz=False)).tolist() == [0.001 * F12]
    df["g_mag"] = np.nan
    assert np.isnan(lichtkurve.messfehler(df, "g")).all()


def test_asymmetrie_vorzeichen():
    m = np.r_[np.random.default_rng(0).normal(12, 0.01, 90), np.full(10, 12.3)]       # fällt ab = größere Magnitude
    assert lichtkurve.asymmetrie(m) > 0.25 and lichtkurve.asymmetrie(24 - m) < -0.25


def test_lichtkurve_wird_nur_einmal_geladen(tmp_path, monkeypatch):
    import requests
    aufrufe = []

    class Antwort:
        text = kurve().to_csv(index=False)
        def raise_for_status(self): pass
    monkeypatch.setattr(requests, "get", lambda *a, **k: aufrufe.append(k["params"]) or Antwort())
    a, b = lichtkurve.lade(123, tmp_path), lichtkurve.lade(123, tmp_path)
    assert len(aufrufe) == 1 and aufrufe[0]["ID"] == "Gaia DR4 123" and a.equals(b)


def test_dr4_bedingung_behaelt_sterne_mit_bahnloesung():
    """Anlass: Bei nss_-Sternen ist unreliable_astrometry leer, „= 'False'“ allein verwarf sie alle."""
    import sqlite3
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE g (source_id INT, winning_source_id_astro INT, unreliable_astrometry TEXT, astrometry_origin TEXT)")
    db.executemany("INSERT INTO g VALUES (?,?,?,?)", [
        (1, 1, "False", "all_source_astrometry"), (2, 2, "True", "all_source_astrometry"), (3, 3, None, "nss_two_body_orbit"),
        (4, 9, None, "gaia_source_environment"), (5, 5, "True", "gaia_source_environment")])
    ids = [z[0] for z in db.execute(f"SELECT source_id FROM g WHERE {DR4['abfrage']['zusatz_bedingung']} ORDER BY 1")]
    assert ids == [1, 3]


def test_dr4_nummer_wartet_bei_voller_warteschlange(monkeypatch):
    class Tab:
        def to_pandas(self): return pd.DataFrame({"source_id": [42], "angular_distance": [0.1]})
    antworten = [RuntimeError("Error 503: Server overloaded"), Tab()]

    def versuch(_):
        a = antworten.pop(0)
        if isinstance(a, Exception):
            raise a
        return a
    monkeypatch.setattr(archiv.gaia_laden, "mit_sitzungs_erneuerung", versuch)
    assert archiv.finde_dr4_nummer(7, "t", pause_s=0) == 42
    antworten[:] = [RuntimeError("Syntaxfehler bei dr3_source_id = 2035035202510918")]   # „503“ nur in der Nummer
    with pytest.raises(RuntimeError, match="Syntax"):                       # andere Fehler: nicht wiederholen
        archiv.finde_dr4_nummer(7, "t", pause_s=0)


def test_metallgehalt_aus_farbspektren_darf_die_grenze_nur_senken():
    """Gaias ap_xp-Werte melden metallarme Sterne oft als normal – sie dürfen echte Unterzwerge nicht „verdunkelt“ machen."""
    hr = K["hr_diagramm"]
    df = pd.DataFrame({"mh": [0.0, -1.6, 0.0, 0.0, np.nan], "ap_origin": ["ap_xp", "ap_xp", "ap_rvs", "ap_xp", None],
                       "fe_h_spektro": [np.nan, np.nan, np.nan, -1.0, np.nan]})
    g = detektoren.metall_grenze(df, np.full(5, -1.4), hr)
    assert g == pytest.approx([-1.4, -2.0, -0.5, -1.3, -1.4])
    assert detektoren.metall_grenze(df, np.full(5, -1.4), {**hr, "metall_gemessen": False}) == pytest.approx([-1.4] * 5)
