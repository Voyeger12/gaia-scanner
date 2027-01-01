"""Paketlisten aus uv.lock erzeugen oder prüfen, ob sie dazu passen. Braucht uv.

    python .github/paketlisten.py             requirements.txt und requirements-dev.txt schreiben
    python .github/paketlisten.py --pruefe    nur vergleichen (GitHub)
    python .github/paketlisten.py --sbom X    Bestandsliste (SBOM, CycloneDX) der Anwenderpakete (Python und Oberfläche) nach X schreiben
"""

import base64
import json
import subprocess
import sys
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]
LISTEN = {
    "requirements.txt": (["--no-dev"], "Pakete zum Ausführen von Gaia Scanner, für Windows, macOS und Linux.\n# Jedes Paket muss zu einer der Prüfsummen passen:  python -m pip install --require-hashes --only-binary :all: -r requirements.txt"),
    "requirements-dev.txt": (["--all-groups"], "Wie requirements.txt, dazu Tests und Prüfwerkzeuge. Einfacher mit uv:  uv sync"),
}


def uv(*args: str) -> str:
    return subprocess.run(["uv", *args], cwd=PROJEKT, check=True, capture_output=True, encoding="utf-8").stdout


def liste(name: str) -> str:
    gruppen, kopf = LISTEN[name]
    inhalt = uv("export", "--locked", "--no-emit-project", "--no-header", "--no-annotate", "--format", "requirements.txt", *gruppen)
    return f"# {kopf}\n# Erzeugt aus uv.lock: python .github/paketlisten.py. Nicht von Hand ändern.\n{inhalt}"


def oberflaeche(sperrliste: dict) -> list[dict]:
    """Bibliotheken, die in der gebauten Oberfläche stecken (package-lock.json ohne Entwicklerwerkzeuge), als Einträge der SBOM."""
    aus = []
    for pfad, p in sperrliste["packages"].items():
        if pfad and not p.get("dev"):
            name, (art, summe) = pfad.split("node_modules/")[-1], p["integrity"].split("-", 1)
            purl = f"pkg:npm/{name.replace('@', '%40')}@{p['version']}"
            aus.append({"type": "library", "bom-ref": purl, "name": name, "version": p["version"], "purl": purl,
                        "hashes": [{"alg": art.upper().replace("SHA", "SHA-"), "content": base64.b64decode(summe).hex()}]})
    return aus


def main(args: list[str]) -> int:
    uv("lock", "--check")                                # uv.lock muss zu pyproject.toml passen
    if "--sbom" in args:
        sbom = json.loads(uv("export", "--locked", "--no-dev", "--format", "cyclonedx1.5", "--preview-features", "sbom-export"))
        sbom["components"] += (js := oberflaeche(json.loads((PROJEKT / "webapp/frontend/package-lock.json").read_text(encoding="utf-8"))))
        ohne = [k["name"] for k in sbom["components"] if not k.get("version") or not k.get("purl")]
        erwartet = sum("==" in z for z in liste("requirements.txt").splitlines()) + len(js)
        if not js or ohne or len(sbom["components"]) < erwartet:
            print(f"SBOM unvollständig: {len(sbom['components'])} von {erwartet} Paketen, ohne Version oder Herkunft: {ohne}")
            return 1
        Path(args[args.index("--sbom") + 1]).write_text(json.dumps(sbom, indent=1), encoding="utf-8")
        print(f"SBOM mit {len(sbom['components'])} Paketen geschrieben.")
        return 0
    veraltet = []
    for name in LISTEN:
        soll, datei = liste(name), PROJEKT / name
        if "--pruefe" in args:
            if not datei.is_file() or datei.read_text(encoding="utf-8") != soll:
                veraltet.append(name)
        else:
            datei.write_text(soll, encoding="utf-8", newline="\n")
    print("Passen nicht zu uv.lock: " + ", ".join(veraltet) + ". Neu erzeugen: python .github/paketlisten.py" if veraltet else "Paketlisten in Ordnung.")
    return 1 if veraltet else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
