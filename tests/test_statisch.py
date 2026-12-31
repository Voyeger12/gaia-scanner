"""Test für den Export der Online-Demo (webapp/statisch.py) – ohne Internet."""

import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))
sys.path.insert(0, str(PROJEKT / "tests"))

from scanner.katalog import bereite_kachel_auf, release_ordner  # noqa: E402
from scanner.konfiguration import lade_konfiguration  # noqa: E402
from webapp import binaer  # noqa: E402


def test_export_der_online_demo(tmp_path, monkeypatch):
    from test_galaxis import bj_kachel, konfig_mit_tmp, schicht
    from webapp import statisch
    from webapp.galaxis import GalaxisDienst
    # Objekt- und Planetenkataloge kämen aus dem Internet -> im Test leer
    monkeypatch.setattr(GalaxisDienst, "objekte", lambda self: {"objekte": [], "fehler": {}})
    monkeypatch.setattr(GalaxisDienst, "_planeten_je_stern", lambda self, q: {})
    monkeypatch.setattr(GalaxisDienst, "planeten_im_katalog", lambda self, q: [])
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    roh = bj_kachel(200, seed=6).reset_index(drop=True)
    roh["parallax_error"] = 0.05
    vorbereitet = bereite_kachel_auf(roh, schicht(k, "nah"), 8178.0)
    n = len(vorbereitet)                                 # wie eine DR4-Kachel: andere alte Nummer, erster Stern ohne, mit Bahn
    vorbereitet["dr3_source_id"] = pd.array([pd.NA, *(int(i) + 1 for i in vorbereitet["source_id"].iloc[1:])], dtype="Int64")
    vorbereitet["nss_typ"] = pd.array(["Orbital", *[None] * (n - 1)], dtype="string")
    vorbereitet["nss_periode"] = [365.0, *[np.nan] * (n - 1)]
    from scanner.katalog import Katalog
    kat = Katalog(release_ordner(k["galaxis"]["katalog_ordner"]), k["galaxis"]["schichten"])
    kat.speichere_kachel("nah", 0, vorbereitet)
    # zwei Sterne mit Infrarot-Treffer (Bit 1) und einer mit RUWE-Treffer (Bit 2)
    ids = vorbereitet["source_id"].to_numpy(np.int64)
    flags = pd.DataFrame({"source_id": ids[:3], "flags": [1, 1, 2], "hr_z": [0.5, -1.0, 2.0],
                          "kategorie": pd.array([None, None, None], dtype="string")})
    kat.speichere_flags(flags, {"sterne": 200})

    bericht = statisch.exportiere(k, "dr4", 50, tmp_path / "demo")
    assert bericht["sterne"] == 50 and bericht["mit_treffer"] >= 2
    for datei in ("konfig_de.json", "konfig_en.json", "status_de.json", "status_en.json", "objekte.json", "planeten.json"):
        assert (tmp_path / "demo" / datei).is_file(), datei
    status = json.loads((tmp_path / "demo" / "status_en.json").read_text(encoding="utf-8"))
    assert status["statisch"]["kacheln"]["nah"] == 1 and all(d["status"] == "statisch" for d in status["downloads"].values())
    assert status["archiv"]["benutzer"] is None                       # nie persönliche Daten in der Online-Demo
    konfig_en = json.loads((tmp_path / "demo" / "konfig_en.json").read_text(encoding="utf-8"))
    konfig_de = json.loads((tmp_path / "demo" / "konfig_de.json").read_text(encoding="utf-8"))
    assert konfig_en["detektoren"]["infrarot_ueberschuss"]["titel"] != konfig_de["detektoren"]["infrarot_ueberschuss"]["titel"]

    kopf, spalten = binaer.dekodiere(gzip.decompress((tmp_path / "demo" / "sterne.bin.gz").read_bytes()))
    assert not (tmp_path / "demo" / "sterne.bin").exists()
    assert kopf["statisch"] and kopf["anzahl"] == 50 and kopf["regeln"]["min_vertrauen"] == k["qualitaet"]["min_vertrauen"]
    assert set(ids[:2]) <= set(spalten["id"])                        # seltene Treffer immer dabei
    assert spalten["ra"].dtype == np.float64 and {"x", "parallax", "w3mpro", "hr_z", "rv_quelle"} <= set(spalten)
    j = int(np.flatnonzero(spalten["id"] == ids[0])[0])
    assert spalten["flags"][j] == 1 and spalten["hr_z"][j] == np.float32(0.5)
    e = int(np.flatnonzero(spalten["id"] == ids[1])[0])
    assert spalten["dr3_id"][j] == 0 and spalten["dr3_id"][e] == ids[1] + 1 and spalten["dr3_id"].dtype == np.int64
    assert kopf["codes"]["nss_typ"][spalten["nss_typ"][j]] == "Orbital" and spalten["nss_periode"][j] == 365.0
    assert kopf["codes"]["rv_quelle"][0] == ""                         # 0 = keine Radialgeschwindigkeit


def test_keine_persoenlichen_pfade_in_herkunft_und_demo(tmp_path):
    """Benutzername/-ordner dürfen weder in Berichten noch in der veröffentlichten Online-Demo stehen
    (passiert war: absoluter Katalogpfad in validierung.json der Demo)."""
    from pathlib import Path
    from scanner.herkunft import PROJEKT, herkunft, ohne_persoenliches
    from webapp.statisch import pruefe_ohne_persoenliches
    heim = Path("C:/Users/Erika")
    daten = {"katalog": str(PROJEKT / "daten" / "katalog"), "anderswo": "c:\\users\\erika\\Desktop\\x.fits", "n": 3}
    sauber = ohne_persoenliches(daten, heim=heim)
    assert sauber == {"katalog": "daten/katalog", "anderswo": "~/Desktop/x.fits", "n": 3}
    assert herkunft({}, {"katalog": str(PROJEKT / "daten")})["daten"]["katalog"] == "daten"
    # Endkontrolle des Exports: findet Benutzerordner und -namen, auch kleingeschrieben oder in JSON-Schreibweise
    (tmp_path / "ok.json").write_text('{"katalog": "daten/katalog"}', encoding="utf-8")
    pruefe_ohne_persoenliches(tmp_path, heim=heim)
    (tmp_path / "schlecht.json").write_text('{"k": "C:\\\\Users\\\\erika\\\\x"}', encoding="utf-8")
    with pytest.raises(RuntimeError, match=r"schlecht\.json"):
        pruefe_ohne_persoenliches(tmp_path, heim=heim)


def test_text_und_ja_nein_werte_der_detektoren_gehen_nicht_verloren():
    """Anlass: „hr_grund“ (Text) kam in der Online-Demo als leere Zahl an. Maßgeblich ist, was die Detektoren liefern."""
    import numpy as np
    import pandas as pd

    from scanner import detektoren
    from scanner.demo_daten import erzeuge_demo_daten
    from scanner.konfiguration import lade_konfiguration
    from webapp import statisch
    k = lade_konfiguration(Path(__file__).resolve().parent.parent / "konfiguration" / "config.toml")
    ergebnisse = detektoren.fuehre_alle_aus(detektoren.bereite_vor(erzeuge_demo_daten(45, seed=1), k["hr_diagramm"], 0.0), k)
    geprueft = set()
    for tabelle in ergebnisse.values():
        for s in set(tabelle.columns) & set(statisch.DETEKTOR_WERTE):
            ist_zahl = pd.api.types.is_numeric_dtype(tabelle[s]) and not pd.api.types.is_bool_dtype(tabelle[s])
            assert (s in statisch.F4_DETEKTOR) == ist_zahl, s
            geprueft.add(s)
    assert {"hr_grund", "gaia_bahn", "ir_basis"} & geprueft and np.all([s in statisch.KODIERT for s in statisch.KEINE_ZAHL])


def test_export_liest_nur_und_veroeffentlicht_nichts_ungeprueftes(tmp_path, monkeypatch):
    """Anlass: Der Export setzte einen angefangenen Download fort, und eine Fehlermeldung mit dem Benutzerordner lag
    schon im Veröffentlichungsordner, als die Prüfung abbrach."""
    from test_galaxis import bj_kachel, konfig_mit_tmp, schicht

    from scanner.katalog import Katalog
    from webapp import statisch
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    kat = Katalog(release_ordner(k["galaxis"]["katalog_ordner"]), k["galaxis"]["schichten"])
    kat.speichere_kachel("nah", 0, bereite_kachel_auf(bj_kachel(30, seed=1), schicht(k, "nah"), 8178.0))
    (kat.ordner / "download_soll_laufen.json").write_text('{"soll_laufen": true}', encoding="utf-8")
    gestartet = []
    monkeypatch.setattr(GalaxisDienst, "starte_download", lambda self, r: gestartet.append(r))
    monkeypatch.setattr(GalaxisDienst, "_pflege_kataloge", lambda self: gestartet.append("pflege"))
    monkeypatch.setattr(GalaxisDienst, "_planeten_je_stern", lambda self, q: {})
    monkeypatch.setattr(GalaxisDienst, "planeten_im_katalog", lambda self, q: [])
    ziel = tmp_path / "demo"
    monkeypatch.setattr(GalaxisDienst, "objekte", lambda self: {"objekte": [], "fehler": {"Pulsare": "weg"}})
    with pytest.raises(RuntimeError, match="Pulsare"):
        statisch.exportiere(k, "dr4", 20, ziel)
    monkeypatch.setattr(GalaxisDienst, "objekte", lambda self: {"objekte": [], "fehler": {}})
    monkeypatch.setattr(statisch, "pruefe_ohne_persoenliches", lambda o: (_ for _ in ()).throw(RuntimeError("persönlich")))
    with pytest.raises(RuntimeError, match="persönlich"):
        statisch.exportiere(k, "dr4", 20, ziel)
    assert not ziel.exists() and gestartet == []


def test_persoenliches_wird_auch_in_gepackten_dateien_gefunden(tmp_path):
    from webapp.statisch import pruefe_ohne_persoenliches
    heim = Path("C:/Users/Erika")
    (tmp_path / "sterne.bin.gz").write_bytes(gzip.compress(b"x" * 500 + b"alles gut"))
    pruefe_ohne_persoenliches(tmp_path, heim=heim)
    (tmp_path / "sterne.bin.gz").write_bytes(gzip.compress(b"x" * 500 + b"C:/Users/Erika/daten"))
    with pytest.raises(RuntimeError, match="persönliche Angaben"):
        pruefe_ohne_persoenliches(tmp_path, heim=heim)
