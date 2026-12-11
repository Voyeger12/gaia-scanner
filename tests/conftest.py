"""Gemeinsame Test-Einstellungen.

Tests dürfen nie von lokal geladenen Daten abhängen (auf GitHub gibt es sie nicht): Die 3D-Staubkarte
(daten/staubkarte.npz) ist darum in allen Tests ausgeschaltet – ein Test, der sie braucht, setzt sie selbst.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def ohne_lokale_staubkarte(monkeypatch):
    from scanner import staubkarte
    monkeypatch.setattr(staubkarte, "lade", lambda pfad: None)


@pytest.fixture(autouse=True)
def ohne_pma_download(monkeypatch):
    """Tests laden nie die Hipparcos–Gaia-Tabelle aus dem Internet (VizieR)."""
    from webapp.galaxis import GalaxisDienst
    monkeypatch.setattr(GalaxisDienst, "_lade_pma", lambda self, ordner: None)
