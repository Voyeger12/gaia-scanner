"""Ist die Python-Version, mit der wir entwickeln und ausliefern, noch in Pflege, und unterstützt OpenSSL darin Sicherheitsupdates?

Fragt den amtlichen Zeitplan der Python-Entwickler ab. Nötig, weil pip-audit nur Pakete prüft, nicht Python selbst.

    python .github/laufzeitpruefung.py
"""

import json
import ssl
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scanner import laufzeit, netzwache

ZEITPLAN = "https://peps.python.org/api/release-cycle.json"
VORLAUF = timedelta(days=90)             # so früh soll der Wechsel auffallen


def bewerte(zeitplan: dict, ziel: str, heute: date) -> list[str]:
    fehler = []
    stand = zeitplan.get(ziel, {}).get("status")
    if stand != "bugfix":
        fehler.append(f"Python {ziel} hat den Stand „{stand}“: Es gibt keine fertigen Installationsdateien mit Korrekturen mehr. Auf eine neuere Version wechseln (.python-version).")
    python = tuple(int(x) for x in ziel.split("."))
    fehler += laufzeit.maengel(heute + VORLAUF, (python[0], python[1]))
    for version, ende in laufzeit.PYTHON.items():
        amtlich = str(zeitplan.get(f"{version[0]}.{version[1]}", {}).get("end_of_life", ""))[:7]
        if amtlich and amtlich != f"{ende:%Y-%m}":
            fehler.append(f"scanner/laufzeit.py nennt für Python {version[0]}.{version[1]} {ende:%Y-%m}, amtlich ist {amtlich}.")
    return fehler


if __name__ == "__main__":
    netzwache.ERLAUBT["peps.python.org"] = "Versorgungszeiträume von Python, nur für diese Prüfung auf GitHub"
    with urllib.request.urlopen(ZEITPLAN, timeout=30) as antwort:
        plan = json.load(antwort)
    ziel = (Path(__file__).resolve().parents[1] / ".python-version").read_text(encoding="utf-8").strip()
    maengel = bewerte(plan, ziel, date.today())  # noqa: DTZ011 - auf einen Tag genau genügt
    print(f"Python {sys.version.split()[0]}, {ssl.OPENSSL_VERSION}, Ziel {ziel}")
    print("\n".join(maengel) or "Laufzeit in Ordnung.")
    sys.exit(1 if maengel else 0)
