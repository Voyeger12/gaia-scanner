"""Tests der Kandidaten-Prüfung (Regeln + Prüfliste + API), ohne Internet."""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from scanner import pruefung  # noqa: E402
from scanner.konfiguration import lade_konfiguration  # noqa: E402


@pytest.fixture(scope="module")
def k():
    return lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")["pruefung"]


SAUBERER_STERN = {"b": 40.0, "hr_z": 0.3, "auf_hauptreihe": True, "ruwe": 1.0, "ph_qual": "AAAA",
                  "ks_m": 7.2, "w3mpro": 6.1, "tmass_ph_qual": "AAA"}   # Ks - W3 = 1,1 mag: echter Überschuss
SAUBERE_INFO = {"ext_flag": 0, "number_of_neighbours": 1, "angular_distance": 0.2,
                "w3mpro_error": 0.03, "w4mpro_error": 0.08, "helle_nachbarn": [],
                "classprob_dsc_combmod_galaxy": 0.0, "classprob_dsc_combmod_quasar": 0.0,
                "in_galaxy_candidates": False, "phot_variable_flag": "NOT_AVAILABLE", "var_flag": "0000"}
SIMBAD_STERN = {"hauptname": "HD 1", "objekttyp": "*"}


def urteil(w=SAUBERER_STERN, info=SAUBERE_INFO, simbad=SIMBAD_STERN, k_=None):
    checks = pruefung.lokale_pruefungen(w, k_) + pruefung.archiv_pruefungen(info, simbad, k_)
    return pruefung.gesamturteil(checks), {c["id"]: c for c in checks}


def test_sauberer_kandidat_ist_ungeklaert(k):
    u, c = urteil(k_=k)
    assert u["kategorie"] == "ungeklaert"
    assert "NICHT außerirdisch" in u["text"]["de"] and "NOT mean alien" in u["text"]["en"]                 # nie übertreiben
    assert all(x["stufe"] == "ok" for x in c.values())


def test_ausgedehnte_wise_quelle_ist_artefakt(k):
    u, c = urteil(info={**SAUBERE_INFO, "ext_flag": 1}, k_=k)
    assert u["kategorie"] == "wahrscheinlich_artefakt" and c["wise_ausgedehnt"]["stufe"] == "warnung"


def test_junger_stern_ist_natuerlich(k):
    u, c = urteil(simbad={"hauptname": "V* XY Tau", "objekttyp": "TT*"}, k_=k)
    assert u["kategorie"] == "wahrscheinlich_natuerlich"
    assert "T-Tauri" in c["simbad"]["text"]["de"] and "T Tauri" in c["simbad"]["text"]["en"]


def test_galaxie_laut_simbad_ist_artefakt(k):
    u, _ = urteil(simbad={"hauptname": "2MASX J1", "objekttyp": "G"}, k_=k)
    assert u["kategorie"] == "wahrscheinlich_artefakt"       # eine Galaxie ist kein "natürlicher Stern"


def test_artefakt_hat_vorrang_vor_natuerlich(k):
    u, _ = urteil(info={**SAUBERE_INFO, "w3mpro_error": 0.5, "w4mpro_error": 0.6},
                  simbad={"hauptname": "X", "objekttyp": "YSO"}, k_=k)
    assert u["kategorie"] == "wahrscheinlich_artefakt"


def test_schwaches_signal_und_nachbarn(k):
    _, c = urteil(info={**SAUBERE_INFO, "w3mpro_error": 0.4, "w4mpro_error": 0.5}, k_=k)
    assert c["wise_signal"]["stufe"] == "warnung"           # S/N ≈ 2,7 und 2,2
    _, c = urteil(info={**SAUBERE_INFO, "helle_nachbarn": [{"g": 9.5, "abstand": 6.2}]}, k_=k)
    assert c["nachbarn"]["stufe"] == "warnung" and "6.2″" in c["nachbarn"]["text"]["de"]


def test_mehrdeutige_zuordnung_und_gaia_galaxie(k):
    _, c = urteil(info={**SAUBERE_INFO, "number_of_neighbours": 3}, k_=k)
    assert c["wise_zuordnung"]["stufe"] == "warnung"
    _, c = urteil(info={**SAUBERE_INFO, "classprob_dsc_combmod_galaxy": 0.8}, k_=k)
    assert c["gaia_klasse"]["stufe"] == "warnung"


def test_ohne_archivdaten_unvollstaendig(k):
    u, c = urteil(info=None, simbad=None, k_=k)
    assert u["kategorie"] == "unvollstaendig"
    assert c["simbad"]["stufe"] == "unbekannt"


def test_lokale_hinweise(k):
    _, c = urteil(w={**SAUBERER_STERN, "b": 3.0, "ruwe": 2.5, "hr_z": -2.0}, k_=k)
    assert c["ebene"]["stufe"] == "hinweis"
    assert c["doppelstern"]["stufe"] == "hinweis"
    assert "jung" in c["entwicklung"]["text"]["de"]


def test_veraenderlich(k):
    _, c = urteil(info={**SAUBERE_INFO, "phot_variable_flag": "VARIABLE"}, k_=k)
    assert c["variabel"]["stufe"] == "hinweis" and "Gaia" in c["variabel"]["text"]["de"]


# ---------------------------------------------------------------- Archiv-Teil (ohne Internet)
def test_pruef_abfragen_und_auswertung(k):
    import pandas as pd
    from scanner import archiv
    konfig = lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")
    haupt, nachbarn = archiv.baue_pruef_abfragen([5853498713190525696, 42], konfig["abfrage"], k)
    assert "IN (5853498713190525696, 42)" in haupt and "ext_flag" in haupt
    assert "CONTAINS(POINT(n.ra, n.dec), CIRCLE(c.ra, c.dec, 0.00416667))" in nachbarn   # 15″
    infos = archiv.fasse_pruef_infos(
        pd.DataFrame({"source_id": [42], "ext_flag": [1], "var_flag": [b"00n6"], "w3mpro_error": [float("nan")]}),
        pd.DataFrame({"ziel": [42, 42], "nachbar": [7, 8], "g": [9.0, 8.0], "abstand": [9.5, 3.1]}))
    i = infos[42]
    assert i["ext_flag"] == 1 and i["var_flag"] == "00n6" and i["w3mpro_error"] is None
    assert [n["abstand"] for n in i["helle_nachbarn"]] == [3.1, 9.5]            # nächster zuerst


# ---------------------------------------------------------------- Prüfliste + Prüflauf
def warte(bedingung, max_s=30):
    ende = time.time() + max_s
    while time.time() < ende:
        if bedingung():
            return
        time.sleep(0.05)
    raise TimeoutError


def test_pruefliste_speichert_dauerhaft(tmp_path):
    from webapp.pruefliste import Pruefliste
    liste = Pruefliste(tmp_path / "p.sqlite")
    eintrag = {"source_id": "123", "dr3_id": "123", "release": "dr3", "demo": False,
               "detektoren": ["infrarot_ueberschuss"], "werte": {"b": 30.0}}
    assert liste.hinzufuegen(eintrag) is True
    assert liste.hinzufuegen(eintrag) is False                     # kein Doppeleintrag
    liste.aendere("123", status="ungeklaert", notiz="In ESASky ansehen")
    neu = Pruefliste(tmp_path / "p.sqlite")                       # wie nach einem Neustart
    k = neu.hole("123")
    assert k["status"] == "ungeklaert" and k["notiz"] == "In ESASky ansehen" and k["werte"]["b"] == 30.0
    with pytest.raises(ValueError):
        neu.aendere("123", status="ausserirdisch")
    with pytest.raises(KeyError):
        neu.aendere("999", status="offen")
    assert "In ESASky ansehen" in neu.export_csv()
    neu.loesche("123")
    assert neu.liste() == []


def test_export_enthaelt_keine_formeln(tmp_path):
    """Eine Tabellenkalkulation führt Zellen aus, die mit = + - @ beginnen. Notizen und Namen sind Text; Zahlen bleiben Zahlen."""
    import csv
    import io

    from webapp.pruefliste import Pruefliste
    liste = Pruefliste(tmp_path / "p.sqlite")
    boese = ['=HYPERLINK("http://x","y")', "+1+1", "-2+3", "@SUM(A1)", "\t=1+1", "\r=1+1", "harmlos = gut"]
    for i, text in enumerate(boese):
        liste.hinzufuegen({"source_id": str(i), "name": text, "detektoren": [], "werte": {"dec": -12.5}})
        liste.aendere(str(i), notiz=text)
    zeilen = {z["source_id"]: z for z in csv.DictReader(io.StringIO(liste.export_csv(), newline=""))}
    for i, text in enumerate(boese[:-1]):
        assert zeilen[str(i)]["notiz"] == zeilen[str(i)]["name"] == "'" + text                   # das Hochkomma heißt überall: Text
    assert zeilen["6"]["notiz"] == "harmlos = gut" and float(zeilen["0"]["dec"]) == -12.5


def test_prueflauf_mit_archiv_und_demo(tmp_path, monkeypatch):
    from scanner import archiv
    from webapp.pruefliste import PruefDienst, Pruefliste
    konfig = lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")
    aufrufe = []

    def ersatz_infos(ids, ka, k):
        aufrufe.append(list(ids))
        return {7: {**SAUBERE_INFO, "ext_flag": 2}}                # Stern 7: ausgedehnte WISE-Quelle

    monkeypatch.setattr(archiv, "lade_pruef_infos", ersatz_infos)
    monkeypatch.setattr(archiv, "frage_sesame", lambda name, k: {"hauptname": "HD 7", "objekttyp": "*"})
    liste = Pruefliste(tmp_path / "p.sqlite")
    liste.hinzufuegen({"source_id": "7", "dr3_id": "7", "release": "dr3", "demo": False, "werte": SAUBERER_STERN})
    liste.hinzufuegen({"source_id": "8", "dr3_id": "8", "release": "dr3", "demo": True, "werte": SAUBERER_STERN})
    dienst = PruefDienst(konfig, liste)
    dienst.starte()
    warte(lambda: not dienst.zustand["laeuft"])
    assert aufrufe == [[7]]                                         # nur echte Sterne, EINE Abfrage
    echt, demo = liste.hole("7"), liste.hole("8")
    assert echt["pruefung"]["urteil"]["kategorie"] == "wahrscheinlich_artefakt" and echt["name"] == "HD 7"
    assert demo["pruefung"]["urteil"]["kategorie"] == "unvollstaendig" and "Demo" in demo["pruefung"]["hinweis"]
    dienst.starte()                                                 # alles geprüft -> nichts zu tun
    assert dienst.zustand["gesamt"] == 0


def test_prueflauf_archiv_ausfall(tmp_path, monkeypatch):
    from scanner import archiv
    from webapp.pruefliste import PruefDienst, Pruefliste

    def kaputt(*a, **kw):
        raise RuntimeError("Archiv überlastet (Test)")
    monkeypatch.setattr(archiv, "lade_pruef_infos", kaputt)
    monkeypatch.setattr(archiv, "frage_sesame", kaputt)
    liste = Pruefliste(tmp_path / "p.sqlite")
    liste.hinzufuegen({"source_id": "7", "dr3_id": "7", "release": "dr3", "demo": False, "werte": SAUBERER_STERN})
    dienst = PruefDienst(lade_konfiguration(PROJEKT / "konfiguration" / "config.toml"), liste)
    dienst.starte()
    warte(lambda: not dienst.zustand["laeuft"])
    p = liste.hole("7")["pruefung"]
    assert p["urteil"]["kategorie"] == "unvollstaendig"            # ehrlich: nicht "ungeklärt"
    assert "nicht erreichbar" in dienst.zustand_lokal()["meldung"]


def test_kandidaten_api_mit_demo_galaxis(tmp_path):
    from fastapi.testclient import TestClient

    from tests.test_galaxis import hole_sterne, konfig_mit_tmp
    from webapp.server import erstelle_app
    datei = konfig_mit_tmp(tmp_path)
    text = datei.read_text(encoding="utf-8").replace(
        'datenbank             = "daten/pruefliste.sqlite"', f'datenbank = "{(tmp_path / "p.sqlite").as_posix()}"')
    datei.write_text(text, encoding="utf-8")
    client = TestClient(erstelle_app(str(datei)), base_url="http://localhost")
    client.post("/api/galaxis/demo")
    warte(lambda: client.get("/api/galaxis/status").json()["demo_status"] != "laeuft", 180)
    _, s = hole_sterne(client, {"flags_maske": 1})                # Infrarot-Treffer der Demo-Galaxis
    ids = [str(int(i)) for i in s["id"][:3]]
    antwort = client.post("/api/kandidaten", json={"eintraege": [
        {"source_id": i, "quelle": "galaxis", "katalog": "demo"} for i in ids]}).json()
    assert antwort["neu"] == 3 and not antwort["fehler"]
    k = client.get("/api/kandidaten").json()["kandidaten"]
    assert {x["source_id"] for x in k} == set(ids) and all(x["demo"] for x in k)
    assert all("infrarot_ueberschuss" in x["detektoren"] for x in k)
    assert client.patch(f"/api/kandidaten/{ids[0]}", json={"status": "artefakt", "notiz": "Test"}).json()["status"] == "artefakt"
    assert client.patch(f"/api/kandidaten/{ids[0]}", json={"status": "quatsch"}).status_code == 422
    assert client.post("/api/kandidaten", json={"eintraege": [{"source_id": "1; DROP", "quelle": "galaxis"}]}).status_code == 422
    client.post("/api/kandidaten/pruefen", json={})
    warte(lambda: not client.get("/api/kandidaten").json()["pruefung"]["laeuft"])
    k = client.get("/api/kandidaten").json()["kandidaten"]
    assert all(x["pruefung"]["urteil"]["kategorie"] == "unvollstaendig" for x in k)   # Demo: kein Archiv
    assert "Test" in client.get("/api/kandidaten/export").text


def test_ks_gegenprobe(k):
    """2MASS: Überschuss nur gegenüber W1, nicht gegenüber Ks -> Hinweis auf W1-Problem."""
    _, c = urteil(w={**SAUBERER_STERN, "ks_m": 6.3, "w3mpro": 6.1}, k_=k)          # Ks - W3 = 0,2
    assert c["ks_gegenprobe"]["stufe"] == "hinweis" and "W1" in c["ks_gegenprobe"]["text"]["de"]
    _, c = urteil(k_=k)
    assert c["ks_gegenprobe"]["stufe"] == "ok" and "bestätigt" in c["ks_gegenprobe"]["text"]["de"]
    _, c = urteil(w={**SAUBERER_STERN, "tmass_ph_qual": "AAU"}, k_=k)             # Ks nur Obergrenze
    assert c["ks_gegenprobe"]["stufe"] == "unbekannt"
    _, c = urteil(w={k_: v for k_, v in SAUBERER_STERN.items() if k_ != "ks_m"}, k_=k)
    assert c["ks_gegenprobe"]["stufe"] == "unbekannt"


def test_unglaubwuerdige_messung_ist_artefakt(k):
    mit = {**k, "min_vertrauen": 0.5}
    u, c = urteil(w={**SAUBERER_STERN, "fidelity": 0.05}, k_=mit)
    assert u["kategorie"] == "wahrscheinlich_artefakt" and c["vertrauen"]["stufe"] == "warnung"
    u, c = urteil(w={**SAUBERER_STERN, "fidelity": 0.99}, k_=mit)
    assert c["vertrauen"]["stufe"] == "ok" and u["kategorie"] == "ungeklaert"


def test_gespeicherte_pruefung_wechselt_die_sprache(k):
    from scanner import sprache
    checks = pruefung.lokale_pruefungen({"b": 3.0, "ruwe": 2.0, "hr_z": 0.1, "auf_hauptreihe": True}, k)
    ergebnis = {"checks": checks, "urteil": pruefung.gesamturteil(checks), "hinweis": None}
    de = pruefung.lokalisiere(ergebnis)
    marke = sprache.setze("en")
    try:
        en = pruefung.lokalisiere(ergebnis)
    finally:
        sprache.zuruecksetzen(marke)
    assert de["checks"][0]["titel"] == "Lage zur Milchstraßen-Ebene" and en["checks"][0]["titel"] == "Position relative to the Galactic plane"
    assert "Unexplained" in en["urteil"]["titel"] and isinstance(en["urteil"]["gruende"][0], str)
    alt = {"checks": [{"id": "x", "titel": "Alt", "art": "info", "stufe": "ok", "text": "nur deutsch"}], "urteil": None}
    assert pruefung.lokalisiere(alt)["checks"][0]["text"] == "nur deutsch"      # ältere Einträge bleiben lesbar


def test_pruefliste_schliesst_ihre_verbindungen(tmp_path, monkeypatch):
    """Jede Verbindung zur Datenbank wird nach dem Vorgang geschlossen (sonst bleibt die Datei unter Windows belegt)."""
    import sqlite3
    from webapp.pruefliste import Pruefliste
    offen = []
    echt = sqlite3.connect

    def merken(*a, **kw):
        db = echt(*a, **kw)
        offen.append(db)
        return db
    monkeypatch.setattr(sqlite3, "connect", merken)
    liste = Pruefliste(tmp_path / "liste.db")
    liste.hinzufuegen({"source_id": "1", "werte": {}})
    liste.aendere("1", status="artefakt", notiz="x")
    assert liste.hole("1")["status"] == "artefakt"
    for db in offen:                                   # geschlossene Verbindung -> jede Abfrage scheitert
        with pytest.raises(sqlite3.ProgrammingError):
            db.execute("SELECT 1")
