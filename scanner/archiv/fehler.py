"""Fehler der Archive erkennen, einordnen und verständlich erklären."""

from __future__ import annotations

import socket

from .. import sprache


def _z(de: str, en: str) -> dict:
    return {"de": de, "en": en}


def setze_netz_zeitlimit(sekunden: float | None) -> None:
    """Grundregel für ALLE Netzverbindungen: So lange ohne ein einziges Byte -> Abbruch mit Fehler.

    astroquery setzt selbst kein Zeitlimit. Ohne diese Regel kann eine eingeschlafene Verbindung
    (auch beim Anmelden oder bei Stern-Details) für immer hängen. Ein laufender, großer Download
    ist nicht betroffen, solange Daten ankommen.
    """
    if sekunden:
        socket.setdefaulttimeout(float(sekunden))


def ist_netzwerkfehler(fehler: Exception) -> bool:
    """Verbindungsabbruch/Zeitüberschreitung/Überlastung -> vorübergehend, kein falsches Passwort."""
    import http.client
    import socket

    import requests
    if isinstance(fehler, (ConnectionError, TimeoutError, socket.timeout, http.client.RemoteDisconnected,
                           requests.exceptions.ConnectionError, requests.exceptions.Timeout)):
        return True
    text = f"{type(fehler).__name__} {fehler}"
    return any(s in text for s in ("RemoteDisconnected", "Timeout", "timed out", "Connection", "429", "503", "502"))


def ist_sitzung_abgelaufen(fehler: BaseException) -> bool:
    """HTTP 401 mit "Credentials expiration": Das Archiv kennt unsere (alte) Sitzung nicht mehr.

    Passiert z. B., wenn die Anmeldung bei Überlastung abbricht, aber noch ein altes
    Sitzungs-Cookie mitgeschickt wird. Das ist KEIN falsches Passwort.
    """
    text = f"{fehler}"
    return "401" in text and ("expir" in text.lower() or "Unauthorized" in text)


def erklaere_archivfehler(fehler: Exception) -> str:
    """Macht aus einem Server-Fehler eine verständliche Meldung mit Tipp.

    Sonderfall HTTP 429 ("Too Many Requests"): Das Archiv ist überlastet.
    Alle Nutzer ohne Anmeldung teilen sich EINE Warteschlange (max. 50 Aufträge);
    an Release-Tagen ist sie oft voll. Dann hilft nur Warten – nicht in einer
    Schleife neu senden, das verlängert die Schlange nur.
    """
    text = str(fehler)
    if ist_ueberlastet(text):
        tipp = _z("Das Gaia-Archiv ist gerade überlastet (Warteschlange voll).\n"
                  "Tipps: in 30–60 Minuten erneut versuchen, oder mit einem eigenen "
                  "(kostenlosen) ESA-Cosmos-Konto anmelden – dann gilt eine eigene Warteschlange.",
                  "The Gaia archive is currently overloaded (queue full).\n"
                  "Tips: try again in 30–60 minutes, or log in with your own "
                  "(free) ESA Cosmos account – you then get your own queue.")
    else:
        tipp = _z("Tipps: Internetverbindung prüfen; mit 'python main.py --spalten' "
                  "kontrollieren, ob die Tabellen-/Spaltennamen in config.toml stimmen.",
                  "Tips: check the internet connection; use 'python main.py --spalten' "
                  "to verify the table/column names in config.toml.")
    return sprache.text(_z("Die Abfrage beim Gaia-Archiv ist fehlgeschlagen.\nGrund: {text}\n{tipp}",
                           "The query to the Gaia archive failed.\nReason: {text}\n{tipp}"), text=text, tipp=sprache.text(tipp))


def ist_ueberlastet(text: str) -> bool:
    """HTTP 429 / volle Warteschlange – unabhängig von der Sprache der Meldung.

    Nur die ALLEINSTEHENDE Zahl 429 zählt: Fehlertexte enthalten die ganze Abfrage, und eine Gaia-Nummer
    wie 4071254063142928383 enthält "429" mittendrin (so wurde ein Speicherfehler als Überlastung gedeutet).
    """
    import re
    return bool(re.search(r"(?<!\d)429(?!\d)", text)) or "maximum number of jobs" in text


def ist_voruebergehend(text: str) -> bool:
    """Störung auf Seiten des Archivs, die nach kurzer Zeit oft weg ist: interner Serverfehler (500/502/503), Datenbank
    gerade nicht erreichbar, abgerissene Verbindung. Nicht: 429 (Warteschlange voll – Wiederholen machte es schlimmer),
    Speicher- und Zeitgrenzen (dieselbe Abfrage scheitert wieder) und echte Abfragefehler."""
    import re
    if ist_ueberlastet(text) or ist_zu_gross(text) or "Maximum execution time" in text:
        return False
    return bool(re.search(r"(?<!\d)50[023](?!\d)", text)) or any(s in text for s in (
        "EntityManager", "Could not open JPA", "RemoteDisconnected", "WinError 10054", "WinError 10060", "Connection reset", "Connection aborted"))


def ist_zu_gross(text: str) -> bool:
    """Das Archiv hatte für die Abfrage nicht genug Speicher (sehr dichte Kachel) -> in Teilen abfragen."""
    return "out of memory" in text.lower() or "memory limit" in text.lower()


# =====================================================================
#  Galaxis-Karte: Himmels-Kacheln und Objektkataloge
# =====================================================================
class ArchivUeberlastet(RuntimeError):
    """Das Archiv lehnt gerade ab (HTTP 429) -> Download pausieren, NICHT wiederholen."""


class DownloadAbgebrochen(RuntimeError):
    """Der Nutzer hat "Anhalten" geklickt; der laufende Archiv-Auftrag wurde abgebrochen."""
