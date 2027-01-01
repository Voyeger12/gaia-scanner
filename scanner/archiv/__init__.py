"""Zugriff auf das Gaia-Archiv der ESA (inkl. Zwischenspeicher).

Dieses Modul ist das EINZIGE, das mit dem Internet spricht (erzwungen durch scanner/netzwache.py). Fällt die
Verbindung aus, sind alle anderen Module davon nicht betroffen.

Teile dieses Pakets (jeder darf nur die vor ihm stehenden benutzen):
  fehler         Fehler der Archive erkennen, einordnen und verständlich erklären.
  tabellen       Antworten der Archive in einheitliche Tabellen bringen.
  tor            Jeder Abruf aus dem Internet: erlaubte Server, HTTPS, Grenzen für Größe und Zeit.
  staubkarte     3D-Staubkarte (Edenhofer et al. 2024): nur die gebrauchten Teile der großen FITS-Datei laden.
  tresor         Zugangsdaten auf diesem Rechner aufbewahren (unter Windows verschlüsselt).
  anmeldung      Anmeldung beim Gaia-Archiv: Zugangsdaten, Sitzung, Erneuerung.
  abfragen       ADQL-Abfragen zusammenbauen – reiner Text, kein Netzzugriff.
  gaia_laden     Daten aus dem Gaia-Archiv holen (Aufträge, Kacheln, einzelne Sterne).
  kataloge       Andere Dienste: IRSA, NASA Exoplanet Archive, TESS, SIMBAD/Sesame, VizieR.
"""

from __future__ import annotations

from . import abfragen, anmeldung, fehler, gaia_laden, kataloge, staubkarte, tabellen, tor, tresor
from .fehler import (
    setze_netz_zeitlimit, ist_netzwerkfehler, ist_sitzung_abgelaufen, erklaere_archivfehler, ist_ueberlastet, ist_voruebergehend, ist_zu_gross,
    ArchivUeberlastet, DownloadAbgebrochen)
from .tabellen import bytes_zu_text, ERWARTETE_SPALTEN, CSV_TEXTSPALTEN, als_ganzzahl, normalisiere
from .staubkarte import anzahl_staubschichten, lade_staubkarte_teile
from .anmeldung import setze_zugangsdaten, gaia, mit_sitzungs_erneuerung, anmelde_status, melde_an, melde_ab, speichere_zugangsdaten_interaktiv
from .abfragen import (
    tmass_verbindung, fidelity_verbindung, baue_fidelity_abfrage, STAUB_SPALTEN, baue_staub_abfrage, FEHLER_SPALTEN, NEUESTE_FEHLER_SPALTE,
    spalten_name, fehler_spalten, baue_adql_abfrage, DOPPELSTERN_SPALTEN, baue_doppelstern_abfrage, ASTROMETRISCHE_BAHNTYPEN,
    baue_nss_bahnen_abfrage, baue_kachel_abfrage, WISE_FEHLER_SPALTEN, TMASS_FEHLER_SPALTEN, baue_ir_fehler_abfrage, baue_tmass_abfrage,
    baue_pruef_abfragen)
from .gaia_laden import (
    DATALINK_URL, lade_lichtkurve_text, finde_dr4_nummer, zeige_spalten, cache_schluessel, lade_daten_gecacht, lade_stern_details,
    lade_doppelstern_bahn, lade_nss_bahnen, lade_kachel, fasse_pruef_infos, lade_pruef_infos)
from .kataloge import (
    lade_text, IRSA_URL, frage_irsa, PLANETEN_SPALTEN, lade_exoplaneten, TOI_SPALTEN, lade_toi, ergaenze_dr3_nummer, frage_sesame, parse_sesame,
    parse_vizier_tsv, lade_vizier_spalten, lade_vizier_katalog)

__all__ = [
    "bytes_zu_text", "ASTROMETRISCHE_BAHNTYPEN", "ArchivUeberlastet", "CSV_TEXTSPALTEN", "DATALINK_URL", "DOPPELSTERN_SPALTEN", "DownloadAbgebrochen",
    "ERWARTETE_SPALTEN", "FEHLER_SPALTEN", "IRSA_URL", "NEUESTE_FEHLER_SPALTE", "PLANETEN_SPALTEN", "STAUB_SPALTEN", "TMASS_FEHLER_SPALTEN",
    "TOI_SPALTEN", "WISE_FEHLER_SPALTEN", "abfragen", "als_ganzzahl", "anmelde_status", "anmeldung", "anzahl_staubschichten",
    "baue_adql_abfrage", "baue_doppelstern_abfrage", "baue_fidelity_abfrage", "baue_ir_fehler_abfrage", "baue_kachel_abfrage",
    "baue_nss_bahnen_abfrage", "baue_pruef_abfragen", "baue_staub_abfrage", "baue_tmass_abfrage", "cache_schluessel", "ergaenze_dr3_nummer",
    "erklaere_archivfehler", "fasse_pruef_infos", "fehler", "fehler_spalten", "fidelity_verbindung", "finde_dr4_nummer", "frage_irsa",
    "frage_sesame", "gaia", "gaia_laden", "ist_netzwerkfehler", "ist_sitzung_abgelaufen", "ist_ueberlastet", "ist_voruebergehend",
    "ist_zu_gross", "kataloge", "lade_daten_gecacht", "lade_doppelstern_bahn", "lade_exoplaneten", "lade_kachel", "lade_lichtkurve_text",
    "lade_nss_bahnen", "lade_pruef_infos", "lade_staubkarte_teile", "lade_stern_details", "lade_text", "lade_toi", "lade_vizier_katalog",
    "lade_vizier_spalten", "melde_ab", "melde_an", "mit_sitzungs_erneuerung", "normalisiere", "parse_sesame", "parse_vizier_tsv",
    "setze_netz_zeitlimit", "setze_zugangsdaten", "spalten_name", "speichere_zugangsdaten_interaktiv", "staubkarte", "tabellen",
    "tmass_verbindung", "tor", "tresor", "zeige_spalten",
]
