"""Schutz des lokalen Servers vor fremden Webseiten.

Der Server läuft auf dem eigenen Rechner und kennt keine Benutzer: Wer ihn erreicht, darf alles. Erreichen darf ihn deshalb nur die
eigene Oberfläche. Jede Webseite, die im selben Browser offen ist, könnte sonst Anfragen an http://localhost:8000 schicken.

Geprüft wird je Anfrage:
  1. Host     Die Adresse muss dieser Rechner sein. Sonst könnte eine fremde Domain, die auf 127.0.0.1 zeigt („DNS-Rebinding“), im
              Browser als dieselbe Herkunft gelten und alles auslesen.
  2. Herkunft Anfragen an /api, die der Browser als fremd kennzeichnet (Sec-Fetch-Site, Origin), werden abgelehnt („CSRF“).
              Programme ohne Browser (curl, Skripte) senden diese Angaben nicht und dürfen weiter zugreifen.
Dazu bekommt jede Antwort Kopfzeilen, die dem Browser verbieten, fremde Skripte auszuführen oder die Seite einzubetten.
"""

from __future__ import annotations

from urllib.parse import urlsplit

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import PlainTextResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

EIGENE_NAMEN = frozenset({"localhost", "127.0.0.1", "::1"})

CSP = "; ".join((
    "default-src 'self'", "script-src 'self'", "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
    "font-src 'self' https://fonts.gstatic.com", "img-src 'self' data: blob:", "connect-src 'self'",
    "object-src 'none'", "base-uri 'none'", "form-action 'self'", "frame-ancestors 'none'"))
KOPFZEILEN = {"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer"}
# Die automatische API-Dokumentation von FastAPI lädt ihre Skripte von einem fremden Server und enthält ein eingebettetes Skript.
# Eingeschaltet wird sie nur mit --stufe debug (webapp/__main__.py); sonst gibt es diese Seiten nicht.
API_DOKU = frozenset({"/docs", "/docs/oauth2-redirect", "/redoc"})


def rechnername(host: str) -> str:
    """'LOCALHOST:8000' -> 'localhost', '[::1]:8000' -> '::1'. Ungültige Angaben -> ''."""
    try:
        return (urlsplit(f"//{host}").hostname or "").lower()
    except ValueError:
        return ""


def ablehnungsgrund(kopf: Headers, pfad: str, erlaubt: frozenset[str]) -> str | None:
    """None = Anfrage ist in Ordnung."""
    host = kopf.get("host", "")
    if rechnername(host) not in erlaubt:
        return "Unbekannter Rechnername (Host)."
    if pfad.startswith("/api"):
        if kopf.get("sec-fetch-site", "same-origin") not in ("same-origin", "none"):
            return "Anfrage von einer fremden Webseite."
        herkunft = kopf.get("origin")
        if herkunft is not None and urlsplit(herkunft).netloc.lower() != host.lower():
            return "Anfrage von einer fremden Webseite (Origin)."
    return None


class Herkunftsschutz:
    """ASGI-Zwischenschicht, siehe oben. 'host' = Adresse aus config.toml ([webapp] host), zusätzlich zu localhost erlaubt.
    ohne_csp: Seiten, die fremde Skripte laden dürfen."""

    def __init__(self, app: ASGIApp, host: str = "127.0.0.1", ohne_csp: frozenset[str] = frozenset()) -> None:
        self.app = app
        self.ohne_csp = ohne_csp
        self.erlaubt = EIGENE_NAMEN | {rechnername(host) or host}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        pfad = scope["path"]
        grund = ablehnungsgrund(Headers(scope=scope), pfad, self.erlaubt)

        async def sende(nachricht: Message) -> None:
            if nachricht["type"] == "http.response.start":
                kopf = MutableHeaders(scope=nachricht)
                for name, wert in KOPFZEILEN.items():
                    kopf[name] = wert
                if pfad not in self.ohne_csp:
                    kopf["Content-Security-Policy"] = CSP
            await send(nachricht)

        ziel: ASGIApp = PlainTextResponse(grund, status_code=403) if grund else self.app
        await ziel(scope, receive, sende)
