"""Python, Pakete und Einrichtung: geprüfte Listen, sicherer Wechsel der Umgebung, schneller Bahnteil ohne Intel MKL."""

import importlib.util
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest
import yaml  # type: ignore[import-untyped]

import einrichten
from scanner import blas_weiterleitung as blas
from scanner import laufzeit, physik

PROJEKT = Path(__file__).resolve().parents[1]


def paketliste(name: str) -> dict[str, list[str]]:
    """Paket -> Prüfsummen."""
    aus, paket = {}, ""
    for z in (PROJEKT / name).read_text(encoding="utf-8").splitlines():
        if m := re.match(r"([a-z0-9][a-z0-9.\-]*)==\S+", z):
            paket = m[1]
            aus[paket] = []
        elif z.strip().startswith("--hash=sha256:"):
            aus[paket].append(z.split("sha256:")[1].split()[0])
    return aus


# ---------------------------------------------------------------- Paketlisten
@pytest.mark.parametrize("name", ["requirements.txt", "requirements-dev.txt"])
def test_jedes_paket_hat_feste_version_und_pruefsumme(name):
    liste = paketliste(name)
    zeilen = [z for z in (PROJEKT / name).read_text(encoding="utf-8").splitlines() if z and not z.startswith(("#", " "))]
    assert len(zeilen) == len(liste) > 50                                  # keine Zeile ohne genaue Version, keine Adresse, kein Pfad
    assert all(h and all(re.fullmatch(r"[0-9a-f]{64}", x) for x in h) for h in liste.values())


def test_anwender_bekommen_keine_entwicklerwerkzeuge_und_nur_quelloffene_pakete():
    anwender, entwickler = set(paketliste("requirements.txt")), set(paketliste("requirements-dev.txt"))
    assert anwender < entwickler
    assert not anwender & {"pytest", "mypy", "ruff", "coverage", "pip-audit", "pre-commit", "httpx", "truststore"}
    assert not [p for p in entwickler if p.startswith(("mkl", "intel", "tbb", "tcmlib", "umf"))]
    assert {"numpy", "galpy", "duckdb", "keyring", "fastapi"} <= anwender


def test_kein_fremder_installationscode_und_versionen_sind_ueberall_gleich():
    text = (PROJEKT / "pyproject.toml").read_text(encoding="utf-8")
    assert "no-build = true" in text and 'requires-python = ">=3.13"' in text
    assert einrichten.MINDESTENS == (3, 13) and "(3, 13)" in (PROJEKT / "webapp" / "__main__.py").read_text(encoding="utf-8")
    ziel = tuple(int(x) for x in (PROJEKT / ".python-version").read_text(encoding="utf-8").split("."))
    assert ziel in laufzeit.PYTHON and ziel >= einrichten.MINDESTENS
    for name in ("start.bat", "start.sh"):
        t = (PROJEKT / name).read_text(encoding="utf-8")
        assert "einrichten.py" in t and "pip install" not in t and ".".join(map(str, ziel)) in t, name


def test_bestandsliste_nennt_die_bibliotheken_der_oberflaeche():
    spez = importlib.util.spec_from_file_location("paketlisten", PROJEKT / ".github/paketlisten.py")
    modul = importlib.util.module_from_spec(spez)
    spez.loader.exec_module(modul)
    ordner = PROJEKT / "webapp/frontend"
    eintraege = {e["name"]: e for e in modul.oberflaeche(json.loads((ordner / "package-lock.json").read_text(encoding="utf-8")))}
    verlangt = json.loads((ordner / "package.json").read_text(encoding="utf-8"))
    assert set(verlangt["dependencies"]) <= set(eintraege) and not set(verlangt["devDependencies"]) & set(eintraege)
    assert all(e["purl"] == f"pkg:npm/{n}@{e['version']}" and e["hashes"][0]["alg"] == "SHA-512" and len(e["hashes"][0]["content"]) == 128 for n, e in eintraege.items())


# ---------------------------------------------------------------- Pflichtprüfung auf GitHub
def maengel_der_sammelpruefung(text: str) -> list[str]:
    """Wege, auf denen `alle-pruefungen` grün würde, obwohl eine Prüfung fehlt oder scheitert."""
    jobs = yaml.safe_load(text)["jobs"]
    sammel = jobs.pop("alle-pruefungen")
    schritt, fehler = sammel["steps"][0], []
    if sorted(sammel["needs"]) != sorted(jobs):
        fehler.append("nicht jeder Job wird verlangt")
    if sammel.get("if") != "always()":
        fehler.append("läuft nach einem Fehler nicht und gilt dann als übersprungen")
    if schritt["run"] != f'test "$ERGEBNISSE" = "{" ".join(["success"] * len(jobs))}"' or schritt["env"]["ERGEBNISSE"] != "${{ join(needs.*.result, ' ') }}":
        fehler.append("verlangt nicht von jedem Job Erfolg")
    for name, job in [*jobs.items(), ("alle-pruefungen", sammel)]:
        if "continue-on-error" in job or any("continue-on-error" in s for s in job["steps"]):
            fehler.append(f"{name} darf scheitern")
        if name != "alle-pruefungen" and "if" in job:
            fehler.append(f"{name} kann ausfallen")
    m = jobs["tests"]["strategy"]["matrix"]
    laeufe = {(o, v) for o in m["os"] for v in m["python"]} | {(i["os"], i["python"]) for i in m["include"]}
    if not laeufe >= {("ubuntu-latest", "3.14"), ("windows-latest", "3.14"), ("macos-latest", "3.14"), ("ubuntu-latest", "3.13"), ("windows-latest", "3.13")} or "exclude" in m:
        fehler.append("ein System oder eine Python-Version fehlt")
    return fehler


def test_sammelpruefung_meldet_nur_bei_vollem_erfolg_gruen():
    text = (PROJEKT / ".github/workflows/tests.yml").read_text(encoding="utf-8")
    assert maengel_der_sammelpruefung(text) == []
    for alt, neu in (("needs: [tests, einrichtung, ", "needs: [tests, "), ("    if: always()\n", ""), ("success success success success success", "success success success success"),
                     ("  browser:\n", "  browser:\n    continue-on-error: true\n"), ("  browser:\n", "  browser:\n    if: github.event_name == 'push'\n"),
                     ("      - run: npm test\n", "      - run: npm test\n        continue-on-error: true\n"), (", macos-latest]\n        python:", "]\n        python:"),
                     ("  oberflaeche:\n", "  neuer-job:\n    runs-on: ubuntu-latest\n    steps: []\n  oberflaeche:\n")):
        assert text.count(alt) == 1 and maengel_der_sammelpruefung(text.replace(alt, neu)), alt


# ---------------------------------------------------------------- Einrichtung
class Nachbau:
    """Statt echter Befehle: legt an, was venv anlegen würde, und scheitert auf Wunsch bei einem Schritt."""

    def __init__(self, scheitert_bei: str | None = None):
        self.befehle, self.scheitert_bei = [], scheitert_bei

    def __call__(self, befehl, **_):
        self.befehle.append(befehl)
        if self.scheitert_bei and self.scheitert_bei in " ".join(befehl):
            raise subprocess.CalledProcessError(1, befehl)
        if "venv" in befehl:
            p = einrichten.python_in(Path(befehl[-1]))
            p.parent.mkdir(parents=True)
            p.write_text(f"Umgebung {len(self.befehle)}", encoding="utf-8")


@pytest.fixture
def projekt(tmp_path):
    (tmp_path / "requirements.txt").write_text("a==1\n", encoding="utf-8")
    return tmp_path


def test_einrichtung_nur_wenn_noetig(projekt):
    erste = Nachbau()
    assert einrichten.main(projekt, erste) == 0 and len(erste.befehle) == 4
    pip = erste.befehle[1]
    assert "--require-hashes" in pip and pip[pip.index("--only-binary") + 1] == ":all:"
    assert einrichten.main(projekt, zweite := Nachbau()) == 0 and not zweite.befehle
    (projekt / "requirements.txt").write_bytes(b"a==1\r\n")                # nur andere Zeilenenden (Git unter Windows)
    assert einrichten.main(projekt, dritte := Nachbau()) == 0 and not dritte.befehle
    (projekt / "requirements.txt").write_text("a==2\n", encoding="utf-8")   # Update: neue Umgebung, die alte bleibt daneben
    assert einrichten.main(projekt, vierte := Nachbau()) == 0 and len(vierte.befehle) == 4
    assert einrichten.ist_stand(projekt / ".venv") == einrichten.soll_stand(projekt) != einrichten.ist_stand(projekt / ".venv-alt")


@pytest.mark.parametrize("schritt", ["venv", "--require-hashes", "blas_weiterleitung", "import duckdb"])
def test_gescheiterte_einrichtung_laesst_die_alte_umgebung_stehen(projekt, schritt, capsys):
    einrichten.main(projekt, Nachbau())
    vorher = {p.relative_to(projekt): p.read_bytes() for p in (projekt / ".venv").rglob("*") if p.is_file()}
    (projekt / "requirements.txt").write_text("a==2\n", encoding="utf-8")
    assert einrichten.main(projekt, Nachbau(schritt)) == 1
    assert {p.relative_to(projekt): p.read_bytes() for p in (projekt / ".venv").rglob("*") if p.is_file()} == vorher
    assert not (projekt / ".venv-neu").exists() and "nichts verändert" in capsys.readouterr().out


def test_wechsel_scheitert_wenn_die_app_laeuft(projekt, monkeypatch):
    """Windows sperrt Dateien eines laufenden Programms: Dann steht wieder die alte Umgebung da."""
    einrichten.main(projekt, Nachbau())
    (projekt / "requirements.txt").write_text("a==2\n", encoding="utf-8")
    echt = Path.rename
    monkeypatch.setattr(Path, "rename", lambda s, z: (_ for _ in ()).throw(PermissionError()) if s.name == ".venv-neu" else echt(s, z))
    assert einrichten.main(projekt, Nachbau()) == 1
    assert einrichten.ist_stand(projekt / ".venv") is not None and not (projekt / ".venv-alt").exists()


def test_umgebung_von_uv_und_altes_python_bleiben_unberuehrt(projekt, monkeypatch, capsys):
    (projekt / ".venv").mkdir()
    (projekt / ".venv" / "pyvenv.cfg").write_text("home = x\nuv = 0.14.0\n", encoding="utf-8")
    assert einrichten.main(projekt, n := Nachbau()) == 0 and not n.befehle
    (projekt / ".venv" / "pyvenv.cfg").write_text("home = x\n", encoding="utf-8")
    monkeypatch.setattr(einrichten.sys, "version_info", (3, 12, 0))
    assert einrichten.main(projekt, n) == 1 and not n.befehle and "3.13" in capsys.readouterr().out


# ---------------------------------------------------------------- Laufzeit
def test_abgelaufene_laufzeit_faellt_auf():
    heute = date(2027, 1, 1)
    assert laufzeit.maengel(heute, (3, 14), (3, 5)) == []
    assert [m.split()[0] for m in laufzeit.maengel(heute, (3, 12), (3, 0))] == ["Python", "OpenSSL"]        # so lief die App bis dahin
    assert "keine Sicherheitsupdates" in laufzeit.maengel(date(2030, 4, 9), (3, 14), (3, 5))[0] and not laufzeit.maengel(date(2030, 4, 8), (3, 14), (3, 5))


def test_linux_pflegt_openssl_selbst(monkeypatch):
    monkeypatch.setattr(laufzeit, "maengel", lambda: ["OpenSSL 3.0 alt", "Python 3.12 alt"])
    monkeypatch.setattr(laufzeit.sys, "platform", "linux")
    assert laufzeit.hinweise() == ["Python 3.12 alt"]
    monkeypatch.setattr(laufzeit.sys, "platform", "win32")
    assert len(laufzeit.hinweise()) == 2


def test_laufzeitpruefung_auf_github():
    spec = importlib.util.spec_from_file_location("laufzeitpruefung", PROJEKT / ".github" / "laufzeitpruefung.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    plan = {"3.14": {"status": "bugfix", "end_of_life": "2030-10"}, "3.13": {"status": "security", "end_of_life": "2029-10"}}
    gut = [f for f in m.bewerte(plan, "3.14", date(2027, 1, 1)) if "OpenSSL" not in f]
    assert gut == [] and "security" in m.bewerte(plan, "3.13", date(2027, 1, 1))[0]
    plan["3.14"]["end_of_life"] = "2029-01"                                # amtlicher Plan geändert: unsere Tabelle ist falsch
    assert any("amtlich ist 2029-01" in f for f in m.bewerte(plan, "3.14", date(2027, 1, 1)))


# ---------------------------------------------------------------- OpenBLAS statt Intel MKL
def test_weiterleitung_ist_eine_namensliste_ohne_code():
    ziele = {"cblas_b": "ziel.scipy_cblas_b", "cblas_a": "ziel.scipy_cblas_a", "B": "ziel.b"}
    b = blas.baue_weiterleitung(ziele)
    assert blas.exporte(b) == ziele and b == blas.baue_weiterleitung(dict(reversed(ziele.items())))
    _, _, _, abschnitte = blas._pe(b)
    pe = int.from_bytes(b[60:64], "little")
    eigenschaften = int.from_bytes(b[pe + 24 + 240 + 36:pe + 24 + 240 + 40], "little")
    assert len(abschnitte) == 1 and eigenschaften == 0x40000040            # nur lesbare Daten: weder ausführbar noch beschreibbar
    assert int.from_bytes(b[pe + 40:pe + 44], "little") == 0               # kein Einsprungpunkt
    with pytest.raises(ValueError):
        blas.exporte(b"MZ" + b"\0" * 200)


@pytest.mark.skipif(sys.platform != "win32", reason="nur Windows braucht die Weiterleitung")
def test_bahnteil_rechnet_mit_openblas_und_veraenderte_datei_wird_nicht_geladen(tmp_path, monkeypatch):
    frage = ("import json, ctypes; from scanner import blas_weiterleitung as b; g = b.lade(); d = ctypes.CDLL(str(b.ort())).cblas_ddot; d.restype = ctypes.c_double; "
             "A = ctypes.c_double * 3; k = ctypes.windll.kernel32; k.GetModuleHandleW.restype = ctypes.c_void_p; from scanner.physik import galpy_mit_c; "
             "print(json.dumps([g, d(3, A(1, 2, 3), 1, A(4, 5, 6), 1), galpy_mit_c(), bool(k.GetModuleHandleW('mkl_core.3.dll'))]))")
    assert blas.schreibe() == blas.ort()
    r = subprocess.run([sys.executable, "-W", "ignore", "-c", frage], cwd=PROJEKT, capture_output=True, text=True, check=True)
    assert json.loads(r.stdout.splitlines()[-1]) == [True, 32.0, True, False]
    falsch = bytearray(blas.berechne())
    falsch[700] ^= 1
    (tmp_path / blas.NAME).write_bytes(bytes(falsch))
    monkeypatch.setattr(blas, "ort", lambda: tmp_path / blas.NAME)
    assert blas.lade() is False


def test_ohne_windows_ist_nichts_zu_tun(monkeypatch):
    monkeypatch.setattr(blas.sys, "platform", "linux")
    assert blas.berechne() is None and blas.schreibe() is None and blas.lade() is False


def test_bahn_stimmt_mit_der_rechnung_ueber_intel_mkl_ueberein():
    """Werte vom 01.01.2027 mit Intels MKL (Windows) gerechnet. OpenBLAS, Linux und macOS müssen dieselbe Bahn liefern."""
    b = physik.integriere_bahn(100.0, 20.0, 150.0, 200.0, -300.0, 80.0, 500.0, 1001, "McMillan17", [11.1, 12.24, 7.25], 20.8)
    soll = {"rperi_kpc": 0.3507809875630215, "rapo_kpc": 8.51713870112197, "zmax_kpc": 0.8427074180644682, "exzentrizitaet": 0.9208876489915442}
    assert {k: b[k] for k in soll} == pytest.approx(soll, rel=1e-6)
