"""Tests für die Radialgeschwindigkeiten aus Spektroskopie (scanner/spektren.py + Katalog-Sicht) – ohne Internet."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))
sys.path.insert(0, str(PROJEKT / "tests"))

from scanner import spektren  # noqa: E402
from scanner.katalog import bereite_kachel_auf  # noqa: E402
from scanner.konfiguration import lade_konfiguration  # noqa: E402
from scanner.physik import raumgeschwindigkeit_galaktisch  # noqa: E402

APOGEE = {"name": "apogee_dr17", "id": "GaiaEDR3", "rv": "HRV", "fehler": "e_HRV", "streuung": "s_HRV", "besuche": "Nvis",
          "max_streuung_kms": 1.0, "max_fehler_kms": 5.0, "min_fehler_kms": 0.1}


def test_vereinheitliche_mit_qualitaetsschnitten():
    roh = pd.DataFrame({  # Werte kommen von VizieR als Text
        "GaiaEDR3": ["4667368899326729856", "", "123", "456", "789", "123", "6000000000000000001"],
        "HRV": ["10.0", "5.0", "20.0", "30.0", "40.0", "21.0", ""],
        "e_HRV": ["0.02", "0.1", "0.5", "9.0", "0.3", "0.2", "0.1"],
        "s_HRV": ["0.1", "0.1", "0.2", "0.1", "3.0", "0.1", "0.1"],
        "Nvis": ["3", "1", "2", "2", "4", "1", "1"],
    })
    df = spektren.vereinheitliche(roh, APOGEE)
    # leer, Fehler 9 km/s, Doppelstern-Verdacht (Streuung 3 km/s bei 4 Besuchen) und fehlender Wert fallen weg
    assert sorted(df["source_id"]) == [123, 4667368899326729856]
    assert df["source_id"].dtype == "int64" and (df["quelle"] == "apogee_dr17").all()
    zeile = df.set_index("source_id").loc[123]
    assert zeile["rv"] == 21.0 and zeile["rv_fehler"] == pytest.approx(0.2)       # genauester von zwei Einträgen
    assert df.set_index("source_id").loc[4667368899326729856, "rv_fehler"] == pytest.approx(0.1)   # Untergrenze


def test_nullpunkt_und_kombination():
    gaia = pd.DataFrame({"source_id": np.arange(100), "radial_velocity": np.linspace(-50, 50, 100)})
    a = pd.DataFrame({"source_id": np.arange(100), "rv": gaia["radial_velocity"] + 0.3, "rv_fehler": 0.5, "quelle": "a"})
    versatz = spektren.nullpunkt(a, gaia, 30)
    assert versatz["versatz"] == pytest.approx(0.3) and versatz["paare"] == 100
    wenig = spektren.nullpunkt(a.head(10), gaia, 30)
    assert wenig["versatz"] == 0.0 and wenig["paare"] == 10                # zu wenige Vergleichssterne
    b = pd.DataFrame({"source_id": [5, 500], "rv": [99.0, 7.0], "rv_fehler": [0.1, 1.0], "quelle": "b"})
    alle = spektren.kombiniere([a, b], {"a": versatz, "b": wenig}).set_index("source_id")
    assert alle.loc[5, "rv"] == 99.0 and alle.loc[5, "quelle"] == "b"      # der genauere gewinnt
    assert alle.loc[6, "rv"] == pytest.approx(gaia["radial_velocity"][6])  # Versatz abgezogen
    assert alle.loc[500, "rv"] == 7.0 and len(alle) == 101


def test_versatz_haengt_von_der_helligkeit_ab():
    """Künstliche Durchmusterung, deren Nullpunkt mit der Helligkeit wandert: Nach dem Abzug darf in keiner Gruppe etwas übrig bleiben."""
    rng = np.random.default_rng(6)
    n = 6000
    g = rng.uniform(8, 14, n)
    gaia = pd.DataFrame({"source_id": np.arange(n), "radial_velocity": rng.normal(0, 30, n), "phot_g_mean_mag": g})
    t = pd.DataFrame({"source_id": np.arange(n), "rv": gaia["radial_velocity"] + 0.3 - 0.1 * (g - 8) + rng.normal(0, 0.2, n), "rv_fehler": 0.1, "quelle": "a"})
    v = spektren.nullpunkt(t, gaia, 30)
    assert len(v["g"]) == 12 and spektren.versatz_bei(v, [8.0, 11.0, np.nan]) == pytest.approx([0.275, 0.0, v["versatz"]], abs=0.04)
    alle = spektren.kombiniere([t], {"a": v}, gaia.set_index("source_id")["phot_g_mean_mag"]).sort_values("source_id")
    rest = pd.Series(alle["rv"].to_numpy() - gaia["radial_velocity"].to_numpy()).groupby(np.floor(g)).median()
    assert rest.abs().max() < 0.04                                          # ein gemeinsamer Wert ließe bis 0,3 km/s übrig


def test_katalog_sicht_nimmt_die_beste_radialgeschwindigkeit(tmp_path):
    """Ohne Gaia-Wert: Spektroskopie-Wert, und die 3D-Bewegung ist dieselbe, als hätte Gaia ihn gemessen."""
    from test_galaxis import bj_kachel, konfig_mit_tmp, schicht
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    g = GalaxisDienst(k)
    roh = bj_kachel(30, seed=3).reset_index(drop=True)
    roh["parallax_error"] = 0.05
    roh.loc[0, "radial_velocity"] = np.nan          # Gaia ohne Wert -> Spektroskopie füllt
    roh.loc[1, "radial_velocity"] = 12.0            # Gaia mit Wert, Fehler 2 km/s -> APOGEE (0,1) ist genauer
    roh.loc[2, "radial_velocity"] = 15.0            # Gaia mit Wert, Fehler unbekannt -> Gaia bleibt
    roh["radial_velocity_error"] = np.nan
    roh.loc[1, "radial_velocity_error"] = 2.0
    g.kataloge["dr3"].speichere_kachel("nah", 0, bereite_kachel_auf(roh, schicht(k, "nah"), 8178.0))
    ids = [int(roh.loc[i, "source_id"]) for i in range(3)]
    g._spektren_roh = [pd.DataFrame({"source_id": ids, "rv": [-33.0, 11.0, 50.0], "rv_fehler": [0.2, 0.1, 0.1],
                                     "quelle": "apogee_dr17"}), pd.DataFrame(columns=spektren.SPALTEN)]
    g._aktualisiere_rv("dr3")
    kat = g.kataloge["dr3"]
    assert kat.rv_spektro_info()["im_katalog"] == 3 and kat.rv_spektro_info()["neu_ohne_gaia"] == 1
    s0, s1, s2 = (kat.stern(i) for i in ids)
    assert s0["radial_velocity"] == -33.0 and s0["rv_quelle"] == "apogee_dr17" and np.isnan(s0["rv_gaia"])
    assert s1["radial_velocity"] == 11.0 and s1["rv_quelle"] == "apogee_dr17" and s1["rv_gaia"] == 12.0
    assert s2["radial_velocity"] == 15.0 and s2["rv_quelle"] == "gaia"
    # 3D-Bewegung wie direkt mit dem neuen Wert gerechnet
    for s, rv in ((s0, -33.0), (s1, 11.0)):
        erwartet = raumgeschwindigkeit_galaktisch(s["ra"], s["dec"], s["pmra"], s["pmdec"], rv, 1000.0 / s["distanz_pc"])
        assert [s["vx"], s["vy"], s["vz"]] == pytest.approx([float(v) for v in erwartet], abs=1e-3)
    # Der Filter "nur mit Radialgeschwindigkeit" zählt den ergänzten Stern mit
    assert kat.anzahl({"nur_mit_rv": True}) == int(roh["radial_velocity"].notna().sum()) + 1


def test_vizier_stoerung_nimmt_die_aeltere_datei(tmp_path, monkeypatch):
    """Serverstart am 15.12.2026: VizieR war gestört, und die vorhandenen Dateien (noch ohne fe_h) blieben ungenutzt."""
    from types import SimpleNamespace

    from scanner import archiv
    from webapp.galaxis import GalaxisDienst
    ordner = tmp_path / "spektren"
    ordner.mkdir()
    pd.DataFrame({"source_id": [5], "rv": [1.0], "rv_fehler": [0.1], "quelle": ["a"]}).to_parquet(ordner / "a.parquet")

    def gestoert(*_):
        raise RuntimeError("HTTPError")
    monkeypatch.setattr(archiv, "lade_vizier_spalten", gestoert)
    kataloge = [{"name": n, "quelle": n, "id": "i", "rv": "r", "fehler": "e"} for n in ("a", "b")]      # b: keine alte Datei
    leer = SimpleNamespace(hat_daten=lambda: False)
    g = SimpleNamespace(konfig={"spektren": {"aktiv": True, "neu_laden_tage": 90, "kataloge": kataloge}}, kataloge={"dr4": leer},
                        g={"katalog_ordner": str(tmp_path / "katalog"), "vizier_spiegel": []})
    GalaxisDienst._lade_spektren(g)
    assert len(g._spektren_roh) == 1 and g._spektren_roh[0]["rv"].tolist() == [1.0] and g._spektren_roh[0]["fe_h"].isna().all()
    assert set(g.spektren_status["fehler"]) == {"a", "b"}                     # die Störung bleibt sichtbar


def test_nach_einer_stoerung_wird_es_noch_einmal_versucht(tmp_path, monkeypatch):
    import time
    from types import SimpleNamespace

    from scanner import archiv
    from webapp.galaxis import GalaxisDienst
    versuche = []

    def erst_gestoert(*_):
        versuche.append(1)
        if len(versuche) == 1:
            raise RuntimeError("HTTPError")
        return pd.DataFrame({"i": ["5"], "r": ["1.0"], "e": ["0.1"]})
    monkeypatch.setattr(archiv, "lade_vizier_spalten", erst_gestoert)
    g = SimpleNamespace(konfig={"spektren": {"aktiv": True, "neu_laden_tage": 90, "erneut_nach_min": 0.002, "kataloge": [
        {"name": "a", "quelle": "a", "id": "i", "rv": "r", "fehler": "e", "max_fehler_kms": 5.0}]}},
        kataloge={"dr4": SimpleNamespace(hat_daten=lambda: False)}, g={"katalog_ordner": str(tmp_path / "katalog"), "vizier_spiegel": []})
    g._lade_spektren = lambda: GalaxisDienst._lade_spektren(g)
    g._lade_spektren()
    assert g.spektren_status["fehler"]
    ende = time.time() + 10
    while (len(versuche) < 2 or g.spektren_status.get("fehler") != {}) and time.time() < ende:
        time.sleep(0.02)
    assert g.spektren_status == {"status": "fertig", "fehler": {}} and g._spektren_roh[0]["source_id"].tolist() == [5]
    time.sleep(0.3)
    assert len(versuche) == 2                                                 # geklappt: keine weiteren Versuche


def test_metallgehalt_nur_aus_guten_spektren():
    import numpy as np
    import pandas as pd

    from scanner import spektren
    roh = pd.DataFrame({"id": ["11", "12", "13"], "rv": ["1", "2", "3"], "e": ["0.1"] * 3, "[Fe/H]": ["-1.5", "0.1", "0.2"],
                        "e_[Fe/H]": ["0.02", "0.5", "0.02"], "flag": ["0", "0", "32"]})
    k = {"id": "id", "rv": "rv", "fehler": "e", "max_fehler_kms": 5, "name": "a", "metall": "[Fe/H]", "metall_fehler": "e_[Fe/H]",
         "metall_flaggen": ["flag"]}
    df = spektren.vereinheitliche(roh, k).set_index("source_id")["fe_h"]
    assert df[11] == -1.5 and np.isnan(df[12]) and np.isnan(df[13])
    ohne = spektren.vereinheitliche(roh.assign(e="0.05"), {**k, "name": "b", "metall": ""})        # genauer, aber ohne Metallgehalt
    beide = spektren.kombiniere([spektren.vereinheitliche(roh, k), ohne], {}).set_index("source_id")
    assert beide.loc[11, "quelle"] == "b" and beide.loc[11, "fe_h"] == -1.5
