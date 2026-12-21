"""Fester Datenstand für Omega: eine schreibgeschützte Kopie mit Prüfsummen (Forschungsplan, Teil F).

Omega liest nie die laufenden Dateien der App. Die App schreibt zum Beispiel flags.parquet nach jeder Himmelskachel neu; so ging
das Original von Argus 1.0 verloren. Deshalb wird einmal kopiert, jede Datei vor und nach dem Kopieren geprüft und das Ergebnis
schreibgeschützt.

    python -m omega.datenstand einfrieren DATEN HOLDOUT [ZIEL]   DATEN: daten-Ordner der App, HOLDOUT: Ordner mit rollen.parquet
    python -m omega.datenstand pruefen [ZIEL]                    alle Prüfsummen nachrechnen

Kopiert wird nur, was es lokal schon gibt. Es wird nichts heruntergeladen.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import sys
import time
from pathlib import Path

ZIEL = Path(os.environ.get("OMEGA_STAND", "daten/omega/stand_1"))
MANIFEST = "manifest.json"
# Festgeschrieben am 17.12.2026 (Argus Research/holdout/holdout.json). Ändert sich eine der Dateien, ist der Holdout nicht mehr gültig.
HOLDOUT_SHA256 = "11b15d9c011f653670a3c926e30faaff78c4186878941701f81cf597a4edeaf6"
ROLLEN_SHA256 = "941adad3a47d556488faa96b3b2e4ed278b3690b894bbda6d64bf12e7151f08a"

# Ziel im Datenstand -> Quelle relativ zum daten-Ordner bzw. zum Holdout-Ordner
EINZELN = {"argus1/sterne.parquet": ("daten", "argus1/sterne.parquet"),
           "argus1/m_alle.npy": ("daten", "argus1/m_alle.npy"),
           "argus1/f_alle.npy": ("daten", "argus1/f_alle.npy"),
           "argus1/teil.npy": ("daten", "argus1/teil.npy"),
           "argus1/gruppe.npy": ("daten", "argus1/gruppe.npy"),
           "argus1/plan.json": ("daten", "argus1/plan.json"),
           "argus1/aufteilung.json": ("daten", "argus1/aufteilung.json"),
           "holdout/rollen.parquet": ("holdout", "rollen.parquet"),
           "holdout/holdout.parquet": ("holdout", "holdout.parquet"),
           "holdout/holdout.json": ("holdout", "holdout.json")}
KACHELN = {"dr4": "katalog_dr4/nah", "dr3": "katalog/nah"}


class DatenstandFehler(RuntimeError):
    """Der Datenstand fehlt, ist unvollständig oder wurde verändert."""


def pruefsumme(datei: Path) -> str:
    h = hashlib.sha256()
    with Path(datei).open("rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def _quellen(daten: Path, holdout: Path) -> dict[str, Path]:
    basis = {"daten": daten, "holdout": holdout}
    aus = {ziel: basis[wo] / pfad for ziel, (wo, pfad) in EINZELN.items()}
    for name, ordner in KACHELN.items():
        for datei in sorted((daten / ordner).glob("*.parquet")):
            aus[f"{name}/{datei.name}"] = datei
    return aus


def einfrieren(daten: Path, holdout: Path, ziel: Path = ZIEL) -> dict:
    """Kopiert alle Quellen nach ziel. Bricht ab, wenn es den Stand schon gibt, eine Quelle fehlt oder sich beim Kopieren ändert."""
    if (ziel / MANIFEST).exists():
        raise DatenstandFehler(f"Den Datenstand gibt es schon: {ziel}")
    quellen = _quellen(Path(daten), Path(holdout))
    fehlt = [z for z, q in quellen.items() if not q.exists()]
    if fehlt:
        raise DatenstandFehler(f"Quellen fehlen: {fehlt}")
    if not any(z.startswith("dr4/") for z in quellen):
        raise DatenstandFehler("Keine DR4-Kacheln gefunden")
    for z, soll in (("holdout/holdout.parquet", HOLDOUT_SHA256), ("holdout/rollen.parquet", ROLLEN_SHA256)):
        if pruefsumme(quellen[z]) != soll:
            raise DatenstandFehler(f"{z} weicht von der festgeschriebenen Prüfsumme ab")
    dateien = {}
    for z, q in quellen.items():
        vorher = pruefsumme(q)
        ort = ziel / z
        ort.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(q, ort)
        nachher, kopie = pruefsumme(q), pruefsumme(ort)
        if not vorher == nachher == kopie:
            raise DatenstandFehler(f"{z} hat sich beim Kopieren verändert")
        os.chmod(ort, stat.S_IREAD)
        dateien[z] = {"sha256": kopie, "bytes": ort.stat().st_size}
    stand = {"erstellt": time.strftime("%Y-%m-%d %H:%M:%S"), "dateien": dateien,
             "anzahl": {n: sum(z.startswith(n + "/") for z in dateien) for n in ("argus1", "holdout", "dr4", "dr3")}}
    (ziel / MANIFEST).write_text(json.dumps(stand, indent=1, ensure_ascii=False), encoding="utf-8")
    os.chmod(ziel / MANIFEST, stat.S_IREAD)
    return stand


# Spätere Ergänzungen: Name -> {Ziel: (Ort, Pfad)}. Bestehende Dateien werden nie ersetzt; jede Ergänzung steht mit Datum im Manifest.
# Gruppe 4 (Research-Vergleich) fehlt absichtlich: sie wird erst in einer Stufe mit eigener Nutzung gebraucht.
ERGAENZUNGEN: dict[str, dict[str, tuple[str, str]]] = {
    "argus1_netze_und_bewertungen": {
        "argus1/argus1.json": ("daten", "argus1/argus1.json"),
        "spektren/cotten_song2016.parquet": ("daten", "spektren/cotten_song2016.parquet"),
        **{f"argus1/netz_argus1_g{g}{n}.pt": ("daten", f"argus1/netz_argus1_g{g}{n}.pt") for g in range(4) for n in "ab"},
        **{f"argus1/zeilen_g{g}.npy": ("daten", f"argus1/zeilen_g{g}.npy") for g in range(4)},
        **{f"argus1/p_g{g}_{w}_{m}.npy": ("daten", f"argus1/p_g{g}_{w}_{m}.npy") for g in range(4) for w in ("a", "b", "team")
           for m in ("wahrsch", "abstand")}},
    # Innere Sternkarte der Netze der Gruppe 3 (argus/endgueltig.py, karte): für lineare Sonden auf eingefrorenen Embeddings
    "argus1_karten_g3": {f"argus1/karte_g3{n}.npy": ("daten", f"argus1/karte_g3{n}.npy") for n in "ab"},
}


def ergaenzen(name: str, daten: Path, holdout: Path, ziel: Path = ZIEL, liste: dict[str, tuple[str, str]] | None = None) -> dict:
    """Fügt eine benannte Ergänzung hinzu. Bricht ab, wenn sie schon da ist, eine Datei fehlt, schon existiert oder sich beim Kopieren ändert."""
    m = lies_manifest(ziel)
    if name in m.get("ergaenzungen", {}):
        raise DatenstandFehler(f"Ergänzung {name} gibt es schon")
    liste = ERGAENZUNGEN[name] if liste is None else liste
    basis = {"daten": Path(daten), "holdout": Path(holdout)}
    quellen = {z: basis[wo] / pfad for z, (wo, pfad) in liste.items()}
    schlecht = [z for z, q in quellen.items() if not q.exists()] + [z for z in quellen if z in m["dateien"]]
    if schlecht:
        raise DatenstandFehler(f"Fehlt oder schon im Stand: {schlecht}")
    for z, q in quellen.items():
        vorher = pruefsumme(q)
        ort = ziel / z
        ort.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(q, ort)
        if not vorher == pruefsumme(q) == pruefsumme(ort):
            raise DatenstandFehler(f"{z} hat sich beim Kopieren verändert")
        os.chmod(ort, stat.S_IREAD)
        m["dateien"][z] = {"sha256": pruefsumme(ort), "bytes": ort.stat().st_size}
    m.setdefault("ergaenzungen", {})[name] = {"zeit": time.strftime("%Y-%m-%d %H:%M:%S"), "dateien": sorted(quellen)}
    datei = ziel / MANIFEST
    os.chmod(datei, stat.S_IREAD | stat.S_IWRITE)
    datei.write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    os.chmod(datei, stat.S_IREAD)
    return m


def lies_manifest(ziel: Path = ZIEL) -> dict:
    datei = Path(ziel) / MANIFEST
    if not datei.exists():
        raise DatenstandFehler(f"Kein Datenstand in {ziel} (python -m omega.datenstand einfrieren)")
    return json.loads(datei.read_text(encoding="utf-8"))


def pruefe_datei(ziel: Path, name: str, manifest: dict) -> Path:
    """Pfad einer Datei des Stands, nachdem ihre Prüfsumme stimmt."""
    eintrag = manifest["dateien"].get(name)
    ort = Path(ziel) / name
    if eintrag is None:
        raise DatenstandFehler(f"{name} gehört nicht zum Datenstand")
    if not ort.exists():
        raise DatenstandFehler(f"{name} fehlt")
    if pruefsumme(ort) != eintrag["sha256"]:
        raise DatenstandFehler(f"{name} wurde verändert")
    return ort


def pruefen(ziel: Path = ZIEL) -> list[str]:
    """Namen aller veränderten oder fehlenden Dateien (leer = alles in Ordnung)."""
    m = lies_manifest(ziel)
    schlecht = []
    for name in m["dateien"]:
        try:
            pruefe_datei(ziel, name, m)
        except DatenstandFehler:
            schlecht.append(name)
    return schlecht


if __name__ == "__main__":
    if sys.argv[1] == "ergaenzen":         # ergaenzen NAME DATEN HOLDOUT
        s = ergaenzen(sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
        print(sys.argv[2], len(s["ergaenzungen"][sys.argv[2]]["dateien"]), "Dateien ergänzt")
    elif sys.argv[1] == "einfrieren":
        s = einfrieren(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]) if len(sys.argv) > 4 else ZIEL)
        print(json.dumps(s["anzahl"]), sum(d["bytes"] for d in s["dateien"].values()) / 1e9, "GB")
    else:
        fehler = pruefen(Path(sys.argv[2]) if len(sys.argv) > 2 else ZIEL)
        print("alles unverändert" if not fehler else f"VERÄNDERT: {fehler}")
        sys.exit(1 if fehler else 0)
