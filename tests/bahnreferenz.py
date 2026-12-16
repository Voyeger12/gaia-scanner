"""Vergleichsbahnen für die Tests der kosmischen Zeitachse (webapp/frontend/src/bahnfeld.test.ts).

Gerechnet mit galpy (physik.integriere_bahn), unabhängig von der Tabelle scanner/kraftfeld.py und vom Verfahren der Oberfläche.
Die Sterne sind erfunden (runde Zahlen), decken aber alle Bahnarten ab. Neu erzeugen: python -m tests.bahnreferenz
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from scanner import physik
from scanner.konfiguration import lade_konfiguration

DATEI = Path(__file__).resolve().parents[1] / "webapp" / "frontend" / "src" / "tabellen" / "bahnfeld.referenz.json"
# (ra, dec in Grad, Entfernung pc, pmra, pmdec in mas/Jahr, Radialgeschwindigkeit km/s)
STERNE = [
    (10.0, 20.0, 50.0, 30.0, -20.0, 5.0), (120.0, -40.0, 200.0, -15.0, 10.0, -30.0), (200.0, 60.0, 120.0, 40.0, -60.0, 60.0),
    (280.0, -10.0, 240.0, 5.0, -8.0, 20.0), (330.0, 5.0, 90.0, 150.0, 60.0, -80.0),         # dünne und dicke Scheibe
    (75.0, -45.0, 4.0, 6500.0, -5700.0, 245.0), (45.0, 10.0, 60.0, -400.0, -900.0, -300.0),    # Halo, bis auf ~1 kpc ans Zentrum
    (250.0, -70.0, 150.0, 200.0, -300.0, 100.0),                                               # steil: 12 kpc über die Scheibe
    (0.0, 0.0, 1e-6, 0.0, 0.0, 0.0),                                                           # die Sonne
]
ZEITEN = [-1000.0, -370.25, 57.3, 333.0, 1000.0]         # Myr
SCHRITTE = 40_001                                          # alle 0,05 Myr; jede Zeit aus ZEITEN liegt genau auf einem Schritt


def sonnenlage() -> tuple[float, list[float]]:
    konfig = lade_konfiguration("config.toml")
    return float(konfig["galaxis"]["z_sonne_pc"]), [float(v) for v in konfig["geschwindigkeit"]["sonne_pekuliar_kms"]]


def rechne(messwerte) -> dict:
    """Startwerte in Kartenkoordinaten und Orte zu den Vergleichszeiten."""
    ra, dec, distanz, pmra, pmdec, rv = messwerte
    hoehe, pekuliar = sonnenlage()
    b = physik.integriere_bahn(ra, dec, distanz, pmra, pmdec, rv, 1000.0, SCHRITTE, "McMillan17", pekuliar, hoehe)
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    g = SkyCoord(ra * u.deg, dec * u.deg).galactic
    ort = physik.galaktisch_kartesisch(g.l.deg, g.b.deg, distanz)
    tempo = physik.raumgeschwindigkeit_galaktisch(ra, dec, pmra, pmdec, rv, 1000.0 / distanz)
    stellen = [int(np.argmin(np.abs(b["t_myr"] - t))) for t in ZEITEN]
    return {"messwerte": list(messwerte), "start": [float(v) for v in (*ort, *tempo)],
            "orte": [[round(float(b["t_myr"][k]), 6), *(round(float(b[a][k]), 4) for a in "xyz")] for k in stellen]}


if __name__ == "__main__":
    hoehe_pc, pekuliar_kms = sonnenlage()
    DATEI.write_text(json.dumps({"quelle": "tests/bahnreferenz.py (galpy, McMillan17, dop853_c)",
                                 "sonne": {"hoehePc": hoehe_pc, "pekuliarKms": pekuliar_kms},
                                 "sterne": [rechne(s) for s in STERNE]}, indent=1), encoding="utf-8")
    print(f"Gespeichert: {DATEI.name}")
