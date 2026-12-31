"""Aufbewahrung der Archiv-Zugangsdaten auf diesem Rechner. Das Passwort wird nie im Klartext gespeichert.

Windows: verschlüsselt mit DPAPI (Data Protection API) in der Zugangsdaten-Datei. Den Schlüssel verwaltet Windows, er hängt am
Benutzerkonto: Eine kopierte Datei ist auf einem anderen Rechner oder unter einem anderen Konto wertlos.

Linux und macOS: im Schlüsselbund des Systems (Paket keyring); in der Datei steht nur der Benutzername. Gibt es keinen sicheren
Schlüsselbund, wird nichts gespeichert (TresorFehler) und die Anmeldung gilt bis zum Beenden der App.

Grenze beider Verfahren: Programme, die unter demselben Benutzerkonto laufen, können das Passwort weiterhin abfragen.
"""

from __future__ import annotations

import base64
import os
import sys
from pathlib import Path

from ..dateien import ersetze, geduldig

DPAPI = "gaia-scanner-dpapi-1"                    # erste Zeile der Datei: so ist das Passwort aufbewahrt
SCHLUESSELBUND = "gaia-scanner-schluesselbund-1"
DIENST = "Gaia Scanner (ESA Gaia Archive)"        # Name des Eintrags im Schlüsselbund


class TresorFehler(Exception):
    """Zugangsdaten lassen sich hier nicht lesen oder nicht sicher speichern. Der Text enthält nie Zugangsdaten."""


if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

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
    def _verschluessele(daten: bytes) -> bytes:
        raise TresorFehler("DPAPI gibt es nur unter Windows")

    def _entschluessele(daten: bytes) -> bytes:
        raise TresorFehler("unter Windows verschlüsselt")


def _mit_dpapi() -> bool:
    return sys.platform == "win32"


def _schluesselbund():
    """Der Schlüsselbund des Systems. Ersatzlösungen, die selbst nur in Textdateien schreiben, haben eine Priorität unter 1."""
    try:
        import keyring
        bund = keyring.get_keyring()
        sicher = float(bund.priority) >= 1
    except Exception as fehler:       # noqa: BLE001 – je nach System fehlen Dienste oder Bibliotheken
        raise TresorFehler(f"Schlüsselbund nicht verfügbar: {type(fehler).__name__}") from None
    if not sicher:
        raise TresorFehler("kein sicherer Schlüsselbund gefunden")
    return bund


def _zeilen(pfad: str | Path) -> list[str]:
    # utf-8-sig: Der Windows-Editor stellt dem Text unsichtbare Zeichen voran; sie gehören nicht zum Benutzernamen
    return geduldig(Path(pfad).read_text, encoding="utf-8-sig").splitlines()


def ist_klartext(pfad: str | Path) -> bool:
    """Datei aus einer älteren Version: Zeile 1 Benutzername, Zeile 2 Passwort."""
    return _zeilen(pfad)[:1] not in ([DPAPI], [SCHLUESSELBUND])


def lies(pfad: str | Path) -> tuple[str, str]:
    """Benutzername und Passwort, egal wie sie aufbewahrt sind."""
    zeilen = _zeilen(pfad)
    if zeilen[:1] == [SCHLUESSELBUND]:
        benutzer = "".join(zeilen[1:2])
        try:
            passwort = _schluesselbund().get_password(DIENST, benutzer)
        except TresorFehler:
            raise
        except Exception as fehler:   # noqa: BLE001 – gesperrt oder abgelehnt
            raise TresorFehler(f"Schlüsselbund: {type(fehler).__name__}") from None
        if not passwort:
            raise TresorFehler("kein Eintrag im Schlüsselbund")
        return benutzer, passwort
    if zeilen[:1] == [DPAPI]:
        try:
            zeilen = _entschluessele(base64.b64decode("".join(zeilen[1:]), validate=True)).decode("utf-8").splitlines()
        except ValueError:            # kaputtes Base64 oder UTF-8; ohne Ursache, damit kein Inhalt ins Protokoll kommt
            raise TresorFehler("Datei beschädigt") from None
    if len(zeilen) < 2:
        raise TresorFehler("Datei unvollständig")
    return zeilen[0].strip(), zeilen[1].strip()


def speichere(pfad: str | Path, benutzer: str, passwort: str) -> None:
    """Speichert verschlüsselt oder gar nicht (TresorFehler)."""
    pfad = Path(pfad)
    if _mit_dpapi():
        geheim = base64.b64encode(_verschluessele(f"{benutzer}\n{passwort}\n".encode())).decode()
        inhalt = f"{DPAPI}\n{geheim}\n"
    else:
        try:
            _schluesselbund().set_password(DIENST, benutzer, passwort)
        except TresorFehler:
            raise
        except Exception as fehler:   # noqa: BLE001 – gesperrt oder abgelehnt
            raise TresorFehler(f"Schlüsselbund: {type(fehler).__name__}") from None
        inhalt = f"{SCHLUESSELBUND}\n{benutzer}\n"
    neu = pfad.with_name(pfad.name + ".neu")
    neu.unlink(missing_ok=True)
    try:
        with os.fdopen(os.open(neu, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as datei:
            datei.write(inhalt)
        ersetze(neu, pfad)
    finally:
        neu.unlink(missing_ok=True)


def loesche(pfad: str | Path) -> None:
    """Datei und, falls vorhanden, den Eintrag im Schlüsselbund entfernen."""
    pfad = Path(pfad)
    try:
        if pfad.is_file() and _zeilen(pfad)[:1] == [SCHLUESSELBUND]:
            _schluesselbund().delete_password(DIENST, "".join(_zeilen(pfad)[1:2]))
    except Exception as fehler:       # noqa: BLE001 – die Datei muss trotzdem weg; ohne sie wird der Eintrag nicht mehr benutzt
        raise TresorFehler(f"Eintrag im Schlüsselbund nicht gelöscht: {type(fehler).__name__}") from None
    finally:
        geduldig(pfad.unlink, missing_ok=True)
