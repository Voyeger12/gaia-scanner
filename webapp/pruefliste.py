"""Prüfliste: Kandidaten dauerhaft speichern, automatisch prüfen, Status + Notizen.

Speicherung in einer SQLite-Datenbank (eine Datei, in Python eingebaut). So bleiben
Status und Notizen auch nach einem Neustart erhalten.

Ablauf:
  1. Treffer wird hinzugefügt -> Momentaufnahme seiner Messwerte wird gespeichert
  2. Prüflauf (Hintergrund) -> lokale Prüfungen + Archiv (Gaia/AllWISE) + SIMBAD
  3. Automatische Einschätzung + DEINE Entscheidung (Status) + Notizen
"""

from __future__ import annotations

import csv
import io
import json
import logging
import sqlite3
import threading
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from scanner import archiv, pruefung, sprache

log = logging.getLogger(__name__)

# Entscheidung durch den Menschen (die automatische Einschätzung steht getrennt daneben)
STATUS = {
    "offen": {"de": "Offen", "en": "Open"},
    "natuerlich": {"de": "Natürlich erklärt", "en": "Naturally explained"},
    "artefakt": {"de": "Artefakt", "en": "Artefact"},
    "ungeklaert": {"de": "Ungeklärt – weiter beobachten", "en": "Unexplained – keep watching"},
    "verworfen": {"de": "Verworfen", "en": "Rejected"},
}


def status_texte() -> dict[str, str]:
    """Status-Namen in der Sprache der aktuellen Anfrage."""
    return {k: sprache.text(v) for k, v in STATUS.items()}


def _z(de: str, en: str) -> dict:
    return {"de": de, "en": en}

# Diese Messwerte werden beim Hinzufügen festgehalten (Momentaufnahme)
SNAPSHOT_FELDER = ["ra", "dec", "l", "b", "x", "y", "z", "distanz_pc", "distanz_quelle", "phot_g_mean_mag",
                   "bp_rp", "abs_g", "ruwe", "hr_z", "ph_qual", "cc_flags", "w1mpro", "w2mpro", "w3mpro",
                   "w4mpro", "v_tan_kms", "parallax", "parallax_over_error",
                   "j_m", "h_m", "ks_m", "tmass_ph_qual", "tess", "fidelity"]


def _als_text(wert):
    """Text für eine CSV-Zelle. Beginnt er wie eine Formel, führt eine Tabellenkalkulation ihn aus; das Hochkomma davor kennzeichnet ihn als Text."""
    return "'" + wert if isinstance(wert, str) and wert.startswith(("=", "+", "-", "@", "\t", "\r")) else wert


def _jetzt() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Pruefliste:
    def __init__(self, pfad: str | Path):
        self.pfad = Path(pfad)
        self.pfad.parent.mkdir(parents=True, exist_ok=True)
        self._sperre = threading.Lock()
        with self._verbindung() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS kandidaten (
                source_id TEXT PRIMARY KEY, dr3_id TEXT, release TEXT, demo INTEGER,
                name TEXT, detektoren TEXT, werte TEXT,
                status TEXT DEFAULT 'offen', notiz TEXT DEFAULT '',
                pruefung TEXT, geprueft_am TEXT, hinzugefuegt TEXT)""")

    @contextmanager
    def _verbindung(self) -> Iterator[sqlite3.Connection]:
        """Eine Verbindung pro Vorgang (sicher bei mehreren Threads): Änderungen werden am Ende gespeichert
        (bei einem Fehler verworfen) und die Verbindung IMMER geschlossen. Achtung: Pythons eigenes
        „with sqlite3.connect(...)“ speichert nur und lässt die Datei offen."""
        db = sqlite3.connect(self.pfad, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def _als_dict(zeile: sqlite3.Row) -> dict:
        d = dict(zeile)
        d["detektoren"] = json.loads(d["detektoren"] or "[]")
        d["werte"] = json.loads(d["werte"] or "{}")
        d["pruefung"] = pruefung.lokalisiere(json.loads(d["pruefung"])) if d["pruefung"] else None
        d["demo"] = bool(d["demo"])
        d["status_text"] = sprache.text(STATUS[d["status"]]) if d["status"] in STATUS else d["status"]
        return d

    def hinzufuegen(self, eintrag: dict) -> bool:
        """True, wenn neu; False, wenn der Stern schon in der Liste ist."""
        with self._sperre, self._verbindung() as db:
            if db.execute("SELECT 1 FROM kandidaten WHERE source_id = ?", [eintrag["source_id"]]).fetchone():
                return False
            db.execute("""INSERT INTO kandidaten (source_id, dr3_id, release, demo, name, detektoren, werte, hinzugefuegt)
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                       [eintrag["source_id"], eintrag.get("dr3_id"), eintrag.get("release"), int(bool(eintrag.get("demo"))),
                        eintrag.get("name"), json.dumps(eintrag.get("detektoren", [])),
                        json.dumps(eintrag.get("werte", {}), default=str), _jetzt()])
            return True

    def liste(self) -> list[dict]:
        with self._verbindung() as db:
            return [self._als_dict(z) for z in db.execute("SELECT * FROM kandidaten ORDER BY hinzugefuegt DESC")]

    def hole(self, source_id: str) -> dict | None:
        with self._verbindung() as db:
            z = db.execute("SELECT * FROM kandidaten WHERE source_id = ?", [source_id]).fetchone()
            return self._als_dict(z) if z else None

    def aendere(self, source_id: str, status: str | None = None, notiz: str | None = None) -> dict:
        if status is not None and status not in STATUS:
            raise ValueError(f"Unbekannter Status '{status}'. Erlaubt: {', '.join(STATUS)}")
        with self._sperre, self._verbindung() as db:
            if not db.execute("SELECT 1 FROM kandidaten WHERE source_id = ?", [source_id]).fetchone():
                raise KeyError(source_id)
            if status is not None:
                db.execute("UPDATE kandidaten SET status = ? WHERE source_id = ?", [status, source_id])
            if notiz is not None:
                db.execute("UPDATE kandidaten SET notiz = ? WHERE source_id = ?", [notiz[:5000], source_id])
        eintrag = self.hole(source_id)
        assert eintrag is not None          # oben geprüft: der Eintrag existiert
        return eintrag

    def loesche(self, source_id: str) -> None:
        with self._sperre, self._verbindung() as db:
            db.execute("DELETE FROM kandidaten WHERE source_id = ?", [source_id])

    def speichere_pruefung(self, source_id: str, ergebnis: dict, name: str | None) -> None:
        with self._sperre, self._verbindung() as db:
            db.execute("UPDATE kandidaten SET pruefung = ?, geprueft_am = ?, name = COALESCE(?, name) WHERE source_id = ?",
                       [json.dumps(ergebnis, ensure_ascii=False), _jetzt(), name, source_id])

    def export_csv(self) -> str:
        puffer = io.StringIO()
        schreiber = csv.writer(puffer)
        schreiber.writerow(["source_id", "dr3_id", "name", "detektoren", "status", "automatische_einschaetzung",
                            "gruende", "notiz", "distanz_pc", "ra", "dec", "geprueft_am", "demo"])
        for k in self.liste():
            p = k["pruefung"] or {}
            u = p.get("urteil", {})
            schreiber.writerow([_als_text(x) for x in (k["source_id"], k["dr3_id"], k["name"], " ".join(k["detektoren"]), k["status_text"],
                                u.get("titel", ""), "; ".join(u.get("gruende", [])), k["notiz"],
                                k["werte"].get("distanz_pc"), k["werte"].get("ra"), k["werte"].get("dec"),
                                k["geprueft_am"], k["demo"])])
        return puffer.getvalue()


class PruefDienst:
    """Führt Prüfläufe im Hintergrund aus (einer gleichzeitig, um das Archiv zu schonen)."""

    def __init__(self, konfig: dict, liste: Pruefliste):
        self.konfig = konfig
        self.k = {**konfig["pruefung"], "min_vertrauen": konfig["qualitaet"]["min_vertrauen"]}
        self.liste = liste
        self.zustand = {"laeuft": False, "meldung": "", "fertig": 0, "gesamt": 0}
        self._arbeiter = ThreadPoolExecutor(max_workers=1, thread_name_prefix="pruefung")
        self._start_sperre = threading.Lock()      # zwei schnelle Klicks dürfen keine zwei Läufe starten

    def zustand_lokal(self) -> dict:
        """Zustand des Prüflaufs; Meldungen (zweisprachig gespeichert) in der Sprache der Anfrage."""
        meldung: dict | str | None = self.zustand["meldung"]  # type: ignore[assignment]
        return {**self.zustand, "meldung": sprache.text(meldung) or ""}

    def starte(self, ids: list[str] | None = None) -> dict:
        with self._start_sperre:
            return self._starte(ids)

    def _starte(self, ids: list[str] | None) -> dict:
        if self.zustand["laeuft"]:
            return self.zustand_lokal()
        alle = self.liste.liste()
        if ids:
            auswahl = [k for k in alle if k["source_id"] in set(ids)]
        else:                                   # ohne Auswahl: alle noch nicht geprüften
            auswahl = [k for k in alle if k["pruefung"] is None]
        auswahl = auswahl[: int(self.k["max_kandidaten_pro_lauf"])]
        self.zustand.update(laeuft=True, fertig=0, gesamt=len(auswahl),
                            meldung=_z(f"Prüfe {len(auswahl)} Kandidaten …", f"Vetting {len(auswahl)} candidates …") if auswahl
                            else _z("Nichts zu prüfen.", "Nothing to vet."))
        if not auswahl:
            self.zustand["laeuft"] = False
            return self.zustand_lokal()
        self._arbeiter.submit(self._lauf, auswahl)
        return self.zustand_lokal()

    def _lauf(self, auswahl: list[dict]) -> None:
        try:
            echte = [k for k in auswahl if not k["demo"] and k.get("dr3_id")]
            infos, archiv_fehler = {}, None
            if echte:
                self.zustand["meldung"] = _z(f"Frage Gaia-Archiv nach {len(echte)} Kandidaten (2 Abfragen) …",
                                             f"Querying the Gaia archive for {len(echte)} candidates (2 queries) …")
                try:
                    infos = archiv.lade_pruef_infos([int(k["dr3_id"]) for k in echte], self.konfig["abfrage"], self.k)
                except Exception as fehler:     # noqa: BLE001 – dann eben ohne Archivdaten
                    archiv_fehler = str(fehler).splitlines()[0]
                    log.warning("Prüfdaten nicht ladbar: %s", fehler)
            for nr, kand in enumerate(auswahl, start=1):
                self.zustand["meldung"] = _z(f"Bewerte {nr}/{len(auswahl)} …", f"Assessing {nr}/{len(auswahl)} …")
                self._pruefe_einen(kand, infos, archiv_fehler)
                self.zustand["fertig"] = nr
            self.zustand["meldung"] = _z(
                f"Fertig: {len(auswahl)} geprüft." + (f" Archiv nicht erreichbar ({archiv_fehler}) – Archivprüfungen fehlen." if archiv_fehler else ""),
                f"Done: {len(auswahl)} vetted." + (f" Archive not reachable ({archiv_fehler}) – archive checks missing." if archiv_fehler else ""))
        except Exception as fehler:
            log.exception("Prüflauf abgebrochen")
            self.zustand["meldung"] = _z(f"Prüflauf abgebrochen: {fehler}", f"Vetting run aborted: {fehler}")
        finally:
            self.zustand["laeuft"] = False

    def _pruefe_einen(self, kand: dict, infos: dict, archiv_fehler: str | None) -> None:
        w = kand["werte"]
        checks = pruefung.lokale_pruefungen(w, self.k)
        simbad, name = None, None
        hinweis: dict | None
        if kand["demo"]:
            hinweis = _z("Demo-Stern: Archiv- und SIMBAD-Prüfungen sind für künstliche Daten nicht möglich.",
                         "Demo star: archive and SIMBAD checks are not possible for synthetic data.")
        else:
            hinweis = _z(archiv_fehler, archiv_fehler) if archiv_fehler else None
            try:
                simbad = archiv.frage_sesame(f"Gaia DR3 {kand['dr3_id']}", self.konfig["simbad"]) or {"unbekannt": True}
                name = simbad.get("hauptname")
            except Exception as fehler:         # noqa: BLE001
                weg = _z(f"SIMBAD nicht erreichbar ({type(fehler).__name__})", f"SIMBAD not reachable ({type(fehler).__name__})")
                hinweis = {s: (hinweis[s] + "; " if hinweis else "") + weg[s] for s in ("de", "en")}
        info = infos.get(int(kand["dr3_id"])) if kand.get("dr3_id") and infos else None
        checks += pruefung.archiv_pruefungen(info, simbad, self.k)
        ergebnis = {"checks": checks, "urteil": pruefung.gesamturteil(checks), "hinweis": hinweis}
        self.liste.speichere_pruefung(kand["source_id"], ergebnis, name)


def snapshot_aus_details(details: dict) -> dict:
    """Aus der Antwort von stern_json (Galaxis) einen Listeneintrag machen."""
    w = details["werte"]
    werte = {f: w.get(f) for f in SNAPSHOT_FELDER}
    for t in details.get("treffer", []):               # Detektor-Werte (z. B. auf_hauptreihe)
        for feld in ("auf_hauptreihe", "staerke_sigma", "z_w1_w3", "z_w1_w4", "hr_z"):
            if t["werte"].get(feld) is not None:
                werte[feld] = t["werte"][feld]
    release = details.get("release", "dr4")
    dr3 = w.get("dr3_source_id") or (w["source_id"] if release == "dr3" else None)
    return {"source_id": str(w["source_id"]), "dr3_id": str(dr3) if dr3 else None, "release": release,
            "demo": bool(details.get("demo")), "detektoren": [t["detektor"] for t in details.get("treffer", [])],
            "werte": werte}
