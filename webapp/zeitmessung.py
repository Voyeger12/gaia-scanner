"""Dauer jeder Anfrage: als Kopfzeile "Server-Timing" (sichtbar in den Entwicklerwerkzeugen des Browsers, Reiter Netzwerk) und im Protokoll.

Langsame Anfragen stehen immer im Protokoll, alle anderen nur mit --stufe debug: Der Status wird alle 2 s abgefragt und würde sonst alles
Wichtige verdrängen. Parameter (hinter dem „?“) werden nicht mitgeschrieben, sie können Suchbegriffe enthalten.
"""

from __future__ import annotations

import logging
import time

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

log = logging.getLogger(__name__)
LANGSAM_S = 3.0


class Zeitmessung:
    def __init__(self, app: ASGIApp, langsam_s: float = LANGSAM_S) -> None:
        self.app, self.langsam_s = app, langsam_s

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        start, status = time.perf_counter(), 500

        async def sende(nachricht: Message) -> None:
            nonlocal status
            if nachricht["type"] == "http.response.start":
                status = nachricht["status"]
                MutableHeaders(scope=nachricht)["Server-Timing"] = f"app;dur={1000 * (time.perf_counter() - start):.1f}"
            await send(nachricht)
        try:
            await self.app(scope, receive, sende)
        finally:
            dauer = time.perf_counter() - start
            stufe = logging.WARNING if status >= 500 or dauer > self.langsam_s else logging.DEBUG
            log.log(stufe, "%s %s -> %d in %.2f s", scope["method"], ascii(scope["path"])[1:-1][:200], status, dauer)
