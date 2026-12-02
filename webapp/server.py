"""HTTP-Schnittstelle (FastAPI). Nimmt Anfragen entgegen und reicht sie an dienst.py weiter.

Diese Datei enthält absichtlich KEINE Logik – nur "Übersetzung" zwischen
HTTP (URLs, JSON, Statuscodes) und der Dienst-Schicht.

Übersicht der Adressen (alle unter /api):
  GET  /konfig                       Standardwerte + Beschreibungen
  POST /scans                        neuen Scan starten
  GET  /scans/{id}                   Status (für die Fortschrittsanzeige)
  GET  /scans/{id}/sterne            alle Sterne (für die 3D-Karte)
  GET  /scans/{id}/planeten          zugeordnete Exoplaneten
  GET  /scans/{id}/kandidaten        Trefferlisten je Detektor
  GET  /scans/{id}/stern/{sid}       Details zu einem Stern (sofort)
  GET  /scans/{id}/stern/{sid}/live  Live-Daten aus Gaia-Archiv + SIMBAD (langsamer)
  GET  /scans/{id}/suche?q=…         Suche nach Nummer oder Namen
  GET  /scans/{id}/export            ZIP mit allen Ergebnissen + Metadaten
Galaxis-Modus (quelle = "echt" oder "demo"):
  GET  /galaxis/status               Katalog- und Download-Stand
  POST /galaxis/download             {"aktion": "start" | "stopp"}
  POST /galaxis/demo                 künstliche Galaxis erzeugen
  POST /galaxis/auswerten?quelle=…   Detektoren jetzt über den geladenen Katalog laufen lassen
  POST /galaxis/sterne?quelle=…      gefilterte Sterne (BINÄR, siehe binaer.py)
  GET  /galaxis/objekte              Sternhaufen, Pulsare, Maser, Planetensysteme …
  GET  /galaxis/planeten?quelle=…    Planeten von Sternen im Katalog
  GET  /galaxis/stern/{sid}[/live]   Details / Live-Daten
  GET  /galaxis/suche?q=…            Suche (Nummer, Objekt, Planet, SIMBAD)
  POST /galaxis/export?quelle=…      gefilterte Sterne als ZIP
Die interaktive Dokumentation gibt es automatisch unter /docs.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from scanner import archiv

from .dienst import Scan, ScanParameter, ScanVerwaltung
from .galaxis import GalaxisDienst
from .pruefliste import STATUS, PruefDienst, Pruefliste, snapshot_aus_details

STATISCH = Path(__file__).resolve().parent / "static"


class ScanAnfrage(BaseModel):
    """Was die Oberfläche beim Start eines Scans schickt (wird automatisch geprüft)."""
    release: str = "dr3"
    demo: bool = False
    radius_pc: float = Field(60.0, gt=0)
    min_parallaxe_snr: float = Field(10.0, ge=1)
    ir_sigma: float = Field(5.0, gt=0)
    ruwe_schwelle: float = Field(1.4, gt=0)
    halo_kms: float = Field(200.0, gt=0)
    hr_sigma: float = Field(5.0, gt=0)
    neu_laden: bool = False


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
    release: str = "dr3"


class KandidatQuelle(BaseModel):
    """Woher der Stern stammt: aus einem Scan (scan_id) oder aus dem Galaxis-Katalog (katalog)."""
    source_id: str = Field(..., pattern=r"^\d{1,20}$")
    quelle: str                       # "scan" oder "galaxis"
    scan_id: str | None = None
    katalog: str | None = None        # "echt" oder "demo"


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


def erstelle_app(konfig_pfad: str) -> FastAPI:
    verwaltung = ScanVerwaltung(konfig_pfad)
    galaxis = GalaxisDienst(verwaltung.basis_konfig)
    app = FastAPI(title="Gaia-Scanner", version="2.0")
    # Antworten komprimieren: die Sternliste schrumpft dadurch auf ~1/4
    app.add_middleware(GZipMiddleware, minimum_size=2000)

    def fertiger_scan(scan_id: str) -> Scan:
        try:
            scan = verwaltung.hole(scan_id)
        except KeyError:
            raise HTTPException(404, "Scan nicht gefunden (evtl. zu alt und schon gelöscht).")
        if scan.status != "fertig":
            raise HTTPException(409, f"Scan ist noch nicht fertig (Status: {scan.status}).")
        return scan

    @app.get("/api/konfig")
    def konfig():
        return verwaltung.standardwerte()

    @app.post("/api/scans")
    def starte_scan(anfrage: ScanAnfrage):
        try:
            scan = verwaltung.starte(ScanParameter(**anfrage.model_dump()))
        except ValueError as fehler:
            raise HTTPException(422, str(fehler))
        return scan.zusammenfassung()

    @app.get("/api/scans/{scan_id}")
    def status(scan_id: str):
        try:
            return verwaltung.hole(scan_id).zusammenfassung()
        except KeyError:
            raise HTTPException(404, "Scan nicht gefunden.")

    @app.get("/api/scans/{scan_id}/sterne")
    def sterne(scan_id: str):
        return fertiger_scan(scan_id).sterne_json

    @app.get("/api/scans/{scan_id}/planeten")
    def planeten(scan_id: str):
        return verwaltung.planeten_json(fertiger_scan(scan_id))

    @app.get("/api/scans/{scan_id}/kandidaten")
    def kandidaten(scan_id: str):
        return verwaltung.kandidaten_json(fertiger_scan(scan_id))

    @app.get("/api/scans/{scan_id}/stern/{source_id}")
    def stern(scan_id: str, source_id: int):
        try:
            return verwaltung.stern_json(fertiger_scan(scan_id), source_id)
        except KeyError:
            raise HTTPException(404, "Stern ist nicht in diesem Scan.")

    @app.get("/api/scans/{scan_id}/stern/{source_id}/live")
    async def stern_live(scan_id: str, source_id: int):
        scan = fertiger_scan(scan_id)
        # Netzwerk dauert -> in einem Hilfs-Thread, damit der Server nicht blockiert
        return await run_in_threadpool(verwaltung.live_json, scan, source_id)

    @app.get("/api/scans/{scan_id}/suche")
    async def suche(scan_id: str, q: str):
        return await run_in_threadpool(verwaltung.suche, fertiger_scan(scan_id), q)

    @app.get("/api/scans/{scan_id}/export")
    def export(scan_id: str):
        scan = fertiger_scan(scan_id)
        name = f"gaia_scan_{scan.parameter.release}_{scan.parameter.radius_pc:g}pc_{scan.id}.zip"
        return Response(verwaltung.export_zip(scan), media_type="application/zip",
                        headers={"Content-Disposition": f'attachment; filename="{name}"'})

    # ---- Galaxis-Modus
    def pruefe(funktion, *args):
        """Fehler aus der Dienst-Schicht in passende HTTP-Antworten übersetzen."""
        try:
            return funktion(*args)
        except KeyError:
            raise HTTPException(404, "Nicht im Katalog.")
        except ValueError as fehler:
            raise HTTPException(422, str(fehler))

    @app.get("/api/galaxis/status")
    def galaxis_status():
        return galaxis.status()

    @app.post("/api/galaxis/download")
    def galaxis_download(a: DownloadAktion):
        if a.aktion not in ("start", "stopp"):
            raise HTTPException(422, "aktion muss 'start' oder 'stopp' sein.")
        try:
            (galaxis.starte_download if a.aktion == "start" else galaxis.stoppe_download)(a.release)
        except ValueError as fehler:
            raise HTTPException(422, str(fehler))
        return galaxis.status()["downloads"]

    @app.post("/api/galaxis/auswerten")
    def galaxis_auswerten(quelle: str = "dr3"):
        try:
            katalog = galaxis.katalog(quelle)
        except (KeyError, ValueError) as fehler:
            raise HTTPException(422, str(fehler))
        if not katalog.hat_daten():
            raise HTTPException(409, "Der Katalog ist noch leer.")
        galaxis.werte_detektoren_aus(quelle, vollstaendig=galaxis.ist_vollstaendig(quelle))
        return {"auswertung": katalog.auswertung()}

    @app.post("/api/galaxis/demo")
    def galaxis_demo():
        galaxis.erzeuge_demo()
        return {"demo_status": galaxis.demo_status}

    @app.post("/api/galaxis/sterne")
    async def galaxis_sterne(f: GalaxisFilter, quelle: str = "echt"):
        daten = await run_in_threadpool(pruefe, galaxis.sterne_binaer, quelle, f.model_dump())
        return Response(daten, media_type="application/octet-stream")

    @app.get("/api/galaxis/objekte")
    async def galaxis_objekte():
        return await run_in_threadpool(galaxis.objekte)

    @app.get("/api/galaxis/planeten")
    async def galaxis_planeten(quelle: str = "echt"):
        return await run_in_threadpool(pruefe, galaxis.planeten_im_katalog, quelle)

    @app.get("/api/galaxis/stern/{source_id}")
    async def galaxis_stern(source_id: int, quelle: str = "echt"):
        return await run_in_threadpool(pruefe, galaxis.stern_json, quelle, source_id)

    @app.get("/api/galaxis/stern/{source_id}/live")
    async def galaxis_live(source_id: int, quelle: str = "echt"):
        return await run_in_threadpool(galaxis.live_json, quelle, source_id)

    @app.get("/api/galaxis/suche")
    async def galaxis_suche(q: str, quelle: str = "echt"):
        return await run_in_threadpool(pruefe, galaxis.suche, quelle, q)

    @app.post("/api/galaxis/export")
    async def galaxis_export(f: GalaxisFilter, quelle: str = "echt"):
        daten = await run_in_threadpool(pruefe, galaxis.export_zip, quelle, f.model_dump())
        return Response(daten, media_type="application/zip",
                        headers={"Content-Disposition": f'attachment; filename="gaia_galaxis_{quelle}.zip"'})

    # ---- Anmeldung beim Gaia-Archiv (Anmeldefenster der Oberfläche)
    # Das Passwort kommt nur im Inhalt der Anfrage (nie in der Adresse), wird nicht
    # protokolliert und nur lokal in der Zugangsdaten-Datei gespeichert.
    zugangsdatei = verwaltung.basis_konfig["abfrage"]["zugangsdaten_datei"]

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
    pruefliste = Pruefliste(verwaltung.basis_konfig["pruefung"]["datenbank"])
    pruefdienst = PruefDienst(verwaltung.basis_konfig, pruefliste)

    @app.get("/api/kandidaten")
    def kandidaten_liste():
        return {"kandidaten": pruefliste.liste(), "pruefung": pruefdienst.zustand, "status_werte": STATUS}

    @app.post("/api/kandidaten")
    async def kandidaten_hinzufuegen(neu: KandidatenNeu):
        def hinzufuegen():
            ergebnis = {"neu": 0, "vorhanden": 0, "fehler": []}
            for e in neu.eintraege:
                try:
                    if e.quelle == "scan":
                        details = verwaltung.stern_json(verwaltung.hole(e.scan_id or ""), int(e.source_id))
                    elif e.quelle == "galaxis":
                        details = galaxis.stern_json(e.katalog or "echt", int(e.source_id))
                    else:
                        raise ValueError("quelle muss 'scan' oder 'galaxis' sein")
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
        except KeyError:
            raise HTTPException(404, "Kandidat nicht in der Prüfliste.")
        except ValueError as fehler:
            raise HTTPException(422, str(fehler))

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
