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
        'katalog_ordner     = "daten/katalog"': f'katalog_ordner = "{(ordner / "katalog").as_posix()}"',
        'datenbank             = "daten/pruefliste.sqlite"': f'datenbank = "{(ordner / "pruefliste.sqlite").as_posix()}"',
        'releases               = { dr3 = "config.toml", dr4 = "config_dr4.toml" }':
            f'releases = {{ dr3 = "{(PROJEKT / "config.toml").as_posix()}", dr4 = "{(PROJEKT / "config_dr4.toml").as_posix()}" }}',
    }
    for a, n in ersetzen.items():
        assert a in text, a
        text = text.replace(a, n)
    return text


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    ordner = tmp_path_factory.mktemp("webapp")
    (ordner / "config.toml").write_text(ohne_echte_daten((PROJEKT / "config.toml").read_text(encoding="utf-8"), ordner),
                                        encoding="utf-8")
    return TestClient(erstelle_app(str(ordner / "config.toml")))


def test_konfig_fuer_die_oberflaeche(client):
    k = client.get("/api/konfig").json()
    assert set(k["releases"]) == {"dr3", "dr4"}
    assert set(k["detektoren"]) == set(DETEKTOR_BITS)
    assert all(d["natuerlich"] for d in k["detektoren"].values())     # immer die natürliche Erklärung
    assert "Gaia" in k["zitierhinweis"]


def test_nachbarschafts_scan_gibt_es_nicht_mehr(client):
    """Alles läuft über die Galaxis – die alten Scan-Adressen sind weg."""
    assert client.post("/api/scans", json={"demo": True}).status_code in (404, 405)
    assert client.get("/api/scans/abc").status_code == 404
    assert client.post("/api/kandidaten", json={"eintraege": [{"source_id": "1", "quelle": "scan"}]}).json()["fehler"]


def test_anmeldefenster_api(tmp_path, monkeypatch):
    """Anmelden über die App: falsch -> 401 + nichts gespeichert; richtig -> gespeichert; abmelden -> gelöscht."""
    from tests.test_scanner import ErsatzGaia
    text = (PROJEKT / "config.toml").read_text(encoding="utf-8").replace(
        'zugangsdaten_datei = "zugang_gaia.txt"', f'zugangsdaten_datei = "{(tmp_path / "zugang.txt").as_posix()}"')
    (tmp_path / "config.toml").write_text(ohne_echte_daten(text, tmp_path), encoding="utf-8")
    client = TestClient(erstelle_app(str(tmp_path / "config.toml")))
    datei = tmp_path / "zugang.txt"
    try:
        falsch = ErsatzGaia(login_klappt=False)
        monkeypatch.setattr(archiv, "_gaia_klasse", lambda: falsch)
        antwort = client.post("/api/anmeldung", json={"benutzer": "testnutzer", "passwort": "falsch"})
        assert antwort.status_code == 401 and "falsch" not in antwort.text
        assert not datei.exists()

        richtig = ErsatzGaia(login_klappt=True)
        richtig.logout = lambda: None
        monkeypatch.setattr(archiv, "_gaia_klasse", lambda: richtig)
        antwort = client.post("/api/anmeldung", json={"benutzer": " testnutzer ", "passwort": "geheim"})
        assert antwort.status_code == 200
        status = antwort.json()
        assert status["angemeldet"] and status["benutzer"] == "testnutzer"
        assert "geheim" not in antwort.text                        # Passwort kommt nie zurück
        assert datei.read_text(encoding="utf-8").splitlines() == ["testnutzer", "geheim"]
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
    k = lade_konfiguration(PROJEKT / "config.toml")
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
