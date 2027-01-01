"""Richtet die Python-Umgebung von Gaia Scanner ein und hält sie aktuell. Wird bei jedem Start von start.bat und start.sh aufgerufen.

Braucht nur ein Python ab 3.13, keine Pakete. Ist nichts zu tun, dauert es Millisekunden.

  1. Passt die Umgebung (.venv) zur Paketliste (requirements.txt) und zur Python-Version? Dann fertig.
  2. Sonst entsteht daneben eine neue (.venv-neu). Jedes Paket muss zu seiner Prüfsumme passen, und es wird kein fremder Code ausgeführt:
     Nur fertige Pakete sind erlaubt.
  3. Die neue Umgebung wird geprüft. Erst danach ersetzt sie die alte; die bleibt als .venv-alt liegen. Geht etwas schief, bleibt alles wie vorher.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

PROJEKT = Path(__file__).resolve().parent
MINDESTENS = (3, 13)
PROBE = "import duckdb, pyarrow, scipy.stats, sklearn.cluster, astropy, galpy, fastapi, uvicorn"


def python_in(umgebung: Path) -> Path:
    return umgebung / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def soll_stand(projekt: Path) -> dict:
    """Wovon die Umgebung abhängt. Ändert sich eins davon, wird sie neu gebaut."""
    return {"pakete": hashlib.sha256((projekt / "requirements.txt").read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            "python": ".".join(map(str, sys.version_info[:3]))}


def ist_stand(umgebung: Path) -> dict | None:
    try:
        return json.loads((umgebung / "gaia-scanner" / "stand.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def von_uv(umgebung: Path) -> bool:
    """Entwickler legen die Umgebung mit „uv sync“ an. Die bleibt in ihrer Hand."""
    try:
        return any(z.startswith("uv =") for z in (umgebung / "pyvenv.cfg").read_text(encoding="utf-8").splitlines())
    except OSError:
        return False


def baue(projekt: Path, neu: Path, fuehre_aus=subprocess.run) -> None:
    """Neue Umgebung anlegen, Pakete mit Prüfsummen installieren, prüfen. Fehler: CalledProcessError oder OSError."""
    shutil.rmtree(neu, ignore_errors=True)
    fuehre_aus([sys.executable, "-m", "venv", str(neu)], check=True)
    python = str(python_in(neu))
    fuehre_aus([python, "-m", "pip", "install", "--disable-pip-version-check", "--no-input", "--require-hashes", "--only-binary", ":all:",
                "-r", str(projekt / "requirements.txt")], check=True, cwd=projekt)
    fuehre_aus([python, "-m", "scanner.blas_weiterleitung"], check=True, cwd=projekt)
    fuehre_aus([python, "-c", PROBE], check=True, cwd=projekt)
    (neu / "gaia-scanner").mkdir(exist_ok=True)
    (neu / "gaia-scanner" / "stand.json").write_text(json.dumps(soll_stand(projekt)), encoding="utf-8")


def tausche(umgebung: Path, neu: Path) -> None:
    """Die neue Umgebung an die Stelle der alten setzen. Scheitert es (Programm läuft noch), steht danach wieder die alte da."""
    alt = umgebung.with_name(umgebung.name + "-alt")
    if umgebung.exists():
        if alt.exists():
            shutil.rmtree(alt)
        umgebung.rename(alt)
    try:
        neu.rename(umgebung)
    except OSError:
        if alt.exists():
            alt.rename(umgebung)
        raise


def main(projekt: Path = PROJEKT, fuehre_aus=subprocess.run) -> int:
    umgebung, neu = projekt / ".venv", projekt / ".venv-neu"
    if von_uv(umgebung) or (python_in(umgebung).exists() and ist_stand(umgebung) == soll_stand(projekt)):
        return 0
    if sys.version_info < MINDESTENS:
        print(f"Gaia Scanner braucht Python {'.'.join(map(str, MINDESTENS))} oder neuer (gefunden: {sys.version.split()[0]}).\n"
              "Download: https://www.python.org/downloads/")
        return 1
    vorher = python_in(umgebung).exists()
    print("Die Programmpakete haben sich geändert. Neue Umgebung wird eingerichtet (1-5 Minuten) ..." if vorher
          else "Erster Start: Umgebung wird eingerichtet (1-5 Minuten) ...", flush=True)
    try:
        baue(projekt, neu, fuehre_aus)
        tausche(umgebung, neu)
    except (subprocess.CalledProcessError, OSError) as fehler:
        shutil.rmtree(neu, ignore_errors=True)
        print(f"\nEinrichtung fehlgeschlagen ({type(fehler).__name__}). Es wurde nichts verändert.")
        print("Mögliche Gründe: keine Internetverbindung, zu wenig Speicherplatz, oder Gaia Scanner läuft noch.")
        return 1
    if vorher:
        print("Fertig. Die vorige Umgebung liegt in .venv-alt und kann gelöscht werden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
