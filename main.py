"""Gaia-Scanner – Startpunkt.

Aufruf-Beispiele:
    python main.py --demo          # Testlauf mit künstlichen Daten (ohne Internet)
    python main.py                 # echte Gaia-Daten laden (beim 1. Mal Download)
    python main.py --neu-laden     # Cache ignorieren und neu herunterladen
    python main.py --spalten       # Spalten der Archiv-Tabellen anzeigen (Fehlersuche)
    python main.py --anmelden      # Zugangsdaten fürs Gaia-Archiv eingeben (eigene Warteschlange)
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from scanner import archiv
from scanner.bericht import erstelle_bericht
from scanner.pipeline import analysiere
from scanner.demo_daten import erzeuge_demo_daten
from scanner.konfiguration import KonfigurationsFehler, lade_konfiguration

STANDARD_KONFIG = Path(__file__).resolve().parent / "config.toml"


def lies_argumente(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Durchsucht Gaia-Daten der Sonnenumgebung nach Auffälligkeiten.")
    parser.add_argument("--config", default=str(STANDARD_KONFIG), help="Pfad zur config.toml")
    parser.add_argument("--demo", action="store_true", help="künstliche Testdaten statt echter Daten")
    parser.add_argument("--neu-laden", action="store_true", help="Zwischenspeicher ignorieren")
    parser.add_argument("--spalten", action="store_true", help="Spalten der Archiv-Tabellen anzeigen")
    parser.add_argument("--anmelden", action="store_true",
                        help="Zugangsdaten fürs Gaia-Archiv eingeben, prüfen und lokal speichern")
    parser.add_argument("-v", "--ausfuehrlich", action="store_true", help="mehr Ausgaben (Debug)")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = lies_argumente(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.ausfuehrlich else logging.INFO,
        format="%(asctime)s  %(levelname)-7s %(message)s", datefmt="%H:%M:%S",
    )
    log = logging.getLogger("gaia_scanner")

    try:
        konfig = lade_konfiguration(args.config)
    except KonfigurationsFehler as fehler:
        log.error("Konfigurationsfehler: %s", fehler)
        return 2

    archiv.setze_zugangsdaten(konfig["abfrage"].get("zugangsdaten_datei"))
    if args.anmelden:
        return 0 if archiv.speichere_zugangsdaten_interaktiv(konfig["abfrage"]["zugangsdaten_datei"]) else 1

    if args.spalten:
        archiv.zeige_spalten(konfig["abfrage"])
        return 0

    # 1) Daten beschaffen
    abfrage_meta: dict = {}
    try:
        if args.demo:
            log.info("DEMO-Modus: erzeuge künstliche Daten ...")
            if konfig["ausgabe"]["ordner"].endswith("ergebnisse"):
                konfig["ausgabe"]["ordner"] += "_demo"  # echte Ergebnisse nicht überschreiben
            rohdaten = archiv.normalisiere(erzeuge_demo_daten(konfig["abfrage"]["max_distanz_pc"]))
        else:
            rohdaten, abfrage_meta = archiv.lade_daten_gecacht(konfig["abfrage"], konfig["abfrage"]["cache_ordner"],
                                                                neu_laden=args.neu_laden)
    except (RuntimeError, ValueError) as fehler:
        log.error("%s", fehler)
        return 1

    if rohdaten.empty:
        log.error("Keine Sterne erhalten – Abfrage oder Konfiguration prüfen.")
        return 1

    # 2) + 3) Aufbereiten, Sektoren, Detektoren – alles in der gemeinsamen Pipeline
    a = analysiere(rohdaten, konfig)

    # 4) Bericht
    pfad = erstelle_bericht(a.daten, a.ergebnisse, a.mehrfach, a.dichte, a.richtungen,
                            konfig, args.demo, abfrage_meta)
    log.info("Fertig! Bericht: %s", pfad)
    return 0


if __name__ == "__main__":
    sys.exit(main())
