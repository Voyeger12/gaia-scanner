"""Herkunft eines Ergebnisses: Mit welchem Code, welchen Einstellungen und welchen Daten ist es entstanden?

In der Wissenschaft Standard ("Provenienz"): Jeder Treffer soll sich später exakt nachvollziehen lassen.
Gespeichert wird das bei jeder Auswertung (flags.json), in Exporten und in den Validierungs-Berichten.
Kein Netzwerk; git wird nur lokal gefragt (fehlt git, steht "unbekannt" da).

    python -m scanner.herkunft               Prüfsumme des Katalogs und der Zusatzdaten zeigen und merken
    python -m scanner.herkunft --pruefe      alles neu lesen: Ist eine Datei seit dem letzten Mal beschädigt worden?
    python -m scanner.herkunft --lockdatei   requirements.lock aus den installierten Paketen schreiben
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]

# Abschnitte der Konfiguration, die Ergebnisse der Detektoren beeinflussen
ERGEBNIS_ABSCHNITTE = ("abfrage", "infrarot", "ruwe", "geschwindigkeit", "hr_diagramm", "qualitaet", "haufen", "spektren")


@lru_cache(maxsize=1)
def code_stand() -> dict:
    """Git-Stand des Programms: Commit, ob es ungespeicherte Änderungen gibt."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=PROJEKT, capture_output=True, text=True, timeout=10).stdout.strip()
    try:
        commit = git("rev-parse", "--short", "HEAD")
        geaendert = bool(git("status", "--porcelain", "--untracked-files=no"))
        return {"commit": commit or "unbekannt", "ungespeicherte_aenderungen": geaendert}
    except (OSError, subprocess.SubprocessError):
        return {"commit": "unbekannt", "ungespeicherte_aenderungen": None}


def fingerabdruck(konfig: dict, abschnitte=ERGEBNIS_ABSCHNITTE) -> str:
    """Kurzer Prüfwert der Einstellungen: gleich = gleiche Einstellungen (Reihenfolge egal)."""
    teil = {a: konfig.get(a) for a in abschnitte if a in konfig}
    text = json.dumps(teil, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _pfad_muster(basis: Path) -> re.Pattern:
    """Pfad als Suchmuster: mit / oder \\ getrennt, Groß-/Kleinschreibung egal (Windows)."""
    teile = [re.escape(t) for t in basis.as_posix().strip("/").split("/") if t]
    anfang = "/" if basis.as_posix().startswith("/") else ""
    return re.compile(re.escape(anfang) + r"[\\/]+".join(teile), re.IGNORECASE)


def ohne_persoenliches(wert, projekt: Path = PROJEKT, heim: Path | None = None):
    """Persönliche Pfadteile entfernen, bevor ein Ergebnis gespeichert oder veröffentlicht wird.

    Pfade im Projekt werden relativ ("daten/katalog"), alles andere im Benutzerordner beginnt mit "~" –
    so steht nie der Windows-/Linux-Benutzername in einem Bericht, Export oder der Online-Demo.
    Wirkt auf Texte in beliebig verschachtelten dicts/Listen; alles andere bleibt unverändert."""
    if isinstance(wert, dict):
        return {k: ohne_persoenliches(v, projekt, heim) for k, v in wert.items()}
    if isinstance(wert, (list, tuple)):
        return [ohne_persoenliches(v, projekt, heim) for v in wert]
    if not isinstance(wert, str):
        return wert
    text = wert
    for basis, ersatz in ((projekt, "."), (heim or Path.home(), "~")):
        text = _pfad_muster(basis).sub(ersatz, text)
    if text == wert:
        return wert
    text = text.replace("\\", "/")
    return text[2:] if text.startswith("./") else text


# Pakete, deren Version ein Rechenergebnis ändern kann
RECHEN_PAKETE = ("numpy", "pandas", "scipy", "scikit-learn", "astropy", "astropy-healpix", "galpy", "duckdb", "pyarrow",
                 "gaiadr3-zeropoint")


@lru_cache(maxsize=1)
def paket_versionen() -> dict[str, str]:
    """Installierte Versionen der Pakete, die rechnen."""
    from importlib.metadata import PackageNotFoundError, version
    aus = {}
    for name in RECHEN_PAKETE:
        try:
            aus[name] = version(name)
        except PackageNotFoundError:
            continue
    return aus


# ------------------------------------------------------------------ Prüfsummen der Daten
def _pruefsumme(datei: Path) -> str:
    h = hashlib.sha256()
    with open(datei, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def daten_dateien(konfig: dict) -> list[Path]:
    """Alles, woraus die Ergebnisse gerechnet werden: Katalog-Kacheln, Objektkataloge, Spektren, Staub- und
    Vollständigkeitskarte. Nicht dabei: Ergebnisse (flags) und Zwischenspeicher."""
    ordner = Path(konfig["galaxis"]["katalog_ordner"])
    kacheln = [d for s in konfig["galaxis"]["schichten"] for d in (ordner / s["name"]).glob("kachel_*.parquet")]
    # Die Objektkataloge liegen für alle Quellen gemeinsam in daten/katalog/objekte
    objekte = ordner.with_name(ordner.name.removesuffix("_dr4").removesuffix("_demo")) / "objekte"
    rest = [*objekte.glob("*.parquet"), *(ordner.parent / "spektren").glob("*.parquet"), *ordner.parent.glob("*.npz")]
    return sorted(kacheln + rest)


def daten_stand(konfig: dict, alles_neu: bool = False) -> dict:
    """Prüfsumme (SHA-256) je Datei und EIN kurzer Wert für den ganzen Datenstand.

    Zwei Ergebnisse mit gleichem "stand" beruhen auf bitgleich denselben Daten. Gemerkt wird in
    pruefsummen.json; neu gelesen werden nur Dateien mit anderer Größe oder Änderungszeit.
    alles_neu: alles lesen. "beschaedigt" nennt dann Dateien, deren Inhalt sich geändert hat, OHNE dass sie jemand
    geschrieben hat (Größe und Zeit gleich) – typisch für Festplattenfehler."""
    ordner = Path(konfig["galaxis"]["katalog_ordner"])
    merkzettel = ordner / "pruefsummen.json"
    try:
        alt = json.loads(merkzettel.read_text(encoding="utf-8"))["dateien"]
    except (OSError, ValueError, KeyError):
        alt = {}
    neu, beschaedigt = {}, []
    for datei in daten_dateien(konfig):
        name = datei.relative_to(ordner.parent).as_posix()
        try:
            s = datei.stat()
            bekannt = alt.get(name)
            gleich = bool(bekannt) and bekannt["bytes"] == s.st_size and bekannt["zeit_ns"] == s.st_mtime_ns
            summe = bekannt["sha256"] if gleich and not alles_neu else _pruefsumme(datei)
        except OSError:                          # wird gerade ersetzt (Download läuft) -> beim nächsten Mal
            continue
        if gleich and summe != bekannt["sha256"]:
            beschaedigt.append(name)
            summe = bekannt["sha256"]            # alte Prüfsumme behalten, sonst gälte der Schaden beim nächsten Mal als normal
        neu[name] = {"sha256": summe, "bytes": s.st_size, "zeit_ns": s.st_mtime_ns}
    if neu != alt and neu:
        vorlaeufig = merkzettel.with_suffix(".tmp")
        vorlaeufig.write_text(json.dumps({"dateien": neu}, indent=1), encoding="utf-8")
        os.replace(vorlaeufig, merkzettel)
    gesamt = hashlib.sha256("".join(f"{n}:{d['sha256']}\n" for n, d in sorted(neu.items())).encode()).hexdigest()
    return {"stand": gesamt[:16], "dateien": len(neu), "bytes": sum(d["bytes"] for d in neu.values()), "beschaedigt": beschaedigt}


# ------------------------------------------------------------------ Lockfile
def lockdatei_text(anforderungen: Path = PROJEKT / "requirements.txt") -> str:
    """Genaue Versionen aller direkt und indirekt benötigten Pakete. Bewusst nicht "pip freeze": Das schreibt bei
    lokal installierten Paketen den persönlichen Dateipfad mit hinein und listet auch, was gar nicht gebraucht wird."""
    from importlib.metadata import PackageNotFoundError, distribution
    from packaging.requirements import InvalidRequirement, Requirement

    offen = []
    for zeile in anforderungen.read_text(encoding="utf-8").splitlines():
        if text := zeile.split("#")[0].strip():
            offen.append((Requirement(text), frozenset({""})))
    gefunden: dict[str, str] = {}
    erledigt = set()
    while offen:
        r, extras = offen.pop()
        if r.marker and not any(r.marker.evaluate({"extra": e}) for e in extras):
            continue
        name = re.sub(r"[-_.]+", "-", r.name).lower()
        if (name, frozenset(r.extras)) in erledigt:
            continue
        erledigt.add((name, frozenset(r.extras)))
        try:
            paket = distribution(r.name)
        except PackageNotFoundError:
            continue
        gefunden[name] = paket.version
        for text in paket.requires or []:
            try:
                offen.append((Requirement(text), frozenset({"", *r.extras})))
            except InvalidRequirement:
                continue
    return ("# Genaue Paketversionen, mit denen die Ergebnisse entstanden sind (erzeugt: python -m scanner.herkunft --lockdatei).\n"
            "# Benutzen:  pip install -r requirements.txt -c requirements.lock      (Python 3.12)\n"
            "# Als constraints-Datei legt sie nur Versionen fest; Windows-Pakete wie mkl werden unter Linux nicht installiert.\n"
            + "".join(f"{n}=={v}\n" for n, v in sorted(gefunden.items())))


def herkunft(konfig: dict, daten: dict | None = None, katalog_ordner: str | Path | None = None) -> dict:
    """Alles zusammen für ein Ergebnis. daten: z. B. Kachelzahlen, Sternzahl, Staubquelle (Pfade ohne
    persönliche Teile, siehe ohne_persoenliches). katalog_ordner: falls nicht der aus der Konfiguration (DR4, Demo)."""
    aus = {"erstellt_am": datetime.now(timezone.utc).isoformat(timespec="seconds"), "code": code_stand(),
           "pakete": paket_versionen(), "einstellungen": fingerabdruck(konfig), "daten": ohne_persoenliches(daten or {})}
    if "galaxis" in konfig and (ordner := Path(katalog_ordner or konfig["galaxis"]["katalog_ordner"])).is_dir():
        stand = daten_stand({"galaxis": {**konfig["galaxis"], "katalog_ordner": str(ordner)}})
        aus["daten_stand"] = {"sha256_kurz": stand["stand"], "dateien": stand["dateien"]}
    return aus


def main() -> int:
    p = argparse.ArgumentParser(description="Prüfsummen der Daten und genaue Paketversionen")
    from .konfiguration import STANDARD_KONFIG, lade_konfiguration
    p.add_argument("--konfig", default=str(STANDARD_KONFIG))
    p.add_argument("--pruefe", action="store_true", help="alle Dateien neu lesen und mit den gemerkten Prüfsummen vergleichen")
    p.add_argument("--lockdatei", action="store_true", help="requirements.lock schreiben")
    a = p.parse_args()
    if a.lockdatei:
        (PROJEKT / "requirements.lock").write_text(lockdatei_text(), encoding="utf-8", newline="\n")
        print("requirements.lock geschrieben.")
        return 0
    from .katalog import release_ordner
    k = lade_konfiguration(a.konfig)
    s = daten_stand({"galaxis": {**k["galaxis"], "katalog_ordner": str(release_ordner(k["galaxis"]["katalog_ordner"]))}}, alles_neu=a.pruefe)
    print(f"Datenstand {s['stand']}: {s['dateien']} Dateien, {s['bytes'] / 1e6:.0f} MB")
    for name in s["beschaedigt"]:
        print(f"   BESCHAEDIGT: {name} - Datei loeschen, sie wird dann neu geladen")
    return 1 if s["beschaedigt"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
