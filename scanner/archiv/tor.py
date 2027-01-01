"""Tor nach außen: Jeder Abruf aus dem Internet geht hier durch, mit denselben Regeln.

  Server    Nur die Server in ERLAUBT, nur über HTTPS. Das gilt auch für jede Umleitung.
  Größe     Höchstens 'hoechstens_mb' nach dem Entpacken. So füllt weder eine falsche Antwort noch eine gepackte Bombe den Speicher.
  Zeit      'pause_s' ohne ein einziges Byte oder 'gesamt_s' insgesamt, dann ist Schluss. Auch wenn ein Server nur tröpfchenweise schickt.
  Verfahren Mindestens TLS 1.2, nur Verschlüsselung mit Forward Secrecy und Echtheitsprüfung (Empfehlung des BSI, TR-02102-2).

Aufträge und Anmeldung beim Gaia-Archiv laufen über die Bibliothek astroquery. Sie bekommt ihre Verbindungen ebenfalls von hier
(schuetze_astroquery), mit denselben Regeln und eigenen Grenzen. Umleitungen auf andere Server folgt sie nicht.
"""

from __future__ import annotations

import http.client
import logging
import socket
import ssl
import threading
import time
import zlib
from collections.abc import Iterator
from functools import lru_cache
from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

import requests
from requests.adapters import HTTPAdapter

from ..netzwache import ERLAUBT

if TYPE_CHECKING:
    from requests import PreparedRequest, Response

log = logging.getLogger(__name__)

SCHEMA = "https"
VERFAHREN = "ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM"     # für TLS 1.2; bei TLS 1.3 sind alle Verfahren geeignet
UMLEITUNGEN = 5
MB = 1_000_000
# Gaia-Archiv: Die größten Kacheln belegen geladen rund 10 MB. Die Grenzen lassen viel Luft und schützen trotzdem den Arbeitsspeicher.
GAIA_MB, GAIA_ENTPACKT_MB = 500, 2000
GAIA_KOPF_S, GAIA_PAUSE_S, GAIA_GESAMT_S = 600.0, 300.0, 1800.0


class TorFehler(requests.RequestException):
    """Das Tor hat eine Verbindung abgelehnt oder abgebrochen."""


class ZuLangsam(TorFehler, requests.exceptions.Timeout):
    """Die Gesamtzeit ist abgelaufen."""


def _abbruch(art: type[TorFehler], grund: str) -> TorFehler:
    log.warning("Verbindung abgelehnt oder abgebrochen: %s", grund)
    return art(grund)


def _pruefe_ziel(url: str) -> str:
    """Rechnername, wenn das Ziel erlaubt ist. In der Meldung steht nie die ganze Adresse: Sie kann Suchbegriffe enthalten."""
    teile = urlsplit(url)
    rechner = (teile.hostname or "").lower()
    if teile.scheme != SCHEMA:
        grund = f"Verbindung zu {rechner} ist nicht verschlüsselt ({teile.scheme})."
    elif rechner not in ERLAUBT:
        grund = f"Server {rechner} steht nicht auf der Liste erlaubter Server."
    else:
        return rechner
    raise _abbruch(TorFehler, grund)


@lru_cache(maxsize=1)
def tls_regeln() -> ssl.SSLContext:
    regeln = ssl.create_default_context()
    regeln.minimum_version = ssl.TLSVersion.TLSv1_2
    regeln.set_ciphers(VERFAHREN)
    return regeln


class _Adapter(HTTPAdapter):
    def init_poolmanager(self, *args: Any, **kwargs: Any) -> Any:
        return super().init_poolmanager(*args, **kwargs, ssl_context=tls_regeln())

    def proxy_manager_for(self, *args: Any, **kwargs: Any) -> Any:
        return super().proxy_manager_for(*args, **kwargs, ssl_context=tls_regeln())


class _Sitzung(requests.Session):
    """Prüft jede einzelne Anfrage. requests schickt auch Umleitungen durch send()."""

    def __init__(self) -> None:
        super().__init__()
        self.max_redirects = UMLEITUNGEN
        self.headers["User-Agent"] = "gaia-scanner"
        self.mount("https://", _Adapter())

    def send(self, request: PreparedRequest, **kwargs: Any) -> Response:
        _pruefe_ziel(request.url or "")
        return super().send(request, **kwargs)


def _oeffne(sitzung: _Sitzung, art: str, url: str, pause_s: float, ende: float, weiteres: dict[str, Any]) -> Response:
    """Anfrage senden und auf die Kopfzeilen warten. In einem eigenen Thread, weil sich die Zeit bis dahin sonst nicht sicher begrenzen lässt:
    Namensauflösung und tröpfchenweise Kopfzeilen kennen kein Zeitlimit."""
    ablage: dict[str, Any] = {}

    def sende() -> None:
        try:
            ablage["antwort"] = sitzung.request(art, url, timeout=(min(30.0, pause_s), pause_s), stream=True, **weiteres)
        except BaseException as fehler:       # noqa: BLE001 – wird im wartenden Thread ausgelöst
            ablage["fehler"] = fehler

    helfer = threading.Thread(target=sende, daemon=True, name="tor")
    helfer.start()
    helfer.join(max(0.0, ende - time.monotonic()))
    if "fehler" in ablage:
        raise ablage["fehler"]
    if "antwort" not in ablage:
        raise _abbruch(ZuLangsam, f"{urlsplit(url).hostname} hat nicht rechtzeitig geantwortet.")
    return ablage["antwort"]


def _lies(antwort: Response, grenze: int, ende: float) -> Iterator[bytes]:
    import urllib3
    rechner, gelesen = urlsplit(antwort.url).hostname, 0
    zu_gross = f"Antwort von {rechner} ist größer als erwartet (Grenze {grenze / MB:.3g} MB)."
    laenge = antwort.headers.get("Content-Length", "")
    if laenge.isdigit() and int(laenge) > grenze and antwort.request.method != "HEAD":
        raise _abbruch(TorFehler, zu_gross)
    while True:
        try:
            # read1 liefert, was schon da ist. read würde warten, bis der Puffer voll ist, und ein langsamer Server hielte uns beliebig lange auf
            stueck = antwort.raw.read1(1 << 18, decode_content=True)
        except urllib3.exceptions.ReadTimeoutError as fehler:
            raise requests.exceptions.ReadTimeout(f"{rechner} schickt nichts mehr.") from fehler
        except urllib3.exceptions.DecodeError as fehler:
            raise requests.exceptions.ContentDecodingError(f"Antwort von {rechner} ist beschädigt.") from fehler
        except (urllib3.exceptions.HTTPError, OSError) as fehler:
            raise requests.exceptions.ConnectionError(f"Verbindung zu {rechner} ist abgerissen ({type(fehler).__name__}).") from fehler
        if not stueck:
            log.debug("Abruf von %s: %.2f MB", rechner, gelesen / MB)
            return
        gelesen += len(stueck)
        if gelesen > grenze:
            raise _abbruch(TorFehler, zu_gross)
        if time.monotonic() > ende:
            raise _abbruch(ZuLangsam, f"{rechner} hat für die Antwort zu lange gebraucht.")
        yield stueck


def stuecke(url: str, *, art: str = "GET", hoechstens_mb: float, pause_s: float = 60, gesamt_s: float = 600, **weiteres: Any) -> Iterator[bytes]:
    """Antwort stückweise, für große Dateien. Fehlercodes des Servers werden zu requests.HTTPError."""
    ende = time.monotonic() + gesamt_s
    with _Sitzung() as sitzung:
        antwort = _oeffne(sitzung, art, url, pause_s, ende, weiteres)
        with antwort:
            antwort.raise_for_status()
            yield from _lies(antwort, round(hoechstens_mb * MB), ende)


def hole(url: str, *, art: str = "GET", hoechstens_mb: float, pause_s: float = 60, gesamt_s: float = 600, **weiteres: Any) -> Response:
    """Ganze Antwort (.text, .content, .headers wie bei requests). weiteres: params, data, files, headers.
    Fehlercodes des Servers werden zu requests.HTTPError."""
    ende = time.monotonic() + gesamt_s
    with _Sitzung() as sitzung:
        antwort = _oeffne(sitzung, art, url, pause_s, ende, weiteres)
        with antwort:
            antwort.raise_for_status()
            antwort._content = b"".join(_lies(antwort, round(hoechstens_mb * MB), ende))
            antwort._content_consumed = True              # type: ignore[attr-defined]
    return antwort


# ---------------------------------------------------------------- Gaia-Archiv über astroquery
class _GaiaAntwort(http.client.HTTPResponse):
    """Antwort des Gaia-Archivs mit Grenzen für Zeit, Größe und entpackte Größe. astroquery kennt selbst keine davon."""

    def __init__(self, sock: socket.socket, *args: Any, **kwargs: Any) -> None:
        super().__init__(sock, *args, **kwargs)
        self._leitung, self._gelesen, self._ende = sock, 0, 0.0

    def begin(self) -> None:
        """Statuszeile und Kopfzeilen lesen. Ein Wecker legt auf, falls sie nur tröpfchenweise kommen."""
        abgelaufen = threading.Event()

        def lege_auf() -> None:
            abgelaufen.set()
            try:
                self._leitung.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass                                      # schon zu
        wecker = threading.Timer(GAIA_KOPF_S, lege_auf)
        wecker.daemon = True
        wecker.start()
        try:
            super().begin()
        except (OSError, ValueError, http.client.HTTPException) as fehler:
            if abgelaufen.is_set():
                raise _abbruch(ZuLangsam, "Das Gaia-Archiv hat nicht rechtzeitig geantwortet.") from fehler
            raise
        finally:
            wecker.cancel()
        self._ende = time.monotonic() + GAIA_GESAMT_S

    def _zaehle(self, stueck: bytes) -> bytes:
        self._gelesen += len(stueck)
        if self._gelesen > GAIA_MB * MB:
            raise _abbruch(TorFehler, f"Antwort des Gaia-Archivs ist größer als erwartet (Grenze {GAIA_MB} MB).")
        if time.monotonic() > self._ende:
            raise _abbruch(ZuLangsam, "Das Gaia-Archiv hat für die Antwort zu lange gebraucht.")
        return stueck

    def read(self, amt: int | None = None) -> bytes:
        teile: list[bytes] = []
        fehlt = amt if amt is not None and amt >= 0 else None
        while fehlt is None or fehlt > 0:
            stueck = self._zaehle(super().read1(1 << 18 if fehlt is None else min(fehlt, 1 << 18)))
            if not stueck:
                if self.length:                           # weniger als angekündigt: abgerissen
                    raise http.client.IncompleteRead(b"".join(teile), self.length)
                break
            teile.append(stueck)
            fehlt = None if fehlt is None else fehlt - len(stueck)
        daten = b"".join(teile)
        if amt is None:
            _pruefe_entpackt(daten)
        return daten

    def readline(self, limit: int = -1) -> bytes:         # type: ignore[override]
        return self._zaehle(super().readline(limit if 0 <= limit < 1 << 16 else 1 << 16))


def _pruefe_entpackt(daten: bytes) -> None:
    """astroquery entpackt gzip-Ergebnisse auf einmal. Vorher in kleinen Stücken nachmessen, wie groß sie werden. Die Stücke werden verworfen."""
    groesse, rest = 0, daten
    while rest[:2] == b"\x1f\x8b":
        entpacker = zlib.decompressobj(wbits=31)
        while rest and not entpacker.eof:
            try:
                groesse += len(entpacker.decompress(rest, 1 << 20))
            except zlib.error:
                return                                    # beschädigt: Das meldet astroquery beim Lesen
            rest = entpacker.unconsumed_tail
            if groesse > GAIA_ENTPACKT_MB * MB:
                raise _abbruch(TorFehler, f"Ergebnis des Gaia-Archivs ist entpackt größer als erwartet (Grenze {GAIA_ENTPACKT_MB} MB).")
        rest = entpacker.unused_data                      # eine gzip-Datei darf aus mehreren Teilen bestehen


class GaiaVerbindung:
    """Ersatz für astroquery.utils.tap.conn.tapconn.ConnectionHandler: liefert nur geprüfte, verschlüsselte Verbindungen."""

    def __init__(self, host: str, port: int, sslport: int) -> None:
        self.host, self.sslport = host, sslport

    def get_connection(self, *, ishttps: bool = False, cookie: str | None = None, verbose: bool = False) -> http.client.HTTPConnection:
        return self.get_connection_secure(verbose)        # auch wo astroquery unverschlüsselt verbinden würde

    def get_connection_secure(self, verbose: bool) -> http.client.HTTPConnection:
        _pruefe_ziel(f"{SCHEMA}://{self.host}/")
        verbindung = http.client.HTTPSConnection(self.host, self.sslport, timeout=GAIA_PAUSE_S, context=tls_regeln())
        verbindung.response_class = _GaiaAntwort          # type: ignore[assignment]
        return verbindung


def schuetze_astroquery() -> None:
    """Muss vor dem ersten Import von astroquery.gaia laufen: Schon der Import fragt beim Archiv nach Statusmeldungen."""
    from astroquery.utils.tap.conn import tapconn
    tapconn.ConnectionHandler = GaiaVerbindung


def pruefe_astroquery(Gaia: Any) -> None:
    """Geht astroquery wirklich durch das Tor? Eine neue Fassung könnte ihre Verbindungen anders aufbauen. Dann lieber keine Verbindung."""
    for tap in (Gaia, getattr(Gaia, "_GaiaClass__gaiadata", None)):
        verbindung = getattr(getattr(tap, "_TapPlus__connHandler", None) or getattr(tap, "_Tap__connHandler", None), "_TapConn__connectionHandler", None)
        if not isinstance(verbindung, GaiaVerbindung):
            raise _abbruch(TorFehler, "Diese Fassung von astroquery lässt sich nicht absichern.")
