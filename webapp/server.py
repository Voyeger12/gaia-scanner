"""HTTP-Schnittstelle (FastAPI). Nimmt Anfragen entgegen und reicht sie an dienst.py weiter.

Diese Datei enthält absichtlich KEINE Logik – nur "Übersetzung" zwischen
HTTP (URLs, JSON, Statuscodes) und der Dienst-Schicht.

Übersicht der Adressen (alle unter /api):
  GET  /konfig                       Releases, Detektor-Beschreibungen, Zitierhinweis
Galaxis (quelle = "dr4" oder "demo"):
  GET  /galaxis/status               Katalog- und Download-Stand
  POST /galaxis/download             {"aktion": "start" | "stopp"}
  POST /galaxis/demo                 künstliche Galaxis erzeugen
  POST /galaxis/auswerten?quelle=…   Detektoren jetzt über den geladenen Katalog laufen lassen
  POST /galaxis/sterne?quelle=…      gefilterte Sterne (BINÄR, siehe binaer.py)
  GET  /galaxis/objekte              Sternhaufen, Pulsare, Maser, Planetensysteme …
  GET  /galaxis/planeten?quelle=…    Planeten von Sternen im Katalog
  GET  /galaxis/stern/{sid}[/live]   Details / Live-Daten
  GET  /galaxis/mitbeweger/{sid}     Sterne in der Nähe mit gleicher Bewegung
  GET  /galaxis/bahn/{sid}           genaue Bahn im Milchstraßen-Potential (galpy, im Hintergrund)
  GET  /galaxis/lichtkurve/{sid}     Einzelmessungen aus Gaia DR4, Suche nach Helligkeits-Einbrüchen
  GET  /galaxis/haufen/{sid}         Sternhaufen/Bewegungsgruppen im Umkreis finden (HDBSCAN, im Hintergrund)
  GET  /galaxis/validierung          Güte der Detektoren (Injection-Recovery, Goldstandard, Gruppensuche)
  GET  /galaxis/suche?q=…            Suche (Nummer, Objekt, Planet, SIMBAD)
  POST /galaxis/export?quelle=…      gefilterte Sterne als ZIP
Argus (neuronales Netz, echte Sterne bis 250 pc):
  GET  /argus                        Stand des Datenpakets, Fragen, Prüfergebnisse
  GET  /argus/rangliste?frage=…      die auffälligsten Sterne einer Frage
  GET  /argus/stern/{sid}            Urteil mit Begründung
  GET  /argus/aehnliche/{sid}        Sterne mit der ähnlichsten inneren Darstellung
Die interaktive Dokumentation gibt es unter /docs, wenn das Programm mit --stufe debug läuft.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from scanner import archiv, sprache

from scanner.dateien import ist_platte_voll
from scanner.konfiguration import lade_konfiguration

from .browserfehler import Annahme, Browserfehler
from .dienst import konfig_fuer_oberflaeche, ohne_nan
from .galaxis import GalaxisDienst
from .schutz import API_DOKU, Herkunftsschutz
from .pruefliste import PruefDienst, Pruefliste, snapshot_aus_details, status_texte
from .zeitmessung import Zeitmessung

STATISCH = Path(__file__).resolve().parent / "static"


class GalaxisFilter(BaseModel):
    """Filter für die Galaxis-Karte. Leere Grenzen (None) = keine Einschränkung."""
    schichten: list[str] | None = None
    bereiche: dict[str, tuple[float | None, float | None]] = {}
    flags_maske: int = Field(0, ge=0, le=255)
    entfernung_quelle: str = "alle"
    nur_mit_rv: bool = False
    box: dict[str, float] | None = None          # {"x","y","z","halb"} -> Detail-Nachladen
    ab_zufall: float | None = None


class DownloadAktion(BaseModel):
    aktion: str
    release: str = "dr4"


class KandidatQuelle(BaseModel):
    """Woher der Stern stammt: Galaxis-Katalog (dr4 oder demo)."""
    source_id: str = Field(..., pattern=r"^\d{1,20}$")
    quelle: str = "galaxis"
    katalog: str | None = None        # "dr4" oder "demo"


class KandidatenNeu(BaseModel):
    eintraege: list[KandidatQuelle] = Field(..., max_length=500)


class KandidatAenderung(BaseModel):
    status: str | None = None
    notiz: str | None = Field(None, max_length=5000)


class PruefAuftrag(BaseModel):
    ids: list[str] | None = None


class Anmeldung(BaseModel):
    benutzer: str = Field(..., max_length=200)
    passwort: str = Field(..., max_length=500)


class SichereJSONAntwort(JSONResponse):
    """Wie JSONResponse, aber NaN/±∞ werden zu null (sonst Fehler 500 statt Antwort)."""

    def render(self, content) -> bytes:
        return super().render(ohne_nan(content))


def erstelle_app(konfig_pfad: str, api_doku: bool = False) -> FastAPI:
    """api_doku: /docs, /redoc und /openapi.json anbieten. Sie laden Skripte von cdn.jsdelivr.net, darum nur zum Entwickeln."""
    konfig = lade_konfiguration(konfig_pfad)
    # Zugangsdaten (falls vorhanden) – die Anmeldung selbst passiert beim ersten Archivzugriff
    archiv.setze_zugangsdaten(konfig["abfrage"].get("zugangsdaten_datei"))
    archiv.setze_netz_zeitlimit(konfig["abfrage"].get("netz_zeitlimit_s"))
    galaxis = GalaxisDienst(konfig)
    app = FastAPI(title="Gaia-Scanner", version="3.0", default_response_class=SichereJSONAntwort,
                  docs_url="/docs" if api_doku else None, redoc_url="/redoc" if api_doku else None, openapi_url="/openapi.json" if api_doku else None)
    # Antworten komprimieren: die Sternliste schrumpft dadurch auf ~1/4
    app.add_middleware(GZipMiddleware, minimum_size=2000)
    # Zuletzt hinzugefügt = läuft zuerst: fremde Webseiten kommen gar nicht bis zur App
    app.add_middleware(Herkunftsschutz, host=konfig["webapp"]["host"], ohne_csp=API_DOKU if api_doku else frozenset())
    app.add_middleware(Zeitmessung)

    @app.middleware("http")
    async def sprache_der_anfrage(request, call_next):
        """Texte in der Sprache der Oberfläche (?lang=de|en) – gilt nur für diese eine Anfrage."""
        marke = sprache.setze(request.query_params.get("lang"))
        try:
            return await call_next(request)
        finally:
            sprache.zuruecksetzen(marke)

    browserfehler = Annahme()

    @app.post("/api/browserfehler", status_code=204)
    def browserfehler_melden(f: Browserfehler, request: Request):
        if not browserfehler.melde(f, request.headers.get("user-agent", "")):
            raise HTTPException(429, "Zu viele Meldungen.")

    @app.get("/api/konfig")
    def konfig_api():
        return konfig_fuer_oberflaeche(konfig)

    # ---- Galaxis
    def pruefe(funktion, *args):
        """Fehler aus der Dienst-Schicht in passende HTTP-Antworten übersetzen."""
        try:
            return funktion(*args)
        except KeyError as fehler:
            raise HTTPException(404, sprache.text({"de": "Nicht im Katalog.", "en": "Not in the catalogue."})) from fehler
        except ValueError as fehler:
            raise HTTPException(422, str(fehler)) from fehler

    @app.get("/api/galaxis/status")
    def galaxis_status():
        return galaxis.status()

    @app.post("/api/galaxis/download")
    def galaxis_download(a: DownloadAktion):
        if a.aktion not in ("start", "stopp"):
            raise HTTPException(422, sprache.text({"de": "aktion muss 'start' oder 'stopp' sein.", "en": "aktion must be 'start' or 'stopp'."}))
        try:
            (galaxis.starte_download if a.aktion == "start" else galaxis.stoppe_download)(a.release)
        except ValueError as fehler:
            raise HTTPException(422, str(fehler)) from fehler
        return galaxis.status()["downloads"]

    @app.post("/api/galaxis/auswerten")
    def galaxis_auswerten(quelle: str = "dr4"):
        try:
            katalog = galaxis.katalog(quelle)
        except (KeyError, ValueError) as fehler:
            raise HTTPException(422, str(fehler)) from fehler
        if not katalog.hat_daten():
            raise HTTPException(409, sprache.text({"de": "Der Katalog ist noch leer.", "en": "The catalogue is still empty."}))
        galaxis.werte_detektoren_aus(quelle, vollstaendig=galaxis.ist_vollstaendig(quelle))
        return {"auswertung": katalog.auswertung()}

    @app.post("/api/galaxis/demo")
    def galaxis_demo():
        galaxis.erzeuge_demo()
        return {"demo_status": galaxis.demo_status}

    @app.post("/api/galaxis/sterne")
    async def galaxis_sterne(f: GalaxisFilter, quelle: str = "dr4"):
        daten = await run_in_threadpool(pruefe, galaxis.sterne_binaer, quelle, f.model_dump())
        # NICHT komprimieren: Bei Millionen Sternen (hunderte MB) würde GZip viele Sekunden rechnen –
        # auf dem eigenen Rechner ist das unkomprimierte Senden viel schneller.
        return Response(daten, media_type="application/octet-stream", headers={"Content-Encoding": "identity"})

    @app.get("/api/galaxis/objekte")
    async def galaxis_objekte():
        return await run_in_threadpool(galaxis.objekte)

    @app.get("/api/galaxis/planeten")
    async def galaxis_planeten(quelle: str = "dr4"):
        return await run_in_threadpool(pruefe, galaxis.planeten_im_katalog, quelle)

    @app.get("/api/galaxis/stern/{source_id}")
    async def galaxis_stern(source_id: int, quelle: str = "dr4"):
        return await run_in_threadpool(pruefe, galaxis.stern_json, quelle, source_id)

    @app.get("/api/galaxis/stern/{source_id}/live")
    async def galaxis_live(source_id: int, quelle: str = "dr4"):
        return await run_in_threadpool(pruefe, galaxis.live_json, quelle, source_id)

    @app.get("/api/galaxis/mitbeweger/{source_id}")
    async def galaxis_mitbeweger(source_id: int, quelle: str = "dr4", radius: float | None = None, dv: float | None = None):
        return await run_in_threadpool(pruefe, galaxis.mitbeweger, quelle, source_id, radius, dv)

    @app.get("/api/galaxis/bahn/{source_id}")
    async def galaxis_bahn(source_id: int, quelle: str = "dr4"):
        return await run_in_threadpool(pruefe, galaxis.bahn, quelle, source_id)

    @app.get("/api/galaxis/lichtkurve/{source_id}")
    async def galaxis_lichtkurve(source_id: int, quelle: str = "dr4"):
        return await run_in_threadpool(pruefe, galaxis.lichtkurve, quelle, source_id)

    @app.get("/api/galaxis/validierung")
    async def galaxis_validierung():
        return await run_in_threadpool(galaxis.validierung)

    @app.get("/api/galaxis/haufen/{source_id}")
    async def galaxis_haufen(source_id: int, quelle: str = "dr4", radius: float | None = None):
        return await run_in_threadpool(pruefe, galaxis.haufen, quelle, source_id, radius)

    @app.get("/api/galaxis/suche")
    async def galaxis_suche(q: str, quelle: str = "dr4"):
        return await run_in_threadpool(pruefe, galaxis.suche, quelle, q)

    @app.post("/api/galaxis/export")
    async def galaxis_export(f: GalaxisFilter, quelle: str = "dr4"):
        daten, info = await run_in_threadpool(pruefe, galaxis.export_zip, quelle, f.model_dump())
        return Response(daten, media_type="application/zip",
                        headers={"Content-Disposition": f'attachment; filename="gaia_galaxis_{quelle}.zip"',
                                 # damit die Oberfläche warnen kann, wenn nicht alles hineinpasste
                                 "X-Export-Geliefert": str(info["geliefert"]), "X-Export-Passend": str(info["passend"]),
                                 "X-Datenlage": info["datenlage"],
                                 "Access-Control-Expose-Headers": "X-Export-Geliefert, X-Export-Passend, X-Datenlage"})

    # ---- Argus
    @app.get("/api/argus")
    def argus_status():
        return galaxis.argus_status()

    @app.get("/api/argus/rangliste")
    async def argus_rangliste(frage: str, anzahl: int = 100, nur_neue: bool = False, ohne_stoerung: bool = False, nur_heller: bool = False):
        return await run_in_threadpool(pruefe, galaxis.argus_rangliste, frage, anzahl, nur_neue, ohne_stoerung, nur_heller)

    @app.get("/api/argus/stern/{source_id}")
    async def argus_stern(source_id: int, quelle: str = "dr4"):
        return await run_in_threadpool(pruefe, galaxis.argus_stern, quelle, source_id)

    @app.get("/api/argus/aehnliche/{source_id}")
    async def argus_aehnliche(source_id: int, anzahl: int = 20):
        return await run_in_threadpool(pruefe, galaxis.argus_aehnliche, source_id, anzahl)

    # ---- Anmeldung beim Gaia-Archiv (Anmeldefenster der Oberfläche)
    # Das Passwort kommt nur im Inhalt der Anfrage (nie in der Adresse), wird nicht
    # protokolliert und nur lokal in der Zugangsdaten-Datei gespeichert.
    zugangsdatei = konfig["abfrage"]["zugangsdaten_datei"]

    @app.get("/api/anmeldung")
    def anmeldung_status():
        return archiv.anmelde_status()

    @app.post("/api/anmeldung")
    async def anmelden(a: Anmeldung):
        geklappt, meldung = await run_in_threadpool(archiv.melde_an, zugangsdatei, a.benutzer, a.passwort)
        if not geklappt:
            raise HTTPException(401, meldung)
        return {**archiv.anmelde_status(), "meldung": meldung}

    @app.delete("/api/anmeldung")
    def abmelden():
        archiv.melde_ab(zugangsdatei)
        return archiv.anmelde_status()

    # ---- Prüfliste (Kandidaten-Prüfung)
    pruefliste = Pruefliste(konfig["pruefung"]["datenbank"])
    pruefdienst = PruefDienst(konfig, pruefliste)

    @app.get("/api/kandidaten")
    def kandidaten_liste():
        return {"kandidaten": pruefliste.liste(), "pruefung": pruefdienst.zustand_lokal(), "status_werte": status_texte()}

    @app.post("/api/kandidaten")
    async def kandidaten_hinzufuegen(neu: KandidatenNeu):
        def hinzufuegen():
            ergebnis: dict[str, Any] = {"neu": 0, "vorhanden": 0, "fehler": []}
            for e in neu.eintraege:
                try:
                    if e.quelle != "galaxis":
                        raise ValueError("quelle muss 'galaxis' sein")
                    details = galaxis.stern_json(e.katalog or "dr4", int(e.source_id))
                except (KeyError, ValueError) as fehler:
                    ergebnis["fehler"].append(f"{e.source_id}: {fehler}")
                    continue
                ergebnis["neu" if pruefliste.hinzufuegen(snapshot_aus_details(details)) else "vorhanden"] += 1
            return ergebnis
        return await run_in_threadpool(hinzufuegen)

    @app.patch("/api/kandidaten/{source_id}")
    def kandidat_aendern(source_id: str, a: KandidatAenderung):
        try:
            return pruefliste.aendere(source_id, a.status, a.notiz)
        except KeyError as fehler:
            raise HTTPException(404, sprache.text({"de": "Kandidat nicht in der Prüfliste.", "en": "Candidate not in the vetting list."})) from fehler
        except ValueError as fehler:
            raise HTTPException(422, str(fehler)) from fehler

    @app.delete("/api/kandidaten/{source_id}")
    def kandidat_loeschen(source_id: str):
        pruefliste.loesche(source_id)
        return {"geloescht": source_id}

    @app.post("/api/kandidaten/pruefen")
    def kandidaten_pruefen(auftrag: PruefAuftrag):
        return pruefdienst.starte(auftrag.ids)

    @app.get("/api/kandidaten/export")
    def kandidaten_export():
        return Response(pruefliste.export_csv(), media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": 'attachment; filename="pruefliste.csv"'})

    @app.exception_handler(RequestValidationError)
    async def eingabe_ungueltig(_, fehler: RequestValidationError):
        # Ohne die Eingabe selbst: Sie kann Unendlich enthalten (kein gültiges JSON) oder ein Passwort
        liste = [{"type": e["type"], "loc": [str(x) for x in e["loc"]], "msg": e["msg"]} for e in fehler.errors()]
        return Response(json.dumps({"detail": liste}), status_code=422, media_type="application/json")

    @app.exception_handler(OSError)
    @app.exception_handler(sqlite3.OperationalError)
    async def platte_voll(_, fehler: Exception):
        if not ist_platte_voll(fehler):
            raise fehler                              # alles andere bleibt ein Programmfehler (500, mit Fehlerspur im Protokoll)
        return JSONResponse({"detail": sprache.text({"de": "Die Festplatte ist voll. Es wurde nichts gespeichert; vorhandene Daten sind unverändert.",
                                                     "en": "The disk is full. Nothing was saved; existing data are unchanged."})}, status_code=507)

    app.state.galaxis = galaxis   # für Tests erreichbar
    app.state.pruefdienst = pruefdienst

    # ---- Oberfläche (gebautes Frontend) ausliefern
    if (STATISCH / "index.html").is_file():
        app.mount("/assets", StaticFiles(directory=STATISCH / "assets"), name="assets")

        @app.get("/")
        def startseite():
            # no-cache: Browser fragt jedes Mal nach, ob es eine neue Version gibt (sonst sieht man
            # nach einem Update die alte Oberfläche). Die Dateien in /assets haben Fingerabdrücke
            # im Namen und dürfen deshalb dauerhaft zwischengespeichert werden.
            return FileResponse(STATISCH / "index.html", headers={"Cache-Control": "no-cache"})
    else:
        @app.get("/", response_class=HTMLResponse)
        def nicht_gebaut():
            return ("<h1>Frontend noch nicht gebaut</h1><p>Bitte ausführen:</p>"
                    "<pre>cd webapp/frontend\nnpm install\nnpm run build</pre>")

    return app
