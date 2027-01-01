"""Schutz des lokalen Servers vor fremden Webseiten (webapp/schutz.py) – an der echten App geprüft."""

import re

import pytest
from fastapi.testclient import TestClient

from tests.test_galaxis import konfig_mit_tmp
from tests.test_webapp import PROJEKT, ohne_echte_daten
from webapp import schutz
from webapp.server import erstelle_app


@pytest.fixture(scope="module")
def app(tmp_path_factory):
    ordner = tmp_path_factory.mktemp("schutz")
    (ordner / "config.toml").write_text(ohne_echte_daten((PROJEKT / "konfiguration" / "config.toml").read_text(encoding="utf-8"), ordner), encoding="utf-8")
    return erstelle_app(str(ordner / "config.toml"))


@pytest.fixture()
def demo_starts(app, monkeypatch):
    """Zählt, wie oft die Aktion „Demo erzeugen“ wirklich ausgelöst wurde."""
    starts = []
    monkeypatch.setattr(app.state.galaxis, "erzeuge_demo", lambda: starts.append(1))
    return starts


@pytest.mark.parametrize("basis", ["http://localhost:8000", "http://127.0.0.1:8000", "http://LOCALHOST"])
def test_eigene_oberflaeche_darf_alles(app, demo_starts, basis):
    client = TestClient(app, base_url=basis)
    kopf = {"Origin": basis.lower(), "Sec-Fetch-Site": "same-origin"}
    assert client.get("/").status_code == 200
    assert client.post("/api/galaxis/demo", headers=kopf).status_code == 200
    assert client.post("/api/galaxis/demo").status_code == 200            # Skripte ohne Browser senden keine Herkunft
    assert len(demo_starts) == 2


@pytest.mark.parametrize("kopf", [
    {"Origin": "https://boese.example"}, {"Origin": "null"}, {"Origin": "http://localhost:9999"},
    {"Sec-Fetch-Site": "cross-site"}, {"Sec-Fetch-Site": "same-site"},
    {"Origin": "http://localhost:8000.boese.example"}])
def test_fremde_webseite_loest_nichts_aus(app, demo_starts, kopf):
    antwort = TestClient(app, base_url="http://localhost:8000").post("/api/galaxis/demo", headers=kopf)
    assert antwort.status_code == 403 and demo_starts == []


@pytest.mark.parametrize("host", ["boese.example", "boese.example:8000", "localhost.boese.example", "127.0.0.1.nip.io", ""])
def test_fremder_rechnername_bekommt_nichts(app, host):
    """DNS-Rebinding: Eine fremde Domain zeigt auf 127.0.0.1 – der Browser sendet dann deren Namen als Host."""
    client = TestClient(app, base_url="http://localhost:8000")
    for pfad in ("/", "/api/konfig", "/api/anmeldung"):
        antwort = client.get(pfad, headers={"Host": host})
        assert antwort.status_code == 403 and "Gaia" not in antwort.text


def test_kopfzeilen_und_eingebettete_skripte(app):
    """Die CSP verbietet eingebettete Skripte – dann darf die gebaute Seite auch keine enthalten, sonst startet sie nicht."""
    seite = TestClient(app, base_url="http://localhost").get("/")
    regeln = dict(teil.split(" ", 1) for teil in seite.headers["content-security-policy"].split("; "))
    assert regeln["script-src"] == "'self'" and regeln["frame-ancestors"] == "'none'" and regeln["object-src"] == "'none'"
    assert seite.headers["x-content-type-options"] == "nosniff" and seite.headers["x-frame-options"] == "DENY"
    skripte = re.findall(r"<script\b[^>]*>", seite.text, flags=re.I)
    assert skripte and all(re.search(r'src="/assets/', s) for s in skripte)
    assert not re.search(r"\son\w+\s*=", re.sub(r"<!--.*?-->", "", seite.text, flags=re.S), flags=re.I)


@pytest.mark.parametrize("pfad", ["/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect"])
def test_api_dokumentation_nur_auf_wunsch(app, tmp_path, pfad):
    """Die Seite lädt Skripte ohne feste Version von einem fremden Server. Sie liefen mit vollem Zugriff auf die App."""
    zu = TestClient(app, base_url="http://localhost").get(pfad)
    assert zu.status_code == 404 and "script-src 'self'" in zu.headers["content-security-policy"]
    offen = TestClient(erstelle_app(str(konfig_mit_tmp(tmp_path)), api_doku=True), base_url="http://localhost")
    assert offen.get(pfad).status_code == 200
    assert "content-security-policy" in offen.get("/").headers and "content-security-policy" in offen.get("/docs-nicht").headers
    assert offen.get(pfad, headers={"host": "boese.example"}).status_code == 403                  # der übrige Schutz gilt auch dort


def test_eigene_adresse_aus_der_konfiguration_ist_erlaubt():
    assert "192.168.1.5" in schutz.Herkunftsschutz(None, "192.168.1.5").erlaubt     # type: ignore[arg-type]
    assert schutz.rechnername("[::1]:8000") == "::1" and schutz.rechnername("[kaputt") == ""
