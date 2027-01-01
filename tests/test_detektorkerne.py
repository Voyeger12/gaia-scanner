"""Detektoren an künstlichen Sternfeldern, deren Wahrheit bekannt ist: Was wird gemeldet, mit welchen Zahlen, und was nicht?

Die erwarteten Werte stehen hier ausgerechnet oder kommen aus scipy/astropy – nicht aus den Funktionen, die geprüft werden."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from scanner import detektoren, hintergrund
from scanner.detektoren import infrarot_hintergrund
from scanner.konfiguration import lade_konfiguration

K = lade_konfiguration(Path(__file__).resolve().parent.parent / "konfiguration" / "config.toml")
IR, RUWE, TEMPO, HR = K["infrarot"], K["ruwe"], K["geschwindigkeit"], K["hr_diagramm"]


# ---------------------------------------------------------------- Infrarot: Güte der Messwerte
def test_wise_guete_prueft_das_richtige_zeichen():
    """Je Band zählt genau ein Zeichen der Codes; alle anderen dürfen beliebig sein."""
    for i, band in enumerate(("w1", "w2", "w3", "w4")):
        gut, schlecht, artefakt = (["U"] * 4 for _ in range(3))
        gut[i], artefakt[i] = "B", "A"
        schlecht = ["A"] * 4; schlecht[i] = "C"
        flags_gut, flags_schlecht = ["D"] * 4, ["0"] * 4
        flags_gut[i], flags_schlecht[i] = "0", "H"
        df = pd.DataFrame({"ph_qual": ["".join(gut), "".join(schlecht), "".join(artefakt), "".join(gut), "AAA", None],
                           "cc_flags": ["".join(flags_gut), "0000", "".join(flags_schlecht), "0000", "0000", "0000"],
                           f"{band}mpro": [5.0, 5.0, 5.0, np.nan, 5.0, 5.0]})
        assert detektoren.wise_band_sauber(df, band, ["A", "B"]).tolist() == [True, False, False, False, False, False], band
    unvollstaendig = df.assign(ph_qual="AAAA", w4mpro=5.0, cc_flags=["000", None, "0000", "00000", "", "0000"])
    assert detektoren.wise_band_sauber(unvollstaendig, "w4", ["A", "B"]).tolist() == [False, False, True, False, False, True]


def test_2mass_guete_und_saettigung():
    df = pd.DataFrame({"ks_m": [8.0, 4.5, 4.51, 8.0, 8.0, np.nan, 8.0], "tmass_ph_qual": ["UUA", "AAA", "AAB", "AAC", "AA", "AAA", None]})
    assert detektoren.tmass_ks_sauber(df, ["A", "B"], 4.5).tolist() == [True, False, True, False, False, False, False]
    assert not detektoren.tmass_ks_sauber(df.drop(columns="tmass_ph_qual"), ["A"], 4.5).any()
    assert not detektoren.tmass_ks_sauber(df.drop(columns="ks_m"), ["A"], 4.5).any()


def test_verschmelzung_jeder_grund_einzeln():
    sauber = {"ir_nachbar_abstand": 6.0, "wise_mates": 0, "wise_abstand": 1.5, "ext_flag": 0}             # genau an allen Grenzen: noch sauber
    df = pd.DataFrame([sauber, {**sauber, "ir_nachbar_abstand": 5.99}, {**sauber, "wise_mates": 1}, {**sauber, "wise_abstand": 1.51},
                       {**sauber, "ext_flag": 1}, dict.fromkeys(sauber, np.nan)])
    assert detektoren.wise_verschmolzen(df, IR).tolist() == [False, True, True, True, True, False]
    assert not detektoren.wise_verschmolzen(pd.DataFrame({"a": [1]}), IR).any()
    schwach = pd.DataFrame({"ks_m": [9.99, 10.0, 10.0, np.nan], "ir_nachbar_abstand": [6.0, 7.99, 8.0, 6.0]})      # schwache Sterne stört ein Nachbar weiter außen
    assert detektoren.wise_verschmolzen(schwach, IR).tolist() == [False, True, False, False]


# ---------------------------------------------------------------- Infrarot: der Detektor
N_IR = 6000


def infrarotfeld(seed=2):
    """Sterne mit bekannter Infrarotfarbe (0,10 mag), Streuung 0,04 mag und Messfehler 0,03 mag je Band."""
    rng = np.random.default_rng(seed)
    n = N_IR
    ks = rng.uniform(5.0, 7.5, n)
    w1 = np.maximum(ks - 0.05, 8.1) + 0 * ks
    streu = rng.normal(0, np.hypot(0.04, 0.03 * np.sqrt(2)), (2, n))
    return pd.DataFrame({"source_id": np.arange(n) + 10, "distanz_pc": 100.0, "bp_rp": rng.uniform(0.6, 1.4, n), "abs_g": 5.0, "hr_z": 0.0, "ruwe": 1.0,
                         "l": rng.uniform(0, 360, n), "b": rng.uniform(20, 80, n), "ist_weisser_zwerg": False,
                         "ks_m": ks, "w1mpro": w1, "w2mpro": ks, "w3mpro": ks - 0.10 + streu[0], "w4mpro": ks - 0.10 + streu[1],
                         "ks_msigcom": 0.03, "w1mpro_error": 0.03, "w3mpro_error": 0.03, "w4mpro_error": 0.03, "ph_qual": "AAAA", "cc_flags": "0000",
                         "tmass_ph_qual": "AAA", "ir_nachbar_abstand": 30.0, "wise_mates": 0, "wise_abstand": rng.uniform(0, 0.5, n), "ext_flag": 0})


def test_infrarot_findet_genau_die_eingebauten_ueberschuesse():
    df = infrarotfeld()
    df.loc[0, "w3mpro"] -= 1.0                                                  # Staubscheibe, nur bei 12 µm
    df.loc[1, "w4mpro"] -= 1.5                                                  # kalter Staub, nur bei 22 µm
    df.loc[2, "w3mpro"] += 1.0                                                  # Defizit: kein Treffer, zählt als gespiegelter Fehlalarm
    df.loc[3, ["w3mpro", "ph_qual"]] = [df.loc[3, "w3mpro"] - 2.0, "AACA"]      # W3 schlecht gemessen
    df.loc[4, "w3mpro"] -= 2.0; df.loc[4, "wise_mates"] = 1                      # Licht eines Nachbarn
    df.loc[5, "w3mpro"] -= 1.0; df.loc[5, "hr_z"] = -4.0                        # Riese: Treffer, aber nicht auf der Hauptreihe
    df.loc[6, "w3mpro"] -= 1.0; df.loc[6, "ist_weisser_zwerg"] = True
    t = detektoren.finde_infrarot_ueberschuss(df, IR)
    attrs = t.attrs["fehlalarme"]
    t = t.set_index(t["source_id"] - 10)
    assert set(t.index) == {0, 1, 5, 6} and (t["staerke_sigma"].diff().dropna() <= 0).all()
    sigma = np.hypot(0.04, 0.03 * np.sqrt(2))
    assert t.loc[0, "z_ks_w3"] == pytest.approx(((df.loc[0, "ks_m"] - df.loc[0, "w3mpro"]) - 0.10) / sigma, rel=0.06)
    assert t.loc[0, "ueberschuss_mag"] == pytest.approx(df.loc[0, "ks_m"] - df.loc[0, "w3mpro"] - 0.10, abs=0.015)
    assert t.loc[1, "staerke_sigma"] == t.loc[1, "z_ks_w4"] > 15 and abs(t.loc[1, "z_ks_w3"]) < 5
    assert (t["ir_basis"] == "Ks").all() and t["auf_hauptreihe"].to_dict() == {0: True, 1: True, 5: False, 6: False}
    assert t["p_infrarot"].to_numpy() == pytest.approx(stats.norm.cdf(t["staerke_sigma"] - 5.0))
    assert attrs["gespiegelt"] == 1 and attrs["bewertet"] == N_IR - 1            # ohne den Stern mit Nachbarlicht
    alle = detektoren.finde_infrarot_ueberschuss(df, {**IR, "verschmolzene_ausschliessen": False})
    assert 14 in set(alle["source_id"]) and alle.set_index("source_id").loc[14, "wise_verschmolzen"] and alle.attrs["fehlalarme"]["bewertet"] == N_IR


def test_stern_unter_der_nachweisgrenze_wird_nicht_bewertet():
    """Anlass (16.12.2026): Die Hälfte aller Infrarot-Treffer waren Sterne, die WISE bei 12 µm gar nicht sehen kann. Nachgestellt: 40 000
    schwache Sterne ohne jeden Überschuss, 1 % mit einer fremden Quelle (W3 = 12) dahinter; WISE meldet nur, was heller als 12,2 ist."""
    rng = np.random.default_rng(6)
    n = 46_000
    df = pd.concat([infrarotfeld()] * 8, ignore_index=True).head(n)
    df["source_id"] = np.arange(n)
    schwach = df.index >= 6000
    ks = np.where(schwach, rng.uniform(11.0, 15.0, n), df["ks_m"])
    fluss = 10 ** (-0.4 * (ks - 0.10)) + np.where(schwach & (rng.random(n) < 0.01), 10 ** (-0.4 * 12.0), 0.0)
    df["ks_m"], df["w1mpro"], df["w3mpro"] = ks, np.maximum(ks - 0.05, 8.1), -2.5 * np.log10(fluss) + rng.normal(0, 0.06, n)
    df["ph_qual"] = np.where(df["w3mpro"] < 12.2, "AABU", "AAUU")
    df["ecl_lat"] = 10.0
    ungefiltert = {**IR, "fremd_max": 1.0}                                     # hier zählt nur die Auswahl, nicht die örtliche Prüfung
    t = detektoren.finde_infrarot_ueberschuss(df, ungefiltert)
    sichtbar = ks - 0.02 < 11.25 + 0.03                                          # Grenze nahe der Ekliptik, ± Farbe der Sterne
    assert sichtbar[t["source_id"]].all() and 6000 < t.attrs["fehlalarme"]["bewertet"] <= sichtbar.sum()
    assert len(t) == pytest.approx(0.01 * (sichtbar & schwach).sum(), abs=15)     # übrig: sichtbare Sterne mit fremder Quelle, die zählt die Zufallsrechnung
    blind = detektoren.finde_infrarot_ueberschuss(df, {**ungefiltert, "w3_sichtbar_mag": [99.0] * 4})           # so war es vorher
    gefiltert = detektoren.finde_infrarot_ueberschuss(df, IR)                    # dieselben Messfühler verraten auch die restlichen fremden Quellen
    assert len(gefiltert) < 0.2 * len(t)
    assert (~sichtbar[blind["source_id"]]).sum() > 150


def test_sehr_heller_ueberschuss_eines_schwachen_sterns_bleibt():
    """Stark verdunkelter Stern mit viel Abwärme: Ks = 13, aber W3 = 8,5. So helle fremde Quellen sind zu selten, um Zufall zu sein. Ein
    knapper Überschuss (W3 = 12) desselben Sterns sagt dagegen nichts, weil hinter 4 000 schwachen Sternen mehrere solche Galaxien liegen."""
    df = infrarotfeld()
    df["ecl_lat"] = 10.0
    schwach = df.index >= 2000
    df.loc[schwach, "ks_m"] = 13.0; df.loc[schwach, ["w3mpro", "w4mpro"]] = np.nan; df.loc[schwach, "ph_qual"] = "AAUU"
    df.loc[2000, ["w3mpro", "ph_qual"]] = [8.5, "AAAU"]
    df.loc[2001, ["w3mpro", "ph_qual"]] = [12.0, "AAAU"]
    df.loc[2002, ["w3mpro", "ph_qual", "wise_mates"]] = [8.5, "AAAU", 1]
    t = detektoren.finde_infrarot_ueberschuss(df, IR).set_index("source_id")
    assert list(t.index) == [2010]
    assert t.loc[2010, "ueberschuss_mag"] == pytest.approx(13.0 - 8.5 - 0.10, abs=0.02)
    # erwartete Zahl: Galaxien heller als das überschüssige Licht hinter allen schwachen Sternen
    fremd = -2.5 * np.log10(10 ** (-0.4 * 8.5) - 10 ** (-0.4 * 12.9))
    n = hintergrund.zahl_je_stern("w3", np.full(3999, fremd), df["l"][schwach][:3999], df["b"][schwach][:3999]).sum()
    assert t.loc[2010, "hintergrund_faelle"] == pytest.approx(n, rel=0.02) and n < 0.02 and t.loc[2010, "hintergrund_treffer"] == 1
    assert 2011 in set(detektoren.finde_infrarot_ueberschuss(df, {**IR, "schwach_max_zufall": 1.0, "fremd_max": 1.0})["source_id"])


def _fuehlerfeld(leuchtend_l: float, n=6000):
    """Schwache Sterne über den ganzen Himmel; rund um die Länge leuchtend_l (|b| < 10°) leuchtet jeder zehnte mit W3 = 10,5 (Nebel)."""
    rng = np.random.default_rng(12)
    lo, b = rng.uniform(0, 360, n), np.degrees(np.arcsin(rng.uniform(-1, 1, n)))
    neben = (np.abs(lo - leuchtend_l) < 25) & (np.abs(b) < 10) & (np.arange(n) % 10 == 0)
    return lo, b, neben


def test_oertlich_leuchtender_himmel():
    """λ von Hand: 300 nächste Messfühler, davon n leuchtend, die Himmelszählung λ₀ zählt wie 1/λ₀, höchstens 3 000 Messfühler. Ein gleich starker Treffer ist im Nebel wahrscheinlich
    fremd, am ruhigen Himmel nicht."""
    from scanner.detektoren import infrarot_umgebung as iu
    lo, b, neben = _fuehlerfeld(80.0, 60_000)
    f = pd.DataFrame({"l": lo, "b": b, "fremd": np.where(neben, 10.5, np.inf)})
    ort_l, ort_b = np.array([80.0, 250.0]), np.array([0.0, 60.0])
    lam = iu.oertliche_rate("w3", np.array([11.0, 11.0]), ort_l, ort_b, f)
    null = hintergrund.zahl_je_stern("w3", np.array([11.0, 11.0]), ort_l, ort_b)
    from astropy.coordinates import SkyCoord
    for i in range(2):
        abstand = SkyCoord(ort_l[i], ort_b[i], unit="deg").separation(SkyCoord(lo, b, unit="deg")).deg
        naechste = np.argsort(abstand)[:300]
        w = min(1 / null[i], 3000)
        assert lam[i] == pytest.approx((neben[naechste].sum() + null[i] * w) / (300 + w))
    assert iu.oertliche_rate("w3", np.array([10.4]), ort_l[:1], ort_b[:1], f)[0] < lam[0] / 5          # so hell leuchtet dort keiner
    assert iu.oertliche_rate("w3", np.array([11.0]), ort_l[:1], ort_b[:1], f.head(299))[0] == pytest.approx(null[0])
    ruhig = pd.DataFrame({"l": np.linspace(0, 359, 50), "b": 60.0, "ueberschuss": 0.5, "fremd": 11.0})
    t = pd.concat([pd.DataFrame({"l": ort_l, "b": ort_b, "ueberschuss": 0.5, "fremd": 11.0}), ruhig], ignore_index=True)
    p = iu.fremd_wahrscheinlichkeit("w3", t, f, np.full(50_000, 60.0))                                  # 51 Treffer auf 50 000 Sterne: π rund 0,001
    assert p[0] == pytest.approx(lam[0] / (lam[0] + 51 / 50_000), rel=1e-6) and p[0] > 0.9
    assert p[1] == pytest.approx(lam[1] / (51 / 50_000), rel=1e-6) and p[1] < 0.5
    assert np.isnan(iu.fremd_wahrscheinlichkeit("w3", t.head(1), f, np.zeros(10))).all()               # ohne ruhigen Himmel kein Maßstab


def test_fremdes_licht_addiert_sich_zum_stern():
    from scanner.detektoren.infrarot_umgebung import fremdes_licht
    stern, galaxie = np.array([10.0, 12.0]), np.array([11.0, 9.0])
    zusammen = -2.5 * np.log10(10 ** (-0.4 * stern) + 10 ** (-0.4 * galaxie))
    assert fremdes_licht(zusammen, stern) == pytest.approx(galaxie) and np.isinf(fremdes_licht([10.0, 10.1], [10.0, 10.0])).all()


def test_treffer_im_nebel_fallen_weg():
    """Ganzer Detektor: gleiche Überschüsse im Nebel und am ruhigen Himmel, dazu schwache Sterne als Messfühler."""
    df = infrarotfeld()
    lo, b, neben = _fuehlerfeld(80.0, 30_000)
    df.loc[:9, ["l", "b"]] = [80.0, 3.0]; df.loc[10:19, "b"] = 60.0
    df.loc[:19, "w3mpro"] -= 0.6
    f = pd.concat([infrarotfeld(9)] * 5, ignore_index=True).assign(source_id=lambda d: d.index + 100_000, l=lo, b=b, ks_m=14.5, w1mpro=14.4, w4mpro=np.nan,
                                                                     w3mpro=np.where(neben, 5.0, np.nan), ph_qual=np.where(neben, "AAAU", "AAUU"))
    offen: list = []
    t = detektoren.finde_infrarot_ueberschuss(pd.concat([df, f], ignore_index=True), IR, offen_aus=offen)
    assert set(t["source_id"]) == set(range(20, 30)) and (t["p_fremd"] < 0.5).all()
    o = offen[0].set_index("source_id")                                          # nicht verworfen: gemessen, aber Herkunft offen
    assert (o.loc[range(10, 20), "ir_vorbehalt"] == "fremdes_licht").all() and (o.loc[range(10, 20), "staerke_sigma"] > 5).all()
    assert t.attrs["fehlalarme"]["offen"]["fremdes_licht"] == (o["ir_vorbehalt"] == "fremdes_licht").sum()
    assert t.attrs["fehlalarme"]["fremd_erwartet"] == pytest.approx(t["p_fremd"].sum(), abs=0.06)


def test_kein_klarer_ueberschuss_geht_verloren():
    """Jeder Grund einzeln: Der Überschuss ist gleich stark, nur die Herkunft ist unterschiedlich sicher. Nichts fällt unter den Tisch, nichts
    steht in beiden Listen, und der Stern ohne Überschuss in keiner."""
    df = infrarotfeld()
    df["ecl_lat"] = 10.0
    df.loc[[0, 1, 2, 3, 4], "w3mpro"] -= 1.0
    df.loc[1, "wise_mates"], df.loc[2, "ir_nachbar_abstand"], df.loc[3, "ext_flag"], df.loc[4, "wise_abstand"] = 1, 4.0, 1, 2.0
    df.loc[5, "ext_flag"] = 1                                                   # Vorbehalt, aber kein Überschuss
    df.loc[3000:, "ks_m"] = 13.0; df.loc[3000:, ["w3mpro", "w4mpro"]] = np.nan; df.loc[3000:, "ph_qual"] = "AAUU"
    df.loc[3000, ["w3mpro", "ph_qual"]] = [12.0, "AAAU"]
    offen: list = []
    t = detektoren.finde_infrarot_ueberschuss(df, IR, offen_aus=offen)
    o = offen[0].set_index("source_id")
    assert t["source_id"].tolist() == [10] and t["ir_vorbehalt"].isna().all()
    assert o["ir_vorbehalt"].to_dict() == {11: "nachbar", 12: "nachbar", 13: "bild", 14: "nachbar", 3010: "unter_nachweisgrenze"}
    assert (o["staerke_sigma"] > 5).all() and o.loc[11, "ueberschuss_mag"] == pytest.approx(1.0, abs=0.25)
    assert t.attrs["fehlalarme"]["offen"] == {"nachbar": 3, "bild": 1, "unter_nachweisgrenze": 1}
    ohne_liste = detektoren.finde_infrarot_ueberschuss(df, IR)
    assert ohne_liste["source_id"].tolist() == [10]


def test_ein_belegtes_band_genuegt():
    """Bei 12 µm klar sichtbar und viel zu hell, bei 22 µm nur durch den Überschuss sichtbar: belegt über W3. Anlass: Die nicht beweiskräftige
    W4-Messung hatte solche Sterne auf „offen“ gesetzt. Umgekehrt beweist W4 allein nichts."""
    df = infrarotfeld()
    df["ecl_lat"] = 10.0
    schwach = df.index >= 2000
    df.loc[schwach, "ks_m"] += 3.5; df.loc[schwach, "w1mpro"] += 3.5; df.loc[schwach, "w3mpro"] += 3.5      # Ks 8,5 bis 11: W3 sichtbar, W4 nicht
    df.loc[schwach, "w4mpro"] = np.nan; df.loc[schwach, "ph_qual"] = "AAAU"
    df.loc[[2000, 2001], "ks_m"], df.loc[[2000, 2001], "w3mpro"] = 10.0, 9.9
    df.loc[[2000, 2001], ["w4mpro", "ph_qual"]] = [8.4, "AAAA"]
    df.loc[2000, "w3mpro"] -= 1.0
    offen: list = []
    t = detektoren.finde_infrarot_ueberschuss(df, IR, offen_aus=offen).set_index("source_id")
    assert list(t.index) == [2010] and t.loc[2010, "staerke_sigma"] == t.loc[2010, "z_ks_w3"] > 10 and np.isnan(t.loc[2010, "z_ks_w4"])
    assert offen[0]["source_id"].tolist() == [2011] and offen[0]["ir_vorbehalt"].tolist() == ["unter_nachweisgrenze"]


def test_sichtbarkeitsgrenze_von_hand():
    """Sonnenähnlicher Stern (BP−RP 0,823): Ks − W3 = 0,021 und Ks − W4 = 0,045 (Pecaut & Mamajek), dazu 0,1 mag Staubrötung."""
    from scanner.detektoren.infrarot import sicher_sichtbar
    df = pd.DataFrame({"bp_rp": 0.823, "ecl_lat": [0.0, 29.9, -30.0, 60.0, -75.0, np.nan]})
    for band, farbe in (("w3", 0.021), ("w4", 0.045)):
        for i, grenze in enumerate([IR[f"{band}_sichtbar_mag"][j] for j in (0, 0, 1, 2, 3, 0)]):
            for rand, soll in ((-0.01, True), (0.01, False)):
                ks = pd.Series(np.full(6, grenze + farbe + 0.1 + rand))
                assert bool(sicher_sichtbar(df, ks, "ks", band, np.full(6, 0.1), IR)[i]) is soll, (band, i)
    w1 = pd.Series([11.25 - 0.040 - 0.01, 11.25 - 0.040 + 0.01])
    assert sicher_sichtbar(df.head(2), w1, "w1", "w3", np.zeros(2), IR).tolist() == [True, False]
    assert not sicher_sichtbar(df.assign(bp_rp=np.nan), pd.Series(np.full(6, 5.0)), "ks", "w3", np.zeros(6), IR).any()


def test_infrarot_ohne_gutes_ks_ueber_w1_und_getrennt_bewertet():
    """Sterne ohne brauchbares Ks werden über W1 verglichen, in einer eigenen Gruppe: Deren andere Normalfarbe darf niemanden auffällig machen."""
    df = infrarotfeld()
    ohne = df.index % 3 == 0
    df.loc[ohne, "tmass_ph_qual"] = "AAU"
    df.loc[ohne, ["w3mpro", "w4mpro"]] = df.loc[ohne, ["w3mpro", "w4mpro"]].to_numpy() + (df.loc[ohne, "w1mpro"] - df.loc[ohne, "ks_m"]).to_numpy()[:, None] - 0.4
    df.loc[[0, 3], "w3mpro"] -= 1.0
    df.loc[3, "w1mpro"] = 7.99                                                  # W1 überbelichtet: gar nicht bewertet
    t = detektoren.finde_infrarot_ueberschuss(df, IR)
    assert t["source_id"].tolist() == [10] and t["ir_basis"].tolist() == ["W1"] and t["z_ks_w3"].isna().all()
    assert t["w1_w3"].iloc[0] == pytest.approx(df.loc[0, "w1mpro"] - df.loc[0, "w3mpro"])
    assert t["ueberschuss_mag"].iloc[0] == pytest.approx(t["w1_w3"].iloc[0] - 0.5, abs=0.03)
    nur_w1 = detektoren.finde_infrarot_ueberschuss(infrarotfeld().assign(w3mpro=lambda d: d["w1mpro"] - np.where(d.index == 7, 1.5, 0.1)), {**IR, "basis": "w1"})
    assert 17 in set(nur_w1["source_id"]) and (nur_w1["ir_basis"] == "W1").all()


def test_infrarot_zieht_staub_ab_und_rechnet_seine_unsicherheit_ein():
    df = infrarotfeld()
    e = np.where(df.index < 40, 3.0, 0.0)                                       # 40 Sterne hinter dichtem Staub: Ks − W3 um 0,32 mag röter
    df["staub_e"], df["staub_e_sigma"] = e, 0.0
    for band, a in (("w3", 0.040), ("w4", 0.028)):
        df[f"{band}mpro"] -= e * 2.8 * (0.078 - a) * np.where(df.index < 20, 1.0, 0.0)
    df.loc[0, "w3mpro"] -= 0.6; df.loc[1, "w3mpro"] -= 0.6
    df.loc[1, "staub_e_sigma"] = 3.0                                            # Staub unbekannt: 0,32 mag Spielraum
    t = detektoren.finde_infrarot_ueberschuss(df, IR).set_index("source_id")
    assert list(t.index) == [10]                                                # nur der echte Überschuss mit bekanntem Staub
    assert t.loc[10, "ks_w3"] == pytest.approx(df.loc[0, "ks_m"] - df.loc[0, "w3mpro"] - 3.0 * 2.8 * 0.038)


def test_erwartete_galaxien_sind_auch_bei_starken_treffern_genau():
    rng = np.random.default_rng(1)
    x = np.sort(np.r_[rng.exponential(0.5, 2000) + 0.4, rng.uniform(2, 6, 20)])
    n = 4000
    m, s, lo, b = rng.uniform(6, 12, n), rng.lognormal(np.log(0.12), 0.4, n), rng.uniform(0, 360, n), rng.uniform(-80, 80, n)
    stufen = infrarot_hintergrund.stuetzstellen(x)
    assert stufen[0] == x[0] and stufen[-1] == x[-1] and (np.diff(stufen) > 0).all()
    probe = x[::25].tolist() + x[-15:].tolist()
    for band in ("w3", "w4"):
        exakt = hintergrund.erwartete_faelle(band, m, s, lo, b, 5.0, probe)
        genaehert = 10 ** np.interp(probe, stufen, np.log10(hintergrund.erwartete_faelle(band, m, s, lo, b, 5.0, stufen)))
        assert genaehert == pytest.approx(exakt, rel=0.003)


# ---------------------------------------------------------------- Unsichtbare Begleiter
def begleiterfeld(n=8000, seed=5):
    rng = np.random.default_rng(seed)
    farbe = rng.uniform(0.6, 2.5, n)
    return pd.DataFrame({"source_id": np.arange(n), "bp_rp": farbe, "abs_g": 3 + 3 * farbe, "phot_g_mean_mag": np.where(np.arange(n) % 2, 10.2, 14.2),
                         "ruwe": rng.normal(1.0, 0.02, n), "distanz_pc": 100.0, "parallax": 10.0, "parallax_error": 0.02, "l": 10.0, "b": 20.0,
                         "ipd_frac_multi_peak": 0.0, "astrometric_excess_noise": 0.1})


def test_begleiter_schwelle_je_helligkeit_und_werte():
    df = begleiterfeld()
    hell = df.index % 2 == 1
    df.loc[hell, "ruwe"] = 1.3 + (df.loc[hell, "ruwe"] - 1.0) * 5                # helle Sterne: Median 1,3 und Streuung 0,1 -> Schwelle 1,8
    df.loc[[0, 2, 1, 3], "ruwe"] = [1.45, 1.38, 1.7, 2.3]
    df.loc[0, "astrometric_excess_noise"] = 0.4
    t = detektoren.finde_unsichtbare_begleiter(df, RUWE).set_index("source_id")
    assert list(t.index) == [3, 0]                                              # 2 und 1 bleiben unter ihrer Schwelle; stärkster zuerst
    assert t.loc[0, "ruwe_schwelle"] == 1.4 and t.loc[3, "ruwe_schwelle"] == pytest.approx(1.8, abs=0.03)
    assert t.loc[0, "wackel_mas"] == 0.4 and t.loc[0, "wackel_ae"] == pytest.approx(0.04)      # 0,4 mas in 100 pc = 0,04 AE
    assert not t["gaia_bahn"].any() and abs(t.loc[0, "hoehe_ueber_hauptreihe"]) < 0.01
    attrs = detektoren.finde_unsichtbare_begleiter(df, RUWE).attrs["fehlalarme"]
    assert attrs["bewertet"] == len(df) and attrs["gaia_bahnen"] == 0 and attrs["doppelbild_ausgeschlossen"] == 0
    fest = detektoren.finde_unsichtbare_begleiter(df, {**RUWE, "je_helligkeit": False})
    assert {0, 1, 3} <= set(fest["source_id"]) and len(fest) > 500 and (fest["ruwe_schwelle"] == 1.4).all()


def test_begleiter_leuchtet_mit_oder_bild_ist_doppelt():
    df = begleiterfeld()
    df.loc[[0, 2, 4, 6, 8], "ruwe"] = 3.0
    df.loc[0, "abs_g"] -= 0.35                                                  # über der Hauptreihe: gewöhnlicher Doppelstern
    df.loc[2, "abs_g"] -= 0.25                                                  # noch im erlaubten Bereich
    df.loc[4, "ipd_frac_multi_peak"] = 10.1                                     # zwei Lichtflecken im Bild
    df.loc[6, "ipd_frac_multi_peak"] = 10.0
    df.loc[8, "bp_rp"] = np.nan                                                 # Lage unbekannt -> „unsichtbar“ nicht belegbar
    t = detektoren.finde_unsichtbare_begleiter(df, RUWE)
    assert set(t["source_id"]) == {2, 6} and t.attrs["fehlalarme"]["doppelbild_ausgeschlossen"] == 1
    alle = detektoren.finde_unsichtbare_begleiter(df, {**RUWE, "heller_begleiter_mag": 0})
    assert set(alle["source_id"]) == {0, 2, 6, 8}


def test_begleiter_fehlalarme_aus_der_gespiegelten_seite():
    """Verteilung mit breiten Rändern, symmetrisch um den Median: So viele Treffer durch Zufall, wie auf der anderen Seite liegen."""
    df = begleiterfeld(20000)
    rng = np.random.default_rng(7)
    df["ruwe"] = 2.0 + rng.standard_t(3, len(df)) * 0.02
    df["phot_g_mean_mag"] = 14.2
    t = detektoren.finde_unsichtbare_begleiter(df, RUWE)
    e = t.attrs["fehlalarme"]
    schwelle = t["ruwe_schwelle"].iloc[0]
    unten = (df["ruwe"] < 2 * df["ruwe"].median() - schwelle).sum()
    assert len(t) > 100 and e["gespiegelt"] == unten and e["erwartet"] == pytest.approx(unten, rel=0.2)
    df.loc[:299, "ruwe"] = 4.0                                                  # 300 echte Wackler, weit außerhalb
    t2 = detektoren.finde_unsichtbare_begleiter(df, RUWE).set_index("source_id")
    assert t2.loc[:299, "fdr_ruwe"].max() < 0.02 < t2["fdr_ruwe"].max()


# ---------------------------------------------------------------- Schnellläufer
def test_schnelllaeufer_grenzen_und_untergrenze():
    """Blick zum galaktischen Zentrum (x-Achse), Sonne ohne Eigenbewegung: Tempo mit und ohne Radialgeschwindigkeit von Hand."""
    k = {**TEMPO, "sonne_pekuliar_kms": [0.0, 0.0, 0.0]}
    df = pd.DataFrame({"source_id": range(6), "l": 0.0, "b": 0.0, "distanz_pc": 100.0, "v_tan_kms": 0.0, "phot_g_mean_mag": 10.0, "bp_rp": 1.0,
                       "vx": [0.0, 0.0, 190.0, 190.0, 0.0, 0.0], "vy": [199.0, 201.0, 100.0, 100.0, 501.0, 499.0], "vz": 0.0,
                       "radial_velocity": [np.nan, np.nan, 190.0, np.nan, 0.0, 0.0]})
    t = detektoren.finde_schnelllaeufer(df, k).set_index("source_id")
    assert list(t.index) == [4, 5, 2, 1]                                        # 3: ohne Radialgeschwindigkeit zählen nur 100 km/s quer
    assert t.loc[2, "v_lsr_kms"] == pytest.approx(np.hypot(190, 100)) and bool(t.loc[2, "v_lsr_3d"]) and not t.loc[1, "v_lsr_3d"]
    assert t["kategorie"].to_dict() == {4: "extrem schnell", 5: "Halo-Stern", 2: "Halo-Stern", 1: "Halo-Stern"}
    assert t["p_schnell"].isna().all() and detektoren.finde_schnelllaeufer(df, k).attrs["fehlalarme"]["erwartet"] is None


# ---------------------------------------------------------------- HR-Sonderlinge
def hr_feld(n=3000, seed=4):
    """Dichte Hauptreihe, überall heller als die tiefste Hauptreihe der Modelle; alle Sterne sauber gemessen."""
    rng = np.random.default_rng(seed)
    farbe = rng.uniform(0.9, 1.3, n)
    hell = 1.2 + 4.5 * farbe + rng.normal(0, 0.05, n)
    return pd.DataFrame({"source_id": np.arange(n), "bp_rp": farbe, "abs_g": hell, "hr_z": 0.0, "ist_weisser_zwerg": False, "distanz_pc": 100.0, "ruwe": 1.0,
                         "parallax": 10.0, "parallax_error": 0.02, "l": 0.0, "b": 0.0, "x": 100.0, "y": 0.0, "z": 0.0, "vx": -11.1, "vy": -12.24, "vz": -7.25,
                         "phot_g_mean_mag": 12.0, "phot_g_mean_flux_over_error": 1000.0, "phot_bp_mean_flux_over_error": 500.0,
                         "phot_rp_mean_flux_over_error": 500.0, "visibility_periods_used": 20, "radial_velocity": 0.0})


HR_KLEIN = {**HR, "min_sterne_dichte": 1000, "sonne_pekuliar_kms": [11.1, 12.24, 7.25]}


def test_hr_findet_einsame_und_verdunkelte_sterne():
    df = hr_feld()
    df.loc[0, ["abs_g", "hr_z"]] = [1.0, -9.0]                                   # allein, weit über der Hauptreihe
    df.loc[1, ["abs_g", "hr_z"]] = [11.0, 9.0]                                   # allein und tiefer als jede Hauptreihe
    df.loc[2, ["abs_g", "hr_z"]] = [1.5, -9.0]; df.loc[3, ["abs_g", "hr_z"]] = [1.5, -9.0]
    df.loc[[2, 3], "bp_rp"] = 1.2                                               # ein Paar ähnlicher Sterne: höchstens EIN Nachbar ist selten
    df.loc[4:6, ["bp_rp", "abs_g"]] = [0.95, 0.5]                               # drei ähnliche: nicht mehr selten
    df.loc[7, ["abs_g", "visibility_periods_used"]] = [1.2, 8]                  # allein, aber nicht sauber gemessen
    t = detektoren.finde_hr_sonderlinge(df, HR_KLEIN)
    a = t.attrs["fehlalarme"]
    t = t.set_index("source_id")
    assert set(t.index) == {0, 1, 2, 3} and t["nachbarn_im_diagramm"].to_dict() == {0: 0, 1: 0, 2: 1, 3: 1}
    assert t["hr_grund"].to_dict() == {0: "rand", 1: "beides", 2: "rand", 3: "rand"}
    assert t["richtung"].to_dict() == {0: "zu hell", 1: "unter jeder Hauptreihe", 2: "zu hell", 3: "zu hell"}
    assert a["nicht_sauber"] == 1 and len(df) - 12 <= a["bewertet"] < len(df) - 4 and a["farbe_verfaelscht"] == 0 and a["sauber_uebersprungen"] == []
    assert a["verdunkelt_bewertet"] == len(df) - 1 and a["verdunkelt_erwartet"] == pytest.approx((len(df) - 1) * stats.norm.sf(5), abs=5e-4)
    assert (t["p_hr"] == 1.0).all()                                             # Entfernung auf 0,2 % genau: sicher allein
    ohne = detektoren.finde_hr_sonderlinge(df, {**HR_KLEIN, "verdunkelung": False}).set_index("source_id")
    assert ohne.loc[1, "hr_grund"] == "rand" and np.isnan(ohne.loc[1, "p_wert_hr"]) and ohne.loc[1, "richtung"] == "zu lichtschwach" and ohne["verdunkelt_sigma"].isna().all()
    wz = detektoren.finde_hr_sonderlinge(df.assign(ist_weisser_zwerg=df.index == 1), HR_KLEIN).set_index("source_id")
    assert wz.loc[1, "richtung"] == "Weißer-Zwerg-Bereich" and np.isnan(wz.loc[1, "verdunkelt_sigma"])


def test_hr_p_werte_der_beiden_kriterien():
    """Nur verdunkelt: Φ(−z), verdoppelt wegen zweier Kriterien. Lücke inmitten anderer Sterne: die bedingte Wahrscheinlichkeit, ebenfalls
    verdoppelt. Am Rand des Diagramms, ohne genug Sterne ringsum: kein p-Wert."""
    from scanner import diagramm, isochronen
    df = hr_feld()
    grenze = isochronen.tiefste_hauptreihe([1.1], -0.8)[0]
    df.loc[:9, "bp_rp"], df.loc[:9, "abs_g"] = 1.1, grenze + 0.80                # zehn gleiche Sterne darunter: nicht selten, aber verdunkelt
    df.loc[:9, "parallax_error"] = 0.10                                         # 1 % -> 0,0217 mag, dazu Farbfehler · Steigung und Modellfehler
    df.loc[10, ["bp_rp", "abs_g"]] = [1.1, 1.0]                                  # Mitte eines Rings aus zwölf Sternen im 1,2-fachen Abstand
    w = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    df.loc[11:22, "bp_rp"], df.loc[11:22, "abs_g"] = 1.1 + 1.2 * 0.08 * np.cos(w), 1.0 + 1.2 * 0.30 * np.sin(w)
    df.loc[23, ["bp_rp", "abs_g"]] = [1.1, -3.0]                                 # ganz allein
    ergebnis = detektoren.finde_hr_sonderlinge(df, HR_KLEIN)
    t = ergebnis.set_index("source_id")
    assert (t.loc[range(10), "hr_grund"] == "verdunkelt").all() and t.loc[10, "hr_grund"] == "selten" and t.loc[23, "hr_grund"] == "rand"
    z = t.loc[0, "verdunkelt_sigma"]
    assert t.loc[0, "p_wert_hr"] == pytest.approx(2 * stats.norm.sf(z), rel=1e-6, abs=0) and t.loc[0, "p_hr"] == pytest.approx(stats.norm.cdf(z - 5.0))
    p = diagramm.p_zufaellig_allein(df["bp_rp"], df["abs_g"], 0.08, 0.30, 2)
    assert t.loc[10, "p_wert_hr"] == pytest.approx(min(2 * p[10], 1.0)) and p[10] < 0.05 and np.isnan(t.loc[23, "p_wert_hr"])
    a = ergebnis.attrs["fehlalarme"]
    assert a["erwartet"] == pytest.approx(p[p < 1].sum(), abs=0.06) and a["bewertet"] == (p < 1).sum() and a["arten"]["rand"] >= 1 and a["arten"]["selten"] >= 1


def test_weisser_und_roter_zwerg_statt_verdunkelung():
    """Drei Sterne 2 mag unter der Hauptreihe: ein echtes Paar (Licht addiert), ein grau verdunkelter Stern, einer ohne Ks-Messung. Nur das
    Paar leuchtet in Ks zu rot. Gemeldet werden alle, das Unerklärte zuerst."""
    df = hr_feld()
    df["ks_m"], df["ks_msigcom"], df["tmass_ph_qual"] = df["phot_g_mean_mag"] - (0.4 + 1.6 * df["bp_rp"]), 0.02, "AAA"
    tief = 1.2 + 4.5 * 1.1 + 4.0
    df.loc[[0, 1, 2], "bp_rp"], df.loc[[0, 1, 2], "abs_g"] = 1.1, tief
    df.loc[0, "ks_m"] = 12.0 - (0.4 + 1.6 * 1.1) - 1.2                            # 1,2 mag mehr Ks-Licht als bei dieser Farbe üblich
    df.loc[1, "ks_m"] = 12.0 - (0.4 + 1.6 * 1.1)
    df.loc[2, "tmass_ph_qual"] = "AAU"
    ergebnis = detektoren.finde_hr_sonderlinge(df, HR_KLEIN)
    t = ergebnis.set_index("source_id")
    assert t.loc[[0, 1, 2], "hr_erklaerung"].tolist() == ["zwergenpaar", "farbe_normal", "ohne_ks"]
    assert t.loc[0, "ks_abweichung_mag"] == pytest.approx(1.2, abs=0.02) and abs(t.loc[1, "ks_abweichung_mag"]) < 0.02
    assert ergebnis["source_id"].tolist()[:2] == [1, 2] and ergebnis.attrs["fehlalarme"]["arten"]["zwergenpaar"] == 1


def test_hr_grenze_waechst_mit_der_zahl_der_sterne():
    df = hr_feld(4000)
    df.loc[:3, ["bp_rp", "abs_g"]] = [1.0, 1.0]                                  # vier gleiche Sterne -> je 3 Nachbarn
    assert 0 not in set(detektoren.finde_hr_sonderlinge(df, HR_KLEIN)["source_id"])
    t = detektoren.finde_hr_sonderlinge(df, {**HR_KLEIN, "max_anteil_nachbarn": 0.001})      # weniger als 4 von 4 000 gilt als selten
    assert {0, 1, 2, 3} <= set(t["source_id"])
    assert 0 not in set(detektoren.finde_hr_sonderlinge(df, {**HR_KLEIN, "max_anteil_nachbarn": 0.00074})["source_id"])


def test_hr_wenige_sterne_abstand_vom_normalwert():
    df = hr_feld(200)
    df.loc[[0, 1, 2], "hr_z"] = [-5.1, 7.0, 4.9]
    t = detektoren.finde_hr_sonderlinge(df, HR_KLEIN)
    assert t["source_id"].tolist() == [1, 0] and t["richtung"].tolist() == ["zu lichtschwach", "zu hell"]


def test_hr_sicherheit_aus_der_parallaxe():
    """Stern 0,9 mag neben einer dichten Gruppe; mit 15 % Entfernungsfehler liegt er vielleicht in ihr. Soll: Anteil der Entfernungen,
    bei denen weniger als 2 Nachbarn im Umkreis von 0,3 mag liegen (Entfernungsverteilung von Hand: Normalverteilung der Parallaxe · d⁴)."""
    gruppe = np.full(50, 5.0)
    plx, fehler = 10.0, 1.5
    k = pd.DataFrame({"bp_rp": [1.0], "abs_g": [5.9], "parallax": [plx], "parallax_error": [fehler]})
    p = detektoren.hr_wahrscheinlichkeit(k, pd.Series(np.r_[np.full(50, 1.0), 1.0]), pd.Series(np.r_[gruppe, 5.9]), 0.08, 0.30, 2, n=4000)[0]
    from scanner.physik import entfernung_posterior
    d = np.array([entfernung_posterior([plx], [fehler], (q,))[0] for q in (np.arange(2000) + 0.5) / 2000]).ravel()
    h = 5.9 - 5 * np.log10(d / entfernung_posterior([plx], [fehler], (0.5,))[0])
    assert 0.5 < p < 0.97 and p == pytest.approx((np.abs(h - 5.0) > 0.30).mean(), abs=0.004)
    assert np.isnan(detektoren.hr_wahrscheinlichkeit(k.assign(parallax=-1.0), pd.Series([1.0]), pd.Series([5.0]), 0.08, 0.3, 2)[0])
    assert np.isnan(detektoren.hr_wahrscheinlichkeit(k.drop(columns="parallax_error"), pd.Series([1.0]), pd.Series([5.0]), 0.08, 0.3, 2)[0])


def test_saubere_stichprobe_jede_grenze():
    gut = {"parallax": 10.0, "parallax_error": 0.9, "phot_g_mean_flux_over_error": 51.0, "phot_bp_mean_flux_over_error": 21.0,
           "phot_rp_mean_flux_over_error": 21.0, "visibility_periods_used": 9, "ruwe": 1.39}
    an_der_grenze = {"parallax_error": 1.0, "phot_g_mean_flux_over_error": 50.0, "phot_bp_mean_flux_over_error": 20.0,
                     "phot_rp_mean_flux_over_error": 20.0, "visibility_periods_used": 8, "ruwe": 1.4}
    df = pd.DataFrame([gut, *({**gut, s: w} for s, w in an_der_grenze.items()), *({**gut, s: np.nan} for s in an_der_grenze)])
    ok, fehlt = detektoren.hr_sauber(df, HR)
    assert ok.tolist() == [True] + [False] * 12 and fehlt == []
    ok, fehlt = detektoren.hr_sauber(df.head(1).drop(columns=["ruwe", "parallax_error"]), HR)
    assert ok.all() and fehlt == ["parallax_error", "ruwe"]
    assert detektoren.hr_sauber(df, {**HR, "saubere_stichprobe": False})[0].all()


def test_verdunkelung_mit_staub_von_hand():
    """Unsicherer Staub verschiebt einen Stern schräg: A_G nach unten, E(BP−RP) zur Seite. Nur der Anteil quer zur Hauptreihe zählt."""
    from scanner import extinktion, isochronen
    df = hr_feld(3)
    df["bp_rp"], df["parallax_error"], df["staub_e"], df["staub_e_sigma"] = 1.1, 0.0, 0.2, [0.0, 0.1, 0.2]
    df["phot_bp_mean_flux_over_error"], df["phot_rp_mean_flux_over_error"] = 100.0, 50.0
    df["abs_g"] = isochronen.tiefste_hauptreihe([1.1], -0.8)[0] + 1.0
    t = detektoren.verdunkelung(df, HR_KLEIN)
    steigung = np.diff(isochronen.tiefste_hauptreihe([1.08, 1.12], -0.8))[0] / 0.04
    a, r = (float(x[0]) for x in extinktion.koeffizienten([1.1], [0.2]))
    farbe = 2.5 / np.log(10) * np.hypot(0.01, 0.02) * steigung
    soll = [1.0 / np.linalg.norm([farbe, abs(a - steigung * r) * s, HR["modell_sigma_mag"]]) for s in (0.0, 0.1, 0.2)]
    assert t["verdunkelt_sigma"].to_numpy() == pytest.approx(soll, rel=1e-6) and t["unter_hauptreihe_mag"].to_numpy() == pytest.approx(np.ones(3))
    assert (t["min_metall"] == -0.8).all()
    df.loc[0, "staub_e_sigma"] = np.nan
    assert detektoren.verdunkelung(df, HR_KLEIN)["verdunkelt_sigma"].iloc[0] == pytest.approx(soll[0])


def test_metallgrenze_rundet_nach_unten_und_bleibt_im_modellbereich():
    df = pd.DataFrame({"fe_h_spektro": [-0.35, -0.3, 0.6, -2.5], "mh": np.nan, "ap_origin": None})
    assert detektoren.metall_grenze(df, np.full(4, -1.4), HR) == pytest.approx([-0.7, -0.6, 0.0, -2.0])
    ohne = pd.DataFrame({"a": [1]})
    assert detektoren.metall_grenze(ohne, np.array([-0.8]), HR) == pytest.approx([-0.8])


# ---------------------------------------------------------------- Vorbereitung
def test_vorbereitung_von_hand():
    """Ein Stern mit runden Zahlen: Entfernung, Helligkeit, Tempo und Ort (astropy) und die Trennlinie der Weißen Zwerge."""
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    df = pd.DataFrame({"source_id": [1, 2], "ra": [120.0, 300.0], "dec": [30.0, -50.0], "parallax": [9.944, 9.944], "parallax_error": 1e-4, "pmra": [30.0, 0.0],
                       "pmdec": [40.0, 0.0], "radial_velocity": [20.0, np.nan], "phot_g_mean_mag": [15.0, 17.51], "bp_rp": [1.0, 1.0]})
    ort = SkyCoord(df["ra"].to_numpy() * u.deg, df["dec"].to_numpy() * u.deg).galactic
    df["l"], df["b"] = ort.l.deg, ort.b.deg
    ohne_staub = {**HR, "staub_korrektur": False}
    t = detektoren.bereite_vor(df, ohne_staub, -0.056)
    assert t["distanz_pc"].to_numpy() == pytest.approx([100, 100], rel=1e-6) and t["abs_g"].to_numpy() == pytest.approx([10.0, 12.51], abs=1e-5)
    assert t["v_tan_kms"].iloc[0] == pytest.approx((50 * u.mas / u.yr * 100 * u.pc).to(u.km / u.s, u.dimensionless_angles()).value, rel=1e-5)
    xyz = SkyCoord(ort.l, ort.b, distance=100 * u.pc, frame="galactic").cartesian.xyz.value.T
    assert t[["x", "y", "z"]].to_numpy() == pytest.approx(xyz, rel=1e-4)
    v = SkyCoord(ra=120 * u.deg, dec=30 * u.deg, distance=100 * u.pc, pm_ra_cosdec=30 * u.mas / u.yr, pm_dec=40 * u.mas / u.yr,
                 radial_velocity=20 * u.km / u.s).galactic.velocity.d_xyz.value
    assert t[["vx", "vy", "vz"]].iloc[0].to_numpy(float) == pytest.approx(v, abs=2e-3)
    assert t["ist_weisser_zwerg"].tolist() == [False, True]                     # Grenze bei BP−RP = 1: M_G = 3,0 + 9,5 = 12,5
    assert t["staub_e"].isna().all() and (t["staub_e_sigma"] == 0).all() and "rv_fehlmessung" not in t
    assert detektoren.bereite_vor(df, ohne_staub, 0.0)["distanz_pc"].iloc[0] == pytest.approx(1000 / 9.944, rel=1e-6)


def test_unzuverlaessig_nur_mit_wert_unter_der_grenze():
    assert detektoren.ist_unzuverlaessig(pd.DataFrame({"fidelity": [0.49, 0.5, np.nan]}), 0.5).tolist() == [True, False, False]
    assert not detektoren.ist_unzuverlaessig(pd.DataFrame({"a": [1]}), 0.5).any()

# ---------------------------------------------------------------- Alle zusammen
def test_gesamtbewertung_gegen_scipy():
    """q-Werte wie scipy.stats.false_discovery_control (nicht gemeldete Tests mit p = 1 aufgefüllt), Mehrfach-Treffer wie combine_pvalues."""
    ir = pd.DataFrame({"source_id": [1, 2, 3], "p_wert_infrarot": [1e-6, 0.004, 0.03]})
    ir.attrs["fehlalarme"] = {"bewertet": 30}
    tempo = pd.DataFrame({"source_id": [2, 4], "p_wert_schnell": [0.002, np.nan]})
    tempo.attrs["fehlalarme"] = {"bewertet": 20}
    leer = pd.DataFrame(); leer.attrs["fehlalarme"] = {"bewertet": 10}
    t, info = detektoren.gesamt_bewertung({"infrarot_ueberschuss": ir, "schnelllaeufer": tempo, "hr_sonderlinge": leer})
    t = t.set_index("source_id")
    q = stats.false_discovery_control(np.r_[1e-6, 0.004, 0.03, 0.002, np.ones(56)])[:4]
    assert t["q_gesamt"].to_dict() == pytest.approx({1: q[0], 2: min(q[1], q[3]), 3: q[2], 4: np.nan}, nan_ok=True)
    assert t.loc[2, "p_kombiniert"] == pytest.approx(stats.combine_pvalues([0.004, 0.002]).pvalue) and t["p_kombiniert"].notna().sum() == 1
    assert t["anzahl_detektoren"].to_dict() == {1: 1, 2: 2, 3: 1, 4: 1} and info["_tests"] == 60
    assert info["infrarot_ueberschuss"] == {"treffer": 3, "q_unter_5_prozent": int((q[:3] < 0.05).sum())}
    leer_t, leer_info = detektoren.gesamt_bewertung({"hr_sonderlinge": leer})
    assert len(leer_t) == 0 and leer_info == {}


def test_mehrfach_auffaellige_und_einstellungen():
    df = pd.DataFrame({"source_id": [1, 2, 3], "distanz_pc": [50.0, 20.0, 30.0], "bp_rp": 1.0, "abs_g": 5.0})
    e = {"a": pd.DataFrame({"source_id": [1, 2, 3]}), "b": pd.DataFrame({"source_id": [2, 1]}), "c": pd.DataFrame({"source_id": [1]}), "d": pd.DataFrame()}
    m = detektoren.mehrfach_auffaellige(e, df)
    assert m["source_id"].tolist() == [1, 2] and m["detektoren"].tolist() == ["a, b, c", "a, b"] and m["anzahl"].tolist() == [3, 2]
    nah_zuerst = detektoren.mehrfach_auffaellige({"a": e["a"], "b": e["a"]}, df)
    assert nah_zuerst["source_id"].tolist() == [2, 3, 1]
    assert detektoren.mehrfach_auffaellige({"a": e["a"]}, df).empty
    assert detektoren.einstellungen_fuer("hr_sonderlinge", K)["sonne_pekuliar_kms"] == TEMPO["sonne_pekuliar_kms"] and "sonne_pekuliar_kms" not in K["hr_diagramm"]


def test_ein_kaputter_detektor_stoppt_die_anderen_nicht(monkeypatch):
    df = begleiterfeld(300)

    def kaputt(_df, _konfig, offen_aus=None):
        raise ValueError("Testfehler")

    def heil(_df, _konfig):
        return pd.DataFrame({"source_id": pd.Series([5], dtype="int64")})
    monkeypatch.setattr(detektoren.auswertung, "DETEKTOREN", {"infrarot_ueberschuss": (kaputt, "infrarot"), "unsichtbare_begleiter": (heil, "ruwe")})
    monkeypatch.setattr(detektoren.auswertung, "vertraege", type("V", (), {"DETEKTOR_EINGANG": type("E", (), {"pruefe": staticmethod(lambda d: d)}),
                                                                            "pruefe_ergebnis": staticmethod(lambda t, d: t)}))
    e = detektoren.fuehre_alle_aus(df, K)
    assert e["infrarot_ueberschuss"].empty and e["infrarot_ueberschuss"].attrs["fehler"] == "ValueError: Testfehler"
    assert e["unsichtbare_begleiter"]["source_id"].tolist() == [5] and "fehler" not in e["unsichtbare_begleiter"].attrs


# ---------------------------------------------------------------- Einzelne Grenzen
def test_zufallsgalaxien_bericht_stern_fuer_stern_nachgerechnet():
    """Erwartete Zufallstreffer des ganzen Felds gegen die Summe über einzelne Sterne; Fehler je Band und je Gitterfeld quadratisch."""
    df = infrarotfeld(3).head(600).reset_index(drop=True)
    df.loc[:199, "b"] = np.linspace(-9.5, 9.5, 200)                              # Milchstraßenebene
    df.loc[0, "w3mpro"] -= 1.0; df.loc[300, "w4mpro"] -= 1.5; df.loc[5, "wise_mates"] = 1
    t = detektoren.finde_infrarot_ueberschuss(df, {**IR, "fenster_sterne": 101})
    a = t.attrs["fehlalarme"]
    t = t.set_index("source_id")
    sigma, normal = np.hypot(0.04, 0.03 * np.sqrt(2)), 0.10
    summe, quadrat, ebene, felder = 0.0, {"w3": 0.0, "w4": 0.0}, 0.0, {}
    for _, z in df.drop(index=5).iterrows():
        m = z["ks_m"] - normal                                                  # Helligkeit, die der Stern allein hätte
        band = max(("w3", "w4"), key=lambda b: hintergrund.zufall(b, m, 5 * sigma, z["l"], z["b"])[0])
        n = hintergrund.erwartete_faelle(band, m, sigma, z["l"], z["b"], 5.0, [0.0])[0]
        summe += n
        if abs(z["b"]) < 10:
            ebene += n
            felder[int(hintergrund.gitterfeld([z["l"]], [z["b"]])[0])] = felder.get(int(hintergrund.gitterfeld([z["l"]], [z["b"]])[0]), 0.0) + n
        else:
            quadrat[band] += n
    fehler = np.sqrt(summe + sum((quadrat[b] * hintergrund.unsicherheit(b)) ** 2 for b in quadrat)
                     + sum((n * hintergrund.unsicherheit("ebene")) ** 2 for n in felder.values()))
    assert a["hintergrund_erwartet"] == pytest.approx(summe, abs=0.05 + 0.06 * summe) and a["hintergrund_ebene"] == pytest.approx(ebene, abs=0.05 + 0.06 * ebene)
    assert a["hintergrund_fehler"] == pytest.approx(fehler, abs=0.05 + 0.06 * fehler)
    x = t.loc[10, "ueberschuss_mag"]                                            # einzelner Treffer: Zufall für genau diesen Stern
    z = df.loc[0]
    assert t.loc[10, "p_hintergrund"] == pytest.approx(hintergrund.zufall("w3", z["w3mpro"] + x, x, z["l"], z["b"])[0])
    assert t.loc[[10, 310], "hintergrund_treffer"].tolist() == [1.0, 1.0] and (t["hintergrund_faelle"] < a["hintergrund_erwartet"] + 0.1).all()


def test_hintergrund_ohne_himmelsort_bleibt_leer():
    df = infrarotfeld().head(800)
    df.loc[0, "w3mpro"] -= 1.0
    assert "hintergrund_erwartet" in detektoren.finde_infrarot_ueberschuss(df, IR).attrs["fehlalarme"]
    alle = detektoren.finde_infrarot_ueberschuss(df, {**IR, "sigma_schwelle": -99.0})        # so fragt literatur.py die z-Werte ALLER Sterne ab
    assert len(alle) == 800 and "hintergrund_erwartet" not in alle.attrs["fehlalarme"] and alle["p_hintergrund"].isna().all()


def test_infrarot_braucht_genug_vergleichssterne():
    df = infrarotfeld().head(20).copy()
    df.loc[0, "w3mpro"] -= 3.0
    assert detektoren.finde_infrarot_ueberschuss(df, IR)["source_id"].tolist() == [10]
    assert detektoren.finde_infrarot_ueberschuss(df.head(19), IR).empty


def test_spektroskopische_bahn_grenzen():
    df = pd.DataFrame({"nss_typ": ["SB1", "SB1", "SB1", "SB1", "SB1", "SB2", None], "nss_signifikanz": [10.1, 10.0, 11, 11, 11, 99, 99],
                       "nss_periode": [1.0, 50, 200.0, 0.99, 200.1, 50, 50]})
    assert detektoren.spektroskopische_bahn(df, RUWE).tolist() == [True, False, True, False, False, False, False]
    assert not detektoren.spektroskopische_bahn(df.drop(columns="nss_periode"), RUWE).any()


def test_unrundheit_vergleicht_nur_mit_ruhigen_sternen_derselben_klasse():
    """Drei Klassen mit je eigener Verteilung; laute Sterne (RUWE ab 1,1 oder zwei Lichtflecken) setzen den Maßstab nie."""
    def klasse(n, g, perioden, wert, ruwe=1.0, gipfel=0.0):
        return pd.DataFrame({"phot_g_mean_mag": g, "visibility_periods_used": perioden, "ruwe": ruwe, "ipd_frac_multi_peak": gipfel,
                             "ipd_gof_harmonic_amplitude": wert + np.linspace(0, 0.01, n)})
    df = pd.concat([klasse(500, 15.5, 28, 0.02), klasse(500, 15.5, 45, 0.05), klasse(499, 16.5, 28, 0.08), klasse(900, 15.5, 28, 5.0, ruwe=1.1),
                    klasse(900, 15.5, 45, 5.0, gipfel=1.0)], ignore_index=True)
    g = detektoren.ipd_harmonisch_grenze(df, RUWE)
    q = 0.99 * 0.01
    assert g[0] == pytest.approx(0.02 + q) and g[500] == pytest.approx(0.05 + q) and g[1000] == RUWE["max_ipd_harmonisch"]
    assert (g[1499:2399] == g[0]).all() and (g[2399:] == g[500]).all()


def test_wackelrechnung_fuer_dr3_gegen_die_veroeffentlichte_tabelle():
    """Lindegren et al. (2021), Tabelle 4: Zahl der Einzelmessungen und Median-Parallaxenfehler; RUWE 2 -> √3 · σ_AL."""
    tabelle = {11: (378, 0.018), 13: (378, 0.015), 14: (377, 0.019), 15: (376, 0.027), 16: (374, 0.042), 17: (374, 0.069), 18: (376, 0.120),
               19: (368, 0.221), 20: (334, 0.459), 21: (175, 1.320)}
    for g, (n, fehler) in tabelle.items():
        soll = 0.53 * np.sqrt(n) * np.sqrt(3)
        assert detektoren.wackel_amplitude_mas([2.0], [g])[0] == pytest.approx(soll * fehler)
        assert detektoren.wackel_amplitude_mas([2.0] * 3, [g] * 3, [0.4, 0.0, np.nan]) == pytest.approx([soll * 0.2, soll * fehler, soll * fehler])


def _schnelle(tempo, fehler, **weitere) -> pd.DataFrame:
    """Sterne in 100 pc, deren Tempo (km/s, nach Osten) nur durch die Eigenbewegung unsicher ist: P(> 200 km/s) = Φ((Tempo − 200) / Fehler)."""
    tempo, fehler = np.broadcast_arrays(np.asarray(tempo, float), np.asarray(fehler, float))
    ra, dec, je_mas = np.radians(40.0), np.radians(20.0), 4.740470463 * 0.1
    ost, blick = np.array([-np.sin(ra), np.cos(ra), 0.0]), np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    from scanner.physik import ICRS_ZU_GALAKTISCH
    v, r = tempo[:, None] * (ICRS_ZU_GALAKTISCH @ ost), ICRS_ZU_GALAKTISCH @ blick * 100.0
    return pd.DataFrame({"source_id": np.arange(len(tempo)), "ra": 40.0, "dec": 20.0, "l": np.degrees(np.arctan2(r[1], r[0])) % 360, "b": np.degrees(np.arcsin(r[2] / 100.0)),
                         "distanz_pc": 100.0, "v_tan_kms": tempo, "parallax": 10.0, "parallax_error": 1e-6, "pmra": tempo / je_mas, "pmdec": 0.0, "pmra_error": fehler / je_mas,
                         "pmdec_error": 1e-6, "pmra_pmdec_corr": 0.0, "parallax_pmra_corr": 0.0, "parallax_pmdec_corr": 0.0, "radial_velocity": np.nan, "phot_g_mean_mag": 12.0,
                         "bp_rp": 1.0, "x": r[0], "y": r[1], "z": r[2], "vx": v[:, 0], "vy": v[:, 1], "vz": v[:, 2], **weitere})


OHNE_SONNE = {**TEMPO, "sonne_pekuliar_kms": [0.0, 0.0, 0.0]}


def test_schnellsicherheit_an_der_schwelle_und_bei_jeder_messunsicherheit():
    """Genau bekannte Lösung für Sterne knapp über der Schwelle, von sehr genau bis sehr ungenau gemessen."""
    abstand, fehler = (x.ravel() for x in np.meshgrid([0.001, 0.1, 0.5, 2.0, 5.0, 15.0, 60.0], [0.05, 0.5, 2.0, 7.0, 20.0, 60.0]))
    p = detektoren.schnell_wahrscheinlichkeit(_schnelle(200.0 + abstand, fehler), OHNE_SONNE)
    soll = stats.norm.cdf(abstand / fehler) + stats.norm.cdf((-400.0 - abstand) / fehler)          # zweiter Teil: so ungenau, dass auch −200 km/s möglich ist
    assert np.abs(p - soll).max() < 0.005


def test_schnellsicherheit_haengt_nur_vom_eigenen_stern_ab():
    """Anlass: Jeder Stern zog seine Zufallszahlen nach seiner Zeile. Die Datenbank liefert jedes Mal eine andere Reihenfolge, und bei
    rund 1180 von 10 303 Sternen änderte sich die Wahrscheinlichkeit von Auswertung zu Auswertung, um bis zu 0,08."""
    rng = np.random.default_rng(3)
    df = _schnelle(200.0 + rng.exponential(10.0, 2500), rng.uniform(1.0, 20.0, 2500))               # mehr als eine Portion zu 2000
    p = pd.Series(detektoren.schnell_wahrscheinlichkeit(df, OHNE_SONNE), index=df["source_id"])
    gemischt = df.sample(frac=1, random_state=1)
    assert (pd.Series(detektoren.schnell_wahrscheinlichkeit(gemischt, OHNE_SONNE), index=gemischt["source_id"]).reindex(p.index) == p).all()
    assert detektoren.schnell_wahrscheinlichkeit(df.iloc[[2345]], OHNE_SONNE)[0] == p[2345]
    zwilling = pd.concat([df.head(1)] * 3, ignore_index=True)
    assert len(set(detektoren.schnell_wahrscheinlichkeit(zwilling, OHNE_SONNE))) == 1               # gleiche Messwerte, gleiches Ergebnis


def test_widerspruechliche_korrelationen_bleiben_beim_betroffenen_stern():
    """Anlass: Ein einziger Stern mit unmöglichen Korrelationen schaltete sie für alle bis zu 2000 Sterne seiner Portion ab."""
    df = _schnelle(np.full(50, 204.0), 5.0, parallax_error=0.3, pmdec_error=30.0, parallax_pmra_corr=0.8)
    vorher = detektoren.schnell_wahrscheinlichkeit(df, OHNE_SONNE)
    df.loc[7, ["parallax_pmra_corr", "parallax_pmdec_corr", "pmra_pmdec_corr"]] = [0.99, 0.99, -0.99]
    nachher = detektoren.schnell_wahrscheinlichkeit(df, OHNE_SONNE)
    assert (np.delete(nachher, 7) == np.delete(vorher, 7)).all() and 0 < nachher[7] < 1
    ohne = detektoren.schnell_wahrscheinlichkeit(df.assign(parallax_pmra_corr=0.0), OHNE_SONNE)
    assert np.abs(np.delete(ohne - vorher, 7)).min() > 0.02                                        # die Korrelation macht hier wirklich etwas aus


def test_schnellsicherheit_gegen_die_normalverteilung():
    """Nur die Eigenbewegung ist unsicher, nur in Flugrichtung: P(schneller als 200 km/s) folgt direkt aus der Normalverteilung."""
    from astropy import units as u
    from astropy.coordinates import SkyCoord
    d, n = 100.0, 2001                                                          # 2 001: auch die Aufteilung in Portionen
    k = {**TEMPO, "sonne_pekuliar_kms": [0.0, 0.0, 0.0]}
    je_mas = (1 * u.mas / u.yr * d * u.pc).to(u.km / u.s, u.dimensionless_angles()).value
    c = SkyCoord(ra=40 * u.deg, dec=20 * u.deg)
    soll_tempo = np.full(n, 220.0); soll_tempo[-1] = 260.0
    v = SkyCoord(ra=np.full(n, 40) * u.deg, dec=np.full(n, 20) * u.deg, distance=np.full(n, d) * u.pc, pm_ra_cosdec=soll_tempo / je_mas * u.mas / u.yr,
                 pm_dec=np.zeros(n) * u.mas / u.yr, radial_velocity=np.zeros(n) * u.km / u.s).galactic
    df = pd.DataFrame({"source_id": range(n), "ra": 40.0, "dec": 20.0, "l": c.galactic.l.deg, "b": c.galactic.b.deg, "distanz_pc": d, "v_tan_kms": soll_tempo,
                       "parallax": 10.0, "parallax_error": 1e-6, "pmra": soll_tempo / je_mas, "pmdec": 0.0, "pmra_error": 20.0 / je_mas, "pmdec_error": 1e-6,
                       "pmra_pmdec_corr": 0.0, "parallax_pmra_corr": 0.0, "parallax_pmdec_corr": 0.0, "radial_velocity": np.nan, "phot_g_mean_mag": 12.0, "bp_rp": 1.0,
                       "x": v.cartesian.x.value, "y": v.cartesian.y.value, "z": v.cartesian.z.value,
                       "vx": v.velocity.d_x.value, "vy": v.velocity.d_y.value, "vz": v.velocity.d_z.value})
    t = detektoren.finde_schnelllaeufer(df, k)
    e = t.attrs["fehlalarme"]
    t = t.set_index("source_id")
    assert len(t) == n and t["v_lsr_kms"].to_numpy()[0] == pytest.approx(260.0, rel=1e-4)
    p = t["p_schnell"]
    assert p[:2000].mean() == pytest.approx(stats.norm.cdf(1.0), abs=0.002) and p[2000] == pytest.approx(stats.norm.cdf(3.0), abs=0.006)
    assert e["erwartet"] == pytest.approx((1 - p).sum(), abs=0.06) and e["bewertet"] == n
    # Zweifel an der Radialgeschwindigkeit zählt nur, wenn der Stern ohne sie zu langsam wäre
    zwei = df.head(2).assign(rv_fehlmessung=[0.4, np.nan], radial_velocity=0.0, rv_fehler=0.01)
    s = detektoren.finde_schnelllaeufer(zwei, k).set_index("source_id")["p_schnell"]
    assert s[0] == pytest.approx(stats.norm.cdf(1.0), abs=0.04)                 # quer schon 220 km/s: kein Abzug
    blick = np.array([df["x"][0], df["y"][0], df["z"][0]]) / d
    laengs = df.head(2).assign(rv_fehlmessung=[0.4, np.nan], radial_velocity=300.0, rv_fehler=0.01, pmra=0.0, pmra_error=1e-6,
                               vx=blick[0] * 300, vy=blick[1] * 300, vz=blick[2] * 300)
    assert detektoren.finde_schnelllaeufer(laengs, k).set_index("source_id")["p_schnell"].to_dict() == pytest.approx({0: 0.6, 1: 1.0})
    assert np.isnan(detektoren.schnell_wahrscheinlichkeit(df.head(1).drop(columns="pmra_error"), k)).all()
    assert len(detektoren.schnell_wahrscheinlichkeit(df.head(0), k)) == 0


def test_verworfene_radialgeschwindigkeit_verschwindet_aus_der_bewegung(monkeypatch):
    from scanner import rv_pruefung
    df = pd.DataFrame({"source_id": [1, 2, 3], "ra": 10.0, "dec": 20.0, "l": 120.0, "b": -40.0, "parallax": 10.0, "pmra": 5.0, "pmdec": 5.0,
                       "radial_velocity": 400.0, "phot_g_mean_mag": 12.0, "bp_rp": 1.0})
    monkeypatch.setattr(rv_pruefung, "ausreisser_wahrscheinlichkeit", lambda d, sonne: np.array([0.5, 0.51, np.nan]))
    t = detektoren.bereite_vor(df, {**HR, "staub_korrektur": False}, konfig_v=TEMPO)
    assert t["radial_velocity"].tolist() == pytest.approx([400.0, np.nan, 400.0], nan_ok=True)
    tempo = np.linalg.norm(t[["vx", "vy", "vz"]].to_numpy(float), axis=1)
    assert tempo == pytest.approx(np.hypot(t["v_tan_kms"], [400, 0, 400]), rel=1e-5)
    assert "rv_fehlmessung" not in detektoren.bereite_vor(df, {**HR, "staub_korrektur": False})


def test_feste_staubumrechnung_und_fehlende_karte(monkeypatch):
    from scanner import staubkarte
    df = pd.DataFrame({"bp_rp": [1.0], "abs_g": [5.0], "l": [0.0], "b": [50.0], "distanz_pc": [100.0], "a_g": [0.3], "e_bp_rp": [0.2]})
    monkeypatch.setattr(staubkarte, "lade", lambda pfad: {"pfad": pfad})
    monkeypatch.setattr(detektoren.vorbereitung, "staub_entlang", lambda karte, l, b, d: np.array([0.1 if karte["pfad"].endswith("karte.npz") else 0.02]))
    k = {**HR, "karte_umrechnung": "fest"}
    farbe, hell = detektoren.staub_bereinigt(df, True, k)
    assert farbe[0] == pytest.approx(1.0 - 0.1339) and hell[0] == pytest.approx(5.0 - 0.2740)
    assert detektoren.staub_e_aus_karte(df, k)[0] == 0.1 and detektoren.staub_sigma_aus_karte(df, k)[0] == 0.02
    ohne_ort = df.drop(columns="l")
    assert np.isnan(detektoren.staub_e_aus_karte(ohne_ort, k)[0]) and detektoren.staub_sigma_aus_karte(ohne_ort, k)[0] == 0
    for ohne_karte in ({**k, "staub_quelle": "gspphot"}, {**k, "staubkarte": ""}):
        farbe, hell = detektoren.staub_bereinigt(df, True, ohne_karte)
        assert farbe[0] == pytest.approx(0.8) and hell[0] == pytest.approx(4.7) and np.isnan(detektoren.staub_e_aus_karte(df, ohne_karte)[0])
    assert detektoren.staub_bereinigt(df, False, k)[0][0] == 1.0


# ---------------------------------------------------------------- Lücken, die python -m tests.mutationspruefung gezeigt hat
def test_weisse_zwerge_trennlinie_ist_schraeg():
    df = pd.DataFrame({"source_id": range(4), "ra": 0.0, "dec": 0.0, "parallax": 100.0, "pmra": 0.0, "pmdec": 0.0, "radial_velocity": np.nan,
                       "bp_rp": [0.5, 0.5, 2.0, 2.0], "phot_g_mean_mag": [10.99, 11.01, 15.49, 15.51]})          # 3 · 0,5 + 9,5 = 11; 3 · 2 + 9,5 = 15,5
    t = detektoren.bereite_vor(df, {**HR, "staub_korrektur": False})
    assert t["ist_weisser_zwerg"].tolist() == [False, True, False, True] and "x" not in t
    mit_ort = detektoren.bereite_vor(df.assign(l=0.0, b=0.0, x=7.0, y=8.0, z=9.0), {**HR, "staub_korrektur": False})
    assert mit_ort[["x", "y", "z"]].iloc[0].tolist() == [7.0, 8.0, 9.0]          # der Ort aus dem Katalog bleibt


def test_begleiter_vergleicht_je_halber_magnitude_und_in_derselben_auswahl():
    """Zwei Helligkeitsklassen mit verschiedenem Median; die gespiegelte Seite zählt nur Sterne, die auch Treffer sein könnten."""
    df = begleiterfeld(8000)
    df["phot_g_mean_mag"] = np.where(df.index % 2, 14.1, 14.6)
    df.loc[df["phot_g_mean_mag"] > 14.5, "ruwe"] += 0.3
    df.loc[[0, 2], "ruwe"] = 0.5                                                # weit UNTER dem Median: gespiegelte Ausreißer …
    df.loc[2, "ipd_frac_multi_peak"] = 50.0                                     # … aber dieser hat ein Doppelbild
    df.loc[4, "ruwe"], df.loc[6, "ruwe"] = 0.5, 3.0
    df.loc[4, "abs_g"] -= 0.6                                                   # … und dieser leuchtet über der Hauptreihe
    df.loc[[8, 10], "ruwe"] = 3.0; df.loc[8, "ipd_frac_multi_peak"] = 50.0
    df.loc[10, "ipd_frac_multi_peak"] = 50.0; df.loc[10, "abs_g"] -= 0.6
    t = detektoren.finde_unsichtbare_begleiter(df, RUWE)
    e = t.attrs["fehlalarme"]
    assert t["source_id"].tolist() == [6] and e["gespiegelt"] == 1 and e["doppelbild_ausgeschlossen"] == 1


def test_unrundheit_feinklassen_vermischen_sich_nicht():
    """G-Klasse und Beobachtungszahl bilden gemeinsam die Feinklasse: Jede der 15 Kombinationen bekommt ihre eigene Grenze."""
    teile = []
    for i, g in enumerate((11.2, 11.7, 13.2)):
        for j, p in enumerate((20, 27, 32, 38, 50)):
            teile.append(pd.DataFrame({"phot_g_mean_mag": g, "visibility_periods_used": p, "ruwe": 1.0, "ipd_frac_multi_peak": 0.0,
                                       "ipd_gof_harmonic_amplitude": np.full(500, 0.01 * (1 + i * 5 + j))}))
    df = pd.concat(teile, ignore_index=True)
    assert detektoren.ipd_harmonisch_grenze(df, RUWE) == pytest.approx(df["ipd_gof_harmonic_amplitude"].to_numpy())


def test_schnellsicherheit_mit_unsicherer_radialgeschwindigkeit():
    """Bewegung genau auf uns zu: Das Tempo ist die Radialgeschwindigkeit, also P = Φ((210 − 200) / 10)."""
    k = {**TEMPO, "sonne_pekuliar_kms": [0.0, 0.0, 0.0]}
    df = pd.DataFrame({"source_id": [1], "ra": [266.405], "dec": [-28.936], "l": [0.0], "b": [0.0], "distanz_pc": 50.0, "parallax": 20.0, "parallax_error": 1e-6,
                       "pmra": 0.0, "pmdec": 0.0, "pmra_error": 1e-6, "pmdec_error": 1e-6, "pmra_pmdec_corr": 0.0, "parallax_pmra_corr": 0.0,
                       "parallax_pmdec_corr": 0.0, "radial_velocity": 210.0, "x": 50.0, "y": 0.0, "z": 0.0, "vx": 210.0, "vy": 0.0, "vz": 0.0})
    for fehlerspalte in ("rv_fehler", "radial_velocity_error"):
        p = detektoren.schnell_wahrscheinlichkeit(df.assign(**{fehlerspalte: 10.0}), k, n=20_000)
        assert p[0] == pytest.approx(stats.norm.cdf(1.0), abs=0.01), fehlerspalte


def test_hr_sicherheit_rechnet_mit_korrigierter_parallaxe():
    gruppe_f, gruppe_h = pd.Series(np.full(20, 1.0)), pd.Series(np.full(20, 5.0))
    k = pd.DataFrame({"bp_rp": [1.0], "abs_g": [5.9], "parallax": [2.0], "parallax_error": [0.3], "parallaxe_nullpunkt": [-1.0]})
    p = detektoren.hr_wahrscheinlichkeit(k, gruppe_f, gruppe_h, 0.08, 0.30, 2, n=2000)
    gleich = detektoren.hr_wahrscheinlichkeit(k.assign(parallax=3.0, parallaxe_nullpunkt=0.0), gruppe_f, gruppe_h, 0.08, 0.30, 2, n=2000)
    roh = detektoren.hr_wahrscheinlichkeit(k.assign(parallaxe_nullpunkt=0.0), gruppe_f, gruppe_h, 0.08, 0.30, 2, n=2000)
    assert p[0] == gleich[0] and abs(p[0] - roh[0]) > 0.02
    luecke = detektoren.hr_wahrscheinlichkeit(k, pd.Series(np.r_[gruppe_f, np.nan, 1.0]), pd.Series(np.r_[gruppe_h, 5.0, np.nan]), 0.08, 0.30, 2, n=2000)
    assert luecke[0] == p[0]                                                     # Sterne ohne Farbe oder Helligkeit zählen nicht


def test_verdunkelung_population_je_stern():
    """Population aus der Bewegung, hier noch einmal aus den veröffentlichten Werten gerechnet (Bensby et al. 2014, Tab. A.1: Streuungen in U, V, W,
    asymmetrische Drift, Anteil). Ab 1 % Wahrscheinlichkeit gilt die metallärmere Population: −0,8 / −1,4 / −2,0."""
    werte = {"duenn": ((35, 20, 16), 0, -15, 0.85), "dick": ((67, 38, 35), 0, -46, 0.09), "halo": ((160, 90, 90), 0, -220, 0.0015),
             "hercules": ((26, 9, 17), -40, -50, 0.06)}

    def soll(v, w_bekannt):
        d = {name: anteil * stats.norm.pdf(0, u0, su) * stats.norm.pdf(v, v0, sv) * (stats.norm.pdf(0, 0, sw) if w_bekannt else 1.0)
             for name, ((su, sv, sw), u0, v0, anteil) in werte.items()}
        summe = sum(d.values())
        return -2.0 if d["halo"] / summe > 0.01 else -1.4 if d["dick"] / summe > 0.01 else -0.8
    tempo = np.arange(0.0, -301.0, -4.0)
    df = hr_feld(len(tempo))
    df["vy"] = tempo - 12.24
    df["x"], df["y"], df["z"] = 0.0, 0.0, 100.0                                  # Blick zum galaktischen Pol: nur W liegt längs der Blickrichtung
    for rv, bekannt in ((7.25, True), (np.nan, False)):
        grenze = detektoren.verdunkelung(df.assign(radial_velocity=rv), HR_KLEIN)["min_metall"]
        erwartet = [soll(v, bekannt) for v in tempo]
        assert grenze.tolist() == erwartet and len(set(erwartet)) >= 2
    assert detektoren.verdunkelung(df.drop(columns="vx"), HR_KLEIN).isna().all().all()


def test_q_grenze_der_zusammenfassung():
    t = pd.DataFrame({"source_id": [1, 2, 3], "p_wert_schnell": [0.0166, 0.0345, 0.9]})      # q: 0,0498 und 0,0518
    _, info = detektoren.gesamt_bewertung({"schnelllaeufer": t})
    assert info["schnelllaeufer"] == {"treffer": 3, "q_unter_5_prozent": 1} and info["_tests"] == 3


def test_verdunkelung_in_portionen_ist_dieselbe(monkeypatch):
    from scanner.detektoren import verdunkelungstest
    df = hr_feld(2000)
    ganz = detektoren.verdunkelung(df, HR_KLEIN)
    monkeypatch.setattr(verdunkelungstest, "PORTION", 130)
    pd.testing.assert_frame_equal(detektoren.verdunkelung(df, HR_KLEIN), ganz)
