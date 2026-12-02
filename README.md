# Gaia Scanner

**Interaktive 3D-Karte der Milchstraße mit echten ESA-Gaia-Daten – und einer Suche nach Auffälligkeiten, die auf Technosignaturen hindeuten könnten (z. B. Dyson-Sphären). Mit eingebauter Skepsis: Zu jedem Treffer wird die wahrscheinlichste natürliche Erklärung gezeigt und automatisch geprüft.**

![Galaxis-Ansicht mit Sgr A* als Mittelpunkt](docs/bilder/02_galaxis_zentrum.png)

> ⚠️ **Wissenschaftliche Einordnung:** Ein Treffer bedeutet *„statistisch ungewöhnlich“*, nicht *„unerklärlich“* und schon gar nicht *„außerirdisch“*. Fast jeder Infrarot-Überschuss hat eine natürliche Ursache (Staubscheibe, junger Stern, Hintergrundgalaxie, Messartefakt). Dieses Werkzeug hilft, Kandidaten **systematisch auszusortieren**.

---

## Inhalt

- [Was kann die App?](#was-kann-die-app)
- [Technik im Überblick](#technik-im-überblick) · [English summary](#english-summary)
- [Installation (3 Schritte)](#installation-3-schritte)
- [Erste Schritte](#erste-schritte)
- [Screenshots](#screenshots)
- [So funktioniert es](#so-funktioniert-es)
- [Grenzen und ehrliche Einordnung](#grenzen-und-ehrliche-einordnung)
- [Kommandozeile (ohne Oberfläche)](#kommandozeile-ohne-oberfläche)
- [Projektaufbau](#projektaufbau)
- [Entwicklung](#entwicklung)
- [Häufige Probleme](#häufige-probleme)
- [Quellen und Zitierhinweise](#quellen-und-zitierhinweise)
- [Lizenz](#lizenz)

---

## Was kann die App?

| Bereich | Was du damit machst |
|---|---|
| **Galaxis-Karte** | Die ganze Milchstraße in 3D: Sterne aus Gaia DR3 oder **DR4**, Mittelpunkt wahlweise Sonne oder das Schwarze Loch **Sgr A\***. Millionen Sterne durch Stichprobe + Nachladen beim Hineinzoomen. |
| **Echte Objektkataloge** | ~7 000 Sternhaufen (Hunt & Reffert 2023), Kugelsternhaufen, Maser in den Spiralarmen, ~2 500 Pulsare, ~4 800 Planetensysteme – alles anklickbar. |
| **Nachbarschafts-Scan** | Gezielte Suche im Umkreis der Sonne (5–150 pc) mit vier Detektoren. |
| **Vier Detektoren** | **Infrarot-Überschuss** (Abwärme wie bei einer Dyson-Sphäre, WISE W3/W4), **unsichtbare Begleiter** (RUWE), **Schnellläufer**, **HR-Diagramm-Sonderlinge**. |
| **Kandidaten-Prüfung** | Jeder Treffer wird automatisch geprüft: SIMBAD-Objekttyp, ausgedehnte WISE-Quelle (Galaxie?), mehrdeutige Zuordnung, Signalstärke, helle Nachbarn, Gaia-Klassifikation, Veränderlichkeit. Dazu Status + Notizen in einer dauerhaften Prüfliste. |
| **Zeitachse** | *Nah:* ±300 000 Jahre geradlinig. *Kosmisch:* bis ±1 Mrd. Jahre mit einem Bahnmodell (Epizykel-Näherung) – man sieht die differentielle Rotation der Milchstraße. |
| **Filter & Suche** | Entfernung, Abstand zum Zentrum, Höhe, Helligkeit, Farbe, Geschwindigkeit, RUWE … Vorlagen wie „Sonnen-Zwillinge“. Suche nach Namen (über SIMBAD), Gaia-ID oder Planet. |
| **Forschungstauglich** | Jeder Export enthält die exakte ADQL-Abfrage, Zeitpunkt, Parameter und Zitierhinweise. Teilbare Ansichten über die Adresse. |

---

## Technik im Überblick

Gaia Scanner ist eine vollständige Anwendung – von der Archiv-Abfrage über eine eigene Datenhaltung bis zur GPU-Darstellung im Browser. Rund **4 400 Zeilen Python**, **3 700 Zeilen TypeScript** (inkl. GLSL-Shader) und **1 500 Zeilen Tests** (111 automatische Tests, CI auf GitHub Actions).

```mermaid
flowchart LR
  subgraph Quellen["Öffentliche Datenquellen"]
    GA["ESA Gaia-Archiv<br/>(TAP / ADQL, DR3 + DR4)"]
    VZ["VizieR · NASA Exoplanet Archive<br/>SIMBAD / Sesame"]
  end
  subgraph Server["Python-Backend (FastAPI)"]
    AR["archiv.py<br/>einziger Netzwerkzugriff"]
    PH["physik.py<br/>Koordinaten, Bahnmodell"]
    DE["Detektoren<br/>robuste Statistik"]
    KA["Kachel-Katalog<br/>Parquet + DuckDB"]
    PL["Prüfliste<br/>SQLite"]
  end
  subgraph Browser["Browser (TypeScript)"]
    TH["Three.js / WebGL<br/>eigene GLSL-Shader"]
    UI["Bedienoberfläche<br/>ohne UI-Framework"]
  end
  GA --> AR
  VZ --> AR
  AR --> KA --> DE --> KA
  PH --> KA
  KA -- "Binärformat (64-bit IDs)" --> TH
  PL <--> UI
```

### Backend & Datenverarbeitung
| Technik | Wofür | Bemerkenswertes Detail |
|---|---|---|
| **Python 3.10+**, strikt modular | Kernlogik | Netzwerk nur in `archiv.py`, Rechnungen nur in `physik.py`, alle Schwellen in `config.toml` – nichts fest im Code. Ein fehlerhafter Detektor stoppt die anderen nicht. |
| **FastAPI + Uvicorn + Pydantic** | REST-Schnittstelle | Validierte Eingaben, Hintergrund-Aufträge in einem Thread-Pool, Status-Polling, CSV/ZIP-Export mit Herkunftsangaben. |
| **astroquery / TAP / ADQL** | Gaia-Archiv | Asynchrone UWS-Aufträge mit eigenem Abbruch (`PHASE=ABORT`) – der „Anhalten“-Knopf wirkt in Sekunden, auch mitten in einer 30-Minuten-Abfrage. Lastschutz: bei HTTP 429 *keine* Wiederholungsschleifen. |
| **HEALPix-Kachelung** | Download des ganzen Himmels | In jeder Gaia-`source_id` steckt die Himmelsposition – eine Kachel ist ein Zahlenbereich (`source_id >> 35`). Ergebnis: kleine, unterbrechbare, fortsetzbare Abfragen ohne Doppelungen. |
| **Parquet + DuckDB** | Lokaler Sternkatalog | Spaltenorientiert, SQL-Filter direkt auf den Dateien, deterministische Zufalls-Stichprobe (SplitMix64-Hash in SQL) für die Übersicht + Nachladen beim Zoomen (Level of Detail). Atomares Schreiben gegen halb geschriebene Dateien. |
| **pandas · NumPy · Astropy** | Wissenschaftliche Rechnungen | Galaktozentrische Koordinaten (R₀ = 8 178 pc), Raumgeschwindigkeiten, Epizykel-Bahnmodell, Bailer-Jones-Entfernungen. |
| **SQLite** | Prüfliste | Dauerhafte Kandidatenliste mit Status, Notizen und gespeichertem Prüfergebnis. |

### Frontend & Visualisierung
| Technik | Wofür | Bemerkenswertes Detail |
|---|---|---|
| **TypeScript (strict) + Vite** | Oberfläche | Bewusst **ohne UI-Framework** – kleine, klar getrennte Module (Karte, Infotafel, Prüfung, Filter, API). |
| **Three.js / WebGL** | 3D-Karte mit Hunderttausenden Punkten | **Eigene GLSL-Shader**: Das Bahnmodell (Epizykel-Näherung) läuft pro Stern auf der Grafikkarte – dieselben Formeln wie in `physik.py`, mit Tests abgesichert. Zeitreise über ±1 Mrd. Jahre ohne CPU-Last. |
| **Post-Processing & Belichtung** | Optik | UnrealBloom, CSS2D-Beschriftungen, Markierungs-Ringe je Detektor; dynamische Helligkeit nach Sterndichte auf dem Bildschirm. |
| **Eigenes Binärformat** | Server → Browser | Spalten als typisierte Arrays; 19-stellige Gaia-IDs als `BigInt64Array`, weil JavaScript-Zahlen sie sonst verfälschen würden. |
| **Design-System in CSS** | Leitstand-Optik | CSS-Grid-Docks, IBM Plex, feste Farb-Bedeutungen (Signal / Daten / Alarm), teilbare Ansichten über URL-Parameter. |

### Wissenschaftliche Methodik
- **Robuste Statistik** (Median + MAD je Farbklasse) statt Mittelwert/Standardabweichung – Ausreißer verfälschen die Referenz nicht.
- **Kreuzidentifikation** Gaia ↔ AllWISE über die offizielle Zuordnungstabelle; für **DR4** über eine Brückentabelle zu DR3. Die DR4-Qualitätsbedingung wurde empirisch geprüft (137 397 → 266 Sterne in 10 pc; DR3: 315).
- **Skepsis eingebaut:** Jeder Treffer bekommt die wahrscheinlichste natürliche Erklärung und eine automatische Prüfung (SIMBAD-Typ, ausgedehnte WISE-Quelle, Nachbarn im WISE-Strahl, Signal/Rauschen …) mit fester Rangfolge *Artefakt > natürlich > ungeklärt*.
- **Reproduzierbarkeit:** Jeder Export enthält ADQL, Zeitstempel, Parameter und Zitierhinweise.

### Qualität & Betrieb
- **111 pytest-Tests**: Physik-Invarianten (Kreisbahn bleibt Kreis, Sonnenumlauf ≈ 225 Mio. Jahre), verlustfreie 64-bit-IDs, API-Tests mit `TestClient`, simuliertes Archiv (Überlastung, Abbruch mitten in der Kachel, Fortsetzen).
- **GitHub Actions** führt die Tests bei jedem Push aus; die Installation wurde in einem frischen Klon mit leerer Umgebung getestet.
- **Sicherheit:** Zugangsdaten nur lokal (Anmeldedialog in der App, Datei per `.gitignore` ausgeschlossen), keine Nutzerdaten im Repository.
- **Ein-Klick-Start** (`start.bat` / `start.sh`): legt die virtuelle Umgebung an, installiert Abhängigkeiten, prüft die Python-Version und öffnet den Browser. Die gebaute Oberfläche liegt bei – Node.js ist für Nutzer nicht nötig.

### Herausforderungen und Lösungen (Auswahl)
| Problem | Lösung |
|---|---|
| 19-stellige IDs wurden beim Einlesen gerundet → falsche Sterne | Ganzzahl-Pfad durch die ganze Kette (pandas → Parquet → Binärformat → `BigInt64Array`), mit Regressionstest |
| „Anhalten“ wirkte erst nach der laufenden Kachel (bis 30 min) | Archiv-Aufträge im Hintergrund starten, regelmäßig abfragen, bei Bedarf per UWS abbrechen |
| Archiv an Release-Tagen überlastet (429) | Pausieren statt erneut versuchen; Anmeldung für eigene Warteschlange; Fortsetzen ohne Doppel-Downloads |
| Markierungen erst nach dem kompletten Download | Detektoren laufen als **Zwischenstand** alle *N* Kacheln und beim Anhalten (388 750 Sterne in ~1,5 s) |
| Dichte Gegenden wurden beim Hineinzoomen weiß (additive Überlagerung) | **Belichtungsautomatik** wie bei einer Kamera: Bildschirm-Raster, Leuchtfläche je Zelle aus einer Stichprobe, 90-%-Quantil → Helligkeit pro Stern; eigene Regelung für Detektor-Ringe; weiche Nachführung (`belichtung.ts`) |

### English summary
**Gaia Scanner** is a full-stack research tool for exploring ESA Gaia DR3/DR4 data in an interactive 3D map of the Milky Way and for screening stars for unusual signatures (infrared excess as a possible waste-heat signature, hidden companions, high-velocity stars, HR-diagram outliers) — with a built-in skeptic: every hit is shown with its most likely natural explanation and automatically vetted against archive data.
*Stack:* Python (FastAPI, pandas/NumPy/Astropy, astroquery/ADQL, DuckDB on Parquet, SQLite) · TypeScript + Vite · Three.js/WebGL with custom GLSL shaders (GPU-side orbit model over ±1 Gyr) · custom binary transport with lossless 64-bit IDs · HEALPix-tiled, resumable, abortable downloads · 111 pytest tests + GitHub Actions CI.

---

## Installation (3 Schritte)

**Voraussetzungen:** [Python 3.10 oder neuer](https://www.python.org/downloads/) (Windows: bei der Installation *„Add python.exe to PATH“* anhaken) und eine Internetverbindung. **Node.js ist nicht nötig** – die Oberfläche liegt fertig gebaut bei.

1. **Herunterladen**
   - Ohne Git: oben auf dieser Seite **Code → Download ZIP**, dann entpacken.
   - Mit Git:
     ```bash
     git clone https://github.com/Voyeger12/gaia-scanner.git
     cd gaia-scanner
     ```
2. **Starten**
   - **Windows:** Doppelklick auf **`start.bat`**
   - **macOS / Linux:** im Terminal `./start.sh`
3. **Fertig.** Beim ersten Start wird alles automatisch eingerichtet (1–3 Minuten). Danach öffnet sich der Browser mit **http://127.0.0.1:8000**.

<details>
<summary>Manuelle Installation (falls die Start-Skripte nicht passen)</summary>

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python -m webapp --browser
```
</details>

Alle Daten (Caches, Kataloge, Prüfliste, Zugangsdaten) landen lokal im Ordner `daten/` bzw. in `zugang_gaia.txt` – beides wird **nie** mit Git hochgeladen (siehe `.gitignore`).

---

## Erste Schritte

1. **Ausprobieren ohne Archiv:** Startbildschirm → **Demo**. Künstliche Daten mit eingebauten Anomalien, sofort verfügbar.
2. **Galaxis erkunden:** **Galaxis** → Reiter *Daten* → **Demo** → *Demo-Galaxis erzeugen*. Die Objektkataloge (Sternhaufen, Pulsare …) sind dabei **echt**.
3. **Echte Gaia-Daten:** Reiter *Daten* → **DR3** oder **DR4** → *Stufe S laden*. Der Himmel wird in 192 Kacheln geladen; Anhalten und Fortsetzen jederzeit möglich.
4. **Empfohlen: Archiv-Konto.** Ohne Anmeldung teilen sich alle Nutzer eine Warteschlange, die an Release-Tagen voll ist (Fehler „429“). Kostenloses Konto: [ESA Cosmos – Gaia user account](https://www.cosmos.esa.int/web/gaia-users/register). Dann oben rechts **Anmelden** – die App prüft die Daten sofort beim Archiv und speichert sie nur lokal.
5. **Kandidaten prüfen:** Treffer anklicken → *Zur Prüfliste hinzufügen* oder im Reiter **Prüfung** → *IR übernehmen* → *Prüfen*.

**Bedienung der Karte:** linke Maustaste drehen · rechte verschieben · Mausrad zoomen · Klick = Details · Doppelklick = hinfliegen · `/` Suche · `Leertaste` Zeitachse · `R` Ansicht zurücksetzen · `Esc` Auswahl aufheben.

**Teilbare Ansichten:** Parameter in der Adresse, z. B.
`http://127.0.0.1:8000/?modus=galaxis&quelle=demo&zentrum=sgra&zeitmodus=kosmisch&zeit=250000000`
(möglich: `modus`, `quelle`, `zentrum`, `demo=1`, `suche`, `reiter`, `zeitmodus`, `zeit`, `drehen=0`, `panel=0`).

---

## Screenshots

| | |
|---|---|
| ![Startbildschirm](docs/bilder/01_start.png) **Start** | ![Plejaden](docs/bilder/03_plejaden.png) **Objekt-Infotafel** – die Plejaden (Melotte 22) aus dem Katalog von Hunt & Reffert: 134,8 pc, 122 Mio. Jahre |
| ![Kosmische Zeitachse](docs/bilder/04_kosmische_zeitachse.png) **Kosmische Zeitachse** – nach +250 Mio. Jahren: Die Sonne hat das Zentrum fast einmal umrundet, Sterngruppen werden zu Bögen auseinandergezogen | ![Planetensystem](docs/bilder/05_planetensystem.png) **Planetensystem** – Planeten sind anklickbar (Bahnen schematisch) |
| ![Kandidaten-Prüfung](docs/bilder/06_kandidaten_pruefung.png) **Kandidaten-Prüfung** – Detektor-Treffer mit natürlicher Erklärung, automatische Einschätzung, Einzelprüfungen, Status und Notizen | ![Filter](docs/bilder/07_filter.png) **Filter** – Vorlagen, Schichten, Wertebereiche, Detektor-Treffer |

*Alle Screenshots zeigen Demo-Daten (künstlich) und echte, öffentliche Objektkataloge.*

---

## So funktioniert es

### Daten
- **Gaia DR3 / DR4** (ESA) über das [Gaia-Archiv](https://gea.esac.esa.int/archive/) mit ADQL-Abfragen (`astroquery`).
- **Infrarot:** AllWISE über die offizielle Zuordnung `gaiadr3.allwise_best_neighbour`. Für **DR4** gibt es (noch) keine eigene Zuordnung – sie läuft über die Brückentabelle `gaiadr4.dr3_neighbourhood` zum selben Stern in DR3. In DR4 werden nur Sterne mit eigener, zuverlässiger Astrometrie verwendet (`unreliable_astrometry = 'False' AND winning_source_id_astro = source_id`; ohne diese Bedingung lieferte DR4 in einem Test 137 397 statt ~300 Sterne innerhalb 10 pc).
- **Entfernungen:** direkt aus der Parallaxe (nahe Sterne) oder geschätzt nach Bailer-Jones et al. 2021 (ferne Sterne; in der Infotafel als „geschätzt“ markiert).
- **Kataloge:** VizieR (Spiegelserver werden der Reihe nach probiert), NASA Exoplanet Archive, SIMBAD über den CDS-Dienst Sesame.

### Galaxis-Katalog (Kachel-Cache)
In jeder Gaia-`source_id` steckt die Himmelsposition (HEALPix). Eine Himmelskachel ist darum einfach ein **Zahlenbereich** – kleine, schnelle Abfragen, unterbrechbar, ohne Doppelungen. Gespeichert wird als Parquet, gefiltert mit DuckDB. **Stufe S** (< 1 GB): alle genau gemessenen Sterne bis 250 pc (mit WISE, hier laufen die Detektoren), helle Sterne (G < 9) am ganzen Himmel und eine Zufalls-Stichprobe der ganzen Galaxis. Für größere Stufen nur die Grenzen in `config.toml` ändern.

### Detektoren
Für jede Farbklasse (BP−RP) werden **Median und robuste Streuung (MAD)** bestimmt; ein Stern ist auffällig, wenn er mehr als *n σ* abweicht. Robuste Statistik wird von einzelnen Ausreißern kaum verfälscht – wichtig, weil wir ja gerade Ausreißer suchen.

In der Galaxis laufen die Detektoren schon **während des Downloads** (alle `auswerten_alle_kacheln` Kacheln und beim Anhalten), damit geladene Sterne sofort markiert sind. Solange nicht alle Kacheln da sind, steht im Reiter *Daten* „Zwischenstand“: Die Vergleichswerte hängen von der Stichprobe ab, einzelne Treffer können sich mit mehr Daten noch ändern. Der Knopf **Auswerten** startet die Auswertung von Hand.

| Detektor | Kriterium | Wahrscheinlichste natürliche Erklärung |
|---|---|---|
| Infrarot-Überschuss | W1−W3 / W1−W4 > 5 σ über Sternen gleicher Farbe (ähnlich *Project Hephaistos*, Suazo et al. 2024) | Staub-/Trümmerscheibe, junger Stern, Hintergrundgalaxie im unscharfen WISE-Bild |
| Unsichtbarer Begleiter | RUWE > 1,4 | Doppelstern, Brauner Zwerg, großer Planet |
| Schnellläufer | v<sub>tan</sub> > 200 km/s | Halo-Stern, aus Doppelsystem geschleudert |
| HR-Sonderling | > 5 σ zu hell/lichtschwach für die Farbe | Unterzwerg, unaufgelöster Doppelstern, fehlerhafte Parallaxe |

### Kandidaten-Prüfung
Lokal: Lage zur Milchstraßen-Ebene, Entwicklungsstand, Doppelstern, WISE-Qualität. Im Archiv (**zwei Abfragen für alle Kandidaten zusammen**): ausgedehnte WISE-Quelle, eindeutige Zuordnung, Signal/Rauschen W3/W4, helle Gaia-Nachbarn innerhalb der WISE-Auflösung (15″), Gaia-Klassifikation (Galaxie/Quasar), Veränderlichkeit. SIMBAD: bekannte natürliche Infrarotquelle (junger Stern, AGB-Stern, Be-Stern …)?
Gesamteinschätzung in fester Rangfolge: **Artefakt** > **natürlich erklärbar** > **ungeklärt**. Fehlen Daten, steht dort ehrlich **„unvollständig“**. Die automatische Einschätzung und deine Entscheidung werden getrennt gespeichert. Die Prüfliste zeigt standardmäßig nur Kandidaten **passend zur Ansicht** – Demo-Kandidaten erscheinen also nicht, während man echte DR3/DR4-Daten ansieht (umschaltbar über „Herkunft“).

### Kosmische Zeitachse
Über Millionen Jahre laufen Sterne auf Bahnen um das Zentrum. Modell: **Epizykel-Näherung** (Binney & Tremaine, *Galactic Dynamics*, Kap. 3.2.3) – Kreisbahn um das Zentrum + radiale und vertikale Schwingung, flache Rotationskurve 230 km/s. Die Formeln stehen in `scanner/physik.py` (mit Tests: Position heute exakt, Kreisbahnen bleiben Kreise, Sonnenumlauf ~225 Mio. Jahre, vertikale Periode ~85 Mio. Jahre) und laufen identisch auf der Grafikkarte.

---

## Grenzen und ehrliche Einordnung

- Gaia sieht nur **~1 % der Sterne der Milchstraße**; genaue Entfernungen gibt es nur in einer „Blase“ von einigen tausend Lichtjahren um die Sonne. Die andere Seite der Galaxis ist hinter Staub verborgen.
- Das **Schema der Milchstraße** (Spiralarme, Balken) ist ein **Modell zur Orientierung, keine Messung** – das steht auch so in der Karte. Gemessene Spiralarme zeigen die Maser.
- Das **Bahnmodell** kennt keine Spiralarme, keinen Balken und keine Störungen; für Halo-Sterne ist es ungenau. Es zeigt das Prinzip, keine exakte Vorhersage.
- WISE ist **unscharf** (6–12″): Infrarot-Licht von Nachbarn oder Hintergrundgalaxien kann einem Stern zugeschrieben werden. Genau dafür gibt es die Kandidaten-Prüfung.
- Diese Software ist ein Lern- und Hobbyprojekt und **nicht mit der ESA verbunden**.

---

## Kommandozeile (ohne Oberfläche)

```bash
python main.py --demo          # Probelauf mit künstlichen Daten -> ergebnisse_demo/bericht.md
python main.py                 # echter Nachbarschafts-Scan (Einstellungen: config.toml)
python main.py --config config_dr4.toml   # dasselbe mit Gaia DR4
python main.py --spalten       # Spalten der Archiv-Tabellen anzeigen (Fehlersuche)
python main.py --anmelden      # Zugangsdaten fürs Archiv im Terminal eingeben
python -m pytest -v            # alle automatischen Tests
```

Alle Schwellwerte, Tabellennamen und Grenzen stehen in **`config.toml`** (DR3) bzw. **`config_dr4.toml`** – im Code ist nichts hartcodiert.

---

## Projektaufbau

```
gaia-scanner/
├── start.bat / start.sh     Start mit automatischer Einrichtung
├── main.py                  Kommandozeilen-Programm
├── config.toml              alle Einstellungen (DR3) · config_dr4.toml (DR4)
├── scanner/                 die Wissenschaft – ohne Oberfläche, gut testbar
│   ├── archiv.py            EINZIGES Modul mit Internetzugriff (Gaia, VizieR, NASA, SIMBAD)
│   ├── physik.py            reine Rechnungen (Entfernung, Geschwindigkeit, Statistik, Bahnmodell)
│   ├── detektoren.py        die vier Detektoren
│   ├── pruefung.py          Regeln der Kandidaten-Prüfung
│   ├── katalog.py           Kachel-Cache (Parquet) + Filter (DuckDB)
│   ├── kacheln.py           Himmelskacheln über die source_id
│   ├── objekte.py           Objektkataloge vereinheitlichen
│   ├── pipeline.py          Auswertung (von CLI und Web-App gemeinsam genutzt)
│   └── …                    sektoren, bericht, demo_daten, konfiguration, objekttypen
├── webapp/
│   ├── server.py            HTTP-Schnittstelle (FastAPI, Doku unter /docs)
│   ├── dienst.py            Nachbarschafts-Scans
│   ├── galaxis.py           Galaxis-Katalog, Download, Objekte
│   ├── pruefliste.py        Prüfliste (SQLite) + Prüfläufe
│   ├── binaer.py            kompaktes Binärformat für Millionen Sterne
│   ├── static/              gebaute Oberfläche (wird mitgeliefert)
│   └── frontend/            Quellcode der Oberfläche (TypeScript + Three.js)
├── tests/                   über 100 automatische Tests (laufen ohne Internet)
└── docs/                    Screenshots + Projektseite (GitHub Pages)
```

**Prinzipien:** Netzwerk nur in `archiv.py`, Rechnen nur in `physik.py`, keine hartcodierten Werte, ein Detektor darf die anderen nie zum Absturz bringen, Messwerte mit 19-stelligen Gaia-IDs werden nie über Kommazahlen geführt (Rundungsgefahr).

---

## Entwicklung

```bash
pip install -r requirements.txt
python -m pytest -v                     # Tests (ohne Internet)

# Oberfläche ändern (braucht Node.js 18+):
cd webapp/frontend
npm install
npm run dev        # Entwicklungsserver mit sofortigem Neuladen (zusätzlich python -m webapp starten)
npm run build      # schreibt die fertige Oberfläche nach webapp/static/
```

---

## Häufige Probleme

| Problem | Lösung |
|---|---|
| Fehler **429** / „Archiv überlastet“ | Alle anonymen Nutzer teilen sich eine Warteschlange. Später erneut versuchen oder mit kostenlosem ESA-Konto anmelden (eigene Warteschlange). |
| Download sehr langsam | Am Release-Tag einer neuen Gaia-Version normal. Anhalten/Fortsetzen ist jederzeit möglich, fertige Kacheln bleiben erhalten. |
| „Anmeldung abgelehnt“ | Benutzername/Passwort prüfen; neue Konten erst per E-Mail-Link bestätigen. |
| „Archiv gerade nicht erreichbar“ | Server hat die Verbindung abgebrochen – kein falsches Passwort. Es wird beim nächsten Zugriff erneut versucht. |
| `start.bat` meldet Fehler | Python 3.10+ installieren und *„Add to PATH“* anhaken; danach `.venv`-Ordner löschen und neu starten. |
| Objektkataloge fehlen | VizieR kurzzeitig nicht erreichbar – es wird automatisch ein Spiegelserver versucht, sonst alle 10 Minuten erneut. |

---

## Quellen und Zitierhinweise

Wer Ergebnisse veröffentlicht, sollte die Datenquellen zitieren:

- **Gaia:** *This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement.* – Gaia Collaboration, Vallenari et al. 2023, A&A 674, A1 (DR3).
- **AllWISE:** Wright et al. 2010, AJ 140, 1868; Cutri et al. 2013.
- **Entfernungen:** Bailer-Jones et al. 2021, AJ 161, 147.
- **Sternhaufen:** Hunt & Reffert 2023, A&A 673, A114. **Kugelsternhaufen:** Harris 1996 (2010 edition). **Maser:** Reid et al. 2019, ApJ 885, 131. **Pulsare:** ATNF, Manchester et al. 2005, AJ 129, 1993.
- **Exoplaneten:** NASA Exoplanet Archive (Caltech/IPAC). **Objektnamen:** SIMBAD und Sesame, CDS Strasbourg.
- **Methode Infrarot-Überschuss:** angelehnt an *Project Hephaistos*, Suazo et al. 2024, MNRAS 531, 695. **Bahnmodell:** Binney & Tremaine, *Galactic Dynamics*.

---

## Lizenz

Code: [MIT](LICENSE). Das Repository enthält **keine** astronomischen Daten – sie werden zur Laufzeit von den Archiven geladen; dafür gelten die Bedingungen der jeweiligen Anbieter.
