"""Prüft requirements.lock und requirements-dev.txt auf bekannte Sicherheitslücken (pip-audit, Datenbank von PyPI).

Nötig, weil GitHub nur requirements.txt auswertet: Indirekte Pakete wie Pillow und die genauen Versionen kennt Dependabot nicht.
Eine begründete Ausnahme gilt nur, solange es keine reparierte Version gibt. Danach schlägt die Prüfung wieder fehl.

Aufruf:  python .github/paketpruefung.py        (braucht: pip install pip-audit)
"""

import json
import subprocess
import sys

AUSNAHMEN = {
    # Absturz (kein Codeausführen) bei Division in PIL.ImageMath. Weder dieses Projekt noch eines der festgelegten Pakete benutzt
    # ImageMath (bewacht von tests/test_robustheit.py).
    "CVE-2026-137940": "PIL.ImageMath wird nicht benutzt",
}


def bewerte(bericht: dict) -> tuple[list[str], list[str]]:
    """(Fehler, geduldete Lücken) aus dem JSON-Bericht von pip-audit."""
    fehler, geduldet = [], []
    for paket in bericht["dependencies"]:
        if "skip_reason" in paket:
            fehler.append(f"{paket['name']}: nicht geprüft ({paket['skip_reason']})")
        for luecke in paket.get("vulns", []):
            namen = {luecke["id"], *luecke.get("aliases", [])}
            text = f"{paket['name']} {paket['version']}: {', '.join(sorted(namen))}"
            grund = next((AUSNAHMEN[n] for n in namen if n in AUSNAHMEN), None)
            if luecke["fix_versions"]:
                fehler.append(f"{text} – behoben in {', '.join(luecke['fix_versions'])}")
            elif grund:
                geduldet.append(f"{text} – noch keine Reparatur; {grund}")
            else:
                fehler.append(f"{text} – noch keine Reparatur, bitte Betroffenheit prüfen")
    return fehler, geduldet


if __name__ == "__main__":
    lauf = subprocess.run([sys.executable, "-m", "pip_audit", "-r", "requirements.lock", "-r", "requirements-dev.txt", "--no-deps", "--disable-pip", "-f", "json"],
                          capture_output=True, check=False, text=True, encoding="utf-8")
    if not lauf.stdout.strip():
        sys.exit(f"pip-audit lieferte keinen Bericht:\n{lauf.stderr}")
    bericht = json.loads(lauf.stdout)
    fehler, geduldet = bewerte(bericht)
    print(f"{len(bericht['dependencies'])} Pakete geprüft")
    for zeile in geduldet:
        print("Geduldet:", zeile)
    sys.exit("\n".join(["Sicherheitslücken:", *fehler]) if fehler else 0)
