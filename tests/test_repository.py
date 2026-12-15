"""Schutz vor versehentlichem Hochladen von Zugangsdaten oder persönlichen Daten."""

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
    assert 'zugangsdaten_datei = "zugang_gaia.txt"' in (PROJEKT / "config.toml").read_text(encoding="utf-8")
    for konfig in ("config.toml", "config_dr3.toml"):
        assert Path(lade_konfiguration(PROJEKT / konfig)["abfrage"]["zugangsdaten_datei"]) == PROJEKT / "zugang_gaia.txt"


def test_oberflaeche_ist_gebaut():
    # Damit Nutzer kein Node.js brauchen, liegt die gebaute Oberfläche im Repository
    assert (PROJEKT / "webapp" / "static" / "index.html").is_file()
