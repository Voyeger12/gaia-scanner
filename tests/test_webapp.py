"""Tests der Web-Schnittstelle (ohne Internet). Galaxis-Endpunkte: siehe test_galaxis.py.

Ausführen:  python -m pytest -v
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from fastapi.testclient import TestClient  # noqa: E402

from scanner import archiv  # noqa: E402
from webapp.dienst import DETEKTOR_BITS  # noqa: E402
from webapp.server import erstelle_app  # noqa: E402


def ohne_echte_daten(text: str, ordner: Path) -> str:
    """Konfigurationstext so ändern, dass Tests NIE die echten Daten (Katalog, Prüfliste) anfassen.

    Wichtig: Beim Start pflegt der Galaxis-Dienst den Katalog (rechnet alte Kacheln um). Mit der
    echten config.toml würde ein Testlauf das am echten Katalog tun – parallel zu einem laufenden Download.
    """
    ersetzen = {
        'grundordner = ".."': 'grundordner = "."',        # Datenpfade gelten ab dem Testordner
        'katalog_ordner     = "daten/katalog"': f'katalog_ordner = "{(ordner / "katalog").as_posix()}"',
        'datenbank             = "daten/pruefliste.sqlite"': f'datenbank = "{(ordner / "pruefliste.sqlite").as_posix()}"',
        'releases               = { dr4 = "config.toml", dr3 = "config_dr3.toml" }':
            f'releases = {{ dr4 = "{(PROJEKT / "konfiguration" / "config.toml").as_posix()}", dr3 = "{(PROJEKT / "konfiguration" / "config_dr3.toml").as_posix()}" }}',
        "aktiv              = true": "aktiv              = false",      # kein Laden der Spektroskopie-Kataloge
    }
    for a, n in ersetzen.items():
        assert a in text, a
        text = text.replace(a, n)
    return text


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    ordner = tmp_path_factory.mktemp("webapp")
    (ordner / "config.toml").write_text(ohne_echte_daten((PROJEKT / "konfiguration" / "config.toml").read_text(encoding="utf-8"), ordner),
                                        encoding="utf-8")
    return TestClient(erstelle_app(str(ordner / "config.toml")), base_url="http://localhost")


def test_konfig_fuer_die_oberflaeche(client):
    k = client.get("/api/konfig").json()
    assert k["releases"] == ["dr4"]                                   # DR3 ist nur Nachschlagewerk, nicht wählbar
    assert set(k["detektoren"]) == {*DETEKTOR_BITS, "infrarot_offen"}
    assert all(d["natuerlich"] for d in k["detektoren"].values())     # immer die natürliche Erklärung
    assert "Gaia" in k["zitierhinweis"]


def test_nachbarschafts_scan_gibt_es_nicht_mehr(client):
    """Alles läuft über die Galaxis – die alten Scan-Adressen sind weg."""
    assert client.post("/api/scans", json={"demo": True}).status_code in (404, 405)
    assert client.get("/api/scans/abc").status_code == 404
    assert client.post("/api/kandidaten", json={"eintraege": [{"source_id": "1", "quelle": "scan"}]}).json()["fehler"]


def test_anmeldefenster_api(tmp_path, monkeypatch, aufbewahrung):
    """Anmelden über die App: falsch -> 401 + nichts gespeichert; richtig -> gespeichert; abmelden -> gelöscht."""
    from tests.test_scanner import ErsatzGaia
    text = (PROJEKT / "konfiguration" / "config.toml").read_text(encoding="utf-8").replace(
        'zugangsdaten_datei = "zugang_gaia.txt"', f'zugangsdaten_datei = "{(tmp_path / "zugang.txt").as_posix()}"')
    (tmp_path / "config.toml").write_text(ohne_echte_daten(text, tmp_path), encoding="utf-8")
    client = TestClient(erstelle_app(str(tmp_path / "config.toml")), base_url="http://localhost")
    datei = tmp_path / "zugang.txt"
    try:
        falsch = ErsatzGaia(login_klappt=False)
        monkeypatch.setattr(archiv.anmeldung, "_gaia_klasse", lambda: falsch)
        antwort = client.post("/api/anmeldung", json={"benutzer": "testnutzer", "passwort": "falsch"})
        assert antwort.status_code == 401 and "falsch" not in antwort.text
        assert not datei.exists()

        richtig = ErsatzGaia(login_klappt=True)
        richtig.logout = lambda: None
        monkeypatch.setattr(archiv.anmeldung, "_gaia_klasse", lambda: richtig)
        antwort = client.post("/api/anmeldung", json={"benutzer": " testnutzer ", "passwort": "geheim"})
        assert antwort.status_code == 200
        status = antwort.json()
        assert status["angemeldet"] and status["benutzer"] == "testnutzer"
        assert "geheim" not in antwort.text                        # Passwort kommt nie zurück
        assert archiv.tresor.lies(datei) == ("testnutzer", "geheim") and b"geheim" not in datei.read_bytes()
        assert client.get("/api/anmeldung").json()["angemeldet"]

        assert client.delete("/api/anmeldung").json()["angemeldet"] is False
        assert not datei.exists()
        assert client.post("/api/anmeldung", json={"benutzer": "", "passwort": "x"}).status_code == 401
    finally:
        archiv.setze_zugangsdaten(None)


def test_startseite_wird_nicht_veraltet_zwischengespeichert(client):
    # Nach einem Update muss der Browser die neue Oberfläche bekommen
    antwort = client.get("/")
    assert antwort.status_code == 200 and antwort.headers.get("cache-control") == "no-cache"


def test_doppelstern_bahn_in_den_live_daten(monkeypatch):
    """G3: Gaias eigene Doppelstern-Bahn kommt (über die DR3-Nummer) in die Live-Daten; Ausfall stört nichts."""
    from scanner.konfiguration import lade_konfiguration
    from webapp.dienst import live_daten
    k = lade_konfiguration(PROJEKT / "konfiguration" / "config_dr3.toml")
    adql = archiv.baue_doppelstern_abfrage(4373465352415301632, k["abfrage"])
    assert "gaiadr3.nss_two_body_orbit AS o" in adql and "LEFT OUTER JOIN gaiadr3.binary_masses AS m" in adql
    assert "WHERE o.source_id = 4373465352415301632" in adql and "m.m2_lower" in adql
    monkeypatch.setattr(archiv, "lade_stern_details", lambda t, s: {"source_id": s})
    monkeypatch.setattr(archiv, "frage_sesame", lambda n, k: None)
    monkeypatch.setattr(archiv, "lade_doppelstern_bahn",
                        lambda sid, k: [{"nss_solution_type": "Orbital", "period": 185.6, "m1": 0.93, "m2": 9.6}])
    d = live_daten(k, 1, "4373465352415301632")
    assert d["doppelstern"][0]["period"] == 185.6 and "Schwerpunkt" in d["doppelstern"][0]["typ_text"]

    def kaputt(sid, k):
        raise RuntimeError("Archiv überlastet")
    monkeypatch.setattr(archiv, "lade_doppelstern_bahn", kaputt)
    d = live_daten(k, 1, "4373465352415301632")
    assert d["doppelstern"] is None and "überlastet" in d["fehler"]["doppelstern"] and d["gaia"] == {"source_id": 1}


def test_sprache_je_anfrage(client):
    """?lang=en liefert englische Texte, ohne Angabe bleibt es Deutsch – je Anfrage, ohne sich zu stören."""
    de = client.get("/api/konfig").json()["detektoren"]["infrarot_ueberschuss"]
    en = client.get("/api/konfig?lang=en").json()["detektoren"]["infrarot_ueberschuss"]
    assert de["titel"] == "Infrarot-Überschuss" and en["titel"] == "Infrared excess"
    assert "Dyson" in en["bedeutung"] and "dust" in en["natuerlich"]
    assert client.get("/api/konfig?lang=xx").json()["detektoren"]["infrarot_ueberschuss"]["titel"] == "Infrarot-Überschuss"
    st = client.get("/api/galaxis/status?lang=en").json()
    assert st["schichten"][0]["titel"].startswith("Solar neighbourhood") and st["filter_spalten"]["distanz_pc"] == "Distance [pc]"
    assert client.get("/api/galaxis/status").json()["schichten"][0]["titel"].startswith("Sonnenumgebung")
    assert "Not in the catalogue" in client.get("/api/galaxis/stern/1?quelle=demo&lang=en").json()["detail"]


def test_alle_zweisprachigen_tabellen_vollstaendig():
    from scanner import objekttypen, pruefung
    from scanner.katalog import FILTER_SPALTEN
    from webapp.pruefliste import STATUS
    tabellen = [objekttypen.OBJEKTTYPEN, objekttypen.TOI_STATUS, objekttypen.NSS_TYPEN, pruefung.NATUERLICHE_IR_TYPEN,
                pruefung.TITEL, pruefung.URTEILE, pruefung.URTEIL_TEXTE, FILTER_SPALTEN, STATUS,
                *objekttypen.DETEKTOR_INFO.values()]
    for tabelle in tabellen:
        for schluessel, texte in tabelle.items():
            assert set(texte) == {"de", "en"} and all(v.strip() for v in texte.values()), schluessel


def test_antworten_ohne_nan():
    """Ein NaN irgendwo in einem Ergebnis darf die Antwort nicht scheitern lassen (JSON kennt kein NaN)."""
    import json
    import numpy as np
    from webapp.dienst import ohne_nan
    from webapp.server import SichereJSONAntwort
    roh = {"a": float("nan"), "b": [1.0, np.inf, np.float32(2.5)], "c": {"d": np.nan, "e": np.int64(3)}, "f": np.array([np.nan, 1.0])}
    sauber = ohne_nan(roh)
    assert sauber == {"a": None, "b": [1.0, None, 2.5], "c": {"d": None, "e": 3}, "f": [None, 1.0]}
    assert json.loads(SichereJSONAntwort(roh).body) == sauber


def test_unbekannte_quelle_gibt_422_statt_500(client):
    for pfad in ("/api/galaxis/stern/1/live?quelle=xyz", "/api/galaxis/stern/1?quelle=xyz", "/api/galaxis/bahn/1?quelle=xyz"):
        assert client.get(pfad).status_code == 422, pfad
