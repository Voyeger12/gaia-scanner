"""Bewertung (S0, S1, S2) und Aufwandssteckbrief von Omega, ohne echte Daten und ohne PyTorch."""

import json
from pathlib import Path

import numpy as np
import pytest

from argus.merkmale import BEWERTET, FRAGEN, PAARE
from argus.vergleich import seltenheit
from omega import aufwand, bewertung

WURZEL = Path(__file__).resolve().parents[1]


def _roh(n: int, samen: int) -> dict[str, np.ndarray]:
    r = np.random.default_rng(samen)
    w = r.exponential(1.0, (n, len(PAARE)))
    w[r.random(w.shape) < 0.05] = np.nan
    return {"wahrsch": w, "abstand": np.where(np.isfinite(w), np.abs(r.normal(0, 1, w.shape)), np.nan),
            "nll": r.normal(0, 1, w.shape), "kette": r.normal(0, 1, (n, len(bewertung.KETTEN)))}


def test_bewertungscode_ist_eingefroren():
    """S0 heißt unverändert: die Bewertungsdateien gleichen dem Tag argus-1.0-eingefroren."""
    for datei, soll in bewertung.EINGEFROREN.items():
        assert bewertung.quelltext_sha(WURZEL / datei) == soll, datei


def test_s0_wie_argus1():
    """Neutrale Stellung: S0 ist genau die Zusammenfassung aus argus.schluss.Gruppe.fragen."""
    roh, eich = _roh(3000, 1), _roh(5000, 2)
    r = bewertung.raenge(roh, eich)
    erwartet = seltenheit([roh["wahrsch"]], [eich["wahrsch"]])
    erwartet["Staub"] = seltenheit([roh["wahrsch"], roh["abstand"]], [eich["wahrsch"], eich["abstand"]])["Staub"]
    assert set(r) == set(FRAGEN)
    for f in FRAGEN:
        assert r[f].tobytes() == erwartet[f].tobytes()


def test_s1_und_s2():
    roh, eich = _roh(2000, 3), _roh(4000, 4)
    s1 = bewertung.raenge(roh, eich, stellung={"score": "S1"})
    assert set(s1) == set(FRAGEN)
    i = BEWERTET.index("lg_ruwe")
    spalten = [k for k, (_, z) in enumerate(PAARE) if z == "lg_ruwe"]
    roh["nll"][0, spalten] = 50.0                                    # extrem unwahrscheinlich -> kleinster Rang
    assert bewertung.raenge(roh, eich, stellung={"score": "S1"})["Bewegung"][0] == pytest.approx(len(FRAGEN["Bewegung"]) / (1 + len(eich["nll"])))
    assert i >= 0
    s2 = bewertung.raenge(roh, eich, stellung={"score": "S2"})
    assert list(s2) == list(bewertung.KETTEN) and all(len(v) == 2000 for v in s2.values())
    with pytest.raises(ValueError):
        bewertung.raenge(roh, eich, stellung={"score": "S3"})


def test_grenze_haelt_meldequote():
    eich = _roh(20_000, 5)
    r = bewertung.raenge(eich, eich, selbst=True)
    g = bewertung.grenzen(r)
    for f, ja in bewertung.gemeldet(r, g).items():
        assert ja.mean() <= 0.0015, f                                 # Budget 0,1 %, Gleichstände eingeschlossen


def test_steckbrief(tmp_path):
    with aufwand.Steckbrief("probe", tmp_path) as s:
        s.melde(gesehene_sterne=10, parameter=5)
        sum(range(10_000))
    brief = json.loads((tmp_path / "aufwand_probe.json").read_text(encoding="utf-8"))
    assert brief["abgeschlossen"] and brief["gesehene_sterne"] == 10 and brief["epochen"] is None
    assert brief["zeit_s"] >= 0 and brief["hoechster_arbeitsspeicher_mb"] > 1
    with pytest.raises(KeyError):
        s.melde(unbekannt=1)


def test_steckbrief_bei_abbruch(tmp_path):
    with pytest.raises(RuntimeError):
        with aufwand.Steckbrief("abbruch", tmp_path):
            raise RuntimeError("Lauf entgleist")
    assert json.loads((tmp_path / "aufwand_abbruch.json").read_text(encoding="utf-8"))["abgeschlossen"] is False
