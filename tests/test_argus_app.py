"""Argus in der App: gleiche Rechnung wie PyTorch, richtige Ranglisten, ehrliche Antworten, wenn es kein Urteil gibt."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from argus import anwenden
from argus.anwenden import FRAGEN, ArgusPaket
from argus.merkmale import BEWERTET, MERKMALE, PAARE
from scanner import datenlage
from tests.test_webapp import PROJEKT, ohne_echte_daten
from webapp.galaxis_argus import stoerungen
from webapp.server import erstelle_app

REFERENZ = np.load(Path(__file__).with_name("argus_referenz.npz"))
NETZ = {k.split("/", 1)[1]: REFERENZ[k] for k in REFERENZ.files if k.startswith("netz/")}


def test_numpy_rechnet_wie_pytorch():
    r = REFERENZ
    gewicht, mitte, breite = anwenden.vorhersage(NETZ, r["x"], r["da"], r["zu"], r["fehler"])
    for ist, soll in ((gewicht, r["gewicht"]), (mitte, r["mitte"]), (breite, r["breite"])):
        assert np.abs(soll).max() > 0.1                                    # die Probe sagt auch etwas aus
        np.testing.assert_allclose(ist, soll, rtol=1e-9, atol=1e-9)
    n = len(BEWERTET)
    np.testing.assert_allclose(anwenden.auffaelligkeit(r["x"][:, :n], gewicht, mitte, breite), r["stark"], rtol=1e-7, atol=1e-7)
    np.testing.assert_allclose(anwenden.quantil(0.5, gewicht, mitte, breite), r["halb"], rtol=1e-7, atol=1e-7)


def test_verdeckter_wert_hat_keinen_einfluss_auf_seine_vorhersage():
    """Kein Leck: Was geprüft wird, darf die Erwartung nicht verschieben."""
    r = REFERENZ
    x = r["x"].copy()
    x[r["zu"]] += 7.0
    for a, b in zip(anwenden.vorhersage(NETZ, r["x"], r["da"], r["zu"], r["fehler"]), anwenden.vorhersage(NETZ, x, r["da"], r["zu"], r["fehler"]), strict=True):
        np.testing.assert_array_equal(a, b)
    da = r["da"].copy()
    da[r["zu"]] = ~da[r["zu"]]                                             # auch nicht, OB er gemessen wurde
    for a, b in zip(anwenden.vorhersage(NETZ, r["x"], r["da"], r["zu"], r["fehler"]), anwenden.vorhersage(NETZ, r["x"], da, r["zu"], r["fehler"]), strict=True):
        np.testing.assert_array_equal(a, b)


def test_merkmale_werden_richtig_zurueckgerechnet():
    assert anwenden.in_messwert("g_w3", 1.5, 10.0) == 8.5
    assert anwenden.in_messwert("lg_ruwe", 0.0, 10.0) == 1.0 and anwenden.in_messwert("lg_tempo", 2.0, 10.0) == 100.0
    assert anwenden.in_messwert("lg_rauschen", 0.0, 10.0) == 0.0 and anwenden.in_messwert("bp_rp", 0.8, 10.0) == 0.8


NUMMERN = [4_000_000_000_000_000_001 + i for i in range(6)]                 # 19 Stellen: als Kommazahl wären sie nicht mehr zu unterscheiden


def baue_paket(ordner: Path) -> ArgusPaket:
    """Kleines Datenpaket mit sechs Sternen: 0 ist bei Staub gemeldet (zu hell), 1 auch (zu schwach), 4 ist nicht beurteilbar, 5 ein Verwandter von 0."""
    ordner.mkdir(parents=True)
    n = len(NUMMERN)
    d = {"source_id": NUMMERN, "gruppe": np.array([0, 1, 2, 3, 4, 0], np.int32), "paar": np.zeros(n, np.uint8), "gemeldet": np.array([1, 1, 4, 0, 0, 0], np.uint8),
         "beurteilbar": np.array([31, 31, 30, 31, 0, 31], np.uint8), "grund": np.array([0, 0, 8, 0, 3, 0], np.uint8)}
    for f in FRAGEN:
        anteil = np.array([1e-5, 2e-5, 0.4, 0.5, np.nan, 0.6], np.float32)
        if f == "Staub":
            anteil[2] = np.nan
        reihe = np.argsort(np.where(np.isfinite(anteil), anteil, 9), kind="stable")
        platz = np.full(n, -1, np.int32)
        platz[reihe[:int(np.isfinite(anteil).sum())]] = np.arange(1, int(np.isfinite(anteil).sum()) + 1)
        d |= {f"anteil_{f.lower()}": anteil, f"platz_{f.lower()}": platz}
        if f != "Seltenheit":
            d[f"merkmal_{f.lower()}"] = np.where(np.isfinite(anteil), BEWERTET.index({"Staub": "g_w3", "Infrarot": "g_w1", "Licht": "bp_rp", "Bewegung": "lg_ruwe"}[f]), 255).astype(np.uint8)
            d[f"abweichung_{f.lower()}"] = np.array([-2, 1.5, 0.1, 0.1, np.nan, -0.1], np.float32)
    pd.DataFrame(d).to_parquet(ordner / "urteile.parquet", index=False)
    karte = np.zeros((n, 32), np.int8)
    karte[:, 0] = [0, 50, 3, 10, 100, 1]
    np.save(ordner / "karte.npy", karte)
    merkmale = len(anwenden.EINGABE)
    norm = {"norm_mitte": np.zeros(merkmale), "norm_breite": np.ones(merkmale)}
    np.savez(ordner / "modelle.npz", **{f"g0{x}/{k}": v for x in "ab" for k, v in (NETZ | norm).items()})
    zahlen = {f: {"gemeldet": 1, "beurteilbar": 5} for f in FRAGEN}
    (ordner / "meta.json").write_text(json.dumps({"version": "Argus 1.0", "gebaut": "2026-12-17", "sterne": n, "beurteilbar": 5, "max_pc": 250, "je_frage": zahlen, "guete": {},
                                                  "grund_bits": {"ohne_farbe": 1, "wenig_infrarot": 2, "begleitwerte": 4, "ohne_w3_w4": 8, "messlage": 16}, "karte": {"stufe": 0.5}}), encoding="utf-8")
    return ArgusPaket(ordner)


def stern(**anders) -> dict:
    return {**{"source_id": NUMMERN[0], "abs_g": 5.0, "phot_g_mean_mag": 10.0, "bp_rp": 0.9, "j_m": 8.8, "h_m": 8.5, "ks_m": 8.4, "w1mpro": 8.35, "w2mpro": 8.4, "w3mpro": 6.3, "w4mpro": 8.2, "ph_qual": "AABU", "ruwe": 1.0,
                   "astrometric_excess_noise": 0.0, "v_tan_kms": 10.0, "farbguete_c_stern": 0.01, "phot_g_mean_flux_over_error": 1000.0, "parallax_over_error": 100.0, "ir_nachbar_abstand": 30.0,
                   "wise_abstand": 0.1, "ext_flag": 0.0, "wise_mates": 0.0, "ipd_frac_multi_peak": 0.0, "ipd_gof_harmonic_amplitude": 0.02, "ks_msigcom": 0.02, "phot_bp_mean_flux_over_error": 300.0,
                   "phot_rp_mean_flux_over_error": 400.0, "w1mpro_error": 0.02, "w3mpro_error": 0.03, "w4mpro_error": 0.3, "cc_flags": "0000", "distanz_pc": 100.0, "x": 1.0, "y": 2.0, "z": 3.0, "flags": 0}, **anders}


def test_paket_findet_sterne_ueber_die_ganze_nummer(tmp_path):
    p = baue_paket(tmp_path / "argus")
    assert p.urteil(NUMMERN[3])["source_id"] == NUMMERN[3] and p.urteil(123) is None
    assert p.bits(np.array([NUMMERN[2], 7, NUMMERN[0], NUMMERN[3]], np.int64)).tolist() == [4, 0, 1, 0]
    assert p.rangliste("Staub", 10)["source_id"].tolist() == [NUMMERN[i] for i in (0, 1, 3, 5)]       # nicht beurteilbare fehlen
    with pytest.raises(ValueError):
        p.rangliste("staub; drop table", 5)


def test_aehnliche_sterne_ohne_sich_selbst_und_ohne_verwandte(tmp_path):
    ids, abstand, verglichen = baue_paket(tmp_path / "argus").aehnliche(NUMMERN[0], 3, stapel=4)
    assert ids.tolist() == [NUMMERN[2], NUMMERN[3], NUMMERN[1]] and verglichen == 5
    assert abstand.tolist() == pytest.approx([1.5, 5.0, 25.0])


def test_begruendung_und_rangliste_nennen_dieselbe_abweichung(tmp_path):
    """Die Liste rechnet für viele Sterne auf einmal, die Infotafel für einen. Beide müssen dasselbe sagen."""
    from argus.merkmale import berechne, messfehler
    p = baue_paket(tmp_path / "argus")
    sterne = pd.DataFrame([stern(), stern(w3mpro=9.0, phot_g_mean_mag=11.0), stern(ruwe=2.0)])
    m, f = berechne(sterne), messfehler(sterne)
    for frage, name in (("Staub", "g_w3"), ("Bewegung", "lg_ruwe"), ("Licht", "bp_rp")):
        viele = p.abweichung(0, m, f, np.full(3, BEWERTET.index(name)), stapel=2)
        for i in range(3):
            b = p.begruende(sterne.iloc[[i]], {"paar": 0, **{f"merkmal_{x.lower()}": BEWERTET.index(name) for x in FRAGEN[:4]}})[frage]
            assert b["merkmal"] == name and viele[i] == pytest.approx(b["gemessen"] - b["erwartet"], rel=1e-6, abs=1e-6)
            assert b["von"] <= b["erwartet"] <= b["bis"] and BEWERTET.index(name) in [BEWERTET.index(v) for v in b["verdeckt"]]
    assert p.begruende(sterne.iloc[[0]], {"paar": 0, **{f"merkmal_{x.lower()}": 255 for x in FRAGEN[:4]}}) == {}


def test_stoerungen_nur_bei_echten_hinweisen():
    assert stoerungen(stern()) == []
    assert stoerungen(stern(ext_flag=1.0, ir_nachbar_abstand=8.0, cc_flags="00d0")) == ["ausgedehnt", "nachbar", "wise_stoerung"]
    assert stoerungen(stern(cc_flags="d000", ir_nachbar_abstand=np.nan, ext_flag=None)) == []      # Störung nur bei W1: sagt nichts über Staub
    assert stoerungen({}) == []


@pytest.fixture()
def app_mit_argus(tmp_path, monkeypatch):
    (tmp_path / "config.toml").write_text(ohne_echte_daten((PROJEKT / "konfiguration" / "config.toml").read_text(encoding="utf-8"), tmp_path), encoding="utf-8")
    baue_paket(tmp_path / "daten" / "argus_app")
    app = erstelle_app(str(tmp_path / "config.toml"))
    g = app.state.galaxis
    sterne = {NUMMERN[0]: stern(flags=0), NUMMERN[1]: stern(source_id=NUMMERN[1], flags=1, w3mpro=9.9), NUMMERN[2]: stern(source_id=NUMMERN[2], ph_qual="AAUU"),
              NUMMERN[3]: stern(source_id=NUMMERN[3], flags=32, ext_flag=1.0), NUMMERN[4]: stern(source_id=NUMMERN[4], bp_rp=np.nan), 77: stern(source_id=77, distanz_pc=900.0), 78: stern(source_id=78)}
    monkeypatch.setattr(g.kataloge["dr4"], "stern", lambda i: sterne.get(int(i)))
    monkeypatch.setattr(g, "_sterne_mit", lambda ids: pd.DataFrame([sterne[int(i)] for i in ids if int(i) in sterne]))
    # Der Katalog ist hier durch einzelne Sterne ersetzt; seine Datenlage prüft tests/test_datenlage.py
    monkeypatch.setattr(g, "datenlage", lambda quelle, gebiet=None, bewertung_noetig=False: datenlage.feststellen([]))
    return TestClient(app, base_url="http://localhost")


def test_rangliste_filtert_und_behaelt_die_plaetze(app_mit_argus):
    hole = lambda **p: app_mit_argus.get("/api/argus/rangliste", params={"frage": "Staub", **p}).json()
    alle = hole()
    assert [s["platz"] for s in alle["sterne"]] == [1, 2, 3] and alle["sterne"][0]["source_id"] == str(NUMMERN[0])
    assert [s["gemeldet"] for s in alle["sterne"]] == [True, True, False]
    assert [s["source_id"] for s in hole(nur_neue=True)["sterne"]] == [str(NUMMERN[0])]           # auch „Herkunft offen“ zählt als schon gemeldet
    assert [s["platz"] for s in hole(nur_heller=True)["sterne"]] == [1]                           # Stern 2 ist bei W3 schwächer als erwartet: kein Staub
    assert [s["platz"] for s in hole(ohne_stoerung=True)["sterne"]] == [1, 2]
    assert hole(anzahl=1)["passend"] == 3 and len(hole(anzahl=1)["sterne"]) == 1
    assert app_mit_argus.get("/api/argus/rangliste", params={"frage": "Quatsch"}).status_code == 422


def test_urteil_sagt_ehrlich_wenn_es_keins_gibt(app_mit_argus):
    hole = lambda i, q="dr4": app_mit_argus.get(f"/api/argus/stern/{i}", params={"quelle": q}).json()
    gut = hole(NUMMERN[0])
    assert gut["beurteilt"] and [f["id"] for f in gut["fragen"]] == list(FRAGEN) and gut["fragen"][0]["gemeldet"] and gut["fragen"][0]["begruendung"]["merkmal"] == "g_w3"
    assert gut["fragen"][4]["begruendung"] is None
    teils = hole(NUMMERN[2])
    assert teils["beurteilt"] and not teils["fragen"][0]["beurteilbar"] and teils["fragen"][0]["anteil"] is None and teils["gruende"] == ["ohne_w3_w4"]
    assert hole(NUMMERN[4])["beurteilt"] is False and hole(NUMMERN[4])["gruende"] == ["ohne_farbe", "wenig_infrarot"]
    assert hole(77)["gruende"] == ["zu_weit"] and hole(78)["gruende"] == ["nicht_im_paket"]
    assert hole(NUMMERN[0], "demo") == {"vorhanden": True, "beurteilt": False, "gruende": ["demo"], "fragen": [], "stoerungen": []}
    assert app_mit_argus.get("/api/argus/stern/5").status_code == 404
    assert [s["source_id"] for s in app_mit_argus.get(f"/api/argus/aehnliche/{NUMMERN[0]}").json()["sterne"]] == [str(NUMMERN[i]) for i in (2, 3, 1, 4)]
    assert app_mit_argus.get("/api/argus/aehnliche/5").status_code == 404


def test_karte_bekommt_meldungen_nur_fuer_echte_sterne(app_mit_argus):
    g, ids = app_mit_argus.app.state.galaxis, np.array([NUMMERN[0], 5, NUMMERN[2]], np.int64)
    assert g.argus_bits("dr4", ids).tolist() == [1, 0, 4] and g.argus_bits("demo", ids).tolist() == [0, 0, 0]
    s = app_mit_argus.get("/api/argus").json()
    assert s["vorhanden"] and [f["bit"] for f in s["fragen"]] == [1, 2, 4, 8, 16]


def test_ohne_datenpaket_laeuft_die_app_weiter(tmp_path):
    (tmp_path / "config.toml").write_text(ohne_echte_daten((PROJEKT / "konfiguration" / "config.toml").read_text(encoding="utf-8"), tmp_path), encoding="utf-8")
    c = TestClient(erstelle_app(str(tmp_path / "config.toml")), base_url="http://localhost")
    assert c.get("/api/argus").json() == {"vorhanden": False} and c.get("/api/argus/stern/1").json() == {"vorhanden": False}
    for adresse in ("/api/argus/rangliste?frage=Staub", "/api/argus/aehnliche/1"):
        antwort = c.get(adresse)
        assert antwort.status_code == 422 and "nicht installiert" in antwort.json()["detail"]
    assert "not installed" in c.get("/api/argus/aehnliche/1?lang=en").json()["detail"]


def test_fragen_und_gruende_passen_zu_paket_und_oberflaeche():
    from argus import merkmale, paket
    assert paket.FRAGEN == FRAGEN == (*merkmale.FRAGEN, "Seltenheit")
    ts = (PROJEKT / "webapp" / "frontend" / "src" / "argus.ts").read_text(encoding="utf-8")
    for name in (*FRAGEN, *paket.GRUND, *BEWERTET):
        assert f"{name}:" in ts, name                                      # sonst bliebe der Text in der Oberfläche leer
    assert len(PAARE) == 26 and len(MERKMALE) - len(merkmale.FREMDLICHT) == len(anwenden.EINGABE)
