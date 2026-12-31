"""Prüft die Tests: Bemerken sie eingebaute Fehler?

In Kopien des Projekts (Temp-Ordner, nie im Original) wird jeweils EIN Fehler eingebaut: ein vertauschter Vergleich oder Rechenschritt, eine um
10 % veränderte Zahl, ein umgedrehtes Ja/Nein. Schlägt danach kein Test an, ist die Stelle nicht abgesichert.

    python -m tests.mutationspruefung                      alle Module aus PLAN, 12 Fehler je Modul (~25 Minuten)
    python -m tests.mutationspruefung 30 physik/massen     30 Fehler, nur Module, deren Pfad so endet
    python -m tests.mutationspruefung schnell 400 begleiter     ohne die langsamen Tests: zeigt, was nur diese (oder keine) bemerken

Nicht jeder überlebende Fehler ist eine Lücke: Manche ändern das Ergebnis nicht (z. B. < statt <= bei Kommazahlen, ein weiterer Vorfilter).
Die Auswahl ist zufällig, aber fest (gleicher Code -> gleiche Fehler). Wird nicht mit pytest ausgeführt.
"""

from __future__ import annotations

import ast
import random
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue
from typing import Callable

PROJEKT = Path(__file__).resolve().parents[1]
ARBEITER = 8
# Modul -> Testdateien, die es absichern
PLAN = {
    "scanner/physik/grundlagen.py": "scanner kraftfeld unabhaengig",
    "scanner/physik/statistik.py": "infrarot sicherheit tiefe scanner",
    "scanner/physik/entfernung.py": "entfernung dr4",
    "scanner/physik/photometrie.py": "unabhaengig dr4 tiefe infrarot scanner",
    "scanner/physik/bewegung.py": "unabhaengig sicherheit scanner messfehler",
    "scanner/physik/massen.py": "unabhaengig scanner",
    "scanner/physik/messfehler.py": "unabhaengig messfehler entfernung",
    "scanner/physik/position.py": "unabhaengig scanner",
    "scanner/physik/staub.py": "unabhaengig tiefe",
    "scanner/diagramm.py": "unabhaengig diagramm",
    "scanner/extinktion.py": "unabhaengig tiefe",
    "scanner/rv_pruefung.py": "rv_pruefung",
    "scanner/vertraege.py": "vertraege unabhaengig",
    "scanner/katalog.py": "vertraege entfernung kachel_dr4 dr4 galaxis",
    "scanner/detektoren/vorbereitung.py": "detektorkerne tiefe dr4 scanner",
    "scanner/isochronen.py": "validierung begleitermasse",
    "scanner/detektoren/infrarot_messung.py": "detektorkerne infrarot hintergrund tiefe scanner kachel_dr4",
    "scanner/detektoren/infrarot_hintergrund.py": "detektorkerne hintergrund",
    "scanner/detektoren/infrarot_umgebung.py": "detektorkerne",
    "scanner/detektoren/infrarot_schwach.py": "detektorkerne scanner",
    "scanner/detektoren/infrarot.py": "detektorkerne infrarot hintergrund tiefe scanner",
    "scanner/detektoren/begleitermasse.py": "detektorkerne begleitermasse",
    "scanner/detektoren/begleiter.py": "detektorkerne dr4 tiefe sicherheit scanner begleitermasse",
    "scanner/detektoren/schnelllaeufer.py": "detektorkerne unabhaengig rv_pruefung sicherheit dr4 scanner",
    "scanner/detektoren/hr_stichprobe.py": "detektorkerne unabhaengig tiefe validierung dr4",
    "scanner/detektoren/verdunkelungstest.py": "detektorkerne unabhaengig validierung dr4",
    "scanner/detektoren/hr_sonderlinge.py": "detektorkerne unabhaengig tiefe validierung sicherheit scanner",
    "scanner/detektoren/auswertung.py": "detektorkerne vertraege sicherheit dr4",
    "webapp/schutz.py": "schutz unabhaengig",
}
# Dauern je über 3 Sekunden: laufen nur für Fehler, die alle anderen Tests übersehen haben
LANGSAM = ("vorhersage_trifft demo_anomalien vergleicht_ueber_ks kompletter_demo eingebaute_anomalien galpy_bahn demo_hauptreihe ohne_wise "
           "ausgeklammert sicherheit_und_erwartete gleichnamigen").split()
TAUSCH: dict[type, type] = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
                            ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult,
                            ast.And: ast.Or, ast.Or: ast.And, ast.BitAnd: ast.BitOr, ast.BitOr: ast.BitAnd}


def fehlerstellen(baum: ast.Module) -> list[tuple[int, str, Callable[[], None]]]:
    """(Zeile, Beschreibung, Änderung) für jede Stelle. Typangaben, Meldungen und Protokollzeilen zählen nicht."""
    aussen: set[int] = set()
    for k in ast.walk(baum):
        teile: list[ast.AST | None] = []
        if isinstance(k, ast.FunctionDef):
            teile = [a.annotation for a in [*k.args.args, *k.args.kwonlyargs]] + [k.returns]
        elif isinstance(k, ast.AnnAssign):
            teile = [k.annotation]
        elif isinstance(k, (ast.JoinedStr, ast.Raise)) or (isinstance(k, ast.Call) and ast.unparse(k.func).startswith("log.")):
            teile = [k]
        for t in teile:
            if t is not None:
                aussen |= {id(x) for x in ast.walk(t)}
    aus: list[tuple[int, str, Callable[[], None]]] = []
    for k in ast.walk(baum):
        if id(k) in aussen:
            continue
        if isinstance(k, ast.Compare) and type(k.ops[0]) in TAUSCH:
            alt: ast.AST = k.ops[0]
            neu = TAUSCH[type(alt)]
            def aendere(k=k, neu=neu): k.ops[0] = neu()
        elif isinstance(k, (ast.BinOp, ast.BoolOp)) and type(k.op) in TAUSCH and not (isinstance(k, ast.BinOp) and _ist_text(k)):
            alt = k.op
            neu = TAUSCH[type(alt)]
            def aendere(k=k, neu=neu): k.op = neu()
        elif isinstance(k, ast.Constant) and type(k.value) is float and k.value:
            aus.append((k.lineno, f"{k.value} → {k.value * 1.1:.6g}", lambda k=k: setattr(k, "value", k.value * 1.1)))
            continue
        elif isinstance(k, ast.Constant) and type(k.value) is bool:
            aus.append((k.lineno, f"{k.value} → {not k.value}", lambda k=k: setattr(k, "value", not k.value)))
            continue
        else:
            continue
        aus.append((k.lineno, f"{type(alt).__name__} → {TAUSCH[type(alt)].__name__} in: {ast.unparse(k)[:90]}", aendere))
    return aus


def _ist_text(k: ast.BinOp) -> bool:
    return any(isinstance(s, ast.JoinedStr) or (isinstance(s, ast.Constant) and isinstance(s.value, str)) for s in (k.left, k.right))


def kopie(ziel: Path) -> Path:
    """Nur Programm, Tests und Einstellungen – keine Daten, keine Zugangsdaten."""
    for ordner in ("scanner", "webapp", "tests"):
        shutil.copytree(PROJEKT / ordner, ziel / ordner, ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
    for datei in [*PROJEKT.glob("*.py"), *PROJEKT.glob("*.toml")]:
        shutil.copy(datei, ziel / datei.name)
    return ziel


def tests_bestehen(ordner: Path, tests: str, schnell: bool) -> bool:
    wahl = ["-k", f"not ({' or '.join(LANGSAM)})"] if schnell else []
    try:
        return subprocess.run([sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", *wahl, *(f"tests/test_{t}.py" for t in tests.split())],
                              cwd=ordner, capture_output=True, check=False, timeout=600).returncode == 0
    except subprocess.TimeoutExpired:
        return False                                  # Endlosschleife durch den Fehler: auch das fällt auf


def main() -> int:
    nur_schnell = "schnell" in sys.argv[1:]
    argumente = [a for a in sys.argv[1:] if a != "schnell"]
    je = int(argumente[0]) if argumente else 12
    plan = {m: t for m, t in PLAN.items() if len(argumente) < 2 or any(m.removesuffix(".py").endswith(a) for a in argumente[1:])}
    beginn, zufall = time.time(), random.Random(11)
    auftraege = [(m, nr) for m in plan for nr in _auswahl(m, je, zufall)]
    with tempfile.TemporaryDirectory(prefix="mutanten_", ignore_cleanup_errors=True) as basis, ThreadPoolExecutor(ARBEITER) as pool:
        frei: Queue[Path] = Queue()
        for o in pool.map(lambda i: kopie(Path(basis) / f"w{i}"), range(ARBEITER)):
            frei.put(o)

        def probe(modul: str) -> bool:
            ordner = frei.get()
            try:
                return tests_bestehen(ordner, plan[modul], True)
            finally:
                frei.put(ordner)

        def lauf(auftrag: tuple[str, int], schnell: bool) -> tuple[int, str, bool]:
            modul, nr = auftrag
            ordner = frei.get()
            original = (ordner / modul).read_text(encoding="utf-8")
            try:
                baum = ast.parse(original)
                zeile, was, aendere = fehlerstellen(baum)[nr]
                aendere()
                (ordner / modul).write_text(ast.unparse(baum), encoding="utf-8")
                return zeile, was, not tests_bestehen(ordner, plan[modul], schnell)
            finally:
                (ordner / modul).write_text(original, encoding="utf-8")
                frei.put(ordner)

        # Gegenprobe: Ohne eingebauten Fehler müssen alle Tests bestehen, sonst zählte jeder Fehler als entdeckt
        rot = [m for m, gut in zip(plan, pool.map(probe, plan), strict=True) if not gut]
        if rot:
            print("Abbruch – diese Tests bestehen schon ohne eingebauten Fehler nicht:", ", ".join(rot))
            return 1
        print(f"Gegenprobe bestanden ({time.time() - beginn:.0f} s). {len(auftraege)} Fehler in {len(plan)} Modulen …", flush=True)
        ergebnis = dict(zip(auftraege, pool.map(lambda a: lauf(a, True), auftraege), strict=True))
        offen = [a for a, (_, _, entdeckt) in ergebnis.items() if not entdeckt]
        if not nur_schnell:
            print(f"{len(auftraege) - len(offen)} entdeckt ({time.time() - beginn:.0f} s). {len(offen)} laufen auch gegen die langsamen Tests …", flush=True)
            ergebnis |= dict(zip(offen, pool.map(lambda a: lauf(a, False), offen), strict=True))
    for m in plan:
        hier = [e for (modul, _), e in ergebnis.items() if modul == m]
        print(f"{m}: {sum(e[2] for e in hier)} von {len(hier)} entdeckt")
        for zeile, was, entdeckt in hier:
            if not entdeckt:
                print(f"    nicht entdeckt, Zeile {zeile}: {was}")
    print(f"Gesamt: {sum(e[2] for e in ergebnis.values())} von {len(ergebnis)} ({time.time() - beginn:.0f} s)")
    return 0


def _auswahl(modul: str, je: int, zufall: random.Random) -> list[int]:
    n = len(fehlerstellen(ast.parse((PROJEKT / modul).read_text(encoding="utf-8"))))
    return sorted(zufall.sample(range(n), min(je, n)))


if __name__ == "__main__":
    sys.exit(main())
