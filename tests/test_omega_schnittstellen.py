"""Verbindliche Schnittstellen von Omega (ohne PyTorch)."""

import pytest

from omega import schnittstellen as S


def test_layout():
    lay = S.Zustandslayout()
    assert lay.plaetze(False) == 13 and lay.plaetze(True) == 16
    assert lay.bereich("stern") == slice(0, 8) and lay.bereich("beobachtung") == slice(8, 12) and lay.bereich("steuerung") == slice(12, 13)
    assert lay.bereich("hypothesen") == slice(13, 16)
    with pytest.raises(ValueError):
        lay.bereich("hypothesen", mit_hypothesen=False)


def test_konfiguration():
    k = S.neutral()
    assert all(k.stellung(n) == v[0] for n, v in S.SCHALTER.items()) and k.offene_wege() == ["belege"]
    k2 = k.mit(residuen="an", koordination="gelernt")
    assert k2.an("residuen") and k2.stellung("koordination") == "gelernt" and "residuen" in k2.offene_wege()
    with pytest.raises(KeyError):
        k.mit(gibt_es_nicht="an")
    with pytest.raises(ValueError):
        k.mit(residuen="vielleicht")
    with pytest.raises(ValueError):
        S.Konfiguration(breite=30, koepfe=4)


def test_jeder_weg_hat_einen_schalter_und_jede_schnittstelle_eine_form():
    assert all(s is None or s in S.SCHALTER for s in S.WEGE.values())
    assert all(len(v) == 3 and all(v) for v in S.SCHNITTSTELLEN.values())
    assert {"koordinator", "spur", "anfragen", "gedaechtnis", "hypothesen", "beobachtungsmodell"} <= set(S.SCHNITTSTELLEN)
