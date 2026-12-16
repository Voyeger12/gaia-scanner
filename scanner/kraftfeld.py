"""Kraftfeld der Milchstraße für die kosmische Zeitachse: galpys Potential von McMillan (2017, MNRAS 465, 76) als Tabelle.

Die Grafikkarte löst damit die Bewegungsgleichung für jeden Stern einzeln (webapp/frontend/src/bahnfeld.ts). Es ist dasselbe Potential
und dieselbe Lage der Sonne wie bei „Bahn berechnen“ (physik.integriere_bahn), beide müssen also dieselbe Bahn ergeben.

Übergabe an die Oberfläche (webapp/frontend/src/tabellen/kraftfeld.bin, Little Endian):
    4 Byte  Länge n des Kopfes (uint32)
    n Byte  Kopf als JSON (mit Leerzeichen auf ein Vielfaches von 4 aufgefüllt):
            nr, nz            Gitterpunkte in R und |z|
            skala_r, skala_z  Krümmung der Achsen in pc: R = skala_r · sinh(u · asinh(max_pc / skala_r)), u = i / (nr − 1); |z| ebenso
            max_pc            Rand des Gitters
            r0_pc, v0_kms     Abstand der Sonne vom Zentrum und Kreisgeschwindigkeit, zu denen das Potential gehört
    danach  nz · nr Paare (a_R, a_z) als float32 in pc / Myr², zeilenweise über R, Zeile j gehört zu |z|_j; a_z gilt für z > 0

Aufruf (einmalig, ~4 Minuten auf allen Kernen, Ergebnis liegt im Repository): python -m scanner.kraftfeld
"""

from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from .physik import PC_PRO_MYR_PRO_KMS, _galpy_c_vorbereiten

DATEI = Path(__file__).resolve().parents[1] / "webapp" / "frontend" / "src" / "tabellen" / "kraftfeld.bin"
POTENTIAL = "McMillan17"
NR, NZ = 512, 256
SKALA_R, SKALA_Z, MAX_PC = 500.0, 50.0, 200_000.0        # fein im Zentrum und in der nur ~50 pc dicken Gasscheibe


def achse(n: int, skala: float, maximum: float) -> np.ndarray:
    """Gitterpunkte in pc: nahe 0 gleichmäßig, weit draußen logarithmisch."""
    return skala * np.sinh(np.linspace(0.0, 1.0, n) * np.arcsinh(maximum / skala))


def _zeile(z_pc: float) -> np.ndarray:
    """(a_R, a_z) in pc/Myr² für alle R bei einer Höhe z."""
    _galpy_c_vorbereiten()
    from galpy.potential import evaluateRforces, evaluatezforces, mwpotentials
    from galpy.util.conversion import get_physical
    pot = getattr(mwpotentials, POTENTIAL)
    einheit = get_physical(pot)
    ro_pc, vo = 1000.0 * einheit["ro"], einheit["vo"]
    faktor = (vo * PC_PRO_MYR_PRO_KMS) ** 2 / ro_pc
    radien = np.maximum(achse(NR, SKALA_R, MAX_PC), 1e-3)                     # genau R = 0 ist in galpys Formeln 0/0
    aus = [(evaluateRforces(pot, r / ro_pc, z_pc / ro_pc, use_physical=False), evaluatezforces(pot, r / ro_pc, z_pc / ro_pc, use_physical=False))
           for r in radien]
    return faktor * np.array(aus, float)


def berechne(arbeiter: int | None = None) -> tuple[dict, np.ndarray]:
    """(Kopf, Feld der Form (NZ, NR, 2)) – auf mehreren Prozessorkernen."""
    _galpy_c_vorbereiten()
    from galpy.potential import mwpotentials
    from galpy.util.conversion import get_physical
    einheit = get_physical(getattr(mwpotentials, POTENTIAL))
    with ProcessPoolExecutor(max_workers=arbeiter or max(1, (os.cpu_count() or 2) - 1)) as pool:
        feld = np.array(list(pool.map(_zeile, achse(NZ, SKALA_Z, MAX_PC), chunksize=4)))
    feld[:, 0, 0] = 0.0                                                       # auf der Drehachse zieht nichts zur Seite
    feld[0, :, 1] = 0.0                                                       # in der Mittelebene nichts nach oben oder unten
    if not np.isfinite(feld).all():
        raise RuntimeError("Kraftfeld enthält ungültige Werte")
    kopf = {"potential": POTENTIAL, "nr": NR, "nz": NZ, "skala_r": SKALA_R, "skala_z": SKALA_Z, "max_pc": MAX_PC,
            "r0_pc": 1000.0 * einheit["ro"], "v0_kms": einheit["vo"]}
    return kopf, feld


def schreibe(kopf: dict, feld: np.ndarray, datei: Path = DATEI) -> None:
    text = json.dumps(kopf).encode("utf-8")
    text += b" " * (-len(text) % 4)
    datei.parent.mkdir(parents=True, exist_ok=True)
    datei.write_bytes(np.uint32(len(text)).tobytes() + text + feld.astype("<f4").tobytes())


def lies(datei: Path = DATEI) -> tuple[dict, np.ndarray]:
    roh = datei.read_bytes()
    n = int(np.frombuffer(roh, "<u4", 1)[0])
    kopf = json.loads(roh[4:4 + n])
    return kopf, np.frombuffer(roh, "<f4", offset=4 + n).reshape(kopf["nz"], kopf["nr"], 2)


if __name__ == "__main__":
    k, f = berechne()
    schreibe(k, f)
    print(f"Gespeichert: {DATEI.name}, {DATEI.stat().st_size / 1e6:.1f} MB, {k}")
