"""Sicherheitsarchitektur: Die Grenzen aus docs/sicherheitsarchitektur.md gelten im ganzen System, nicht nur in einzelnen Dateien.

Jede Ausnahme steht hier mit Datei. Wer eine neue braucht, ändert diese Liste und begründet das im Pull Request.
"""

import ast
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml  # type: ignore[import-untyped]

PROJEKT = Path(__file__).resolve().parents[1]
ANWENDUNG = ("scanner", "webapp", "argus", "main.py", "einrichten.py")
OBERFLAECHE = PROJEKT / "webapp/frontend"


def dateien(*orte: str) -> list[Path]:
    return sorted(d for o in orte for d in ([PROJEKT / o] if o.endswith(".py") else (PROJEKT / o).rglob("*.py")) if "node_modules" not in d.parts)


def name(d: Path) -> str:
    return d.relative_to(PROJEKT).as_posix()


def module(baum: ast.AST, datei: Path) -> set[str]:
    """Alle importierten Module mit vollem Namen, auch Importe innerhalb von Funktionen und relative."""
    aus, paket = set(), list(datei.relative_to(PROJEKT).parent.parts)
    for k in ast.walk(baum):
        if isinstance(k, ast.Import):
            aus |= {a.name for a in k.names}
        elif isinstance(k, ast.ImportFrom):
            basis = ".".join([*paket[:len(paket) - k.level + 1], *([k.module] if k.module else [])]) if k.level else k.module or ""
            aus |= {basis} | {f"{basis}.{a.name}" for a in k.names}
    return aus


def nutzer(*gesucht: str, orte: tuple[str, ...] = ANWENDUNG) -> set[str]:
    return {name(d) for d in dateien(*orte) for m in module(ast.parse(d.read_text(encoding="utf-8")), d) if any(m == g or m.startswith(g + ".") for g in gesucht)}


# ---------------------------------------------------------------- Tor nach außen
def test_nur_das_tor_oeffnet_verbindungen():
    netz = ("requests", "urllib.request", "http.client", "socket", "httpx", "aiohttp", "ftplib", "smtplib", "telnetlib", "websockets", "astroquery")
    assert nutzer(*netz) == {
        "scanner/netzwache.py", "scanner/archiv/tor.py", "scanner/archiv/anmeldung.py",                 # anmeldung: astroquery, abgesichert durch das Tor
        "scanner/archiv/fehler.py", "scanner/archiv/kataloge.py", "scanner/hintergrund_zaehlung.py", "argus/echte_sterne.py"}    # nur Fehlerklassen
    aufrufe = {"get", "post", "head", "put", "patch", "delete", "options", "request", "Session", "session", "urlopen", "urlretrieve", "create_connection"}
    treffer = [(name(d), k.lineno) for d in dateien(*ANWENDUNG) if name(d) != "scanner/archiv/tor.py" for k in ast.walk(ast.parse(d.read_text(encoding="utf-8")))
               if isinstance(k, ast.Attribute) and k.attr in aufrufe and ast.unparse(k.value) in ("requests", "urllib.request", "socket")]
    assert treffer == []


def wache(code: str) -> subprocess.CompletedProcess[str]:
    """Im eigenen Prozess und ohne Internet: Namensauflösung und Verbindung enden hinter der Wache."""
    ersatz = ("import socket, _socket, sys\n"
              "import scanner\n"
              "def ende(e, a):\n"
              "    if e in ('socket.getaddrinfo', 'socket.connect') and a[0 if e.endswith('info') else 1] not in (None, 'localhost'): raise RuntimeError('durchgelassen')\n"
              "sys.addaudithook(ende)\n")
    return subprocess.run([sys.executable, "-c", ersatz + code], cwd=PROJEKT, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False, timeout=120)


@pytest.mark.parametrize("aufruf", [
    "import urllib.request; urllib.request.urlopen('https://example.org/')",
    "import requests; requests.get('https://example.org/')",
    "import http.client; http.client.HTTPSConnection('example.org').connect()",
    "socket.gethostbyname('example.org')",
    "socket.socket().connect(('93.184.215.14', 443))",
    "socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(b'x', ('8.8.8.8', 53))",
    "from astropy.utils.data import download_file; download_file('https://example.org/x')",
    "from astropy.utils import iers; iers.IERS_A.open(iers.IERS_A_URL)",
])
def test_keine_bibliothek_kommt_an_der_liste_vorbei(aufruf):
    lauf = wache(aufruf)
    assert lauf.returncode != 0 and "durchgelassen" not in lauf.stderr and "steht nicht auf der Liste" in lauf.stderr, lauf.stderr[-800:]


def test_erlaubte_server_eigener_rechner_und_proxy_gehen_durch():
    assert "durchgelassen" in wache("socket.getaddrinfo('gea.esac.esa.int', 443)").stderr
    assert "durchgelassen" in wache("import os; os.environ['HTTPS_PROXY'] = 'http://proxy.firma.example:8080'; socket.getaddrinfo('proxy.firma.example', 8080)").stderr
    lokal = subprocess.run([sys.executable, "-c", "import socket, scanner\ns = socket.create_server(('127.0.0.1', 0)); socket.create_connection(s.getsockname()).close(); "
                            "socket.getaddrinfo('localhost', 80); socket.getaddrinfo('0.0.0.0', 80); print('ok')"], cwd=PROJEKT, capture_output=True, text=True, check=False)
    assert lokal.stdout.strip() == "ok", lokal.stderr


def test_wache_gilt_in_jedem_programmteil_und_in_rechenprozessen():
    code = ("import sys, importlib\nhaken = []\nalt = sys.addaudithook\nsys.addaudithook = lambda f: (haken.append(f), alt(f))\n"
            "importlib.import_module(sys.argv[1])\nfrom scanner import netzwache\nassert haken == [netzwache.pruefe]; print('ok')")
    for m in ("webapp.server", "main", "argus.anwenden", "scanner.parallel"):
        lauf = subprocess.run([sys.executable, "-c", code, m], cwd=PROJEKT, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False, timeout=120)
        assert lauf.stdout.strip().endswith("ok"), (m, lauf.stderr[-600:])


def test_liste_erlaubter_server_wird_nirgends_erweitert():
    """Einzige Ausnahme: die Laufzeitprüfung auf GitHub fragt python.org. Anwender führen sie nicht aus."""
    def erweitert(text: str) -> bool:
        return bool(re.search(r"ERLAUBT\s*(?:\[[^\]]*\]\s*=[^=]|=[^=]|\|=|\.(?:update|setdefault|clear|pop))", text))
    assert {name(d) for d in dateien(*ANWENDUNG, ".github", "docs") if erweitert(d.read_text(encoding="utf-8"))} == {"scanner/netzwache.py", ".github/laufzeitpruefung.py"}


# ---------------------------------------------------------------- Tresor
def test_nur_die_anmeldung_erreicht_zugangsdaten():
    assert nutzer("keyring") == {"scanner/archiv/tresor.py"} and nutzer("getpass") == {"scanner/archiv/anmeldung.py"}
    assert nutzer("scanner.archiv.tresor") == {"scanner/archiv/__init__.py", "scanner/archiv/anmeldung.py"}


# ---------------------------------------------------------------- Rechenkern
def test_rechenkern_kennt_weder_netz_noch_oberflaeche():
    """Detektoren, Physik und Argus in der App rechnen nur auf Daten, die sie übergeben bekommen."""
    kern = ("scanner/detektoren", "scanner/physik", "argus/anwenden.py", "scanner/parallel.py", "scanner/pipeline.py")
    assert nutzer("scanner.archiv", "webapp", "fastapi", orte=kern) == set()
    assert nutzer("webapp", "fastapi", "starlette", "uvicorn", orte=("scanner", "argus")) == set()


def test_keine_ausfuehrung_fremder_inhalte():
    verboten = {"eval", "exec", "compile", "__import__", "os.system", "os.popen", "pickle.load", "pickle.loads", "marshal.loads", "pd.read_pickle", "yaml.load", "tempfile.mktemp"}
    treffer = []
    for d in dateien(*ANWENDUNG, ".github", "docs"):
        for k in ast.walk(ast.parse(d.read_text(encoding="utf-8"))):
            if isinstance(k, ast.Call):
                offen = {a.arg for a in k.keywords if not (isinstance(a.value, ast.Constant) and a.value.value is False)}
                if ast.unparse(k.func) in verboten or offen & {"shell", "allow_pickle"}:
                    treffer.append((name(d), k.lineno, ast.unparse(k.func)))
    assert treffer == [] and nutzer("pickle", "dill", "shelve", "marshal") == set()
    assert nutzer("torch") <= {name(d) for d in dateien("argus")} - {"argus/anwenden.py"}      # PyTorch-Dateien lädt nur die Forschung, nie die App


def test_programme_starten_nur_an_bekannten_stellen():
    """git für die Herkunftsangabe, pip beim Einrichten. Die übrigen gehören zur eingefrorenen Forschung von Argus 1.0."""
    assert nutzer("subprocess") == {"einrichten.py", "scanner/herkunft.py", "argus/aufteilung.py", "argus/endgueltig.py", "argus/paket.py", "argus/schluss.py"}
    assert nutzer("ctypes") == {"scanner/archiv/tresor.py", "scanner/blas_weiterleitung.py", "scanner/physik/bahn.py"}


# ---------------------------------------------------------------- Lokale Schnittstelle und Oberfläche
def test_app_ist_ab_werk_nur_auf_diesem_rechner_erreichbar():
    import tomllib
    for d in (PROJEKT / "konfiguration").glob("config*.toml"):
        web = tomllib.loads(d.read_text(encoding="utf-8")).get("webapp")
        assert web is None or web["host"] == "127.0.0.1", d.name


def test_oberflaeche_spricht_nur_mit_der_eigenen_app():
    fremd = {}
    for d in [OBERFLAECHE / "index.html", *(OBERFLAECHE / "src").rglob("*.ts"), *(OBERFLAECHE / "src").rglob("*.css")]:
        text = d.read_text(encoding="utf-8")
        if d.name.endswith(".test.ts"):
            continue
        geladen = re.findall(r"""(?:fetch\(|import\(|@import\s+(?:url\()?|url\(|new (?:Worker|WebSocket|EventSource)\(|<(?:script|link|img|iframe)[^>]*?(?:src|href)=)\s*["'`]?(https?://[^"'`)\s/]+)""", text)
        if geladen:
            fremd[name(d)] = sorted(set(geladen))
        assert not re.search(r"\beval\(|new Function\(|document\.write\(", text), d.name
    # Offen bis zum Schritt „Schriften mitliefern“: danach ist diese Ausnahme leer
    assert fremd == {"webapp/frontend/index.html": ["https://fonts.googleapis.com", "https://fonts.gstatic.com"]}


# ---------------------------------------------------------------- Lieferkette
def test_github_ablaeufe_haben_wenig_rechte_und_feste_staende():
    for d in (PROJEKT / ".github/workflows").glob("*.yml"):
        text = d.read_text(encoding="utf-8")
        ablauf = yaml.safe_load(text)
        assert ablauf.get("permissions") in ({"contents": "read"}, {}), d.name
        assert "pull_request_target" not in text and "secrets." not in text, d.name
        for zeile in re.findall(r"uses:\s*(\S+)", text):
            assert re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", zeile), (d.name, zeile)


@pytest.mark.parametrize("datei", ["sicherheitsarchitektur.md", "security-architecture.md"])
def test_beschriebene_architektur_gibt_es_wirklich(datei):
    text = (PROJEKT / "docs" / datei).read_text(encoding="utf-8")
    genannt = set(re.findall(r"`((?:scanner|webapp|argus|tests|\.github)/[^`]*|uv\.lock|einrichten\.py)`", text))
    assert len(genannt) >= 15 and [t for t in genannt if not (PROJEKT / t).exists()] == []
