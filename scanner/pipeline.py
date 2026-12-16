"""Die komplette Auswertung in EINER Funktion.

Separation of Concerns: Sowohl das Kommandozeilen-Programm (main.py) als auch
die Web-App (webapp/) rufen genau diese Funktion auf. So gibt es nur EINE
Stelle, an der die Wissenschaft passiert – beide Oberflächen liefern
garantiert dieselben Ergebnisse.
"""

from __future__ import annotations

import logging

from dataclasses import dataclass

import pandas as pd

from . import detektoren, sektoren
from .konfiguration import fehler_faktor


log = logging.getLogger(__name__)


@dataclass
class Auswertung:
    """Alle Ergebnisse eines Scans, sauber gebündelt."""
    daten: pd.DataFrame                      # alle Sterne mit abgeleiteten Größen
    ergebnisse: dict[str, pd.DataFrame]      # Treffer je Detektor
    mehrfach: pd.DataFrame                   # von >= 2 Detektoren gemeldet
    dichte: pd.DataFrame                     # Sterndichte je Sektor und Schale
    richtungen: pd.DataFrame                 # Sterndichte je Himmelsrichtung


def analysiere(rohdaten: pd.DataFrame, konfig: dict) -> Auswertung:
    """Aufbereiten -> Sektoren -> Detektoren. Keine Ein-/Ausgabe, kein Netzwerk."""
    # Unglaubwürdige Messungen gar nicht erst auswerten (sie verfälschen auch die Vergleichswerte)
    schlecht = detektoren.ist_unzuverlaessig(rohdaten, konfig["qualitaet"]["min_vertrauen"])
    if schlecht.any():
        log.info("%d Sterne mit unzuverlässiger Messung ausgeklammert.", int(schlecht.sum()))
        rohdaten = rohdaten[~schlecht]
    daten = detektoren.bereite_vor(rohdaten, konfig["hr_diagramm"],
                                   float(konfig["abfrage"].get("parallaxe_nullpunkt_mas", 0.0)), fehler_faktor(konfig), konfig["geschwindigkeit"])
    daten = sektoren.ordne_sektoren_zu(daten, konfig["sektoren"])
    dichte = sektoren.dichte_tabelle(daten, konfig["sektoren"])
    richtungen = sektoren.gesamt_dichte_nach_richtung(dichte)
    ergebnisse = detektoren.fuehre_alle_aus(daten, konfig)
    mehrfach = detektoren.mehrfach_auffaellige(ergebnisse, daten)
    return Auswertung(daten, ergebnisse, mehrfach, dichte, richtungen)
