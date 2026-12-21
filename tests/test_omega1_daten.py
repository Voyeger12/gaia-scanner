"""Ω1: Arme und Zusatzeingaben (ohne echte Daten, ohne PyTorch)."""

import numpy as np

from argus import merkmale as M
from omega import herkunft as H
from omega.omega1_daten import ARME, MIT_FEHLER, ZUSATZ, leckgerechte_gruppen, plan, zusatz


def _gruppe(gruppen, erstes):
    return next(g for g in gruppen if g[0] == erstes)


def test_leckgerechte_gruppen():
    lg = leckgerechte_gruppen()
    assert len(lg) == len(M.GRUPPEN) and all(lg[i][:len(g)] == list(g) for i, g in enumerate(M.GRUPPEN))
    assert set(_gruppe(lg, "abs_g")) == {"abs_g", "lg_schaerfe_parallaxe", "lg_tempo"}
    assert set(_gruppe(lg, "bp_rp")) == {"bp_rp", "farbguete"}
    assert set(_gruppe(lg, "farbguete")) == {"farbguete", "bp_rp"}
    assert _gruppe(lg, "g_w3") == ["g_w3"] and _gruppe(lg, "lg_ruwe") == ["lg_ruwe"]
    assert "g_mag" not in {m for g in lg for m in g}               # G ist ausgenommen (Modulbeschreibung)


def test_plaene():
    s, m, e = plan("standard"), plan("masken"), plan("e2")
    assert s["merkmale"] == list(H.EINGABE) and s["bewertet"] == len(M.BEWERTET) == m["bewertet"] == e["bewertet"]
    assert s["paare"] == m["paare"] == e["paare"]                   # gleiche Prüfaufgaben in allen Armen
    assert e["merkmale"] == list(H.EINGABE) + ZUSATZ
    for g_s, g_e in zip(s["gruppen"], e["gruppen"]):
        verdeckt = {e["merkmale"][i] for i in g_s}
        dazu = {e["merkmale"][i] for i in g_e} - verdeckt
        assert dazu == {f"lg_fehler_{x}" for x in verdeckt if x in MIT_FEHLER}   # der Fehler eines verdeckten Bandes ist mitverdeckt
    assert set(ARME) == {"e0_5", "r09_mlp", "r09_resmlp", "r09_tabm", "e2", "masken", "klein"}
    assert sum(a["laeufe"] for a in ARME.values()) == 32


def test_zusatz_unbekannt_ist_luecke():
    f = np.zeros((3, len(M.BEWERTET)), dtype=np.float32)
    f[0, M.BEWERTET.index("g_ks")] = 0.01
    x = zusatz(f, np.array([[0.1, -0.2, 0.3]] * 3))
    assert x.shape == (3, len(ZUSATZ))
    assert np.isclose(x[0, MIT_FEHLER.index("g_ks")], -2) and np.isnan(x[1, MIT_FEHLER.index("g_ks")])
    assert np.allclose(x[:, -3:], [0.1, -0.2, 0.3])
