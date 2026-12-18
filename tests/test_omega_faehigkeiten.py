"""Fähigkeitsprüfung von Omega (Entwurf): Register und Messfunktionen."""

import numpy as np
import pytest

from omega import faehigkeiten as F


def test_register_vollstaendig():
    assert [f.nr for f in F.FAEHIGKEITEN] == [f"F{i}" for i in range(1, 10)]
    for f in F.FAEHIGKEITEN:
        assert f.aufgabe and f.mass and f.vergleich and f.daten and f.ab.startswith("Ω")
        assert "holdout" not in f.daten.lower() and "vergleich" not in f.daten.lower()   # Prüfung nie auf gesperrten Sternen


def test_f1_platz():
    a = np.array([[5.0, 1.0, np.nan], [1.0, 2.0, 3.0], [2.0, 2.0, 1.0]])
    r = F.f1_platz(a, np.array([0, 0, 1]))
    # Plätze: 1; 3; 2 (Gleichstand zählt gegen den vertauschten Wert)
    assert r["platz1"] == pytest.approx(1 / 3) and r["kehrwert"] == pytest.approx((1 + 1 / 3 + 1 / 2) / 3)
    assert r["zufall_platz1"] == pytest.approx((1 / 2 + 1 / 3 + 1 / 3) / 3)
    with pytest.raises(ValueError):
        F.f1_platz(a, np.array([2, 0, 0]))


def test_f1_zufall_trifft_zufall():
    r = np.random.default_rng(1)
    a = r.normal(size=(50_000, 13))
    a[r.random(a.shape) < 0.2] = np.nan
    v = np.array([r.choice(np.flatnonzero(np.isfinite(z))) for z in a])
    e = F.f1_platz(a, v)
    assert abs(e["platz1"] - e["zufall_platz1"]) < 0.006


def test_logit():
    assert F.logit(0.5) == pytest.approx(0.0) and np.isfinite(F.logit(1.0))
