"""Windows: galpys schneller Bahnteil ohne Intel MKL.

galpy bringt für seine C-Erweiterung die Bibliothek GSL mit. Deren Rechenfunktionen (cblas_*) verweisen auf eine Datei „mkl_rt.3.dll“ von
Intel, die nicht dabei und nicht quelloffen ist. Fehlt sie, rechnet galpy rund 30-mal langsamer. SciPy liefert dieselben Funktionen mit:
OpenBLAS, quelloffen, unter Namen mit dem Vorsatz „scipy_“.

Dieses Modul erzeugt eine mkl_rt.3.dll, die nur aus einer Namensliste besteht: cblas_ddot -> OpenBLAS.scipy_cblas_ddot und so weiter.
Sie enthält keinen ausführbaren Abschnitt. Der Inhalt hängt nur von den installierten Paketen ab und ist jedes Mal bytegleich. Vor dem
Laden wird er neu berechnet und verglichen, eine veränderte Datei wird nicht geladen.

    python -m scanner.blas_weiterleitung          nach dem Installieren der Pakete (machen die Startskripte)
"""

from __future__ import annotations

import logging
import struct
import sys
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path

log = logging.getLogger(__name__)
NAME = "mkl_rt.3.dll"                 # so heißt die Datei, nach der galpys GSL fragt


def _pe(b: bytes) -> tuple[int, int, int, list[tuple[int, int, int, int]]]:
    """(Ort der Verzeichnisse, Beginn und Länge der Exporte, Abschnitte) einer 64-Bit-DLL."""
    pe = struct.unpack_from("<I", b, 60)[0]
    if b[:2] != b"MZ" or b[pe:pe + 4] != b"PE\0\0" or struct.unpack_from("<H", b, pe + 24)[0] != 0x20B:
        raise ValueError("keine 64-Bit-DLL")
    anzahl, optional = struct.unpack_from("<H", b, pe + 6)[0], struct.unpack_from("<H", b, pe + 20)[0]
    ort, laenge = struct.unpack_from("<II", b, pe + 24 + 112)
    abschnitte = [struct.unpack_from("<IIII", b, pe + 24 + optional + 40 * i + 8) for i in range(anzahl)]
    return pe, ort, laenge, abschnitte


def exporte(b: bytes) -> dict[str, str]:
    """Name -> Weiterleitung („Datei.Funktion“) oder leer, wenn die Funktion in der Datei selbst liegt."""
    _, ort, laenge, abschnitte = _pe(b)

    def stelle(adresse: int) -> int:
        for groesse, beginn, roh, in_datei in abschnitte:
            if beginn <= adresse < beginn + max(groesse, roh):
                return adresse - beginn + in_datei
        raise ValueError("Adresse außerhalb der Datei")

    def text(adresse: int) -> str:
        i = stelle(adresse)
        return b[i:b.index(0, i)].decode("ascii")

    anzahl_namen, funktionen, namen, nummern = struct.unpack_from("<IIII", b, stelle(ort) + 24)
    aus = {}
    for i in range(anzahl_namen):
        nummer = struct.unpack_from("<H", b, stelle(nummern) + 2 * i)[0]
        adresse = struct.unpack_from("<I", b, stelle(funktionen) + 4 * nummer)[0]
        aus[text(struct.unpack_from("<I", b, stelle(namen) + 4 * i)[0])] = text(adresse) if ort <= adresse < ort + laenge else ""
    return aus


def baue_weiterleitung(ziele: dict[str, str], name: str = NAME) -> bytes:
    """DLL ohne Code: Jeder Name in ziele wird an „Datei.Funktion“ weitergereicht. Gleiche Eingabe, gleiche Bytes."""
    namen = sorted(ziele, key=lambda n: n.encode("ascii"))            # Windows sucht binär, die Reihenfolge ist Pflicht
    n, beginn = len(namen), 0x1000
    tabellen = 40 + n * 10                                            # Kopf, Funktionen (4), Namen (4), Nummern (2)
    texte, orte = bytearray(), {}
    for t in [name, *namen, *(ziele[x] for x in namen)]:
        if t not in orte:
            orte[t] = beginn + tabellen + len(texte)
            texte += t.encode("ascii") + b"\0"
    kopf = struct.pack("<IIHHIIIIIII", 0, 0, 0, 0, orte[name], 1, n, n, beginn + 40, beginn + 40 + 4 * n, beginn + 40 + 8 * n)
    inhalt = (kopf + struct.pack(f"<{n}I", *(orte[ziele[x]] for x in namen)) + struct.pack(f"<{n}I", *(orte[x] for x in namen))
              + struct.pack(f"<{n}H", *range(n)) + bytes(texte))
    roh = -(-len(inhalt) // 512) * 512
    bild = beginn + -(-len(inhalt) // 0x1000) * 0x1000
    dos = b"MZ" + b"\0" * 58 + struct.pack("<I", 64)
    coff = b"PE\0\0" + struct.pack("<HHIIIHH", 0x8664, 1, 0, 0, 0, 240, 0x2022)                  # x64, 1 Abschnitt, DLL
    opt = struct.pack("<HBBIIIIIQIIHHHHHHIIIIHHQQQQII", 0x20B, 14, 0, 0, roh, 0, 0, beginn, 0x180000000, 0x1000, 512,
                      6, 0, 0, 0, 6, 0, 0, bild, 512, 0, 2, 0x160, 0x100000, 0x1000, 0x100000, 0x1000, 0, 16)
    verzeichnisse = struct.pack("<II", beginn, len(inhalt)) + b"\0" * 120
    abschnitt = b".rdata\0\0" + struct.pack("<IIIIIIHHI", len(inhalt), beginn, roh, 512, 0, 0, 0, 0, 0x40000040)     # nur lesen
    return (dos + coff + opt + verzeichnisse + abschnitt).ljust(512, b"\0") + inhalt.ljust(roh, b"\0")


def _dateien() -> tuple[Path, Path] | None:
    """(galpys BLAS-Datei, SciPys OpenBLAS). None: nicht Windows, oder ein Paket fehlt."""
    if sys.platform != "win32":
        return None
    try:
        wurzel = Path(str(distribution("galpy").locate_file("")))
        scipy = Path(str(distribution("scipy").locate_file("scipy.libs")))
    except PackageNotFoundError:
        return None
    cblas, openblas = sorted(wurzel.glob("libcblas-*.dll")), sorted(scipy.glob("libscipy_openblas-*.dll"))
    return (cblas[0], openblas[0]) if cblas and openblas else None


def berechne() -> bytes | None:
    """Der richtige Inhalt für die installierten Pakete, oder None, wenn er hier nicht gebraucht wird."""
    dateien = _dateien()
    if dateien is None:
        return None
    gesucht = [n for n, ziel in exporte(dateien[0].read_bytes()).items() if ziel.startswith(NAME + ".")]
    vorhanden = exporte(dateien[1].read_bytes())
    ziele = {n: f"{dateien[1].stem}.scipy_{n}" for n in gesucht if f"scipy_{n}" in vorhanden}
    return baue_weiterleitung(ziele) if ziele else None


def ort() -> Path:
    """Bei den Paketen dieser Umgebung, nicht bei den Anwenderdaten: Dort soll nichts Ausführbares liegen."""
    return Path(sys.prefix) / "gaia-scanner" / NAME


def schreibe() -> Path | None:
    """Einmal nach dem Installieren der Pakete. Rückgabe: die Datei, oder None, wenn sie nicht gebraucht wird."""
    inhalt = berechne()
    if inhalt is None:
        return None
    ort().parent.mkdir(parents=True, exist_ok=True)
    if not ort().is_file() or ort().read_bytes() != inhalt:
        ort().write_bytes(inhalt)
    return ort()


def lade() -> bool:
    """OpenBLAS und die Weiterleitung laden, damit galpys C-Teil sie findet. False: nicht vorhanden oder verändert."""
    dateien = _dateien()
    if sys.platform != "win32" or dateien is None or not ort().is_file():
        return False
    import ctypes
    try:
        if ort().read_bytes() != berechne():
            log.warning("%s passt nicht zu den installierten Paketen und wird nicht geladen. Neu erzeugen: python -m scanner.blas_weiterleitung", ort().name)
            return False
        ctypes.CDLL(str(dateien[1]))                                  # zuerst das Ziel, sonst findet Windows es nicht
        ctypes.CDLL(str(ort()))
        return True
    except (OSError, ValueError) as fehler:
        log.warning("Schneller Bahnteil nicht verfügbar (%s).", type(fehler).__name__)
        return False


if __name__ == "__main__":
    datei = schreibe()
    print(f"Geschrieben: {datei.name}" if datei else "Hier nicht nötig.")
