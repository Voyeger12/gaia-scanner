"""Aufbewahrung der Archiv-Zugangsdaten auf diesem Rechner.

Windows: verschlüsselt mit DPAPI (Data Protection API). Den Schlüssel verwaltet Windows,
er hängt am Benutzerkonto: Eine kopierte Datei ist auf einem anderen Rechner oder unter
einem anderen Konto wertlos. Programme, die unter demselben Konto laufen, können sie
weiterhin entschlüsseln; davor schützt DPAPI nicht.

Andere Systeme: Textdatei, die nur der eigene Benutzer lesen darf (Rechte 0600).
"""

from __future__ import annotations

import base64
import os
import sys
from pathlib import Path

KENNUNG = "gaia-scanner-dpapi-1"      # erste Zeile einer verschlüsselten Datei


class TresorFehler(Exception):
    """Die Datei lässt sich hier nicht entschlüsseln (anderer Rechner, anderes Konto, beschädigt)."""


if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

    VERSCHLUESSELT = True
    _OHNE_FENSTER = 0x1               # CRYPTPROTECT_UI_FORBIDDEN

    class _Blob(ctypes.Structure):
        _fields_ = [("laenge", wintypes.DWORD), ("daten", ctypes.POINTER(ctypes.c_char))]

    _crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    _kernel32.LocalFree.restype = ctypes.c_void_p
    for _funktion in (_crypt32.CryptProtectData, _crypt32.CryptUnprotectData):
        _funktion.argtypes = [ctypes.POINTER(_Blob), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
                              ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(_Blob)]
        _funktion.restype = wintypes.BOOL

    def _dpapi(funktion, daten: bytes) -> bytes:
        puffer = ctypes.create_string_buffer(daten, len(daten))
        ein, aus = _Blob(len(daten), ctypes.cast(puffer, ctypes.POINTER(ctypes.c_char))), _Blob()
        if not funktion(ctypes.byref(ein), None, None, None, None, _OHNE_FENSTER, ctypes.byref(aus)):
            raise TresorFehler(f"Windows-Fehler {ctypes.get_last_error()}")
        try:
            return ctypes.string_at(aus.daten, aus.laenge)
        finally:
            _kernel32.LocalFree(aus.daten)

    def _verschluessele(daten: bytes) -> bytes:
        return _dpapi(_crypt32.CryptProtectData, daten)

    def _entschluessele(daten: bytes) -> bytes:
        return _dpapi(_crypt32.CryptUnprotectData, daten)
else:
    VERSCHLUESSELT = False

    def _entschluessele(daten: bytes) -> bytes:
        raise TresorFehler("Die Datei wurde unter Windows verschlüsselt")


def ist_verschluesselt(pfad: str | Path) -> bool:
    with open(pfad, "rb") as datei:
        return datei.readline().strip() == KENNUNG.encode()


def lies(pfad: str | Path) -> tuple[str, str]:
    """Benutzername und Passwort aus der Datei, egal ob verschlüsselt oder alte Textdatei."""
    text = Path(pfad).read_text(encoding="utf-8")
    if ist_verschluesselt(pfad):
        try:
            text = _entschluessele(base64.b64decode("".join(text.splitlines()[1:]), validate=True)).decode("utf-8")
        except ValueError:            # kaputtes Base64 oder UTF-8; ohne Ursache, damit kein Inhalt ins Protokoll kommt
            raise TresorFehler("Die Datei ist beschädigt") from None
    zeilen = text.splitlines()
    if len(zeilen) < 2:
        raise TresorFehler("Die Datei ist unvollständig")
    return zeilen[0].strip(), zeilen[1].strip()


def speichere(pfad: str | Path, benutzer: str, passwort: str) -> None:
    """Schreibt die Datei in einem Zug neu; eine halb geschriebene Datei kann nicht entstehen."""
    pfad = Path(pfad)
    inhalt = f"{benutzer}\n{passwort}\n".encode()
    if sys.platform == "win32":
        inhalt = f"{KENNUNG}\n{base64.b64encode(_verschluessele(inhalt)).decode()}\n".encode()
    neu = pfad.with_name(pfad.name + ".neu")
    neu.unlink(missing_ok=True)
    try:
        with os.fdopen(os.open(neu, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600), "wb") as datei:
            datei.write(inhalt)
        os.replace(neu, pfad)
    finally:
        neu.unlink(missing_ok=True)
