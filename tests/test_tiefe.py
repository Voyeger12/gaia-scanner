"""Tests: Parallaxen-Nullpunkt je Stern (Lindegren), 3D-Staubkarte, Goldstandard-Auswertung – ohne Internet."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from scanner import archiv, detektoren, extinktion, goldstandard, physik, staubkarte  # noqa: E402
from scanner.konfiguration import lade_konfiguration  # noqa: E402

KONFIG = lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")


# ---------------------------------------------------------------- D6 Nullpunkt je Stern
def test_nullpunkt_je_stern_mit_rueckfall_auf_den_pauschalwert():
    z = physik.nullpunkt_je_stern([12.0, 18.0, 22.0, np.nan, 12.0], [1.5, 1.4, 1.5, 1.5, np.nan], [np.nan] * 5,
                                  [10.0, -40.0, 0.0, 10.0, 30.0], [31, 31, 31, 31, 3], -0.017)
    assert -0.05 < z[0] < 0.0 and -0.05 < z[1] < 0.0 and z[0] != z[1]       # Lindegren: je Stern verschieden
    assert z[2] == z[3] == z[4] == -0.017                                  # außerhalb / unvollständig / 2-Parameter


def test_kachel_nutzt_nullpunkt_je_stern():
    from scanner.katalog import bereite_kachel_auf
    sys.path.insert(0, str(PROJEKT / "tests"))
    from test_galaxis import bj_kachel, schicht
    roh = bj_kachel(20, seed=1).reset_index(drop=True)
    roh["parallax_error"] = 0.05
    roh["nu_eff_used_in_astrometry"], roh["pseudocolour"], roh["ecl_lat"], roh["astrometric_params_solved"] = 1.5, np.nan, 20.0, 31
    pauschal = bereite_kachel_auf(roh, schicht(KONFIG, "nah"), 8178.0, -0.017)
    je = bereite_kachel_auf(roh, schicht(KONFIG, "nah"), 8178.0, -0.017, je_stern=True)
    assert (pauschal["parallaxe_nullpunkt"] == -0.017).all() and je["parallaxe_nullpunkt"].nunique() > 1
    assert np.allclose(je["distanz_pc"], 1000.0 / (roh.set_index("source_id").loc[je["source_id"], "parallax"].to_numpy()
                                                   - je["parallaxe_nullpunkt"].to_numpy()))


# ---------------------------------------------------------------- D9 Staubkarte
def kleine_karte():
    """nside 1 (12 Pixel), Grenzen 50/100/200 pc; Pixel 0 staubig: 0,01 E/pc ab 50 pc, innen 0,1."""
    teile = [{"grenzen": np.array([50.0, 100.0, 200.0]), "innen": np.array([0.1] + [0.0] * 47, np.float32),
              "nside": 2, "radien": np.array([75.0, 150.0]), "anzahl_schichten": 2},
             np.array([0.01] + [0.0] * 47, np.float32), np.array([0.01] + [0.0] * 47, np.float32)]
    return physik.baue_staubkarte(iter(teile), 1)


def test_staubkarte_aufbau_und_abfrage():
    karte = kleine_karte()
    assert karte["kumuliert"].shape == (3, 12)
    # nside 2 -> 1: Mittel über 4 Unterpixel (Pixel 0 hat 1 staubigen von 4)
    assert karte["kumuliert"][:, 0] == pytest.approx([0.025, 0.025 + 0.125, 0.025 + 0.375])
    import astropy.units as u
    from astropy_healpix import HEALPix
    l, b = HEALPix(nside=1, order="nested").healpix_to_lonlat([0, 5])
    l, b = l.to_value(u.deg), b.to_value(u.deg)
    e = physik.staub_entlang(karte, [l[0]] * 4 + [l[1]], [b[0]] * 4 + [b[1]], [25.0, 50.0, 150.0, 500.0, 150.0])
    assert e[0] == pytest.approx(0.0125) and e[1] == pytest.approx(0.025)          # innen gleichmäßig verteilt
    assert e[2] == pytest.approx(0.025 + 0.25) and np.isnan(e[3]) and e[4] == 0.0    # jenseits der Karte: NaN


def test_detektoren_nehmen_die_staubkarte(monkeypatch, tmp_path):
    karte = kleine_karte()
    monkeypatch.setattr(staubkarte, "lade", lambda pfad: karte)
    df = pd.DataFrame({"bp_rp": [1.0], "abs_g": [5.0], "l": [45.0], "b": [40.0], "distanz_pc": [150.0], "a_g": [0.9],
                       "e_bp_rp": [0.5]})
    konfig = {**KONFIG["hr_diagramm"], "staub_quelle": "karte", "staubkarte": str(tmp_path / "x.npz")}
    farbe, hell = detektoren.staub_bereinigt(df, True, konfig)
    e = physik.staub_entlang(karte, [45.0], [40.0], [150.0])[0]
    a_je_e, e_je_e = extinktion.koeffizienten(farbe.to_numpy(), e)          # Koeffizienten bei der STAUBFREIEN Farbe:
    assert farbe[0] + e_je_e[0] * e == pytest.approx(1.0, abs=1e-5)         # wieder verrötet muss die gemessene Farbe herauskommen
    assert hell[0] == pytest.approx(5.0 - a_je_e[0] * e, abs=1e-5)
    farbe, hell = detektoren.staub_bereinigt(df, True, {**konfig, "karte_umrechnung": "fest"})
    assert hell[0] == pytest.approx(5.0 - 2.740 * e) and farbe[0] == pytest.approx(1.0 - 1.339 * e)
    farbe, hell = detektoren.staub_bereinigt(df, True, {**konfig, "staub_quelle": "gspphot"})
    assert hell[0] == pytest.approx(4.1) and farbe[0] == pytest.approx(0.5)              # GSP-Phot wie bisher


def test_extinktion_aus_der_kurve():
    # Tabelle liegt im Repository (python -m scanner.extinktion); rote Sterne verlieren in G weniger Licht, und viel Staub
    # schwächt je Einheit weniger als wenig Staub (übrig bleibt rotes Licht)
    a1, _ = extinktion.koeffizienten([0.5])
    a2, _ = extinktion.koeffizienten([2.5])
    viel, _ = extinktion.koeffizienten([0.5], 1.0)
    assert a2[0] < a1[0] and viel[0] < a1[0]
    # Gemessen an unseren DR4-Sternen (16.12.2026): Rote Zwerge gleicher M_Ks werden je Staubeinheit um 1,24 ± 0,01 (BP−RP = 2,0)
    # bzw. 1,25 ± 0,01 (2,3) röter; die Karte selbst ist auf rund 10 % genau. Ein Wärmestrahler ergäbe 1,03 bzw. 1,01 und fiele durch.
    _, r = extinktion.koeffizienten([2.01, 2.33], 0.15)
    assert r == pytest.approx([1.24, 1.25], rel=0.10)
    # Gegenprobe mit Gaias eigenem Gesetz (Babusiaux et al. 2018, Gl. 1 + Tab. 1, für A0 -> 0) bei BP−RP = 1:
    # k_G = 0,815, k_BP − k_RP = 0,460 je A0; A0 ≈ A_V ≈ 2,8 E (Edenhofer et al. 2024). Andere Kurve
    # (Fitzpatrick 1999) -> Übereinstimmung auf ~10 % erwartet, nicht exakt
    a, e = extinktion.koeffizienten([1.0])
    assert a[0] == pytest.approx(0.815 * 2.8, rel=0.10) and e[0] == pytest.approx(0.460 * 2.8, rel=0.12)
    # Integration selbst: graue Kurve (überall gleich) -> jedes Band hat genau diesen Wert
    lam = np.linspace(300, 1100, 400)
    grau = np.column_stack([lam, np.full_like(lam, 2.0)])
    durchlass = np.exp(-0.5 * ((lam - 650) / 80) ** 2)
    assert extinktion.band_koeffizient(lam, durchlass, grau, extinktion.planck(lam, 5000.0)) == pytest.approx(2.0, rel=1e-6)


def test_entroeten_ist_die_umkehrung_des_verroetens():
    f0 = np.array([-0.1, 0.8, 1.45, 2.4, 3.3, np.nan])
    for e in (0.0, 0.05, 0.4, 1.5):
        _, r = extinktion.koeffizienten(f0, e)
        a_g, roetung = extinktion.entroete(f0 + e * r, np.full(6, e))
        assert roetung[:5] == pytest.approx(e * r[:5], abs=1e-5) and np.isfinite(a_g[:5]).all()
    a_g, roetung = extinktion.entroete([1.0], [np.nan])
    assert np.isnan(a_g[0]) and np.isnan(roetung[0])


def test_koeffizienten_zwischen_den_stuetzstellen():
    tab = {"farbe_bp_rp0": [0.0, 2.0], "staub_e": [0.0, 1.0], "a_g_je_e": [[2.0, 1.0], [4.0, 3.0]], "a_bp_je_e": [[3.0, 3.0], [3.0, 3.0]],
           "a_rp_je_e": [[1.0, 1.0], [2.0, 2.0]]}
    a, r = extinktion.koeffizienten([0.5, 0.0, 9.0], [0.25, 1.0, -1.0], tab)
    assert a == pytest.approx([2.25, 1.0, 4.0]) and r == pytest.approx([1.75, 2.0, 1.0])        # bilinear; außerhalb der Randwert


def test_fits_kopf_lesen():
    zeilen = ["SIMPLE  =                    T", "NAXIS1  =               786432", "NSIDE   =                  256 / Aufloesung",   # FITS-Köpfe sind reines ASCII
              "EXTNAME = 'MEAN    '           / Name", "END"]
    kopf = "".join(z.ljust(80) for z in zeilen).encode().ljust(2880, b" ")
    assert archiv.staubkarte._fits_wert(kopf, "NAXIS1") == "786432" and archiv.staubkarte._fits_wert(kopf, "NSIDE") == "256"
    assert archiv.staubkarte._fits_wert(kopf, "EXTNAME") == "MEAN" and archiv.staubkarte._fits_kopf_ende(kopf, 0) == 2880


# ---------------------------------------------------------------- B3 Goldstandard
def test_goldstandard_bewertung():
    objekte = [{"name": "A", "nummer": 1, "erwartet": ["infrarot_ueberschuss"], "nicht": [], "quelle": ""},
               {"name": "B", "nummer": 2, "erwartet": ["infrarot_ueberschuss"], "nicht": ["schnelllaeufer"], "quelle": ""},
               {"name": "C", "nummer": 99, "erwartet": ["schnelllaeufer"], "nicht": [], "quelle": ""},
               {"name": "D", "nummer": None, "erwartet": ["schnelllaeufer"], "nicht": [], "quelle": ""},
               {"name": "E", "nummer": 3, "erwartet": [], "nicht": ["schnelllaeufer"], "quelle": ""},
               {"name": "F", "nummer": 0, "erwartet": [], "nicht": ["hr_sonderlinge"], "quelle": ""}]      # aufgelöst, Kachel fehlt
    tab = goldstandard.bewerte(objekte, {1, 2, 3}, {"infrarot_ueberschuss": {1}, "schnelllaeufer": {3}})
    status = dict(zip(tab["name"] + "/" + tab["detektor"], tab["status"], strict=True))
    assert status == {"A/infrarot_ueberschuss": "gefunden", "B/infrarot_ueberschuss": "verpasst",
                      "B/schnelllaeufer": "richtig still", "C/schnelllaeufer": "nicht im Katalog",
                      "D/schnelllaeufer": "nicht aufgelöst", "E/schnelllaeufer": "Fehlalarm", "F/hr_sonderlinge": "nicht im Katalog"}
    z = goldstandard.zusammenfassung(tab)
    assert z["infrarot_ueberschuss"] == {"gefunden": 1, "geprueft": 2, "fehlalarme": 0, "gegenproben": 0, "nicht_im_katalog": 0}
    assert z["schnelllaeufer"]["fehlalarme"] == 1 and z["schnelllaeufer"]["gegenproben"] == 2
    assert len(goldstandard.lade_liste(PROJEKT / "konfiguration" / "goldstandard.toml")) >= 15


def test_bahn_gegenprobe():
    b = goldstandard.bahn_gegenprobe([1, 2, 3, 4, 5], {1, 2, 3, 4}, {1, 2}, {1: 0.0, 2: 0.1, 3: -1.0, 4: 0.0}, 0.3)
    assert b == {"im_katalog": 4, "ueber_hauptreihe": 1, "geprueft": 3, "gefunden": 2, "quote": pytest.approx(2 / 3)}


# ---------------------------------------------------------------- E12 Herkunft
def test_herkunft_jedes_ergebnisses():
    from scanner import herkunft
    k2 = {**KONFIG, "infrarot": {**KONFIG["infrarot"], "sigma_schwelle": 4.0}}
    assert herkunft.fingerabdruck(KONFIG) == herkunft.fingerabdruck(dict(reversed(list(KONFIG.items()))))  # Reihenfolge egal
    assert herkunft.fingerabdruck(KONFIG) != herkunft.fingerabdruck(k2)                                     # Schwelle zählt
    assert herkunft.fingerabdruck(KONFIG) == herkunft.fingerabdruck({**KONFIG, "webapp": {"port": 1}})       # Oberfläche nicht
    h = herkunft.herkunft(KONFIG, {"kacheln": {"nah": 3}})
    assert set(h) - {"daten_stand"} == {"pakete", "erstellt_am", "code", "einstellungen", "daten"}        # daten_stand nur, wenn ein Katalog da ist
    assert h["daten"]["kacheln"]["nah"] == 3
    assert h["code"]["commit"] != "" and len(h["einstellungen"]) == 16


def test_infrarot_roetung_nach_wang_und_chen():
    r = detektoren.infrarot_roetung([0.0, 1.0], KONFIG["infrarot"], 2)
    # E = 1 -> A_V = 2,8; E(Ks−W3) = (0,078 − 0,040) · 2,8 = 0,1064 mag; W1−W3 praktisch 0
    assert r["ks_w3"].tolist() == pytest.approx([0.0, 0.1064]) and abs(r["w1_w3"][1]) < 0.01
    # W4 nach Xue et al. (2016): A_W4 = 0,364 · A_Ks, also E(Ks−W4) = 0,636 · 0,078 · 2,8 = 0,139 mag (config.toml auf drei Stellen gerundet)
    assert r["ks_w4"].tolist() == pytest.approx([0.0, 0.636 * 0.078 * 2.8], abs=0.0015)
    assert r["w1_w4"][1] == pytest.approx((0.039 - 0.364 * 0.078) * 2.8, abs=0.0015)
    assert not detektoren.infrarot_roetung([1.0], {**KONFIG["infrarot"], "staub_korrektur": False}, 1)["ks_w3"].any()


def test_hipparcos_gaia_anomalie():
    from scanner import pma
    roh = pd.DataFrame({"GaiaEDR3": ["4472832130942575872", "123", "x", " 42 "], "snrPMaH2EG3a": ["12.5", "1.0", "5", ""],
                        "dVt": ["310", "20", "1", "5"], "e_dVt": ["10", "15", "1", "2"]})
    df = pma.vereinheitliche(roh)
    assert df["source_id"].tolist() == [4472832130942575872, 123]           # exakt, ohne Kommazahl-Rundung
    assert df["pma_snr"].tolist() == [12.5, 1.0]
    g = pma.gegenprobe(pd.DataFrame({"source_id": [1, 2, 3, 4], "pma_snr": [5.0, 8.0, 9.0, 1.0]}),
                       im_katalog={1, 2, 3, 4}, ruwe_treffer={1}, ueber_hauptreihe={3})
    assert g == {"bedeutsam_im_katalog": 3, "ueber_hauptreihe": 1, "geprueft": 2, "auch_ruwe": 1, "quote": 0.5}


def test_anzahl_staubschichten_am_kartenrand():
    radien = np.array([70.0, 100.0, 150.0, 200.0])
    assert archiv.anzahl_staubschichten(radien, 120.0) == 3          # bis 100 pc plus eine darüber
    assert archiv.anzahl_staubschichten(radien, 1250.0) == 4          # ganze Karte: nicht mehr als vorhanden


def test_gaia_auswahlfunktion():
    from scanner import auswahlfunktion as a
    # S-Kurve: hell = vollständig, weit jenseits von M10 = fehlt, dazwischen fallend
    f = a.vollstaendigkeit_aus_m10([21.0, 21.0, 21.0, 19.5], [15.0, 20.8, 23.0, 21.0])
    assert f[0] == pytest.approx(1.0, abs=1e-6) and 0.1 < f[1] < 1.0 and f[2] < 0.01 and f[3] < f[1]
    assert np.isnan(a.vollstaendigkeit_aus_m10([np.nan], [15.0])[0])
    # Mehrstufen-Karte: Stufe 0, Zelle 0 (UNIQ = 4) mit M10 = 20; eine feinere Zelle (Stufe 1, Zelle 0 -> UNIQ 16)
    karte = {"uniq": np.array([4, 16]), "m10": np.array([20.0, 21.0], np.float32)}
    import astropy.units as u
    from astropy_healpix import HEALPix
    lon, lat = HEALPix(nside=2, order="nested").healpix_to_lonlat([0])            # Mitte von Stufe-1-Zelle 0
    m = a.m10_am_ort(karte, [lon.to_value(u.deg)[0]], [lat.to_value(u.deg)[0]])
    assert m[0] == pytest.approx(21.0)                                            # feinste passende Zelle gewinnt
    # Gewichteter Anteil: kaum erfasste Sterne zählen stärker (stellvertretend für übersehene)
    assert a.gewichteter_anteil([True, False], [0.5, 1.0]) == pytest.approx(2 / 3)
    assert a.vollstaendigkeit(None, [0.0], [0.0], [15.0]).tolist() == [1.0]          # ohne Karte: keine Korrektur
