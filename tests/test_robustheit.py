"""Beschädigte Dateien und unsinnige Eingaben dürfen die App nicht lahmlegen."""

from __future__ import annotations

import json

import numpy as np
import pytest
from fastapi.testclient import TestClient

from scanner.katalog import Katalog, bereite_kachel_auf
from scanner.konfiguration import lade_konfiguration
from tests.test_galaxis import bj_kachel, konfig_mit_tmp, schicht
from webapp.server import erstelle_app


@pytest.fixture
def katalog(tmp_path):
    k = lade_konfiguration(konfig_mit_tmp(tmp_path))
    kat = Katalog(tmp_path / "kat", k["galaxis"]["schichten"], r0_pc=8275.0)
    for nr in (0, 1):
        df = bereite_kachel_auf(bj_kachel(50, seed=nr + 1), schicht(k, "nah"), 8178.0)
        df["source_id"] = np.arange(50) + 1000 * (nr + 1)
        kat.speichere_kachel("nah", nr, df)
    return kat


def _mitte_zerstoert(roh: bytes) -> bytes:
    """Dateikopf heil, Werte kaputt: fällt erst beim Lesen der Werte auf."""
    return roh[:4] + bytes(b ^ 0xFF for b in roh[4:len(roh) // 2]) + roh[len(roh) // 2:]


@pytest.mark.parametrize("kaputt", [lambda r: b"", lambda r: r[:len(r) // 2], lambda r: b"PAR1" + b"x" * 500, _mitte_zerstoert],
                         ids=["leer", "halb", "Unsinn", "Werte zerstört"])
def test_beschaedigte_kachel_wird_ausgelassen_und_kommt_repariert_zurueck(katalog, kaputt):
    datei = katalog.kachel_datei("nah", 1)
    heil = datei.read_bytes()
    datei.write_bytes(kaputt(heil))
    df, gesamt, _ = katalog.abfrage({}, 0)
    assert gesamt == 50 and set(df["source_id"]) == set(range(1000, 1050))        # die heile Kachel bleibt vollständig
    assert katalog.vorhandene_kacheln("nah") == {0}                               # gilt als fehlend -> wird neu geladen
    assert katalog.statistik()["beschaedigt"] == ["nah/kachel_00001.parquet"] and katalog.statistik()["sterne"] == 50
    assert katalog.kacheln_ohne_spalte("nah", "gibt_es_nicht") == [0]
    assert datei.read_bytes() == kaputt(heil)                                     # nichts gelöscht oder verändert
    datei.write_bytes(heil)
    assert katalog.anzahl({}) == 100 and katalog.statistik()["beschaedigt"] == []


def test_alle_kacheln_beschaedigt_ist_wie_ein_leerer_katalog(katalog):
    for nr in (0, 1):
        katalog.kachel_datei("nah", nr).write_bytes(b"")
    assert not katalog.hat_daten() and katalog.anzahl({}) == 0 and katalog.statistik()["sterne"] == 0


def test_beschaedigte_auswertung_gilt_als_fehlend(katalog):
    (katalog.ordner / "flags.json").write_text("{}", encoding="utf-8")
    for name in ("flags.parquet", "rv_spektro.parquet"):
        (katalog.ordner / name).write_bytes(b"PAR1kaputt")
    assert katalog.auswertung() is None and katalog.anzahl({}) == 100
    assert katalog.statistik()["beschaedigt"] == ["flags.parquet", "rv_spektro.parquet"]


def test_falsche_abfrage_bleibt_ein_fehler(katalog):
    import duckdb
    with pytest.raises(duckdb.Error):                      # ein Programmfehler darf nicht als kaputte Datei durchgehen
        katalog._df("SELECT gibt_es_nicht FROM sterne")
    assert katalog.statistik()["beschaedigt"] == []


def test_abstand_zum_zentrum_folgt_der_konfiguration(katalog):
    """Die Kacheln wurden mit 8178 pc gespeichert, eingestellt sind 8275: Es gilt die Einstellung."""
    df = katalog._df("SELECT x, y, r_gc_pc FROM sterne")
    assert np.allclose(df["r_gc_pc"], np.hypot(df["x"] - 8275.0, df["y"]), rtol=1e-6)
    x, soll = df["x"].iloc[0], df["r_gc_pc"].iloc[0]
    assert katalog.anzahl({"bereiche": {"r_gc_pc": [float(soll) - 0.01, float(soll) + 0.01]}}) >= 1 and np.isfinite(x)


@pytest.mark.parametrize("weg, koerper", [
    ("/api/anmeldung", '{"benutzer": 1e999, "passwort": "streng-geheim"}'), ("/api/galaxis/download", '{"x": -1e999}'),
    ("/api/kandidaten", '{"eintraege": [NaN]}'), ("/api/galaxis/sterne?quelle=demo", '{"box": {"x": 1e999}, "flags_maske": -1}'),
    ("/api/galaxis/download", '{"\\ud800": 1}')])
def test_unsinnige_eingaben_ergeben_422(tmp_path, weg, koerper):
    client = TestClient(erstelle_app(str(konfig_mit_tmp(tmp_path))), base_url="http://localhost", raise_server_exceptions=False)
    antwort = client.post(weg, content=koerper, headers={"Content-Type": "application/json"})
    assert antwort.status_code == 422 and json.loads(antwort.content)["detail"]
    assert "streng-geheim" not in antwort.text             # Eingaben werden nicht zurückgeschickt


def test_ungueltige_zeichen_in_der_notiz(tmp_path):
    client = TestClient(erstelle_app(str(konfig_mit_tmp(tmp_path))), base_url="http://localhost", raise_server_exceptions=False)
    antwort = client.patch("/api/kandidaten/1", content='{"notiz": "\\ud800"}', headers={"Content-Type": "application/json"})
    assert antwort.status_code in (404, 422)


def test_verwundbare_pillow_funktion_wird_nirgends_benutzt():
    """CVE-2026-137940 (PIL.ImageMath) hat noch keine Reparatur; alle Pillow-Versionen sind betroffen, matplotlib braucht Pillow. Die
    Ausnahme in .github/paketpruefung.py gilt nur, solange weder dieses Projekt noch ein Paket, das Pillow benutzt, ImageMath aufruft."""
    from importlib.metadata import distributions
    from pathlib import Path

    projekt = Path(__file__).resolve().parents[1]
    dateien = [p for o in ("scanner", "webapp", "argus", "docs") for p in (projekt / o).rglob("*.py")] + [projekt / "main.py"]
    nutzer = [d for d in distributions() if any(r.lower().startswith("pillow") for r in d.requires or [])]
    assert "matplotlib" in {d.metadata["Name"].lower() for d in nutzer}
    dateien += [Path(str(d.locate_file(f))) for d in nutzer for f in d.files or [] if f.suffix == ".py"]
    treffer = [p.as_posix() for p in dateien if p.is_file() and "ImageMath" in p.read_text(encoding="utf-8", errors="replace")]
    assert len(dateien) > 200 and treffer == []
