"""Der Weg der Anwender, echt durchgespielt (GitHub, alle Systeme): python -m tests.pruefe_einrichtung

Lädt Pakete aus dem Internet und legt .venv in einer Kopie des Projekts an. Nicht Teil von pytest."""

import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]


def main() -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as ordner:
        p = Path(ordner) / "gaia"
        shutil.copytree(PROJEKT, p, ignore=shutil.ignore_patterns(".git", ".venv*", "node_modules", "daten", "docs"))
        python = p / (".venv/Scripts/python.exe" if sys.platform == "win32" else ".venv/bin/python")

        def richte_ein() -> tuple[int, float]:
            t = time.time()
            return subprocess.run([sys.executable, "einrichten.py"], cwd=p, check=False).returncode, time.time() - t

        code, dauer = richte_ein()
        assert code == 0, "erste Einrichtung"
        print(f"Erste Einrichtung: {dauer:.0f} s")
        pruefe = "from scanner.physik import galpy_mit_c; from scanner import laufzeit; assert galpy_mit_c(), 'schneller Bahnteil fehlt'; assert not laufzeit.hinweise(), laufzeit.hinweise()"
        subprocess.run([str(python), "-W", "ignore", "-c", pruefe], cwd=p, check=True)
        code, dauer = richte_ein()
        assert code == 0 and dauer < 5, f"zweiter Aufruf soll nichts tun ({dauer:.1f} s)"

        liste = p / "requirements.txt"
        gut = liste.read_text(encoding="utf-8")
        liste.write_text(re.sub(r"sha256:[0-9a-f]{8}", "sha256:00000000", gut), encoding="utf-8")
        assert richte_ein()[0] == 1, "falsche Prüfsummen müssen abgelehnt werden"
        subprocess.run([str(python), "-W", "ignore", "-c", pruefe], cwd=p, check=True)          # die alte Umgebung läuft weiter
        liste.write_text(gut + "# geändert\n", encoding="utf-8")
        assert richte_ein()[0] == 0 and (p / ".venv-alt").is_dir(), "Update der Pakete"
        subprocess.run([str(python), "-W", "ignore", "-c", pruefe], cwd=p, check=True)
        print("Einrichtung, Wiederholung, Abwehr und Update in Ordnung.")


if __name__ == "__main__":
    main()
