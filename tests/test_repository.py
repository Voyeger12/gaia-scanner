"""Schutz vor versehentlichem Hochladen von Zugangsdaten oder persönlichen Daten."""

import re
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]


def test_gitignore_schuetzt_zugangsdaten_und_daten():
    regeln = (PROJEKT / ".gitignore").read_text(encoding="utf-8").split()
    for muss in ("zugang_gaia.txt", "daten/", "*.sqlite", ".venv/", "ergebnisse/"):
        assert muss in regeln, f"{muss} fehlt in .gitignore"


def test_zugangsdatei_liegt_nicht_im_code():
    # Der Name der Zugangsdatei muss in der Konfiguration stehen, aber die Datei selbst
    # darf nie Teil des Quellcodes sein (wird per .gitignore ausgeschlossen).
    from scanner.konfiguration import lade_konfiguration
    assert 'zugangsdaten_datei = "zugang_gaia.txt"' in (PROJEKT / "konfiguration" / "config.toml").read_text(encoding="utf-8")
    for konfig in ("config.toml", "config_dr3.toml"):
        assert Path(lade_konfiguration(PROJEKT / "konfiguration" / konfig)["abfrage"]["zugangsdaten_datei"]) == PROJEKT / "zugang_gaia.txt"


def test_oberflaeche_ist_gebaut():
    # Damit Nutzer kein Node.js brauchen, liegt die gebaute Oberfläche im Repository
    assert (PROJEKT / "webapp" / "static" / "index.html").is_file()


def test_datenpfade_gelten_ab_dem_hauptordner():
    """Die Einstellungen liegen in konfiguration/, die Daten im Hauptordner: Katalog, Prüfliste und Ausgabe dürfen nicht mitwandern."""
    from scanner.konfiguration import lade_konfiguration
    k = lade_konfiguration()
    gefunden = {"katalog": k["galaxis"]["katalog_ordner"], "auswahl": k["galaxis"]["auswahlfunktion"], "cache": k["webapp"]["cache_ordner"],
                "pruefliste": k["pruefung"]["datenbank"], "staub": k["hr_diagramm"]["staubkarte"], "ausgabe": k["ausgabe"]["ordner"]}
    assert gefunden == {"katalog": str(PROJEKT / "daten" / "katalog"), "auswahl": str(PROJEKT / "daten" / "auswahlfunktion_m10.npz"),
                        "cache": str(PROJEKT / "daten" / "cache"), "pruefliste": str(PROJEKT / "daten" / "pruefliste.sqlite"),
                        "staub": str(PROJEKT / "daten" / "staubkarte.npz"), "ausgabe": str(PROJEKT / "ergebnisse_dr4")}
    assert all(Path(datei).is_file() for datei in k["webapp"]["releases"].values())


def test_ohne_grundordner_gelten_pfade_ab_der_datei(tmp_path):
    from scanner.konfiguration import STANDARD_KONFIG, lade_konfiguration
    text = STANDARD_KONFIG.read_text(encoding="utf-8")
    assert 'grundordner = ".."' in text
    (tmp_path / "config.toml").write_text(text.replace('grundordner = ".."', ""), encoding="utf-8")
    assert lade_konfiguration(tmp_path / "config.toml")["galaxis"]["katalog_ordner"] == str(tmp_path / "daten" / "katalog")


def _sprungmarken(datei: Path) -> set[str]:
    """Marken wie bei GitHub: Überschrift klein, ohne Satzzeichen, Leerzeichen als Bindestrich; dazu von Hand gesetzte."""
    text = datei.read_text(encoding="utf-8")
    titel = re.findall(r"^#{1,6} +(.+?)\s*$", text, re.MULTILINE)
    return {re.sub(r"[^\w\- ]", "", t.lower()).replace(" ", "-") for t in titel} | set(re.findall(r'<a (?:id|name)="([^"]+)"', text))


def test_links_der_doku_zeigen_auf_vorhandene_dateien():
    """Jeder Verweis in den Dokumenten (auch die GitHub-Links der Webseite) muss auf eine Datei im Repository zeigen, Sprungmarken auf eine Überschrift."""
    fehlt = []
    for seite in sorted(d for ordner in (".", "docs", "argus", ".github") for d in (PROJEKT / ordner).glob("*.md")):
        text = seite.read_text(encoding="utf-8")
        for ziel in re.findall(r'\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"', text):
            pfad, _, marke = (ziel[0] or ziel[1]).partition("#")
            if re.match(r"[a-z]+:", pfad):
                continue
            datei = seite.parent / pfad if pfad else seite
            if not datei.exists():
                fehlt.append(f"{seite.name}: {pfad}")
            elif marke and datei.suffix == ".md" and marke not in _sprungmarken(datei):
                fehlt.append(f"{seite.name}: {pfad}#{marke}")
    for seite in (PROJEKT / "docs" / "index.html", PROJEKT / "docs" / "en" / "index.html"):
        fehlt += [f"{seite.parent.name}/{seite.name}: {pfad}"
                  for pfad in re.findall(r'github\.com/[^/"]+/gaia-scanner/blob/main/([^"#]+)', seite.read_text(encoding="utf-8"))
                  if not (PROJEKT / pfad).is_file()]
    assert not fehlt, fehlt
