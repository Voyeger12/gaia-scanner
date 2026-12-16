"""Detektoren für auffällige Sterne.

Jeder Detektor ist eine eigenständige Funktion:
    Eingabe:  aufbereitete Sterntabelle + eigener Konfig-Abschnitt
    Ausgabe:  Tabelle der Kandidaten (leere Tabelle, wenn nichts gefunden)
Fällt ein Detektor aus (z. B. weil WISE-Daten fehlen), laufen die anderen weiter.

WICHTIG zur Einordnung: Ein Treffer heißt "ungewöhnlich, genauer ansehen" –
NICHT "unerklärlich". Für fast alle Treffer gibt es natürliche Erklärungen.

Teile dieses Pakets (jeder darf nur die vor ihm stehenden benutzen):
  vorbereitung   Eingang aller Detektoren: aus Katalogwerten werden korrigierte Parallaxen, Helligkeiten und Farben.
  infrarot       Detektor 1: Infrarot-Überschuss.
  begleiter      Detektor 2: unsichtbare Begleiter.
  schnelllaeufer Detektor 3: Schnellläufer.
  hr_sonderlinge Detektor 4: Sonderlinge im HR-Diagramm.
  auswertung     Alle Detektoren zusammen: Einstellungen, Durchlauf, gemeinsame Bewertung.
"""

from __future__ import annotations

from . import auswertung, begleiter, hr_sonderlinge, infrarot, schnelllaeufer, vorbereitung
from .vorbereitung import (
    ist_unzuverlaessig, korrigierte_parallaxe, parallaxenfehler, staub_aus_karte, staub_e_aus_karte, staub_sigma_aus_karte, staub_bereinigt,
    bereite_vor)
from .infrarot import (
    WISE_BAND_INDEX, wise_band_sauber, tmass_ks_sauber, FEHLER_SPALTE, farb_fehler, infrarot_roetung, finde_infrarot_ueberschuss,
    HINTERGRUND_SPALTEN, wise_verschmolzen)
from .begleiter import (
    BEIDE_SICHTBAR, NUR_EINER_SICHTBAR, beide_sichtbar, spektroskopische_bahn, finde_unsichtbare_begleiter, begleiter_art, ruwe_doppelbild,
    ipd_harmonisch_grenze, wackel_amplitude_mas)
from .schnelllaeufer import finde_schnelllaeufer, schnell_wahrscheinlichkeit
from .hr_sonderlinge import hr_wahrscheinlichkeit, farbe_verfaelscht, HR_SAUBER, hr_sauber, metall_grenze, verdunkelung, finde_hr_sonderlinge
from .auswertung import DETEKTOREN, P_SPALTE, gesamt_bewertung, einstellungen_fuer, fuehre_alle_aus, mehrfach_auffaellige

__all__ = [
    "BEIDE_SICHTBAR", "DETEKTOREN", "FEHLER_SPALTE", "HINTERGRUND_SPALTEN", "HR_SAUBER", "NUR_EINER_SICHTBAR", "P_SPALTE", "WISE_BAND_INDEX",
    "auswertung", "begleiter", "begleiter_art", "beide_sichtbar", "bereite_vor", "einstellungen_fuer", "farb_fehler", "farbe_verfaelscht",
    "finde_hr_sonderlinge", "finde_infrarot_ueberschuss", "finde_schnelllaeufer", "finde_unsichtbare_begleiter", "fuehre_alle_aus",
    "gesamt_bewertung", "hr_sauber", "hr_sonderlinge", "hr_wahrscheinlichkeit", "infrarot", "infrarot_roetung", "ipd_harmonisch_grenze",
    "ist_unzuverlaessig", "korrigierte_parallaxe", "mehrfach_auffaellige", "metall_grenze", "parallaxenfehler", "ruwe_doppelbild",
    "schnell_wahrscheinlichkeit", "schnelllaeufer", "spektroskopische_bahn", "staub_aus_karte", "staub_bereinigt", "staub_e_aus_karte",
    "staub_sigma_aus_karte", "tmass_ks_sauber", "verdunkelung", "vorbereitung", "wackel_amplitude_mas", "wise_band_sauber",
    "wise_verschmolzen",
]
