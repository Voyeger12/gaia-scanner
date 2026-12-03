"""Kompaktes Binärformat für viele Sterne (statt JSON).

Warum? 400 000 Sterne als JSON wären ~40 MB Text, die der Browser erst mühsam
in Zahlen zurückverwandeln muss. Als Binärdaten sind es ~15 MB, die der Browser
DIREKT als Zahlen-Arrays (Float32Array, BigInt64Array …) benutzen kann.

Aufbau (alle Zahlen "little-endian"):
    [4 Byte: Länge L des Kopfes] [L Byte: Kopf als JSON]
    dann jede Spalte, jeweils beginnend an der nächsten durch 8 teilbaren Position.
Der Kopf nennt pro Spalte nur Name, Datentyp und Anzahl – die Startpositionen
berechnen Sender und Empfänger auf dieselbe Weise selbst.
"""

from __future__ import annotations

import json
import struct

import numpy as np

# Kürzel -> Datentyp (gleiche Kürzel benutzt binaer.ts im Browser)
DATENTYPEN = {"f4": "<f4", "f8": "<f8", "i8": "<i8", "u1": "u1", "i4": "<i4"}


def _naechste_acht(n: int) -> int:
    """Auf die nächste durch 8 teilbare Zahl aufrunden (BigInt64Array verlangt das)."""
    return (n + 7) // 8 * 8


def kodiere(meta: dict, spalten: dict[str, tuple[str, np.ndarray]]) -> bytes:
    """spalten: Name -> (Datentyp-Kürzel, Werte)."""
    arrays = {name: np.ascontiguousarray(werte, dtype=DATENTYPEN[typ]) for name, (typ, werte) in spalten.items()}
    kopf = json.dumps({**meta, "spalten": [
        {"name": name, "typ": typ, "anzahl": int(len(arrays[name]))} for name, (typ, _) in spalten.items()
    ]}, ensure_ascii=False).encode("utf-8")

    teile = [struct.pack("<I", len(kopf)), kopf]
    position = 4 + len(kopf)
    for werte in arrays.values():
        start = _naechste_acht(position)
        teile.append(b"\0" * (start - position))
        roh = werte.tobytes()
        teile.append(roh)
        position = start + len(roh)
    return b"".join(teile)


def dekodiere(daten: bytes) -> tuple[dict, dict[str, np.ndarray]]:
    """Gegenstück (für Tests – im Browser macht das binaer.ts genauso)."""
    laenge = struct.unpack_from("<I", daten, 0)[0]
    kopf = json.loads(daten[4:4 + laenge].decode("utf-8"))
    position, spalten = 4 + laenge, {}
    for s in kopf["spalten"]:
        start = _naechste_acht(position)
        typ = np.dtype(DATENTYPEN[s["typ"]])
        spalten[s["name"]] = np.frombuffer(daten, dtype=typ, count=s["anzahl"], offset=start)
        position = start + typ.itemsize * s["anzahl"]
    return kopf, spalten
