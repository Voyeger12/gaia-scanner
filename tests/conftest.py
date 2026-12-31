"""Gemeinsame Test-Einstellungen.

Tests dürfen nie von lokal geladenen Daten abhängen (auf GitHub gibt es sie nicht): Die 3D-Staubkarte
(daten/staubkarte.npz) ist darum in allen Tests ausgeschaltet – ein Test, der sie braucht, setzt sie selbst.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True, scope="session")
def ohne_internet():
    """Verbindungen nach außen scheitern sofort. Anlass (15.12.2026): Einige Tests fragten unbemerkt echte Archive; war
    VizieR gestört, warteten sie minutenlang auf eine Antwort. Verbindungen im eigenen Rechner bleiben erlaubt."""
    import socket
    echt = socket.getaddrinfo

    def nur_lokal(host, *args, **kwargs):
        name = host.decode() if isinstance(host, bytes) else host
        if name in (None, "", "localhost", "127.0.0.1", "::1", "0.0.0.0"):
            return echt(host, *args, **kwargs)
        raise socket.gaierror(f"Tests laufen ohne Internet ({name})")
    with pytest.MonkeyPatch.context() as m:
        m.setattr(socket, "getaddrinfo", nur_lokal)
        yield


@pytest.fixture(autouse=True, scope="session")
def ohne_echtes_protokoll(tmp_path_factory):
    """Tests, die das ganze Programm starten, schreiben nicht in die Protokolldatei, die man zur Fehlersuche liest."""
    from scanner import protokoll
    with pytest.MonkeyPatch.context() as m:
        m.setattr(protokoll, "DATEI", tmp_path_factory.mktemp("protokoll") / "gaia-scanner.log")
        yield


@pytest.fixture(autouse=True, scope="session")
def ohne_echten_schluesselbund():
    """Tests lesen und schreiben nie im Schlüsselbund des Rechners."""
    import keyring
    from keyring.backends.fail import Keyring
    keyring.set_keyring(Keyring())


@pytest.fixture(autouse=True)
def ohne_lokale_staubkarte(monkeypatch):
    from scanner import staubkarte
    monkeypatch.setattr(staubkarte, "lade", lambda pfad: None)


@pytest.fixture(autouse=True)
def ohne_pma_download(monkeypatch):
    """Tests laden nie die Hipparcos–Gaia-Tabelle aus dem Internet (VizieR)."""
    from webapp.galaxis import GalaxisDienst
    monkeypatch.setattr(GalaxisDienst, "_lade_pma", lambda self, ordner: None)


class ErsatzSchluesselbund:
    """Schlüsselbund im Speicher (wie macOS-Schlüsselbund oder Secret Service unter Linux)."""

    def __init__(self, priority=5):
        self.priority, self.eintraege = priority, {}

    def get_password(self, dienst, benutzer):
        return self.eintraege.get((dienst, benutzer))

    def set_password(self, dienst, benutzer, passwort):
        self.eintraege[dienst, benutzer] = passwort

    def delete_password(self, dienst, benutzer):
        del self.eintraege[dienst, benutzer]


@pytest.fixture(params=["dpapi", "schluesselbund"])
def aufbewahrung(request, monkeypatch):
    """Beide Arten der Aufbewahrung; die Schlüsselbund-Seite läuft auf jedem System."""
    if request.param == "dpapi" and sys.platform != "win32":
        pytest.skip("DPAPI gibt es nur unter Windows")
    import keyring

    from scanner.archiv import tresor
    bund = ErsatzSchluesselbund()
    monkeypatch.setattr(keyring, "get_keyring", lambda: bund)
    monkeypatch.setattr(tresor, "_mit_dpapi", lambda: request.param == "dpapi")
    return bund
