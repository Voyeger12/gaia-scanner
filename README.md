# Gaia Scanner

**Interaktive 3D-Karte der Milchstraße mit echten ESA-Gaia-Daten – und einer Suche nach Auffälligkeiten, die auf Technosignaturen hindeuten könnten (z. B. Dyson-Sphären). Mit eingebauter Skepsis: Zu jedem Treffer wird die wahrscheinlichste natürliche Erklärung gezeigt und automatisch geprüft.**

![Galaxis-Ansicht mit Sgr A* als Mittelpunkt](docs/bilder/02_galaxis_zentrum.png)

> ⚠️ **Wissenschaftliche Einordnung:** Ein Treffer bedeutet *„statistisch ungewöhnlich“*, nicht *„unerklärlich“* und schon gar nicht *„außerirdisch“*. Fast jeder Infrarot-Überschuss hat eine natürliche Ursache (Staubscheibe, junger Stern, Hintergrundgalaxie, Messartefakt). Dieses Werkzeug hilft, Kandidaten **systematisch auszusortieren**.

---

## Inhalt

- [Was kann die App?](#was-kann-die-app)
- [Technischer Deep Dive](#technischer-deep-dive) · [English summary](#english-summary)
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
| **Galaxis-Karte** | Die ganze Milchstraße in 3D: Sterne aus Gaia DR3 oder **DR4** (oder eine Demo-Galaxis mit identischen Funktionen), Mittelpunkt wahlweise Sonne oder das Schwarze Loch **Sgr A\***. Bis 600 000 Sterne gleichzeitig, darüber Stichprobe + Nachladen beim Hineinzoomen. |
| **Echte Objektkataloge** | ~7 000 Sternhaufen (Hunt & Reffert 2023), Kugelsternhaufen, Maser in den Spiralarmen, ~2 500 Pulsare, ~4 800 Planetensysteme – alles anklickbar. |
| **Mehr Wellenlängen** | Infrarot aus **AllWISE** (W1–W4) und **2MASS** (J/H/Ks), Entfernungen nach Bailer-Jones, **TESS-Planetenkandidaten** am Ort jedes Sterns. |
| **Vier Detektoren** | **Infrarot-Überschuss** (Abwärme wie bei einer Dyson-Sphäre, WISE W3/W4), **unsichtbare Begleiter** (RUWE), **Schnellläufer**, **HR-Diagramm-Sonderlinge**. |
| **Kandidaten-Prüfung** | Jeder Treffer wird automatisch geprüft: SIMBAD-Objekttyp, ausgedehnte WISE-Quelle (Galaxie?), mehrdeutige Zuordnung, Signalstärke, helle Nachbarn, Gaia-Klassifikation, Veränderlichkeit, 2MASS-Gegenprobe. Dazu Status + Notizen in einer dauerhaften Prüfliste. |
| **Zeitachse** | *Nah:* ±300 000 Jahre geradlinig. *Kosmisch:* bis ±1 Mrd. Jahre mit einem Bahnmodell (Epizykel-Näherung) – man sieht die differentielle Rotation der Milchstraße. Kamera wahlweise *mitfliegen*, *mitdrehen* (ruhige Videos) oder *fest*. |
| **Filter & Suche** | Entfernung, Abstand zum Zentrum, Höhe, Helligkeit, Farbe, Geschwindigkeit, RUWE … Vorlagen wie „Sonnen-Zwillinge“. Suche nach Namen (über SIMBAD), Gaia-ID oder Planet. |
| **Forschungstauglich** | Jeder Export enthält die exakte ADQL-Abfrage, Zeitpunkt, Parameter und Zitierhinweise. Teilbare Ansichten über die Adresse. |

---

## Technischer Deep Dive

Gaia Scanner ist eine entkoppelte Full-Stack-Plattform für die räumliche, kinematische und photometrische Exploration der ESA-Gaia-Kataloge (DR3/DR4) – mit eigener Daten-Pipeline, Multi-Katalog-Crossmatch, statistischer Anomalie-Detektion, automatisierter Falsch-Positiv-Prüfung und einer WebGL-Visualisierung, die Hunderttausende Sterne in Echtzeit auf der GPU bewegt.

**Umfang:** ~4 300 Zeilen Python · ~3 600 Zeilen TypeScript inkl. GLSL · ~1 700 Zeilen Tests (111 pytest + 8 Vitest) · CI auf Ubuntu und Windows.

```mermaid
flowchart LR
  subgraph Quellen["Öffentliche Datenquellen"]
    GA["ESA Gaia-Archiv · TAP/ADQL<br/>DR3, DR4, AllWISE, 2MASS, Bailer-Jones"]
    EX["NASA Exoplanet Archive<br/>Planeten + TESS-TOIs"]
    VZ["VizieR · SIMBAD/Sesame"]
  end
  subgraph Domaene["scanner/ – Domäne"]
    AR["archiv.py<br/>einziger Netzwerkzugriff"]
    KA["kacheln.py + katalog.py<br/>HEALPix · Parquet · DuckDB"]
    PH["physik.py<br/>Koordinaten · Epizykel · Crossmatch"]
    DE["detektoren.py · pruefung.py<br/>robuste Statistik · Vetting"]
  end
  subgraph Web["webapp/ – FastAPI"]
    GD["galaxis.py<br/>Download · Auswertung · TESS"]
    BI["binaer.py<br/>spaltenweises Binärformat"]
    PL["pruefliste.py<br/>SQLite"]
  end
  subgraph Browser["Browser – TypeScript/WebGL"]
    GL["karte.ts · GLSL<br/>Bahnmodell auf der GPU"]
    PK["picking.ts · belichtung.ts · kamera.ts"]
  end
  GA & EX & VZ --> AR --> KA --> DE --> KA
  PH --> KA
  KA --> GD --> BI -- "BigInt64/Float32" --> GL
  GD --> PL
  GL <--> PK
```

### 1 · Systemarchitektur & Daten-Pipeline

- **Strikte Trennung der Zuständigkeiten.** `scanner/` enthält die reine Domänenlogik (kein HTTP), `webapp/server.py` übersetzt nur zwischen HTTP und Dienst-Schicht (keine Logik), das Frontend spricht ausschließlich über `api.ts` mit dem Server. Netzwerkzugriffe laufen **nur** über `scanner/archiv.py`, Rechnungen **nur** über `scanner/physik.py`; alle Schwellen, Tabellennamen und Modellparameter stehen in `config.toml` (DR4 als eigene `config_dr4.toml`). Fällt ein Detektor oder ein Katalog aus, laufen die anderen weiter.
- **Asynchrone TAP/ADQL-Aufträge mit echtem Abbruch.** Kacheln werden als UWS-Hintergrundaufträge gestartet (`launch_job_async(background=True)`) und alle 5 s abgefragt; „Anhalten“ schickt `PHASE=ABORT` an das Archiv – der Download stoppt in Sekunden statt nach bis zu 30 Minuten. Bei HTTP 429 (Warteschlange voll) wird **pausiert statt wiederholt**, um die gemeinsame Warteschlange nicht zu verstopfen. Eine abgelaufene Sitzung (HTTP 401 „Credentials expiration“) wird erkannt, das Sitzungs-Cookie verworfen und **genau ein** neuer Versuch gemacht.
- **Multi-Katalog-Crossmatch in einer Abfrage.** `gaia_source` wird per `LEFT OUTER JOIN` (Sterne ohne Gegenstück bleiben erhalten) mit den offiziellen Gaia-Zuordnungstabellen verbunden:
  - **AllWISE** (W1–W4, `ph_qual`, `cc_flags`): `allwise_best_neighbour` → `allwise_original_valid`
  - **2MASS** (J/H/Ks): `tmass_psc_xsc_best_neighbour` → `tmass_psc_xsc_join` (über `clean_tmass_psc_xsc_oid`) → `tmass_original_valid` (über `designation`) – Pfad und Spaltennamen live gegen das Archiv geprüft
  - **Bailer-Jones-Entfernungen** (`external.gaiaedr3_distance`) als `INNER JOIN` für die fernen Schichten
  - **DR4** hat noch keine eigenen Crossmatch-Tabellen: Die Abfrage geht über die Brücke `gaiadr4.dr3_neighbourhood` (`probable_match = 'True'`) zum selben Stern in DR3 und von dort zu AllWISE/2MASS/Bailer-Jones. Eine Qualitätsbedingung (`unreliable_astrometry = 'False' AND winning_source_id_astro = source_id`) wurde empirisch bestimmt: ohne sie lieferte DR4 **137 397** „Sterne“ innerhalb 10 pc, mit ihr **266** (DR3: 315).
- **HEALPix-Partitionierung über die `source_id`.** Gaia kodiert die Himmelsposition in der ID: `source_id // 2^35` ist der HEALPix-Index auf Stufe 12. Eine Kachel auf Stufe 2 (192 = 12·4² Kacheln) ist deshalb ein reiner Ganzzahlbereich `source_id BETWEEN k·4¹⁰·2³⁵ AND (k+1)·4¹⁰·2³⁵ − 1` – keine sphärischen Polygon-Abfragen, keine Überlappung, beliebig unterbrech- und fortsetzbar (`scanner/kacheln.py`, getestet auf lückenlose Abdeckung).
- **Lokaler Katalog: Parquet + DuckDB.** Jede Kachel ist eine Parquet-Datei; DuckDB fragt sie direkt per `read_parquet(..., union_by_name = true)` ab. Sterne, die in mehreren Schichten vorkommen, werden mit `QUALIFY row_number() OVER (PARTITION BY source_id ORDER BY <Schicht-Priorität>) = 1` dedupliziert. **Schema-Evolution:** Spalten, die alte Kacheln noch nicht haben (z. B. 2MASS), werden in der View als typisierte `NULL` ergänzt – kein Neu-Download nötig. Schreiben ist atomar (temporäre Datei + `replace`), Statistiken werden über einen Datei-Fingerabdruck (Pfad + mtime) gecacht.
- **Deterministische Stichprobe & Level of Detail.** Beim Einlesen bekommt jeder Stern einen festen Pseudo-Zufallswert aus seiner ID (**SplitMix64**, vektorisiert in NumPy). Übersicht = `ORDER BY zufall LIMIT N` (gleichmäßig, bei jeder Abfrage identisch); beim Hineinzoomen werden in einer Box um das Blickziel genau die Sterne mit `zufall > Grenze` nachgeladen – ohne Duplikate, ohne Lücken. Bis 600 000 Sterne zeigt die Übersicht vollständig.
- **Binärer Transport.** `binaer.py` schreibt `[u32 Kopf-Länge][JSON-Kopf][Spalten, 8-Byte-ausgerichtet]` mit den Typen `f4/i8/u1/i4`; der Browser legt direkt `Float32Array`/`BigInt64Array`/`Uint8Array`-Sichten auf den Puffer, ohne JSON-Parsing der Daten. 400 000 Sterne: ~15 MB statt ~40 MB JSON, zusätzlich GZip. 19-stellige Gaia-IDs bleiben als 64-Bit-Ganzzahlen **verlustfrei** (JavaScript-Zahlen wären ab 2⁵³ ungenau) – mit Regressionstest über die ganze Kette pandas → Parquet → Binär → `BigInt64Array`.
- **Inkrementelle Auswertung.** Die Detektoren laufen nicht erst nach 576 Kacheln, sondern alle *N* neuen Kacheln und beim Anhalten/Pausieren (388 750 Sterne in ~1,5 s); die Oberfläche kennzeichnet das als „Zwischenstand“, weil sich die Vergleichsstatistik mit mehr Daten noch verschiebt.

### 2 · Astrometrische & kinematische Engine (`scanner/physik.py`)

- **Vektorisierte Koordinatentransformation** (NumPy): ICRS-Position (α, δ), Parallaxe ϖ, Eigenbewegung (μα*, μδ) und Radialgeschwindigkeit → heliozentrische kartesische Koordinaten (X, Y, Z) und Raumgeschwindigkeit (U, V, W) über die ICRS→galaktisch-Rotationsmatrix; Tangentialgeschwindigkeit v_tan = 4,74047 · μ · d. Galaktozentrischer Rahmen mit R₀ = 8 178 pc (GRAVITY 2019), z⊙ = 20,8 pc (Bennett & Bovy 2019), Sgr A* bei l = 359,944°, b = −0,046°.
- **Analytisches Bahnmodell (Epizykel-Näherung, Binney & Tremaine).** Für jeden Stern: Drehimpuls L_z, Führungszentrum R_g = |L_z| / v_c, Winkelgeschwindigkeit Ω = v_c / R_g, Epizykelfrequenz κ = √2 · Ω (flache Rotationskurve, v_c = 230 km/s), radiale Amplituden a = R − R_g und b = v_R / κ, vertikale Frequenz ν(R) = ν⊙ · exp(−(R_g − R₀) / 2h_R). Stabilitäts-Rückfall: Bei großen Amplituden oder R_g < 1 kpc (Bulge) wird auf eine reine Kreisbahn umgeschaltet. Tests prüfen physikalische Invarianten: Position bei t = 0 exakt, Kreisbahnen bleiben Kreise, Sonnenumlauf ≈ 225 Mio. Jahre, vertikale Periode ≈ 85 Mio. Jahre.
- **Dieselben Formeln auf drei Ebenen:** Python (Referenz + Tests), TypeScript (Bahnparameter je Stern beim Laden) und **GLSL** (Position je Stern und Bild im Vertex-Shader) – Zeitreisen über ±1 Mrd. Jahre ohne CPU-Last.
- **Crossmatch mit Epochen-Korrektur (TESS).** Die TOI-Tabelle hat keine Gaia-ID. Die Gaia-Position (Epoche 2016,0; DR4: 2017,5) wird deshalb mit der Eigenbewegung auf die TOI-Epoche J2000 zurückgerechnet (μα* wird dabei korrekt durch cos δ geteilt) und per Haversine-Abstand (numerisch stabil, mit Deklinations-Vorfilter) innerhalb 2″ zugeordnet. Ohne Korrektur läge z. B. ein Stern mit 1″/Jahr nach 16 Jahren 16″ daneben – das ist als Test festgehalten.

### 3 · Statistische Anomalie-Detektion & Verifikation

- **Vier unabhängige Detektoren** (`scanner/detektoren.py`), Ergebnis als Bitmaske je Stern (1/2/4/8), Mehrfachtreffer separat:
  - **Infrarot-Überschuss** (W1−W3, W1−W4; angelehnt an *Project Hephaistos*, Suazo et al. 2024): robuster z-Wert innerhalb von BP−RP-Farbklassen (Breite 0,25 mag, mindestens 20 Sterne je Klasse), Schwelle 5σ; nur saubere WISE-Messungen (`ph_qual` A/B, `cc_flags` = 0, W1 nicht gesättigt).
  - **Astrometrische Auffälligkeit:** RUWE > 1,4 (unaufgelöste Doppelsterne, substellare Begleiter).
  - **Kinematik:** v_tan > 200 km/s (Halo), > 500 km/s (extrem).
  - **HR-Diagramm:** robuster z-Wert der absoluten Helligkeit M_G je Farbklasse, Weiße Zwerge über eine Trennlinie abgegrenzt.
  - **Robuste Statistik** überall: z = (x − Median) / (1,4826 · MAD) – Ausreißer verschieben die Referenz nicht, obwohl genau sie gesucht werden.
- **Automatisierte Falsch-Positiv-Prüfung** (`scanner/pruefung.py`), getrennt von der menschlichen Entscheidung gespeichert (SQLite):
  - **Lokal:** Lage zur Milchstraßen-Ebene (|b| < 10°), Entwicklungsstand (über/auf der Hauptreihe, Riese, Weißer Zwerg), Doppelstern (RUWE), WISE-Qualität und die **2MASS-Gegenprobe**: Ist der Überschuss auch in Ks − W3 sichtbar (≥ 0,5 mag), oder nur gegenüber W1 – dann ist eher die W1-Messung das Problem.
  - **Archiv – zwei gebündelte ADQL-Abfragen für alle Kandidaten:** (1) Gaia-Klassifikation (DSC-Wahrscheinlichkeit Galaxie/Quasar, `in_galaxy_candidates`), Veränderlichkeit, AllWISE-Zuordnung (Abstand, Nachbarn, Mehrfachpartner), ausgedehnte Quelle (`ext_flag`), Signal/Rauschen W3/W4; (2) helle Gaia-Nachbarn innerhalb der WISE-Auflösung per `CONTAINS(POINT, CIRCLE(…, 15″))`.
  - **SIMBAD** über Sesame: bekannte natürliche Infrarotquellen (junge Sterne, AGB-Sterne, Be-Sterne …).
  - **Gesamturteil in fester Rangfolge:** Artefakt > natürlich erklärbar > unvollständig > ungeklärt. Fehlen Daten, steht dort ehrlich „unvollständig“ – nie „ungeklärt“.

### 4 · Echtzeit-3D-Rendering (Three.js / WebGL2)

- **Eigene Shader-Pipeline.** Positionen (geradlinig über ±300 000 Jahre oder Epizykelbahn), Punktgröße (aus M_G und Entfernung) und Farbe (BP−RP → Temperatur → Schwarzkörperfarbe) werden im Vertex-Shader berechnet; additive Mischung in Float-Rendertargets, UnrealBloom und **Khronos-PBR-Neutral-Tone-Mapping** (helle, dichte Gebiete werden komprimiert statt weiß abgeschnitten, die Farbe bleibt erhalten).
- **Belichtungsautomatik** (`belichtung.ts`): Alle 250 ms werden höchstens 8 000 Sterne auf den Bildschirm projiziert und je Zelle eines Rasters ihre Leuchtfläche summiert; das 97-%-Quantil der belegten Zellen bestimmt die Helligkeit pro Stern (weich nachgeführt, τ = 0,35 s). So bleiben dichte Felder lesbar, ohne dünne Gegenden abzudunkeln.
- **Detektor-Ringe als eigener Zeichendurchgang:** Eine zweite `Points`-Geometrie **teilt sich alle GPU-Puffer** mit den Sternen und zeichnet über einen Index-Puffer nur die markierten – kein doppelter Speicher. Normale Transparenz statt additiv (Ringe sind Markierungen, kein Licht); Größe (7–15 px) und Deckkraft passen sich der Ringdichte auf dem Bildschirm an.
- **GPU-Color-Picking** (`picking.ts`): Statt alle Sterne auf der CPU zu projizieren, wird nur ein 21 × 21-Pixel-Ausschnitt um den Zeiger (per `camera.setViewOffset`) in ein Offscreen-`WebGLRenderTarget` gezeichnet – jeder Stern mit `gl_VertexID + 1` als 24-Bit-RGB-Farbe, ohne Mischung, mit Tiefentest. Ein `readRenderTargetPixels` liefert den Stern, der der Mitte am nächsten ist. **Gemessen** bei 226 000 Sternen: 0,34 ms statt 2,89 ms pro Mausbewegung; der Aufwand auf dem Hauptthread bleibt mit wachsender Sternzahl nahezu konstant. Da derselbe Vertex-Shader benutzt wird, trifft das Picking auch auf der kosmischen Zeitachse exakt (30/30 Stichproben bei +250 Mio. Jahren).
- **Kamera-Anker für die Zeitachse** (`kamera.ts`): *mitfliegen* (mit Stern oder Sonne), *mitdrehen* (zusätzlich mit dem Umlauf um das Zentrum – der Anker steht im Bild still, die Galaxis dreht sich vorbei; für ruhige Videos) oder *fest*. Angewendet wird nur die Änderung je Bild, eigene Kamerabewegungen bleiben als Versatz erhalten; einem Stern wird über seine Gaia-Nummer auch über das Nachladen hinweg gefolgt.
- **Gekoppelte 2D/3D-Ansicht:** Ein Rechteck im HR-Diagramm (M_G gegen BP−RP, Canvas 2D) blendet in der 3D-Karte alle anderen Sterne ab; ein Klick wählt den Stern in beiden Ansichten.
- **Gefundene und behobene Rendering-Fehler** (mit Ursache): `pow(x, 2.0)` ist in GLSL für negative x undefiniert (→ NaN, schwarze Flecken) – ersetzt durch Multiplikation; bei einem near/far-Verhältnis bis 1 : 25 Mio. schnitt die GPU Dreiecke der Himmelskugel weg – deren Tiefe wird nun fest gesetzt.

### 5 · Qualitätssicherung, Sicherheit & Betrieb

- **Tests:** 111 pytest-Tests (Physik-Invarianten, Koordinaten, Kachelgrenzen, verlustfreie IDs, Binärformat, Detektoren, Prüfregeln, DR4-Brücke, Schema-Evolution, simuliertes Archiv mit 429-Pause/Fortsetzen, Abbruch mitten in einer Kachel, abgelaufener Sitzung, API-Tests mit `TestClient`, Gleichverhalten von Demo und echten Daten bei TESS/2MASS) und 8 Vitest-Tests (Picking-Kodierung, Belichtung, Kamera-Anker).
- **CI** (GitHub Actions): Matrix Ubuntu/Windows × Python 3.10/3.12, dazu ein Frontend-Job mit TypeScript-Typprüfung, Vitest und Produktions-Build.
- **Sicherheit:** Zugangsdaten nur lokal (Anmeldedialog in der App, Datei per `.gitignore` ausgeschlossen); das Passwort wird weder protokolliert noch zurückgegeben (per Test geprüft). Filter-Werte gehen als Parameter ins SQL, Spaltennamen nur aus einer Positivliste; Eingaben werden mit Pydantic validiert (z. B. `source_id` nur Ziffern).
- **Betrieb:** Ein-Klick-Start (`start.bat`/`start.sh`) legt die virtuelle Umgebung an, prüft die Python-Version und öffnet den Browser; die gebaute Oberfläche liegt bei, Node.js ist für Nutzer nicht nötig. Eine Demo-Galaxis mit eingebauten Anomalien, künstlichen TESS-Kandidaten und 2MASS-Werten verhält sich in allen Funktionen wie echte Daten.

### English summary
**Gaia Scanner** is a decoupled full-stack platform for exploring ESA Gaia DR3/DR4 in an interactive 3D Milky Way and screening stars for anomalies (infrared excess as a possible waste-heat signature, hidden companions, high-velocity and HR-diagram outliers) — with automated false-positive vetting (Gaia/AllWISE/2MASS/SIMBAD) and the most likely natural explanation for every hit.
*Highlights:* HEALPix tiling via `source_id` bit ranges · async TAP/UWS jobs with server-side abort · multi-catalog crossmatch (AllWISE, 2MASS, Bailer-Jones, DR4→DR3 bridge) · TESS TOI matching with proper-motion epoch propagation · Parquet + DuckDB with deterministic SplitMix64 sampling and schema evolution · lossless 64-bit binary transport · epicycle orbit model mirrored in Python, TypeScript and GLSL (±1 Gyr) · GPU color picking (8.5× faster than CPU at 226k stars, constant cost) · density-based auto-exposure with neutral tone mapping · 111 pytest + 8 Vitest tests, CI on Ubuntu/Windows.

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

1. **Ausprobieren ohne Archiv:** Startbildschirm → **Demo**. Eine künstliche Galaxis mit eingebauten Anomalien, Demo-TESS-Kandidaten und 2MASS-Werten – alle Funktionen verhalten sich wie mit echten Daten. Die Objektkataloge (Sternhaufen, Pulsare …) sind dabei **echt**.
2. **Echte Gaia-Daten:** Startbildschirm → **Galaxis** → Reiter *Daten* → **DR3** oder **DR4** → *Stufe S laden*. Der Himmel wird in 192 Kacheln geladen; Anhalten und Fortsetzen jederzeit möglich, die Detektoren werten schon während des Downloads aus.
3. **Kosmische Zeitachse:** unten *Kosmisch* → ▶. Für Videos die Kamera auf **Mitdrehen** stellen – der gewählte Stern (oder die Sonne) bleibt dann ruhig im Bild.
4. **Empfohlen: Archiv-Konto.** Ohne Anmeldung teilen sich alle Nutzer eine Warteschlange, die an Release-Tagen voll ist (Fehler „429“). Kostenloses Konto: [ESA Cosmos – Gaia user account](https://www.cosmos.esa.int/web/gaia-users/register). Dann oben rechts **Anmelden** – die App prüft die Daten sofort beim Archiv und speichert sie nur lokal.
5. **Kandidaten prüfen:** Treffer anklicken → *Zur Prüfliste hinzufügen* oder im Reiter **Prüfung** → *IR übernehmen* → *Prüfen*.

**Bedienung der Karte:** linke Maustaste drehen · rechte verschieben · Mausrad zoomen · Klick = Details · Doppelklick = hinfliegen · `/` Suche · `Leertaste` Zeitachse · `R` Ansicht zurücksetzen · `Esc` Auswahl aufheben.

**Teilbare Ansichten:** Parameter in der Adresse, z. B.
`http://127.0.0.1:8000/?quelle=demo&zentrum=sgra&zeitmodus=kosmisch&zeit=250000000`
(möglich: `quelle`, `zentrum`, `demo=1`, `suche`, `reiter`, `zeitmodus`, `zeit`, `drehen=0`, `panel=0`).

---

## Screenshots

| | |
|---|---|
| ![Startbildschirm](docs/bilder/01_start.png) **Start** | ![Plejaden](docs/bilder/03_plejaden.png) **Objekt-Infotafel** – die Plejaden (Melotte 22) aus dem Katalog von Hunt & Reffert: 134,8 pc, 122 Mio. Jahre |
| ![Kosmische Zeitachse](docs/bilder/04_kosmische_zeitachse.png) **Kosmische Zeitachse** – nach +250 Mio. Jahren: Die Sonne hat das Zentrum fast einmal umrundet, Sterngruppen werden zu Bögen auseinandergezogen | ![Planetensystem](docs/bilder/05_planetensystem.png) **Planetensystem** – Planeten sind anklickbar (Bahnen schematisch) |
| ![Kandidaten-Prüfung](docs/bilder/06_kandidaten_pruefung.png) **Kandidaten-Prüfung** – Detektor-Treffer mit natürlicher Erklärung, automatische Einschätzung, Einzelprüfungen (inkl. 2MASS-Gegenprobe), Status und Notizen | ![Filter](docs/bilder/07_filter.png) **Filter** – Vorlagen, Schichten, Wertebereiche, Detektor-Treffer |
| ![TESS und 2MASS](docs/bilder/08_tess_2mass.png) **TESS + 2MASS** – Planetenkandidat am Ort des Sterns (Positionsabgleich mit Eigenbewegung), Nahinfrarot J/H/Ks | ![Galaxis](docs/bilder/02_galaxis_zentrum.png) **Galaxis** – Belichtungsautomatik und Tone Mapping halten auch dichte Gebiete lesbar |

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
python main.py                 # Auswertung der Sonnenumgebung als Bericht (Einstellungen: config.toml)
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
│   ├── dienst.py            gemeinsame Bausteine (TESS-Abgleich, Live-Daten, Links)
│   ├── galaxis.py           Galaxis-Katalog, Download, Auswertung, Objekte
│   ├── pruefliste.py        Prüfliste (SQLite) + Prüfläufe
│   ├── binaer.py            kompaktes Binärformat für Millionen Sterne
│   ├── static/              gebaute Oberfläche (wird mitgeliefert)
│   └── frontend/            Quellcode der Oberfläche (TypeScript + Three.js + GLSL)
│       └── src/             karte.ts (Shader) · picking.ts (GPU-Picking) · belichtung.ts · kamera.ts …
├── tests/                   111 automatische Tests (laufen ohne Internet) + 8 Vitest-Tests im Frontend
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
