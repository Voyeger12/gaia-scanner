"""Alle Tests auf mehrere Prozessorkerne verteilt – dieselben Tests wie „python -m pytest“, nur gleichzeitig.

    python -m tests.parallel_lauf                    alle Tests
    python -m tests.parallel_lauf tests/test_dr4.py  nur diese Dateien (beliebige pytest-Auswahl)
    python -m tests.parallel_lauf --abdeckung        dazu messen, welche Zeilen kein Test ausführt (braucht requirements-dev.txt)

Jede Gruppe läuft in einem eigenen Programm, Tests können sich also nicht gegenseitig stören. Am Ende wird geprüft, dass wirklich jeder
gefundene Test gelaufen ist; sonst endet der Lauf mit einem Fehler."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]
GRUPPE = 6


ABDECKUNG = "--abdeckung" in sys.argv


def _pytest(*argumente: str) -> subprocess.CompletedProcess:
    # je Programm wenige Rechen-Threads, sonst nehmen sich die Programme gegenseitig die Kerne weg
    umgebung = {**os.environ, "PYTHONUTF8": "1", "OMP_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2"}
    messen = ["-m", "coverage", "run"] if ABDECKUNG and "--collect-only" not in argumente else []
    return subprocess.run([sys.executable, *messen, "-m", "pytest", "-q", "-p", "no:cacheprovider", *argumente], cwd=PROJEKT, capture_output=True, check=False, text=True,
                          encoding="utf-8", errors="replace", env=umgebung)


def zaehle(ausgabe: str) -> dict[str, int]:
    """Schlusszeile von pytest: {"passed": 5, "failed": 1, …}."""
    zeile = next((z for z in reversed(ausgabe.splitlines()) if re.search(r"\d+ (passed|failed|error|skipped)", z)), "")
    return {wort.rstrip("s") if wort.startswith("error") else wort: int(n) for n, wort in re.findall(r"(\d+) (passed|failed|errors?|skipped|xfailed|xpassed)", zeile)}


def main() -> int:
    beginn = time.time()
    gefunden = _pytest("--collect-only", *(a for a in sys.argv[1:] if a != "--abdeckung"))
    tests = [z.strip() for z in gefunden.stdout.splitlines() if "::" in z and not z.startswith(("ERROR", " "))]
    if gefunden.returncode or not tests:
        print(gefunden.stdout[-3000:], gefunden.stderr[-2000:])
        return 1
    gruppen = [tests[i:i + GRUPPE] for i in range(0, len(tests), GRUPPE)]
    arbeiter = max(2, (os.cpu_count() or 4) // 2)
    summe: dict[str, int] = {}
    schlecht = []
    with ThreadPoolExecutor(arbeiter) as pool:
        for ergebnis in pool.map(lambda g: _pytest(*g), gruppen):
            for wort, n in zaehle(ergebnis.stdout).items():
                summe[wort] = summe.get(wort, 0) + n
            if ergebnis.returncode:
                schlecht.append(ergebnis.stdout[-6000:] + ergebnis.stderr[-1000:])
    print("\n".join(schlecht))
    gelaufen = sum(summe.values())
    print(f"{', '.join(f'{n} {w}' for w, n in summe.items())} von {len(tests)} Tests in {time.time() - beginn:.0f} s ({arbeiter} gleichzeitig)")
    if gelaufen != len(tests):
        print(f"FEHLER: {len(tests) - gelaufen} Tests sind nicht gelaufen")
    if ABDECKUNG:
        for befehl in (["combine", "--quiet"], ["report"]):
            subprocess.run([sys.executable, "-m", "coverage", *befehl], cwd=PROJEKT, check=True)
    return int(bool(schlecht) or gelaufen != len(tests))


if __name__ == "__main__":
    sys.exit(main())
