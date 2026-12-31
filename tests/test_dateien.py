"""Dateien lesen und ersetzen, während sie gesperrt sind (scanner/dateien.py)."""

from __future__ import annotations

import sys
import threading
import time

import numpy as np
import pandas as pd
import pytest

from scanner import dateien
from scanner.katalog import Katalog


def test_geduldig_wartet_nur_bei_gesperrter_datei(monkeypatch):
    monkeypatch.setattr(dateien.time, "sleep", lambda s: None)
    rufe = []

    def gesperrt(n, fehler):
        rufe.append(n)
        if len(rufe) <= n:
            raise fehler("gesperrt")
        return "gelesen"
    assert dateien.geduldig(gesperrt, 3, PermissionError) == "gelesen" and len(rufe) == 4
    rufe.clear()
    with pytest.raises(PermissionError):                   # dauerhaft gesperrt: der echte Fehler kommt an
        dateien.geduldig(gesperrt, 99, PermissionError)
    assert len(rufe) == 8
    rufe.clear()
    with pytest.raises(FileNotFoundError):                 # andere Fehler sofort
        dateien.geduldig(gesperrt, 99, FileNotFoundError)
    assert len(rufe) == 1


@pytest.mark.skipif(sys.platform != "win32", reason="nur Windows sperrt Dateien beim Öffnen")
def test_katalog_liest_trotz_kurzer_sperre(tmp_path):
    """So geschehen am 25.12.2026 (GitHub, Windows): Eine Kachel wurde genau beim Lesen ersetzt -> PermissionError."""
    import ctypes
    k = Katalog(tmp_path, [{"name": "nah"}])
    datei = k.kachel_datei("nah", 3)
    dateien.schreibe_tabelle(pd.DataFrame({"source_id": np.arange(5)}), datei)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.restype = ctypes.c_void_p
    griff = kernel.CreateFileW(str(datei), 0x80000000, 0, None, 3, 0, None)          # lesen, ohne Freigabe für andere
    assert griff not in (None, ctypes.c_void_p(-1).value)
    with pytest.raises(PermissionError):                   # Gegenprobe: Die Sperre wirkt wirklich
        datei.read_bytes()
    threading.Timer(0.3, lambda: kernel.CloseHandle(ctypes.c_void_p(griff))).start()
    start = time.time()
    assert k.kacheln_ohne_spalte("nah", "fidelity") == [3] and time.time() - start > 0.2


def test_schreiben_hinterlaesst_nie_eine_halbe_datei(tmp_path, monkeypatch):
    ziel = tmp_path / "neu" / "flags.json"
    dateien.schreibe_text("alt", ziel)
    monkeypatch.setattr(dateien, "ersetze", lambda neu, z: (_ for _ in ()).throw(OSError("Platte voll")))
    with pytest.raises(OSError):
        dateien.schreibe_text("neu", ziel)
    assert ziel.read_text(encoding="utf-8") == "alt"
