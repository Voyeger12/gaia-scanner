"""Fehler, die im Browser auftreten, ins Protokoll des Programms schreiben. Ohne das sieht sie nur, wer die Entwicklerkonsole offen hat."""

from __future__ import annotations

import logging
import threading
import time
from collections import deque

from pydantic import BaseModel, Field

log = logging.getLogger("browser")
HOECHSTENS, JE_SEKUNDEN = 20, 60.0        # ein Fehler je Bild (60 pro Sekunde) darf das Protokoll nicht fluten


class Browserfehler(BaseModel):
    text: str = Field(..., max_length=1000)
    stelle: str = Field("", max_length=300)
    spur: str = Field("", max_length=6000)


class Annahme:
    def __init__(self) -> None:
        self._zeiten: deque[float] = deque()
        self._sperre = threading.Lock()

    def melde(self, f: Browserfehler, browser: str) -> bool:
        """False, wenn gerade zu viele Meldungen kommen. Umbrüche und Steuerzeichen werden sichtbar gemacht: Fremder Text darf keine
        Protokollzeilen vortäuschen."""
        jetzt = time.monotonic()
        with self._sperre:
            while self._zeiten and jetzt - self._zeiten[0] > JE_SEKUNDEN:
                self._zeiten.popleft()
            if len(self._zeiten) >= HOECHSTENS:
                return False
            self._zeiten.append(jetzt)
        log.error("%s | %s | %s | %s", *(repr(x)[1:-1] for x in (f.text, f.stelle, browser[:200], f.spur)))
        return True
