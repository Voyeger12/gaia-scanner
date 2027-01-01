"""3D-Staubkarte (Edenhofer et al. 2024): nur die gebrauchten Teile der großen FITS-Datei laden."""

from __future__ import annotations

import math

from . import tor


# ---------------------------------------------------------------- 3D-Staubkarte (Edenhofer et al. 2024)
def _fits_bereich(url: str, von: int, bis: int, timeout_s: float = 120) -> bytes:
    """Nur einen Teil einer großen Datei laden (HTTP-Range) – die Karte hat 3,3 GB, wir brauchen ~750 MB davon."""
    anzahl = bis - von + 1
    inhalt = tor.hole(url, hoechstens_mb=anzahl / tor.MB, pause_s=timeout_s, gesamt_s=3600, headers={"Range": f"bytes={von}-{bis}"}).content
    if len(inhalt) != anzahl:
        raise ValueError(f"Staubkarte: {len(inhalt)} statt {anzahl} Byte erhalten")
    return inhalt


def _fits_wert(kopf: bytes, schluessel: str) -> str:
    """Wert einer FITS-Kopfzeile (80 Zeichen je Zeile: Schlüssel in 1–8, '= ' in 9–10, Wert bis zum Kommentar '/')."""
    for i in range(0, len(kopf), 80):
        zeile = kopf[i:i + 80].decode("ascii", "replace")
        if zeile[:8].strip() == schluessel and zeile[8:10] == "= ":
            return zeile[10:].split("/")[0].strip().strip("'").strip()
    raise KeyError(schluessel)


def _fits_kopf_ende(daten: bytes, start: int) -> int:
    """Position, an der die Daten nach einem FITS-Kopf (ab 'start') beginnen (Blöcke zu 2880 Byte)."""
    j = start
    while daten[j:j + 80].strip() != b"END":
        j += 80
        if j >= len(daten):
            raise ValueError("FITS-Kopf ohne END")
    return start + ((j - start) // 2880 + 1) * 2880


def _fits_teile(url: str) -> dict[str, dict]:
    """Inhaltsverzeichnis einer FITS-Datei über HTTP-Range: je Teil (EXTNAME) Beginn der Daten und Achsenlängen.
    Gelesen werden nur die Köpfe (je ein paar KB), nicht die Daten."""
    groesse = int(tor.hole(url, art="HEAD", hoechstens_mb=1, allow_redirects=True).headers["Content-Length"])
    teile: dict[str, dict] = {}
    pos = 0
    while pos < groesse:
        if len(teile) > 50:                            # die echte Karte hat 8 Teile
            raise ValueError("Staubkarte: zu viele Teile")
        kopf = _fits_bereich(url, pos, min(pos + 28799, groesse - 1))
        ende = _fits_kopf_ende(kopf, 0)
        k = kopf[:ende]
        try:
            name = _fits_wert(k, "EXTNAME")
        except KeyError:
            name = ""
        naxis = int(_fits_wert(k, "NAXIS"))
        achsen = [int(_fits_wert(k, f"NAXIS{i}")) for i in range(1, naxis + 1)]
        if min(achsen, default=0) < 0:                 # sonst liefe die Suche rückwärts oder im Kreis
            raise ValueError(f"Staubkarte: unmögliche Achsenlängen {achsen}")
        bytes_daten = abs(int(_fits_wert(k, "BITPIX"))) // 8 * math.prod(achsen) if naxis else 0
        teile[name] = {"daten": pos + ende, "achsen": achsen, "kopf": k}
        pos += ende + (bytes_daten + 2879) // 2880 * 2880
    return teile


def _fits_vektor(url: str, teil: dict, anzahl: int):
    import numpy as np
    return np.frombuffer(_fits_bereich(url, teil["daten"], teil["daten"] + anzahl * 4 - 1), ">f4").astype(np.float32)


def anzahl_staubschichten(radien, max_pc: float) -> int:
    """Wie viele Entfernungsschichten bis max_pc gebraucht werden: eine über max_pc hinaus (zum Interpolieren),
    aber nie mehr, als die Karte hat – sonst scheitert das Lesen, wenn max_pc schon der Kartenrand ist."""
    import numpy as np
    return min(int(np.sum(np.asarray(radien) <= max_pc)) + 1, len(radien))


def lade_staubkarte_teile(url: str, max_pc: float, teil: str = "MEAN"):
    """Edenhofer et al. (2024): Staubdichte je HEALPix-Pixel (nside 256, NEST) und Entfernungsschicht.

    teil: "MEAN" (Mittelwert) oder "STD." (Unsicherheit je Zelle). Liefert zuerst ein Wörterbuch (radien, grenzen,
    innen = über die innersten 68,8 pc aufsummiert bzw. dessen Unsicherheit, nside, anzahl_schichten), danach je
    Schicht bis max_pc ein Array (E pro pc). Gelesen wird nur, was gebraucht wird (HTTP-Range)."""
    import numpy as np
    teile = _fits_teile(url)
    dichte = teile[teil]
    pixel = dichte["achsen"][0]
    nside = int(_fits_wert(dichte["kopf"], "NSIDE"))
    radien = _fits_vektor(url, teile["RADIAL PIXEL CENTERS"], teile["RADIAL PIXEL CENTERS"]["achsen"][-1])
    grenzen = _fits_vektor(url, teile["RADIAL PIXEL BOUNDARIES"], teile["RADIAL PIXEL BOUNDARIES"]["achsen"][-1])
    innen_name = next(n for n in teile if n.startswith("MEAN OF INTEGRATED" if teil == "MEAN" else "STD. OF INTEGRATED"))
    innen = _fits_vektor(url, teile[innen_name], pixel)
    n = anzahl_staubschichten(radien, max_pc)
    yield {"radien": radien[:n], "grenzen": grenzen[:n + 1], "innen": innen, "nside": nside, "anzahl_schichten": n}
    schicht = pixel * 4
    for k in range(n):
        roh = _fits_bereich(url, dichte["daten"] + k * schicht, dichte["daten"] + (k + 1) * schicht - 1, timeout_s=600)
        yield np.frombuffer(roh, ">f4").astype(np.float32)
