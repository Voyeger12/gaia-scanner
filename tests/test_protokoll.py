"""Protokolldatei, Zeitmessung und Meldungen aus dem Browser."""

from __future__ import annotations

import logging
import sys
import threading
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from scanner import protokoll
from tests.test_galaxis import konfig_mit_tmp
from webapp import browserfehler
from webapp.server import erstelle_app
from webapp.zeitmessung import Zeitmessung


@pytest.fixture
def datei(tmp_path):
    """Protokoll in einen Testordner; danach alles wie vorher."""
    wurzel = logging.getLogger()
    vorher = wurzel.level, sys.excepthook, threading.excepthook
    d = tmp_path / "protokoll" / "p.log"
    assert protokoll.einrichten("info", d) == d
    yield d
    for h in [h for h in wurzel.handlers if getattr(h, "_gaia_scanner", False)]:
        wurzel.removeHandler(h)
        h.close()
    wurzel.setLevel(vorher[0])
    sys.excepthook, threading.excepthook = vorher[1:]


@pytest.fixture
def client(tmp_path):
    return TestClient(erstelle_app(str(konfig_mit_tmp(tmp_path))), base_url="http://localhost")


def test_datei_ohne_benutzerordner_und_mit_stufe(datei):
    log = logging.getLogger("probe")
    log.debug("unsichtbar")
    log.warning("Datei %s fehlt", Path.home() / "geheim" / "x.parquet")
    try:
        raise ValueError(str(Path.home()))
    except ValueError:
        log.exception("Fehler")
    text = datei.read_text(encoding="utf-8")
    assert "unsichtbar" not in text and "x.parquet fehlt" in text and "Traceback" in text and "ValueError" in text
    assert str(Path.home()) not in text and Path.home().as_posix() not in text
    protokoll.einrichten("debug", datei)
    log.debug("jetzt sichtbar")
    assert datei.read_text(encoding="utf-8").count("jetzt sichtbar") == 1             # zweimal einrichten: keine doppelten Zeilen


def test_fremder_text_kann_keine_protokollzeile_vortaeuschen(datei, capsys):
    """Antworten fremder Server und Namen aus Dateien landen im Protokoll. Jede echte Zeile beginnt mit der Uhrzeit, Fortsetzungen sind eingerückt."""
    boese = "x\n2026-01-01 00:00:00,000 INFO    gefälscht\r\nzwei\u2028drei\x1b[31mrot"
    protokoll.einrichten("info", datei)               # noch einmal: Das Terminal, das pytest beim Vorbereiten zeigte, ist jetzt geschlossen
    log = logging.getLogger("probe")
    log.warning("Antwort: %s", boese)
    try:
        raise ValueError(boese)
    except ValueError:
        log.exception("Fehler")
    for text in (datei.read_text(encoding="utf-8"), capsys.readouterr().err):
        zeilen = [z for z in text.splitlines() if z]
        assert any("gefälscht" in z for z in zeilen) and "\x1b" not in text                     # nichts geht verloren, keine Steuerzeichen fürs Terminal
        echte = [z for z in zeilen if not z.startswith("    ")]
        assert not any("gefälscht" in z for z in echte) and sum("Antwort" in z or "Fehler" in z for z in echte) == 2


def test_datei_waechst_nicht_unbegrenzt(datei):
    log = logging.getLogger("probe")
    for _ in range(700):
        log.info("x" * 10_000)
    dateien = list(datei.parent.iterdir())
    assert len(dateien) == 5 and sum(d.stat().st_size for d in dateien) < 5_100_000


def test_schreibgeschuetzter_ordner_verhindert_den_start_nicht(tmp_path, datei):
    (tmp_path / "belegt").write_text("", encoding="utf-8")
    assert protokoll.einrichten("info", tmp_path / "belegt" / "p.log") is None


def test_absturz_im_hintergrund_steht_im_protokoll(datei):
    f = threading.Thread(target=lambda: 1 / 0, name="download")
    f.start()
    f.join()
    text = datei.read_text(encoding="utf-8")
    assert "Unbehandelter Fehler im Thread download" in text and "ZeroDivisionError" in text


def test_jede_antwort_nennt_ihre_dauer_langsame_stehen_im_protokoll(client, caplog):
    with caplog.at_level(logging.INFO, "webapp.zeitmessung"):
        assert client.get("/api/konfig?lang=de").headers["server-timing"].startswith("app;dur=")
        assert not caplog.records
        langsam = TestClient(Zeitmessung(client.app, langsam_s=0.0), base_url="http://localhost")
        langsam.get("/api/konfig?suche=geheimer-suchbegriff")
    assert "GET /api/konfig -> 200" in caplog.text and "geheimer-suchbegriff" not in caplog.text


def test_browserfehler_landen_im_protokoll_ohne_zeilen_vorzutaeuschen(client, caplog):
    with caplog.at_level(logging.ERROR, "browser"):
        a = client.post("/api/browserfehler", json={"text": "TypeError: x\n2026-01-01 ERROR gefälscht", "stelle": "index.js:1:2", "spur": "at f"})
    assert a.status_code == 204 and len(caplog.records) == 1
    zeile = caplog.records[0].getMessage()
    assert "\n" not in zeile and "gefälscht" in zeile and "index.js:1:2" in zeile


def test_browserfehler_sind_begrenzt(client):
    antworten = [client.post("/api/browserfehler", json={"text": "x"}).status_code for _ in range(browserfehler.HOECHSTENS + 5)]
    assert antworten.count(204) == browserfehler.HOECHSTENS and antworten.count(429) == 5
    assert client.post("/api/browserfehler", json={"text": "x" * 1001}).status_code == 422
    assert client.post("/api/browserfehler", json={"text": "x"}, headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403


def test_programmstart_im_test_beruehrt_die_echte_datei_nicht(tmp_path):
    import main
    echte = protokoll.PROJEKT / "daten" / "protokoll" / "gaia-scanner.log"
    vorher = echte.stat().st_mtime_ns if echte.is_file() else None
    assert main.main(["--config", str(tmp_path / "fehlt.toml")]) == 2
    assert (echte.stat().st_mtime_ns if echte.is_file() else None) == vorher
    assert "Konfigurationsfehler" in protokoll.DATEI.read_text(encoding="utf-8")
