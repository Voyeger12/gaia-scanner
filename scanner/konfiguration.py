"""Lädt die Einstellungen aus konfiguration/config.toml.

Separation of Concerns: Dieses Modul kümmert sich NUR ums Einlesen und Prüfen
der Konfiguration. Alle anderen Module bekommen fertige Werte übergeben.
"""

from __future__ import annotations

import os
from pathlib import Path

try:  # Python 3.11+ hat tomllib eingebaut
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - nur für Python 3.10
    try:
        import tomli as tomllib  # type: ignore[no-redef]
    except ModuleNotFoundError as fehler:
        raise SystemExit(
            "Für Python < 3.11 bitte 'pip install tomli' ausführen."
        ) from fehler


ORDNER = Path(__file__).resolve().parents[1] / "konfiguration"
STANDARD_KONFIG = ORDNER / "config.toml"
GOLDSTANDARD = ORDNER / "goldstandard.toml"

# Diese Abschnitte müssen in der config.toml vorhanden sein.
PFLICHT_ABSCHNITTE = (
    "abfrage", "sektoren", "infrarot", "ruwe",
    "geschwindigkeit", "hr_diagramm", "ausgabe",
)


class KonfigurationsFehler(Exception):
    """Wird geworfen, wenn die config.toml unvollständig oder ungültig ist."""


def lade_toml(pfad: str | Path) -> dict:
    """Beliebige TOML-Datei lesen (ohne die Prüfungen der Hauptkonfiguration), z. B. goldstandard.toml."""
    with Path(pfad).open("rb") as datei:
        return tomllib.load(datei)


def _mit_basis(pfad: Path, abweichungen: dict) -> dict:
    """Grunddatei + Abweichungen (je Abschnitt Wert für Wert). Die Abweichungen stehen zusätzlich unter "_abweichungen"."""
    grund = pfad.parent / abweichungen["basis"]
    if not grund.is_file():
        raise KonfigurationsFehler(f"{pfad.name}: Grunddatei nicht gefunden: {grund}")
    konfig = lade_toml(grund)
    if "basis" in konfig:
        raise KonfigurationsFehler(f"{grund.name} darf nicht selbst auf eine Grunddatei verweisen.")
    abschnitte = {a: w for a, w in abweichungen.items() if a != "basis"}
    for a, werte in abschnitte.items():
        if a not in konfig:                    # vermutlich ein Tippfehler – sonst wirkte die Abweichung still nicht
            raise KonfigurationsFehler(f"{pfad.name}: Abschnitt [{a}] gibt es in {grund.name} nicht.")
        konfig[a] = {**konfig[a], **werte}
    konfig["_abweichungen"] = {a: dict(w) for a, w in abschnitte.items()}
    return konfig


def fehler_faktor(konfig: dict) -> float:
    """Um so viel größer als angegeben ist der Parallaxenfehler wirklich (an Doppelsternen gemessen, siehe config.toml)."""
    return float(konfig["abfrage"].get("parallaxe_fehler_faktor", 1.0))


def lade_konfiguration(pfad: str | Path = STANDARD_KONFIG) -> dict:
    """Liest die TOML-Datei und gibt ein Dictionary zurück.

    Relative Datenpfade (Cache, Ausgabeordner) gelten ab "grundordner", und der zählt ab dem Ordner der
    Konfigurationsdatei (fehlt er: dieser Ordner selbst). So ist das Programm von überall startbar.
    """
    pfad = Path(pfad).resolve()
    if not pfad.is_file():
        raise KonfigurationsFehler(f"Konfigurationsdatei nicht gefunden: {pfad}")

    with pfad.open("rb") as datei:
        konfig = tomllib.load(datei)
    if "basis" in konfig:                      # nur Abweichungen (config_dr3.toml): der Rest kommt aus der genannten Datei
        konfig = _mit_basis(pfad, konfig)

    fehlend = [a for a in PFLICHT_ABSCHNITTE if a not in konfig]
    if fehlend:
        raise KonfigurationsFehler(
            f"In {pfad.name} fehlen die Abschnitte: {', '.join(fehlend)}"
        )

    # normpath statt resolve: macht aus "konfiguration/.." den Hauptordner, folgt aber keinen Verknüpfungen
    basis = Path(os.path.normpath(pfad.parent / konfig.get("grundordner", ".")))
    konfig["abfrage"]["cache_ordner"] = str(basis / konfig["abfrage"].get("cache_ordner", "daten/cache"))
    konfig["ausgabe"]["ordner"] = str(basis / konfig["ausgabe"]["ordner"])
    if konfig["abfrage"].get("zugangsdaten_datei"):
        konfig["abfrage"]["zugangsdaten_datei"] = str(basis / konfig["abfrage"]["zugangsdaten_datei"])
    # Optionaler Abschnitt für die Web-App (das CLI-Programm braucht ihn nicht)
    if "webapp" in konfig:
        konfig["webapp"]["cache_ordner"] = str(basis / konfig["webapp"]["cache_ordner"])
        konfig["webapp"]["releases"] = {
            name: str(pfad.parent / datei) for name, datei in konfig["webapp"]["releases"].items()}
    if "galaxis" in konfig:
        konfig["galaxis"]["katalog_ordner"] = str(basis / konfig["galaxis"]["katalog_ordner"])
        if konfig["galaxis"].get("auswahlfunktion"):
            konfig["galaxis"]["auswahlfunktion"] = str(basis / konfig["galaxis"]["auswahlfunktion"])
        namen = [s["name"] for s in konfig["galaxis"]["schichten"]]
        if len(set(namen)) != len(namen):
            raise KonfigurationsFehler("Die Namen der Galaxis-Schichten müssen eindeutig sein.")
        for s in konfig["galaxis"]["schichten"]:
            if s["entfernung"] not in ("parallaxe", "bailer_jones"):
                raise KonfigurationsFehler(
                    f"Schicht {s['name']}: entfernung muss 'parallaxe' oder 'bailer_jones' sein.")
    if konfig.get("argus", {}).get("ordner"):
        konfig["argus"]["ordner"] = str(basis / konfig["argus"]["ordner"])
    if "pruefung" in konfig:
        konfig["pruefung"]["datenbank"] = str(basis / konfig["pruefung"]["datenbank"])
    for schluessel in ("staubkarte", "staubkarte_unsicherheit"):
        if konfig["hr_diagramm"].get(schluessel):
            konfig["hr_diagramm"][schluessel] = str(basis / konfig["hr_diagramm"][schluessel])
    konfig["_datei"] = str(pfad)   # merken, woher die Einstellungen stammen

    _pruefe_werte(konfig)
    return konfig


def _pruefe_werte(konfig: dict) -> None:
    """Fängt typische Tippfehler früh ab, statt später kryptische Fehler zu erzeugen."""
    max_d = konfig["abfrage"]["max_distanz_pc"]
    if not (0 < max_d <= 2000):
        raise KonfigurationsFehler("max_distanz_pc muss zwischen 0 und 2000 liegen.")

    schalen = konfig["sektoren"]["distanz_schalen_pc"]
    if schalen != sorted(schalen) or len(schalen) < 2:
        raise KonfigurationsFehler("distanz_schalen_pc muss aufsteigend sortiert sein (mind. 2 Werte).")
    if schalen[-1] > max_d:
        raise KonfigurationsFehler(
            "Die letzte Distanzschale darf nicht größer als max_distanz_pc sein."
        )

    breiten = konfig["sektoren"]["breiten_grenzen_grad"]
    if breiten[0] != -90 or breiten[-1] != 90 or breiten != sorted(breiten):
        raise KonfigurationsFehler("breiten_grenzen_grad muss von -90 bis 90 aufsteigend gehen.")

    if konfig["sektoren"]["anzahl_laengen_sektoren"] < 1:
        raise KonfigurationsFehler("anzahl_laengen_sektoren muss mindestens 1 sein.")
