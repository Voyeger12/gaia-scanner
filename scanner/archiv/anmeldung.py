"""Anmeldung beim Gaia-Archiv: Zugangsdaten, Sitzung, Erneuerung."""

from __future__ import annotations

import logging
import threading
from pathlib import Path
from typing import Any

from .. import sprache
from . import tor, tresor
from .fehler import _z, DownloadAbgebrochen, ist_netzwerkfehler, ist_sitzung_abgelaufen

log = logging.getLogger(__name__)


# ---------------------------------------------------------------- Anmeldung
# Ohne Anmeldung teilen sich ALLE anonymen Nutzer eine Warteschlange (50 Aufträge).
# Mit einem (kostenlosen) ESA-Cosmos-Konto gibt es eine eigene. Die Zugangsdaten
# werden nur lokal und nie im Klartext gespeichert (siehe tresor.py) – erstellt über den Knopf „Anmelden“ oder mit
# "python main.py --anmelden". Klartextdateien aus älteren Versionen gelten weiter und werden nach der ersten
# erfolgreichen Anmeldung umgestellt.
_anmeldung: dict[str, Any] = {"datei": None, "angemeldet": False, "fehler": None, "benutzer": None}
_anmelde_sperre = threading.Lock()
_nur_im_speicher: list[tuple[str, str]] = []      # (Benutzer, Passwort), wenn sicheres Speichern nicht geht: gilt bis zum Beenden


def _gaia_klasse():
    """Eigene Funktion, damit Tests das Archiv durch einen Ersatz austauschen können."""
    try:
        tor.schuetze_astroquery()
        from astroquery.gaia import Gaia
    except ImportError as fehler:
        raise SystemExit("Bitte zuerst installieren: pip install astroquery") from fehler
    tor.pruefe_astroquery(Gaia)
    return Gaia


def setze_zugangsdaten(pfad: str | Path | None) -> None:
    """Merkt sich, wo die Zugangsdaten-Datei liegt (angemeldet wird erst bei Bedarf)."""
    with _anmelde_sperre:
        _nur_im_speicher.clear()
        _anmeldung.update(datei=Path(pfad) if pfad else None, angemeldet=False, fehler=None, benutzer=None, hinweis=None)


def gaia():
    """Liefert den Gaia-Zugang – angemeldet, falls eine Zugangsdaten-Datei existiert.

    Schlägt die Anmeldung fehl, geht es anonym weiter (mit verständlicher Meldung).
    Das Passwort wird nie ausgegeben oder protokolliert.
    """
    Gaia = _gaia_klasse()
    with _anmelde_sperre:
        datei = _anmeldung["datei"]
        gespeichert = datei is not None and datei.is_file()
        if (_nur_im_speicher or gespeichert) and not _anmeldung["angemeldet"] and _anmeldung["fehler"] is None:
            try:
                klartext = not _nur_im_speicher and tresor.ist_klartext(datei)
                benutzer, passwort = _nur_im_speicher[0] if _nur_im_speicher else tresor.lies(datei)
                if klartext:
                    Gaia.login(credentials_file=str(datei))
                else:
                    Gaia.login(user=benutzer, password=passwort)
                _anmeldung["angemeldet"] = True
                _anmeldung["hinweis"] = None
                _anmeldung["benutzer"] = benutzer
                log.info("Beim Gaia-Archiv angemeldet.")
                if klartext:
                    _stelle_klartext_um(datei, benutzer, passwort)
            except tresor.TresorFehler as fehler:
                _anmeldung["fehler"] = unlesbar = _z(f"Gespeicherte Zugangsdaten sind nicht lesbar ({fehler}) – "
                                                     "bitte neu anmelden (Knopf „Anmelden“ in der App).",
                                                     "Stored credentials cannot be read – please log in again (“Log in” button in the app).")
                log.warning(unlesbar["de"])
            except Exception as fehler:   # noqa: BLE001 – nur der Fehlertyp wird gemeldet, nie Inhalte der Datei
                if ist_netzwerkfehler(fehler):
                    # Server überlastet/nicht erreichbar: NICHT als "falsches Passwort" werten,
                    # beim nächsten Archivzugriff erneut versuchen (diesmal anonym weiter).
                    _anmeldung["hinweis"] = _z(f"Archiv gerade nicht erreichbar ({type(fehler).__name__}) – Anmeldung wird erneut versucht.",
                                               f"Archive currently unreachable ({type(fehler).__name__}) – login will be retried.")
                    log.warning(_anmeldung["hinweis"]["de"])
                else:
                    _anmeldung["fehler"] = abgelehnt = _z(f"Anmeldung abgelehnt ({type(fehler).__name__}) – "
                                              "Benutzername/Passwort prüfen (Knopf „Anmelden“ in der App).",
                                              f"Login rejected ({type(fehler).__name__}) – check username/password (“Log in” button in the app).")
                    log.warning(abgelehnt["de"])
    return Gaia


def _stelle_klartext_um(datei: Path, benutzer: str, passwort: str) -> None:
    """Klartextdatei einer älteren Version sicher speichern. Geht das nicht, bleibt sie, und der Status sagt es."""
    try:
        tresor.speichere(datei, benutzer, passwort)
        log.info("Das gespeicherte Passwort liegt jetzt nicht mehr im Klartext vor.")
    except (OSError, tresor.TresorFehler) as fehler:
        grund = fehler if isinstance(fehler, tresor.TresorFehler) else type(fehler).__name__
        _anmeldung["hinweis"] = _z(f"Das Passwort liegt noch im Klartext in {datei.name} ({grund}). „Abmelden“ löscht die Datei.",
                                   f"The password is still stored as plain text in {datei.name}. “Log out” deletes the file.")
        log.warning(_anmeldung["hinweis"]["de"])


def _sitzung_verwerfen(Gaia) -> None:
    """Altes Sitzungs-Cookie wegwerfen; beim nächsten gaia()-Aufruf wird neu angemeldet."""
    try:
        Gaia.logout()
    except Exception as fehler:               # noqa: BLE001 – Abmelden darf scheitern (Sitzung ist ja schon ungültig)
        log.debug("Abmelden beim Archiv: %s", type(fehler).__name__)
    # astroquery hält das Cookie in den Verbindungen von TAP- und Daten-Server -> sicher entfernen
    for tap in (Gaia, getattr(Gaia, "_GaiaClass__gaiadata", None)):
        if tap is None:
            continue
        try:
            tap._TapPlus__getconnhandler().unset_cookie()
            tap._TapPlus__isLoggedIn = False
        except Exception as fehler:           # noqa: BLE001 – andere astroquery-Fassung: Das Cookie bleibt, die neue Anmeldung ersetzt es
            log.warning("Altes Sitzungs-Cookie nicht entfernt (%s).", type(fehler).__name__)
    with _anmelde_sperre:
        _anmeldung["angemeldet"] = False
        _anmeldung["hinweis"] = _z("Archiv-Sitzung war abgelaufen – neu angemeldet.", "Archive session had expired – logged in again.")
    log.warning(_anmeldung["hinweis"]["de"])


def mit_sitzungs_erneuerung(versuch):
    """Führt versuch(Gaia) aus; bei abgelaufener Sitzung GENAU EINMAL neu anmelden und wiederholen.

    Kein Endlos-Wiederholen (schont das Archiv) – andere Fehler gehen unverändert weiter.
    """
    Gaia = gaia()
    try:
        return versuch(Gaia)
    except DownloadAbgebrochen:
        raise
    except Exception as fehler:
        ursache = fehler.__cause__ or fehler
        if not (ist_sitzung_abgelaufen(fehler) or ist_sitzung_abgelaufen(ursache)):
            raise
        _sitzung_verwerfen(Gaia)
        return versuch(gaia())


def anmelde_status() -> dict:
    datei = _anmeldung["datei"]
    return {"datei_vorhanden": bool(datei and datei.is_file()), "angemeldet": _anmeldung["angemeldet"],
            "benutzer": _anmeldung["benutzer"], "fehler": sprache.text(_anmeldung["fehler"]),
            "hinweis": sprache.text(_anmeldung.get("hinweis"))}


def melde_an(pfad: str | Path, benutzer: str, passwort: str) -> tuple[bool, str]:
    """Prüft Benutzername + Passwort beim Archiv und speichert sie NUR bei Erfolg.

    Wird vom Terminal (--anmelden) und vom Anmeldefenster der Web-App benutzt.
    Rückgabe: (geklappt?, Meldung). Das Passwort taucht in keiner Meldung auf.
    """
    benutzer, passwort = benutzer.strip(), passwort.strip()
    if not benutzer or not passwort:
        return False, sprache.text(_z("Benutzername und Passwort dürfen nicht leer sein.", "Username and password must not be empty."))
    Gaia = _gaia_klasse()
    with _anmelde_sperre:
        try:
            Gaia.login(user=benutzer, password=passwort)
        except Exception as fehler:           # noqa: BLE001 – je nach Störung verschiedene; gemeldet wird nur der Typ
            if ist_netzwerkfehler(fehler):
                return False, sprache.text(_z(f"Das ESA-Archiv ist gerade nicht erreichbar ({type(fehler).__name__}). "
                                              "Bitte gleich nochmal versuchen. Nichts gespeichert.",
                                              f"The ESA archive is currently unreachable ({type(fehler).__name__}). "
                                              "Please try again shortly. Nothing was stored."))
            return False, sprache.text(_z(f"Anmeldung abgelehnt ({type(fehler).__name__}). Benutzername/Passwort prüfen "
                                          "– oder das Konto ist noch nicht per E-Mail bestätigt. Nichts gespeichert.",
                                          f"Login rejected ({type(fehler).__name__}). Check username/password "
                                          "– or the account has not been confirmed by e-mail yet. Nothing was stored."))
        pfad = Path(pfad)
        # Wir SIND jetzt angemeldet – Zustand direkt übernehmen
        _nur_im_speicher.clear()
        _anmeldung.update(datei=pfad, angemeldet=True, fehler=None, benutzer=benutzer, hinweis=None)
        try:
            tresor.speichere(pfad, benutzer, passwort)
        except (OSError, tresor.TresorFehler) as fehler:
            # Nie im Klartext speichern: Dann gilt die Anmeldung nur, bis die App beendet wird
            _nur_im_speicher.append((benutzer, passwort))
            grund = fehler if isinstance(fehler, tresor.TresorFehler) else type(fehler).__name__
            _anmeldung["hinweis"] = _z(f"Angemeldet als {benutzer}, aber nicht gespeichert ({grund}). Nach einem Neustart der App bitte neu anmelden.",
                                       f"Logged in as {benutzer}, but not stored (no secure password store). Please log in again after restarting the app.")
            log.warning("Zugangsdaten nicht gespeichert (%s).", grund)
            return True, sprache.text(_anmeldung["hinweis"])
    log.info("Beim Gaia-Archiv angemeldet (Zugangsdaten gespeichert).")
    return True, sprache.text(_z(f"Angemeldet als {benutzer}. Ab jetzt eigene Warteschlange.", f"Logged in as {benutzer}. Own queue from now on."))


def melde_ab(pfad: str | Path) -> None:
    """Abmelden und die gespeicherten Zugangsdaten löschen."""
    Gaia = _gaia_klasse()
    with _anmelde_sperre:
        if _anmeldung["angemeldet"]:
            try:
                Gaia.logout()
            except Exception as fehler:       # noqa: BLE001 – Archiv nicht erreichbar: lokal wird trotzdem abgemeldet
                log.warning("Abmelden beim Archiv nicht bestätigt (%s).", type(fehler).__name__)
        _nur_im_speicher.clear()
        _anmeldung.update(angemeldet=False, fehler=None, benutzer=None, hinweis=None)
        try:
            tresor.loesche(pfad)
        except tresor.TresorFehler as fehler:
            log.warning("%s", fehler)


def speichere_zugangsdaten_interaktiv(pfad: str | Path) -> bool:
    """Terminal-Variante: fragt Benutzername + Passwort ab (Passwort verdeckt)."""
    import getpass

    print("Anmeldung beim ESA-Gaia-Archiv (Konto: https://www.cosmos.esa.int/web/gaia-users/register)")
    print("Tipp: Einfacher geht es in der Web-App über den Knopf „Anmelden“ oben rechts.")
    benutzer = input("Benutzername: ")
    passwort = getpass.getpass("Passwort (wird nicht angezeigt, Einfügen mit Rechtsklick): ")
    geklappt, meldung = melde_an(pfad, benutzer, passwort)
    print(meldung)
    return geklappt
