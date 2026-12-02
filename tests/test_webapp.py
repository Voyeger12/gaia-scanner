"""Tests der Web-Schnittstelle (ohne Internet, mit Demo-Daten).

Ausführen:  python -m pytest -v
"""

from __future__ import annotations

import io
import json
import sys
import time
import zipfile
from pathlib import Path

import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from fastapi.testclient import TestClient  # noqa: E402

from scanner import archiv  # noqa: E402
from webapp.dienst import DETEKTOR_BITS, ScanParameter, baue_konfig  # noqa: E402
from webapp.server import erstelle_app  # noqa: E402


def warte_bis_fertig(client, scan_id, max_s=60):
    """Fragt den Status ab, bis der Hintergrund-Scan fertig (oder fehlgeschlagen) ist."""
    ende = time.time() + max_s
    while time.time() < ende:
        status = client.get(f"/api/scans/{scan_id}").json()
        if status["status"] in ("fertig", "fehler"):
            return status
        time.sleep(0.1)
    raise TimeoutError("Scan wurde nicht fertig")


@pytest.fixture(scope="module")
def client():
    return TestClient(erstelle_app(str(PROJEKT / "config.toml")))


@pytest.fixture(scope="module")
def demo_scan(client):
    antwort = client.post("/api/scans", json={"demo": True, "radius_pc": 30})
    assert antwort.status_code == 200
    status = warte_bis_fertig(client, antwort.json()["id"])
    assert status["status"] == "fertig", status
    return status


def test_konfig_liefert_standardwerte(client):
    k = client.get("/api/konfig").json()
    assert set(k["releases"]) == {"dr3", "dr4"}
    assert k["standard"]["radius_pc"] > 0
    assert set(k["detektoren"]) == set(DETEKTOR_BITS)
    assert "natuerlich" in k["detektoren"]["infrarot_ueberschuss"]   # Erklärung immer dabei


def test_sterne_sind_vollstaendig_und_ids_text(client, demo_scan):
    s = client.get(f"/api/scans/{demo_scan['id']}/sterne").json()
    n = s["anzahl"]
    assert n == demo_scan["anzahl_sterne"] > 0
    for spalte in ("id", "x", "y", "z", "vx", "bp_rp", "abs_g", "flags", "planeten"):
        assert len(s[spalte]) == n, spalte
    assert all(isinstance(i, str) for i in s["id"])     # 19-stellige IDs als Text!
    # Kein Stern weiter weg als der Radius
    assert max((x * x + y * y + z * z) ** 0.5 for x, y, z in zip(s["x"], s["y"], s["z"])) <= 30.01
    # Treffer-Bits passen zu den Trefferzahlen
    for name, bit in DETEKTOR_BITS.items():
        assert sum(1 for f in s["flags"] if f & bit) == demo_scan["treffer"][name]


def test_planeten_haengen_an_sternen_aus_dem_scan(client, demo_scan):
    sid = demo_scan["id"]
    planeten = client.get(f"/api/scans/{sid}/planeten").json()
    sterne = client.get(f"/api/scans/{sid}/sterne").json()
    assert planeten, "Demo sollte Planeten haben"
    ids = set(sterne["id"])
    assert all(p["stern_id"] in ids for p in planeten)
    # Planetenzahl pro Stern stimmt mit der Planetenliste überein
    gezaehlt = sum(sterne["planeten"])
    assert gezaehlt == len(planeten)


def test_stern_details_und_planet_suche(client, demo_scan):
    sid = demo_scan["id"]
    planet = client.get(f"/api/scans/{sid}/planeten").json()[0]
    gefunden = client.get(f"/api/scans/{sid}/suche", params={"q": planet["pl_name"]}).json()
    assert gefunden["gefunden"] and gefunden["source_id"] == planet["stern_id"]
    details = client.get(f"/api/scans/{sid}/stern/{planet['stern_id']}").json()
    assert details["werte"]["source_id"] == planet["stern_id"]
    assert any(p["pl_name"] == planet["pl_name"] for p in details["planeten"])
    assert "SIMBAD" in details["links"]
    # Demo: keine Live-Daten, aber eine freundliche Meldung statt eines Fehlers
    live = client.get(f"/api/scans/{sid}/stern/{planet['stern_id']}/live").json()
    assert "hinweis" in live


def test_treffer_haben_natuerliche_erklaerung(client, demo_scan):
    sid = demo_scan["id"]
    kandidaten = client.get(f"/api/scans/{sid}/kandidaten").json()
    ir = kandidaten["infrarot_ueberschuss"]
    assert ir["gesamt"] >= 1 and ir["natuerlich"]
    stern = client.get(f"/api/scans/{sid}/stern/{ir['zeilen'][0]['source_id']}").json()
    assert stern["treffer"][0]["natuerlich"]


def test_suche_nach_nummer_und_unbekanntem(client, demo_scan):
    sid = demo_scan["id"]
    eine_id = client.get(f"/api/scans/{sid}/sterne").json()["id"][5]
    assert client.get(f"/api/scans/{sid}/suche", params={"q": eine_id}).json()["source_id"] == eine_id
    assert not client.get(f"/api/scans/{sid}/suche", params={"q": "Wega"}).json()["gefunden"]


def test_export_zip(client, demo_scan):
    antwort = client.get(f"/api/scans/{demo_scan['id']}/export")
    assert antwort.status_code == 200
    with zipfile.ZipFile(io.BytesIO(antwort.content)) as z:
        namen = set(z.namelist())
        meta = json.loads(z.read("metadaten.json"))
    assert {"metadaten.json", "infrarot_ueberschuss.csv", "planeten.csv"} <= namen
    assert meta["demo"] is True and "Gaia" in meta["zitierhinweis"]


def test_ungueltige_eingaben(client):
    assert client.post("/api/scans", json={"radius_pc": -5}).status_code == 422
    assert client.post("/api/scans", json={"radius_pc": 100000}).status_code == 422
    assert client.post("/api/scans", json={"release": "dr9"}).status_code == 422
    assert client.get("/api/scans/gibtsnicht").status_code == 404
    assert client.get("/api/scans/gibtsnicht/sterne").status_code == 404


def test_archivfehler_wird_als_status_gemeldet(client, monkeypatch):
    # Archiv überlastet -> Scan endet sauber mit Status "fehler" und verständlichem Text
    def ueberlastet(k):
        raise RuntimeError(archiv.erklaere_archivfehler(Exception("Error 429: queue (50)")))
    monkeypatch.setattr(archiv, "_frage_archiv_ab", ueberlastet)
    antwort = client.post("/api/scans", json={"radius_pc": 3.21, "neu_laden": True})
    status = warte_bis_fertig(client, antwort.json()["id"])
    assert status["status"] == "fehler"
    assert "überlastet" in status["fehler"]


def test_schalen_passen_zum_radius():
    from scanner.konfiguration import lade_konfiguration
    k = baue_konfig(lade_konfiguration(PROJEKT / "config.toml"), ScanParameter(radius_pc=90))
    assert k["sektoren"]["distanz_schalen_pc"][-1] == 90
    assert k["abfrage"]["max_distanz_pc"] == 90


def test_anmeldefenster_api(tmp_path, monkeypatch):
    """Anmelden über die App: falsch -> 401 + nichts gespeichert; richtig -> gespeichert; abmelden -> gelöscht."""
    from tests.test_scanner import ErsatzGaia
    text = (PROJEKT / "config.toml").read_text(encoding="utf-8").replace(
        'zugangsdaten_datei = "zugang_gaia.txt"', f'zugangsdaten_datei = "{(tmp_path / "zugang.txt").as_posix()}"')
    text = text.replace('releases               = { dr3 = "config.toml", dr4 = "config_dr4.toml" }',
                        f'releases = {{ dr3 = "{(PROJEKT / "config.toml").as_posix()}", dr4 = "{(PROJEKT / "config_dr4.toml").as_posix()}" }}')
    (tmp_path / "config.toml").write_text(text, encoding="utf-8")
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
