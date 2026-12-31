"""Datenlage: Kein Ergebnis darf still auf fehlenden, beschädigten oder ungeprüften Daten beruhen (scanner/datenlage.py)."""

from __future__ import annotations

import errno
import io
import json
import time
import zipfile

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from scanner import bericht, dateien, datenlage, detektoren, kacheln
from scanner.demo_daten import erzeuge_demo_daten
from scanner.katalog import Katalog
from scanner.konfiguration import lade_konfiguration
from scanner.pipeline import analysiere
from tests.test_galaxis import konfig_mit_tmp
from webapp.server import erstelle_app

STUFE = 2


def warte(bedingung, max_s=60):
    ende = time.time() + max_s
    while time.time() < ende:
        if bedingung():
            return
        time.sleep(0.05)
    raise TimeoutError


@pytest.fixture(scope="module")
def app(tmp_path_factory):
    """App mit künstlicher, ausgewerteter Galaxis."""
    app = erstelle_app(str(konfig_mit_tmp(tmp_path_factory.mktemp("lage"))))
    dienst = app.state.galaxis
    dienst._baue_demo()
    assert dienst.demo_status == "fertig"
    return app


@pytest.fixture
def demo(app):
    """(Client, Dienst, Katalog); danach sind alle Dateien wieder heil."""
    dienst = app.state.galaxis
    kat = dienst.katalog("demo")
    vorher = {p: p.read_bytes() for p in [*kat.ordner.glob("*/kachel_*.parquet"), *kat.ordner.glob("flags.*")]}
    yield TestClient(app, base_url="http://localhost", raise_server_exceptions=False), dienst, kat
    warte(lambda: not dienst._auswerte_sperre.locked())
    for p, inhalt in vorher.items():
        p.write_bytes(inhalt)
    dienst._heilung.clear()


def stern(kat, wo="TRUE"):
    return str(int(kat._df(f"SELECT source_id FROM sterne WHERE schicht = 'nah' AND distanz_pc < 60 AND {wo} ORDER BY distanz_pc LIMIT 1")["source_id"].iloc[0]))


def ohne_heilung(dienst, monkeypatch):
    monkeypatch.setattr(dienst, "_heile_auswertung", lambda q: False)


# ---------------------------------------------------------------- die drei Zustände
def test_drei_zustaende_und_unbekannte_auswirkung():
    leicht = datenlage.grund("x", "Etwas fehlt.", "Something is missing.")
    schwer = datenlage.grund("y", "Alles fehlt.", "All is missing.", {"de": "Folge.", "en": "Effect."}, wesentlich=True)
    assert [datenlage.feststellen(g)["zustand"] for g in ([], [leicht], [leicht, schwer])] == ["vollstaendig", "unvollstaendig", "nicht_auswertbar"]
    assert not leicht["auswirkung_bekannt"] and "Auswirkung unbekannt" in datenlage.als_text(datenlage.feststellen([leicht]))
    with pytest.raises(datenlage.NichtAuswertbar, match="Alles fehlt"):
        datenlage.verlange_auswertbar(datenlage.feststellen([schwer]))


def test_vollstaendig_wenn_alles_da_ist(demo):
    client, _, kat = demo
    r = client.get(f"/api/galaxis/mitbeweger/{stern(kat)}?quelle=demo").json()
    assert r["datenlage"]["zustand"] == "vollstaendig" and r["datenlage"]["gruende"] == []
    assert kat.auswertung()["datenlage"]["zustand"] == "vollstaendig"


# ---------------------------------------------------------------- fehlende Kacheln: nur, wo sie das Ergebnis betreffen
def test_fehlende_kachel_zaehlt_nur_im_suchgebiet(tmp_path):
    """Echte Himmelskacheln: Mitten in Kachel 17 fehlt sie, auf der Gegenseite des Himmels ist die Suche vollständig."""
    from astropy import units as u
    from astropy.coordinates import SkyCoord
    from astropy_healpix import HEALPix
    kat = Katalog(tmp_path, [{"name": "nah", "titel": "Nah", "reichweite_pc": 250}])
    n = kacheln.anzahl_kacheln(STUFE)
    for nr in set(range(n)) - {17}:
        dateien.schreibe_tabelle(pd.DataFrame({"source_id": [nr]}), kat.kachel_datei("nah", nr))
    lon, lat = HEALPix(nside=2 ** STUFE, order="nested").healpix_to_lonlat([17])
    ort = SkyCoord(lon, lat, distance=100 * u.pc).galactic.cartesian.xyz.to_value(u.pc)[:, 0]

    def fehlend(mitte, radius):
        return [g["kacheln"] for g in kat.datenlage(STUFE, (mitte, radius))["gruende"] if g["art"] == "kachel_fehlt"]
    assert fehlend(ort, 10.0) == [[17]] and fehlend(-ort, 10.0) == []
    assert fehlend(-ort / 20, 10.0) == [[17]]                       # die Sonne liegt im Suchgebiet: alle Richtungen zählen
    assert [g["art"] for g in kat.datenlage(STUFE, (ort * 2.45, 10.0))["gruende"]][:2] == ["kachel_fehlt", "nur_stichprobe"]
    kat.kachel_datei("nah", 3).write_bytes(b"kaputt")
    ganz = {g["art"]: g["kacheln"] for g in kat.datenlage(STUFE)["gruende"] if "kacheln" in g}
    assert ganz == {"kachel_beschaedigt": [3], "kachel_fehlt": [17]}                # beschädigt und nicht geladen sind zweierlei


def test_beschaedigte_kachel_steht_an_jedem_ergebnis(demo, monkeypatch):
    client, dienst, kat = demo
    ohne_heilung(dienst, monkeypatch)
    sid = stern(kat)
    andere = next(k for k in sorted(kat.vorhandene_kacheln("nah")) if int(sid) not in set(pd.read_parquet(kat.kachel_datei("nah", k))["source_id"]))
    kat.kachel_datei("nah", andere).write_bytes(b"kaputt")
    for r in (client.get(f"/api/galaxis/mitbeweger/{sid}?quelle=demo").json(), client.get("/api/galaxis/status").json()["kataloge"]["demo"]):
        assert r["datenlage"]["zustand"] == "unvollstaendig" and "beschädigte Kachel" in r["datenlage"]["gruende"][0]["text"]
        assert "zu klein" in r["datenlage"]["gruende"][0]["auswirkung"]
    # Eine Bahn hängt nur am Stern selbst und bleibt uneingeschränkt
    assert client.get(f"/api/galaxis/bahn/{stern(kat, 'radial_velocity IS NOT NULL AND NOT isnan(radial_velocity)')}?quelle=demo").status_code == 200


def test_ergebnis_behaelt_seinen_zustand_und_wird_nach_der_reparatur_neu_gesucht(demo, monkeypatch):
    client, dienst, kat = demo
    ohne_heilung(dienst, monkeypatch)
    sid = stern(kat)
    weg = f"/api/galaxis/haufen/{sid}?quelle=demo&radius=20"

    def suche():
        warte(lambda: client.get(weg).json()["status"] != "rechnet")
        return client.get(weg).json()
    datei = next(kat.kachel_datei("nah", k) for k in sorted(kat.vorhandene_kacheln("nah")) if int(sid) not in set(pd.read_parquet(kat.kachel_datei("nah", k))["source_id"]))
    heil = datei.read_bytes()
    datei.write_bytes(b"kaputt")
    assert suche()["datenlage"]["zustand"] == "unvollstaendig"
    gespeichert = {p: p.read_text(encoding="utf-8") for p in (kat.ordner / "haufen").glob("*.json")}
    datei.write_bytes(heil)
    assert suche()["datenlage"]["zustand"] == "vollstaendig"
    for p, text in gespeichert.items():                   # der historische Bericht bleibt, wie er war – in beiden Sprachen lesbar
        assert p.read_text(encoding="utf-8") == text
    alt = [json.loads(t) for t in gespeichert.values() if json.loads(t)["datenlage"]["zustand"] == "unvollstaendig"]
    assert alt and set(alt[0]["datenlage"]["gruende"][0]["text"]) == {"de", "en"}


# ---------------------------------------------------------------- Bewertung der Messungen fehlt: kontrollierter Abbruch
@pytest.mark.parametrize("schaden", [lambda o: (o / "flags.parquet").write_bytes(b"kaputt"), lambda o: (o / "flags.json").write_text("{", encoding="utf-8"),
                                     lambda o: (o / "flags.json").write_text((o / "flags.json").read_text(encoding="utf-8").replace('"flags_sha256": "', '"flags_sha256": "0'), encoding="utf-8")],
                         ids=["Tabelle", "Beschreibung", "passen nicht zusammen"])
def test_ohne_bewertung_kein_ergebnis_aus_ungeprueften_geschwindigkeiten(demo, monkeypatch, schaden):
    client, dienst, kat = demo
    ohne_heilung(dienst, monkeypatch)
    mit_rv, ohne_rv = stern(kat, "rv_quelle = 'gaia'"), stern(kat, "(radial_velocity IS NULL OR isnan(radial_velocity)) AND pmra IS NOT NULL")
    schaden(kat.ordner)
    for weg in ("mitbeweger", "haufen", "bahn"):
        a = client.get(f"/api/galaxis/{weg}/{mit_rv}?quelle=demo")
        assert a.status_code == 422 and "Nicht auswertbar" in a.json()["detail"] and "beschädigt" in a.json()["detail"], weg
    assert client.get(f"/api/galaxis/mitbeweger/{mit_rv}?quelle=demo&lang=en").json()["detail"].startswith("Cannot be evaluated")
    # Nicht betroffen: Bahn ohne Radialgeschwindigkeit (gekennzeichnet), Karte, Infotafel mit Hinweis
    b = client.get(f"/api/galaxis/bahn/{ohne_rv}?quelle=demo")
    assert b.status_code == 200
    assert client.post("/api/galaxis/sterne?quelle=demo", json={}).status_code == 200
    s = client.get(f"/api/galaxis/stern/{mit_rv}?quelle=demo").json()
    assert s["datenlage"]["zustand"] == "unvollstaendig" and "nicht aussortiert" in s["datenlage"]["gruende"][0]["auswirkung"]


def test_bahn_ohne_radialgeschwindigkeit_ist_unvollstaendig(demo):
    client, _, kat = demo
    weg = f"/api/galaxis/bahn/{stern(kat, '(radial_velocity IS NULL OR isnan(radial_velocity)) AND pmra IS NOT NULL')}?quelle=demo"
    warte(lambda: client.get(weg).json()["status"] != "rechnet", 120)
    d = client.get(weg).json()["datenlage"]
    assert d["zustand"] == "unvollstaendig" and "0 km/s" in d["gruende"][0]["auswirkung"]


# ---------------------------------------------------------------- Selbstreparatur
def test_beschaedigte_auswertung_wird_einmal_erneuert(demo):
    client, dienst, kat = demo
    vorher = kat.auswertung()
    (kat.ordner / "flags.parquet").write_bytes(b"kaputt")
    assert client.get("/api/galaxis/status").status_code == 200
    warte(lambda: kat.auswertung() is not None and "demo" not in dienst._heilung)
    nachher = kat.auswertung()
    assert nachher["treffer"] == vorher["treffer"] and nachher["ausgewertet_am"] >= vorher["ausgewertet_am"]
    assert (kat.ordner / "flags.parquet.beschaedigt").read_bytes() == b"kaputt"             # für die Ursachensuche aufgehoben
    assert client.get("/api/galaxis/status").json()["kataloge"]["demo"]["datenlage"]["zustand"] == "vollstaendig"


def test_selbstreparatur_laeuft_nicht_im_kreis(demo, monkeypatch):
    client, dienst, kat = demo
    versuche = []
    monkeypatch.setattr(dienst, "_werte_sicher_aus", lambda q, vollstaendig: versuche.append(q))        # Reparatur gelingt nie
    (kat.ordner / "flags.parquet").write_bytes(b"kaputt")
    for _ in range(5):
        lage = client.get("/api/galaxis/status").json()["kataloge"]["demo"]["datenlage"]
        time.sleep(0.05)
    assert versuche == ["demo"] and lage["zustand"] == "unvollstaendig"


def test_neuer_schaden_wird_nach_fremder_reparatur_wieder_erneuert(demo, monkeypatch):
    """Der erste Versuch scheitert, danach wird die Datei auf anderem Weg heil (z. B. Knopf „Neu auswerten“): Ein späterer Schaden ist ein neuer."""
    client, dienst, kat = demo
    versuche = []
    monkeypatch.setattr(dienst, "_werte_sicher_aus", lambda q, vollstaendig: versuche.append(q))
    datei = kat.ordner / "flags.parquet"
    heil = datei.read_bytes()
    for nr, schaden in enumerate((b"kaputt", b"wieder kaputt"), start=1):
        datei.write_bytes(schaden)
        client.get("/api/galaxis/status")
        warte(lambda n=nr: len(versuche) == n, 5)
        datei.write_bytes(heil)
        client.get("/api/galaxis/status")
    assert versuche == ["demo", "demo"]


# ---------------------------------------------------------------- Exporte und Berichte
def test_export_traegt_den_zustand_in_sich(demo, monkeypatch):
    client, dienst, kat = demo
    ohne_heilung(dienst, monkeypatch)
    f = {"bereiche": {"distanz_pc": [0, 15]}}

    def export():
        a = client.post("/api/galaxis/export?quelle=demo", json=f)
        z = zipfile.ZipFile(io.BytesIO(a.content))
        return a, z, json.loads(z.read("metadaten.json"))["datenlage"], z.read("DATENLAGE.txt").decode("utf-8")
    a, z, lage, text = export()
    assert a.headers["x-datenlage"] == lage["zustand"] == "vollstaendig" and "sterne.csv" in z.namelist() and "Complete data basis" in text
    kat.kachel_datei("nah", 5).write_bytes(b"kaputt")
    a, z, lage, text = export()
    assert a.headers["x-datenlage"] == lage["zustand"] == "unvollstaendig" and "sterne_UNVOLLSTAENDIG_INCOMPLETE.csv" in z.namelist() and "sterne.csv" not in z.namelist()
    assert "beschädigte Kachel" in text and "damaged tile" in text and lage["gruende"][0]["kacheln"] == [5]


def test_ausgefallener_detektor_ist_im_bericht_nie_null_treffer(tmp_path, monkeypatch):
    konfig = lade_konfiguration(konfig_mit_tmp(tmp_path))
    konfig["ausgabe"]["ordner"] = str(tmp_path / "aus")
    (tmp_path / "aus").mkdir()
    (tmp_path / "aus" / "schnelllaeufer.csv").write_text("alter Lauf", encoding="utf-8")
    monkeypatch.setitem(detektoren.auswertung.DETEKTOREN, "schnelllaeufer", (lambda *a, **k: 1 / 0, "geschwindigkeit"))
    e = analysiere(erzeuge_demo_daten(40, seed=3), konfig)
    text = bericht.erstelle_bericht(e.daten, e.ergebnisse, e.mehrfach, e.dichte, e.richtungen, konfig, True).read_text(encoding="utf-8")
    assert "Unvollständige Datengrundlage" in text and "| Schnellläufer | **ausgefallen** |" in text and "ZeroDivisionError" in text
    assert not (tmp_path / "aus" / "schnelllaeufer.csv").exists() and (tmp_path / "aus" / "hr_sonderlinge.csv").is_file()
    assert json.loads((tmp_path / "aus" / "datenlage.json").read_text(encoding="utf-8"))["zustand"] == "unvollstaendig"


# ---------------------------------------------------------------- volle Festplatte (nur simuliert)
@pytest.fixture
def platte_voll(monkeypatch):
    """Ab jetzt scheitert jedes Speichern genau dort, wo das Betriebssystem „kein Platz“ meldet. Geschrieben wird nur im Testordner."""
    def voll(datei):
        raise OSError(errno.ENOSPC, "No space left on device", str(datei))
    monkeypatch.setattr(dateien, "_auf_die_platte", voll)


def test_volle_platte_laesst_alte_datei_heil_und_raeumt_auf(tmp_path, monkeypatch):
    ziel = tmp_path / "flags.json"
    dateien.schreibe_text("alt", ziel)
    monkeypatch.setattr(dateien, "_auf_die_platte", lambda d: (_ for _ in ()).throw(OSError(errno.ENOSPC, "No space left on device")))
    for schreibe in (lambda: dateien.schreibe_text("neu", ziel), lambda: dateien.schreibe_tabelle(pd.DataFrame({"a": [1]}), ziel)):
        with pytest.raises(OSError) as e:
            schreibe()
        assert dateien.ist_platte_voll(e.value)
    assert ziel.read_text(encoding="utf-8") == "alt" and [p.name for p in tmp_path.iterdir()] == ["flags.json"]     # keine Hilfsdatei bleibt liegen


@pytest.mark.parametrize("fehler, voll", [(OSError(errno.ENOSPC, "x"), True), (OSError(errno.EACCES, "x"), False), (RuntimeError("database or disk is full"), True), (ValueError("x"), False), (None, False)])
def test_volle_platte_wird_erkannt(fehler, voll):
    assert dateien.ist_platte_voll(fehler) is voll


def test_ergebnisse_kommen_auch_bei_voller_platte_an(demo, platte_voll):
    client, _, kat = demo
    sid = stern(kat, "rv_quelle = 'gaia'")
    for weg in (f"/api/galaxis/haufen/{sid}?quelle=demo&radius=12", f"/api/galaxis/bahn/{sid}?quelle=demo"):
        warte(lambda w=weg: client.get(w).json()["status"] != "rechnet" and client.get(w).json().get("faecher_status") != "rechnet", 120)
        assert client.get(weg).json()["status"] == "fertig", weg


def test_download_haelt_bei_voller_platte_an(tmp_path, monkeypatch, platte_voll):
    from tests.test_galaxis import bj_kachel
    from webapp.galaxis import GalaxisDienst
    g = GalaxisDienst(lade_konfiguration(konfig_mit_tmp(tmp_path)))
    geladen = []
    monkeypatch.setattr(g, "_lade_eine_kachel", lambda r, s, k, d: geladen.append(k) or bj_kachel(5))
    monkeypatch.setattr(g, "_merke_wunsch", lambda *a: None)
    g.starte_download("dr4")
    warte(lambda: g.downloads["dr4"].status not in ("laeuft", "wartet"))
    assert g.downloads["dr4"].status == "fehler" and "Festplatte ist voll" in g.downloads["dr4"].meldung["de"] and len(geladen) == 1


def test_server_meldet_volle_platte_verstaendlich(app, monkeypatch):
    client = TestClient(app, base_url="http://localhost", raise_server_exceptions=False)
    dienst = app.state.galaxis
    monkeypatch.setattr(dienst, "status", lambda: (_ for _ in ()).throw(OSError(errno.ENOSPC, "No space left on device")))
    a = client.get("/api/galaxis/status")
    assert a.status_code == 507 and "Festplatte ist voll" in a.json()["detail"]
    monkeypatch.setattr(dienst, "status", lambda: (_ for _ in ()).throw(OSError(errno.EIO, "defekt")))
    assert client.get("/api/galaxis/status").status_code == 500                   # andere Fehler werden nicht umgedeutet


def test_protokoll_ueberlebt_eine_volle_platte(tmp_path, monkeypatch, capsys):
    """Logging darf die App nie anhalten: Die Zeile geht verloren, das Programm läuft weiter."""
    import logging
    from logging.handlers import RotatingFileHandler
    h = RotatingFileHandler(tmp_path / "p.log", encoding="utf-8")

    class Voll(io.StringIO):
        def write(self, s):
            raise OSError(errno.ENOSPC, "No space left on device")
    h.stream.close()
    h.stream = Voll()
    log = logging.getLogger("volle-platte")
    log.addHandler(h)
    try:
        log.error("geht verloren")
        weiter = True
    finally:
        log.removeHandler(h)
    assert weiter


# ---------------------------------------------------------------- Argus
def test_argus_liste_nennt_fehlende_sterne_und_verweigert_nur_neue(demo, monkeypatch):
    from webapp.galaxis_argus import FRAGEN
    _, dienst, _ = demo
    d = pd.DataFrame({"source_id": [1], "x": [1.0], "y": [0.0], "z": [0.0], "distanz_pc": [1.0], "phot_g_mean_mag": [5.0], "abs_g": [5.0], "bp_rp": [1.0], "flags": [0],
                      "platz": [1], "anteil": [0.1], "gemeldet": [1], "merkmal": [0], "abweichung": [np.nan], "stoerungen": [[]]})
    d.attrs["fehlend"] = 7
    monkeypatch.setattr(type(dienst.argus), "vorhanden", property(lambda s: True), raising=False)
    monkeypatch.setattr(dienst, "_argus_tabelle", lambda f: d)
    fehlt = datenlage.grund("bewertung_beschaedigt", "Beschädigt.", "Damaged.", {"de": "F.", "en": "E."})
    monkeypatch.setattr(dienst, "datenlage", lambda q, gebiet=None, bewertung_noetig=False: datenlage.feststellen([{**fehlt, "wesentlich": bewertung_noetig}]))
    r = dienst.argus_rangliste(FRAGEN[0])
    assert r["datenlage"]["zustand"] == "unvollstaendig" and "7 Stern(e)" in r["datenlage"]["gruende"][-1]["text"]
    with pytest.raises(datenlage.NichtAuswertbar):
        dienst.argus_rangliste(FRAGEN[0], nur_neue=True)
