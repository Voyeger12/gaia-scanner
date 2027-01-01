"""Werden Python und OpenSSL noch mit Sicherheitsupdates versorgt? OpenSSL verschlüsselt alle Verbindungen zu den Archiven.

Die Tabelle wird bei jedem Wechsel von Hand gepflegt. Läuft ein Datum ab, schlägt die wöchentliche Prüfung auf GitHub fehl
(.github/laufzeitpruefung.py), lange bevor Anwender die Warnung hier sehen.
"""

from __future__ import annotations

import ssl
import sys
from datetime import date, datetime, timezone

# Ende der Unterstützung. Quellen: https://openssl-library.org/roadmap/ und https://peps.python.org/api/release-cycle.json (01.01.2027)
OPENSSL = {(3, 5): date(2030, 4, 8), (4, 0): date(2027, 5, 14)}
PYTHON = {(3, 13): date(2029, 10, 1), (3, 14): date(2030, 10, 1), (3, 15): date(2031, 10, 1)}


def maengel(heute: date | None = None, python: tuple[int, int] | None = None, openssl: tuple[int, int] | None = None) -> list[str]:
    """Was nicht mehr versorgt wird, als Sätze. Leer: alles in Ordnung."""
    heute = heute or datetime.now(timezone.utc).date()
    python = python or (sys.version_info[0], sys.version_info[1])
    openssl = openssl or (ssl.OPENSSL_VERSION_INFO[0], ssl.OPENSSL_VERSION_INFO[1])
    aus = []
    for name, version, tabelle in (("Python", python, PYTHON), ("OpenSSL", openssl, OPENSSL)):
        ende = tabelle.get(version)
        text = f"{name} {version[0]}.{version[1]}"
        if ende is None:
            aus.append(f"{text} ist zu alt oder noch nicht geprüft.")
        elif heute > ende:
            aus.append(f"{text} bekommt seit {ende:%d.%m.%Y} keine Sicherheitsupdates mehr.")
    return aus


def hinweise() -> list[str]:
    """Für Anwender. Linux pflegt ältere OpenSSL-Versionen in eigener Verantwortung weiter; dort zählt nur Python."""
    return [m for m in maengel() if not (sys.platform == "linux" and m.startswith("OpenSSL"))]
