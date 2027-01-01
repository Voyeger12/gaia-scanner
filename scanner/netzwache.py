"""Netzwache: Kein Teil des Programms erreicht einen Server, der nicht auf der Liste steht. Auch keine Bibliothek.

Unser eigener Code holt Daten nur über das Tor (archiv/tor.py). Bibliotheken könnten daran vorbei selbst etwas laden, zum Beispiel lädt
astropy bei manchen Umrechnungen Tabellen zur Erddrehung nach. Python meldet jede Namensauflösung und jede Verbindung an einen Prüfhaken
(sys.addaudithook). Der lässt sich nicht wieder entfernen und gilt für den ganzen Prozess. Eingeschaltet wird er beim Import von scanner,
also in der App, auf der Kommandozeile, in Argus und in allen Rechenprozessen.

Die Wache schützt vor Versehen und vor neugierigen Bibliotheken. Gegen Schadcode im selben Prozess hilft sie nicht.
"""

from __future__ import annotations

import ipaddress
import logging
import socket
import sys
import threading
from typing import Any

log = logging.getLogger(__name__)

# Server -> wofür. Die Liste für Anwender steht in docs/sicherheitsarchitektur.md (ein Test vergleicht sie).
ERLAUBT = {
    "gea.esac.esa.int": "Gaia-Archiv der ESA: Sterne, Lichtkurven, Anmeldung",
    "irsa.ipac.caltech.edu": "AllWISE und 2MASS",
    "exoplanetarchive.ipac.caltech.edu": "Planeten und TESS-Kandidaten",
    "cds.unistra.fr": "SIMBAD-Namenssuche (Sesame)",
    "vizier.cds.unistra.fr": "VizieR: Sternhaufen, Pulsare, Spektroskopie",
    "vizier.cfa.harvard.edu": "VizieR, Spiegelserver",
    "zenodo.org": "Staubkarte, Auswahlfunktion, Extinktionskurve",
    "svo2.cab.inta-csic.es": "Filterkurven und Modellspektren (nur zum Erzeugen mitgelieferter Tabellen)",
    "stev.oapd.inaf.it": "PARSEC-Isochronen (nur zum Erzeugen mitgelieferter Tabellen)",
}
_faden = threading.local()


class NetzGesperrt(OSError):
    """Verbindung zu einem Server, der nicht auf der Liste steht. Ein OSError, damit Bibliotheken ihn wie eine Netzstörung behandeln."""


def _als_ip(rechner: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    try:
        return ipaddress.ip_address(rechner.split("%")[0])
    except ValueError:
        return None


def _proxy_rechner() -> set[str]:
    """Manche Netze erlauben Verbindungen nur über einen Proxy, der im Betriebssystem eingetragen ist."""
    from urllib.parse import urlsplit
    from urllib.request import getproxies
    return {(urlsplit(a if "//" in a else f"//{a}").hostname or "").lower() for a in getproxies().values()}


def _verweigere(rechner: str) -> None:
    log.warning("Netzwache: Verbindung zu %s verweigert, der Server steht nicht auf der Liste.", rechner)
    raise NetzGesperrt(f"Server {rechner} steht nicht auf der Liste erlaubter Server.")


def pruefe(ereignis: str, angaben: tuple[Any, ...]) -> None:
    """Prüfhaken. Läuft bei jedem Ereignis, das Python meldet, deshalb steht die schnelle Ablehnung zuerst."""
    if not ereignis.startswith("socket."):
        return
    if ereignis in ("socket.getaddrinfo", "socket.gethostbyname"):
        rechner = angaben[0]
        if isinstance(rechner, bytes):
            rechner = rechner.decode("ascii", "replace")
        if not rechner or _als_ip(rechner):               # eine fertige Adresse verrät nichts; ob die Verbindung erlaubt ist, zeigt sich unten
            return
        rechner = rechner.rstrip(".").lower()
        if rechner == "localhost" or rechner == socket.gethostname().lower():
            return
        if rechner not in ERLAUBT and rechner not in _proxy_rechner():
            _verweigere(rechner)
        _faden.erlaubt = True                             # die folgende Verbindung geht an die Adresse, die dabei herauskommt
    elif ereignis in ("socket.connect", "socket.sendto"):
        ziel = angaben[1]
        if not isinstance(ziel, tuple) or not isinstance(ziel[0], str):
            return                                        # kein Internet, zum Beispiel der Schlüsselbund unter Linux
        ip = _als_ip(ziel[0])
        if (ip is not None and ip.is_loopback) or getattr(_faden, "erlaubt", False) or (ip is not None and str(ip) in _proxy_rechner()):
            return
        if ip is None:
            pruefe("socket.getaddrinfo", ziel)
        else:
            _verweigere(ziel[0])


def aktiviere() -> None:
    """Wird genau einmal aufgerufen, von scanner/__init__.py."""
    sys.addaudithook(pruefe)
