<div align="center">

**🇩🇪 Deutsch** · [🇬🇧 English](README.en.md)

<img src="docs/bilder/04_kosmische_zeitachse.png" alt="Gaia Scanner – Milchstraße nach 250 Millionen Jahren im Bahnmodell" width="100%">

# Gaia Scanner

**Die Milchstraße in 3D – aus echten Messungen der ESA-Raumsonde Gaia.**<br>
Eine Full-Stack-Plattform, die Hunderttausende Sterne in Echtzeit auf der GPU bewegt und mit robuster Statistik nach Auffälligkeiten sucht, die auf Technosignaturen hindeuten *könnten* – und zu jedem Treffer automatisch die wahrscheinlichste natürliche Erklärung prüft.

[![Tests](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml/badge.svg)](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml)
![Lizenz](https://img.shields.io/badge/Lizenz-MIT-2ea44f)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-355%20pytest%20%2B%2050%20Vitest-f2a93b)
![Sprachen](https://img.shields.io/badge/UI-Deutsch%20%7C%20English-555)
![galpy](https://img.shields.io/badge/galpy-Bahnintegration-6a5acd)

![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?logo=duckdb&logoColor=black)
![Apache Parquet](https://img.shields.io/badge/Parquet-50ABF1?logo=apacheparquet&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)
![Astropy](https://img.shields.io/badge/Astropy-astroquery-D84315)
![Three.js](https://img.shields.io/badge/Three.js-WebGL2%20%2B%20GLSL-000000?logo=threedotjs&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)

**[▶ Online-Demo – ohne Installation](https://voyeger12.github.io/gaia-scanner/demo/)** · **[Projektseite](https://voyeger12.github.io/gaia-scanner/)** · **[Technischer Deep Dive](#technischer-deep-dive)** · **[Engineering-Log](#engineering-log)** · **[Screenshots](#screenshots)** · **[Installation](#installation)** · **[English version](README.en.md)**

<br><br>

<a href="https://voyeger12.github.io/gaia-scanner/#video"><img src="docs/video/vorschau.webp" alt="Kamerafahrt: 500 Millionen Jahre im Zeitraffer und echte Gaia-DR3-Sterne in Bewegung" width="100%"></a>

**[▶ Ganzes Video ansehen (27 s)](https://voyeger12.github.io/gaia-scanner/#video)** · <sub>Zeitraffer mit der Demo-Galaxie, danach echte Gaia-DR3-Messungen (Teilkatalog)</sub>

</div>

> [!IMPORTANT]
> Ein Treffer bedeutet *„statistisch ungewöhnlich“* – nicht *„unerklärlich“* und schon gar nicht *„außerirdisch“*. Fast jeder Infrarot-Überschuss hat eine natürliche Ursache (Staubscheibe, junger Stern, Hintergrundgalaxie, Messartefakt). Das Werkzeug hilft, Kandidaten **systematisch auszusortieren**.

---

## Auf einen Blick

<table>
<tr>
<td align="center" width="16%"><h3>4,9 Mio.</h3>Sterne gleichzeitig in WebGL, ~150 Bilder/s<br><sub>Lasttest, künstliche Daten</sub></td>
<td align="center" width="16%"><h3>0,34 ms</h3>GPU-Picking pro Mausbewegung<br><sub>CPU vorher: 2,89 ms</sub></td>
<td align="center" width="16%"><h3>±1 Mrd. J.</h3>Zeitreise im Bahnmodell, berechnet im Vertex-Shader</td>
<td align="center" width="16%"><h3>12 642 → 494</h3>HR-Fehlalarme nach Methodenwechsel<br><sub>dieselben 925 734 echten Sterne (DR3)</sub></td>
<td align="center" width="16%"><h3>6 von 7</h3>Dyson-Kandidaten aus der Literatur wiedergefunden<br><sub>Project Hephaistos; meist Hintergrundgalaxien</sub></td>
<td align="center" width="16%"><h3>405</h3>automatische Tests<br><sub>CI: Ubuntu + Windows, mypy, ruff</sub></td>
</tr>
</table>

**Was dahintersteckt, in vier Sätzen:** Eine eigene Daten-Pipeline lädt den Himmel in 192 HEALPix-Kacheln asynchron aus dem ESA-Archiv – abbrechbar, fortsetzbar, mit Gaias Doppelstern-Bahnen und einer eigenen Zuordnung zu AllWISE und 2MASS. Die Kacheln liegen als Parquet-Dateien vor und werden mit DuckDB gefiltert, dedupliziert und deterministisch ausgedünnt. Ein spaltenweises Binärformat bringt die Sterne verlustfrei (19-stellige IDs als 64-Bit-Ganzzahlen) in den Browser, wo eigene GLSL-Shader jede Sternbahn im Epizykel-Modell berechnen. Vier Detektoren mit robuster Statistik markieren Auffälligkeiten, und eine automatische Prüfung mit Gaia-, AllWISE-, 2MASS- und SIMBAD-Daten sortiert Fehlalarme aus. Für einzelne Sterne kommt die Gravitation dazu: numerische Bahnen im Milchstraßen-Potential (galpy, McMillan 2017), die Prüfung, ob zwei Sterne aneinander gebunden sind, und Gaias eigene Doppelstern-Bahnen. Eigene Entdeckungen ermöglicht die **Gruppensuche** (HDBSCAN + Konvergenzpunkt-Methode), die Sternhaufen ohne Vorwissen findet – an echten Daten trifft sie die Raumbewegung der Hyaden und Plejaden auf rund 0,5 km/s –, und alle Aussagen berücksichtigen die **Messfehler** (Monte-Carlo).

---

## Highlights

<table>
<tr>
<td width="50%" valign="top">

**Daten-Engineering**
- Asynchrone TAP/UWS-Aufträge mit serverseitigem Abbruch (`PHASE=ABORT`)
- HEALPix-Kachelung allein über Ganzzahlbereiche der `source_id`
- Gaia DR4 in kleinen Schritten: eine Himmelskachel in rund 3 statt 20 Minuten, mit Doppelstern-Bahnen und Massen
- WISE und 2MASS **selbst** zugeordnet (Ort und Eigenbewegung aus DR4) – auf der Testkachel gleich der offiziellen Zuordnung
- Parquet + DuckDB, Schema-Evolution ohne Neu-Download, atomares Schreiben
- Deterministische SplitMix64-Stichprobe → Level of Detail ohne Duplikate

</td>
<td width="50%" valign="top">

**Grafik & Performance**
- Bahnmodell (Epizykel) identisch in Python, TypeScript **und GLSL**
- GPU-Color-Picking: konstanter Aufwand statt O(N) auf der CPU
- Belichtungsautomatik + Khronos-PBR-Neutral-Tone-Mapping
- Marker-Durchgang, der sich die GPU-Puffer mit den Sternen teilt
- Kamera-Anker für ruhige Videos über Millionen Jahre

</td>
</tr>
<tr>
<td width="50%" valign="top">

**Wissenschaftliche Methodik**
- **Gruppensuche ohne Vorwissen:** HDBSCAN in Ort + Querbewegung, dann Konvergenzpunkt-Methode für perspektivisch richtige Mitglieder; Kontrast- und Zufallskontrolle
- **Detektoren vermessen (Injection-Recovery, `scanner/validierung.py`):** künstliche Auffälligkeiten bekannter Stärke in echte Sterne einbauen und messen, ab welcher Stärke jeder Detektor anschlägt – plus seine Grundrate und eine **Empfindlichkeitskarte** nach Entfernung × Sternfarbe
- **Wie viele Treffer wären reiner Zufall?** Jede Auswertung schätzt die erwarteten Fehlalarme (gespiegelte Verteilung, Poisson, Monte-Carlo) und gibt **jedem Treffer eine Wahrscheinlichkeit**
- **Gegen Bekanntes geprüft:** Goldstandard aus der Literatur (Trümmerscheiben, Halo-Sterne, Gegenproben), Hipparcos–Gaia-Bewegungsanomalie, Haufen-Katalog von Hunt & Reffert (2023)
- **Lichtkurven aus Gaia DR4:** Suche nach Helligkeits-Einbrüchen je Stern; ein Einbruch zählt nur, wenn die Farbkanäle BP und RP ihn bestätigen – 20 von 20 bekannten Bedeckungssystemen erkannt, kein falscher Einbruch bei 60 ruhigen Sternen
- **Gegen veröffentlichte Infrarot-Listen gemessen:** 6 der 7 Kandidaten von Project Hephaistos (Suazo et al. 2024) und 31 ± 4 % der auswertbaren Sterne von Cotten & Song (2016)
- **Hintergrundgalaxien gezählt statt geschätzt:** Wie viele Infrarot-Treffer sind nur Galaxien, die zufällig hinter einem Stern liegen? Eigene Zählung in AllWISE, mit Fehlerangabe, gegen eine Simulation geprüft
- **Entfernungen mit Vorwissen** (Bailer-Jones) statt Kehrwert der Parallaxe, auch in den Monte-Carlo-Ziehungen
- **Verdunkelungs-Test:** tiefer als *jede* Hauptreihe, die Metallgehalt und Alter erlauben (PARSEC-Isochronen)
- **Gemeinsame Fehlalarm-Kontrolle** über alle Detektoren (Benjamini-Hochberg) und Gaias Auswahlfunktion für Anteile
- **Infrarot mit Messfehlern:** gleitende Erwartung je Farbe, echte Streuung und eigener WISE/2MASS-Fehler getrennt bewertet; Farbgüte nach Riello et al. (2021) für das HR-Diagramm
- **Messfehler per Monte-Carlo:** Ziehungen mit Gaias Fehlern *und* Korrelationen → „94 % Mitbeweger“, Bahnfächer
- Radialgeschwindigkeiten aus **APOGEE DR17 / GALAH DR3** (exakte Gaia-Nummern, Nullpunkt gegen Gaia gemessen)
- Numerische Bahnen mit **galpy** im Potential McMillan (2017), Einordnung nach Bensby et al. (2014)
- Gebunden-Prüfung weiter Doppelsterne (El-Badry et al. 2021) mit Perspektiven-Korrektur
- HR-Ausreißer über **Seltenheit** im Diagramm (k-d-Baum) statt σ-Abstand – 25× weniger Treffer
- Parallaxen-Nullpunkt **je Stern** (aus DR4) und Staub aus der **3D-Staubkarte** von Edenhofer et al. (2024)
- Störquellen herausgefiltert: aufgelöste Doppelbilder (je Helligkeit und Beobachtungszahl verglichen), verschmolzene WISE-Quellen
- Positionsabgleich mit Eigenbewegungs-Rückrechnung (TESS, J2000)
- Falsch-Positiv-Prüfung: zwei gebündelte ADQL-Abfragen + SIMBAD
- Infrarot über Ks − W3 (2MASS), unabhängig von W1-Messfehlern
- Feste Urteils-Rangfolge, ehrlich „unvollständig“, wenn Daten fehlen

</td>
<td width="50%" valign="top">

**Qualität & Betrieb**
- 355 pytest- + 50 Vitest-Tests, u. a. simuliertes Archiv und Bahnen Python ↔ TypeScript auf < 1 cm; Typprüfung mit mypy
- **Nachvollziehbar:** jeder Bericht und Export nennt Code-Stand (git), Fingerabdruck der Einstellungen und Datenstand
- **[Online-Demo](https://voyeger12.github.io/gaia-scanner/demo/)** auf GitHub Pages: dieselbe Oberfläche ohne Server, 150 000 echte Sterne (noch Gaia DR3; die DR4-Fassung folgt, sobald genug Himmelskacheln geladen sind)
- **Zweisprachig (Deutsch/Englisch):** 578 Oberflächen-Texte, Server antwortet in der Sprache der Anfrage
- CI-Matrix Ubuntu/Windows × Python 3.10/3.12 + Frontend-Build
- Verlustfreie 64-Bit-IDs mit Regressionstest über die ganze Kette
- Zugangsdaten nur lokal, Passwort nie geloggt (per Test geprüft)
- Ein-Klick-Start, gebaute Oberfläche liegt bei (kein Node.js nötig)

</td>
</tr>
</table>

---

## Architektur

```mermaid
flowchart LR
  subgraph Quellen["Öffentliche Datenquellen"]
    GA["ESA Gaia-Archiv · TAP/ADQL<br/>Gaia DR4, Bailer-Jones"]
    IR["IRSA (Caltech) · TAP<br/>AllWISE, 2MASS"]
    EX["NASA Exoplanet Archive<br/>Planeten + TESS-TOIs"]
    VZ["VizieR · SIMBAD/Sesame"]
  end
  subgraph Domaene["scanner/ – Domäne (kein HTTP)"]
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
  subgraph Browser["Browser – TypeScript / WebGL2"]
    GL["karte.ts · GLSL<br/>Bahnmodell auf der GPU"]
    PK["picking.ts · belichtung.ts · kamera.ts"]
  end
  GA & IR & EX & VZ --> AR --> KA --> DE --> KA
  PH --> KA
  KA --> GD --> BI -- "BigInt64 / Float32" --> GL
  GD --> PL
  GL <--> PK
```

**Prinzipien:** Netzwerk im Betrieb nur in `archiv.py` (drei einmalige Hilfsprogramme laden ihre Tabellen selbst) · Rechnungen in `physik.py` (dazu `haufen.py` für die Gruppensuche, `spektren.py` für Radialgeschwindigkeiten) – nie im Web-Teil · alle Schwellen und Tabellennamen in `config.toml` · ein ausfallender Detektor oder Katalog stoppt nie den Rest · Gaia-IDs werden nie über Kommazahlen geführt.

---

## Technischer Deep Dive

<details open>
<summary><b>1 · Systemarchitektur &amp; Daten-Pipeline</b> — TAP/UWS, Crossmatch, HEALPix, Parquet/DuckDB, Binärtransport</summary>

<br>

- **Strikte Trennung der Zuständigkeiten.** `scanner/` enthält die reine Domänenlogik, `webapp/server.py` übersetzt nur zwischen HTTP und Dienst-Schicht, das Frontend spricht ausschließlich über `api.ts` mit dem Server. Datenquelle ist Gaia DR4 (`config.toml`); für alte DR3-Kacheln nennt `config_dr3.toml` nur die Abweichungen.
- **Asynchrone TAP/ADQL-Aufträge mit echtem Abbruch.** Kacheln laufen als UWS-Hintergrundaufträge (`launch_job_async(background=True)`), die alle 5 s abgefragt werden; „Anhalten“ schickt `PHASE=ABORT` an das Archiv – Wirkung in Sekunden statt nach bis zu 30 Minuten. HTTP 429 (Warteschlange voll) → **Pause statt Wiederholung**, um die gemeinsame Warteschlange nicht zu verstopfen; nach 45 Minuten geht es von selbst weiter. Kurze Serverfehler (500/503) werden zweimal nach einer Pause wiederholt, fehlgeschlagene Kacheln in weiteren Durchgängen nachgeholt – „vollständig“ steht erst da, wenn wirklich alle da sind. HTTP 401 „Credentials expiration“ → Sitzungs-Cookie verwerfen, **genau ein** neuer Versuch.
- **Eine Kachel in kleinen Schritten** (`scanner/kachel_dr4.py`). Eine einzige große Abfrage über sieben Tabellen brauchte rund 20 Minuten je Kachel. Einzeln gefragt sind es rund 3 Minuten:

  | Schritt | Quelle | Ergebnis |
  |---|---|---|
  | **Gaia-Werte** | `gaiadr4.gaia_source` | Ort, Parallaxe, Bewegung, Helligkeiten, Sternwerte |
  | **Vergessene Doppelsterne** | `gaiadr4.nss_two_body_orbit`, `nss_acceleration_astro` | Sterne, deren Parallaxe in der Haupttabelle fehlt (bekannter DR4-Fehler) |
  | **Infrarot** | AllWISE und 2MASS direkt beim Archiv IRSA (Caltech) | W1–W4, J, H, Ks mit Qualität und Abstand zum nächsten Nachbarn |
  | **Bahnen und Massen** | `nss_two_body_orbit`, `nss_acceleration_astro`, `nss_masses` | Umlaufzeit, Exzentrizität, Masse beider Sterne |
  | **Alte Nummer** | `gaiadr4.dr3_neighbourhood` | nur zum Nachschlagen in Katalogen, die DR4 noch nicht kennen; fällt der Schritt aus, bleibt die Kachel gültig |

- **WISE und 2MASS selbst zugeordnet** (`scanner/infrarot_abgleich.py`). Für DR4 gibt es keine fertige Zuordnung. Jeder Stern wird mit seiner Eigenbewegung an den Ort zurückgerechnet, an dem der Katalog ihn gesehen hat (WISE 2010, 2MASS 1997–2001, je Quelle mit dem Aufnahmetag); dort zählt die nächste Quelle bis 1,5″. Gegenprobe an einer Kachel mit der offiziellen ESA-Zuordnung für DR3: WISE **14 391 von 14 392** gleich, 2MASS **15 151 von 15 151** – und 1 333 bzw. 712 Sterne bekamen zusätzlich Werte.
  Die DR4-Qualitätsbedingung wurde empirisch bestimmt: ohne sie **137 397** „Sterne“ innerhalb 10 pc (in DR3 315), weil viele Quellen in dichten Feldern die Astrometrie eines Nachbarn übernehmen. Verlangt wird `winning_source_id_astro = source_id` und `unreliable_astrometry = 'False'` **oder** eine Doppelstern-Lösung (`astrometry_origin LIKE 'nss_%'`) – bei diesen Sternen ist das Flag leer, und eine einfache Abfrage verliert sie alle.
- **DR4 als einzige Datenquelle.** DR4 misst Parallaxen 1,5-mal und Eigenbewegungen 3-mal genauer als DR3 (gemessen an 2 370 gemeinsamen Sternen näher als 125 pc). Grenzwerte aus DR3 gelten nicht ungeprüft weiter: Die Farbgüte C\* kommt aus der offiziellen DR4-Eichung, der Parallaxen-Nullpunkt je Stern von Gaia selbst (`tentative_parallax_bias`), und die Bild-Unrundheit `ipd_gof_harmonic_amplitude` wird je Helligkeit und Beobachtungszahl verglichen. Eine feste Grenze taugt in DR4 nicht: Über 0,3 lagen bei G = 11,5–12 **34 %** völlig ruhiger Sterne, bei G > 19 nur 1 % (283 734 Sterne). Auch Gaias Metallgehalt aus den Farbspektren wurde geprüft: Verglichen mit APOGEE an 29 381 Sternen meldet er metallarme Sterne oft als normal. Er darf die Metall-Grenze des Verdunkelungs-Tests darum nur senken, nie anheben.
- **HEALPix-Partitionierung über die `source_id`.** Gaia kodiert die Himmelsposition in der ID: `source_id // 2^35` ist der HEALPix-Index auf Stufe 12. Eine Kachel auf Stufe 2 (192 = 12·4²) ist deshalb ein reiner Ganzzahlbereich
  `source_id BETWEEN k·4¹⁰·2³⁵ AND (k+1)·4¹⁰·2³⁵ − 1` – keine sphärischen Polygon-Abfragen, keine Überlappung, beliebig unterbrech- und fortsetzbar (Abdeckung lückenlos getestet).
- **Verteilte Lade-Reihenfolge.** Die Kacheln werden quer über den Himmel geladen (Grundfelder im Wechsel Nord/Äquator/Süd, Teilfelder über umgedrehte Basis-4-Ziffern): Schon nach 12 von 192 Kacheln ist jedes HEALPix-Grundfeld vertreten, und die Detektor-Statistik stützt sich früh auf den ganzen Himmel.
- **Lokaler Katalog: Parquet + DuckDB.** Eine Parquet-Datei pro Kachel; DuckDB fragt sie direkt per `read_parquet(…, union_by_name = true)` ab. Sterne aus mehreren Schichten werden per `QUALIFY row_number() OVER (PARTITION BY source_id ORDER BY <Priorität>) = 1` dedupliziert. **Schema-Evolution:** Spalten, die alte Kacheln noch nicht haben (z. B. 2MASS), ergänzt die View als typisierte `NULL`. Schreiben atomar (temporäre Datei + `replace`), Statistik-Cache über einen Datei-Fingerabdruck.
- **Deterministische Stichprobe & Level of Detail.** Jeder Stern bekommt beim Einlesen einen festen Pseudo-Zufallswert aus seiner ID (**SplitMix64**, vektorisiert in NumPy). Übersicht = `ORDER BY zufall LIMIT N` (gleichmäßig, reproduzierbar); beim Hineinzoomen werden in einer Box um das Blickziel genau die Sterne mit `zufall > Grenze` nachgeladen – ohne Duplikate oder Lücken. **Ohne Sternlimit:** Die Übersicht zeigt alle geladenen Sterne (Lasttest mit 4,87 Mio. auf dem Entwicklungsrechner: 5 s Ladezeit, ~150 Bilder/s, Browser-Speicher unter 2,7 GB von 4,4 GB). Auf schwächeren Rechnern lässt sich `max_punkte_global` setzen – dann greift Stichprobe + Nachladen.
- **Binärer Transport.** `[u32 Kopflänge][JSON-Kopf][Spalten, 8-Byte-ausgerichtet]` mit `f4/i8/u1/i4`; der Browser legt `Float32Array`/`BigInt64Array`/`Uint8Array` direkt auf den Puffer. 4,87 Mio. Sterne sind 248 MB und in 2,1 s vom Server geliefert – bewusst ohne GZip, das lokal länger rechnen würde als das Senden dauert. 19-stellige IDs bleiben **verlustfrei** (JavaScript-Zahlen sind ab 2⁵³ ungenau).
- **Inkrementelle Auswertung.** Die Detektoren laufen nach jeder neuen Kachel (einstellbar) und beim Anhalten (388 750 Sterne in ~1,5 s); die Oberfläche kennzeichnet das als „Zwischenstand“, weil sich die Vergleichsstatistik mit mehr Daten noch verschiebt.

</details>

<details>
<summary><b>2 · Astrometrische &amp; kinematische Engine</b> — Koordinaten, Epizykel-Bahnen, Epochen-Korrektur</summary>

<br>

- **Vektorisierte Koordinatentransformation** (`scanner/physik.py`, NumPy): ICRS-Position (α, δ), Parallaxe ϖ, Eigenbewegung (μα\*, μδ) und Radialgeschwindigkeit → heliozentrisch kartesisch (X, Y, Z) und Raumgeschwindigkeit (U, V, W) über die ICRS→galaktisch-Rotationsmatrix; v_tan = 4,74047 · μ · d. Galaktozentrischer Rahmen: R₀ = 8 178 pc (GRAVITY 2019), z⊙ = 20,8 pc (Bennett & Bovy 2019), Sgr A\* bei l = 359,944°, b = −0,046°.
- **Parallaxen-Nullpunkt je Stern.** Gaia misst Parallaxen einen Hauch zu klein; wie viel, hängt von Helligkeit, Farbe und Himmelsort ab. DR4 liefert den Wert je Stern mit (`tentative_parallax_bias`, Lindegren et al. 2026); fehlt er, gilt der Median von −0,056 mas (gemessen an 2 987 nahen Sternen). Korrigiert wird vor jeder Entfernungsrechnung: ϖ_korr = ϖ − ϖ₀. Der Rohwert bleibt gespeichert, der angewandte Nullpunkt steht je Stern im Katalog. Für alte DR3-Kacheln gilt weiter die Formel von Lindegren et al. (2021) aus dem Paket `gaiadr3-zeropoint`.
- **Staub aus einer 3D-Karte (Edenhofer et al. 2024).** `python -m scanner.staubkarte` lädt einmalig nur den nötigen Teil der Karte (HTTP-Range-Abfragen in die große FITS-Datei, bis 260 pc, verkleinert auf HEALPix nside 128, ~165 MB) und rechnet sie in die aufsummierte Staubmenge je Richtung und Entfernung um. Umrechnung in A_G = 2,740 · E und E(BP−RP) = 1,339 · E nach Casagrande & VandenBerg (2018) – diese Faktoren sind auf etwa ±30 % unsicher. Warum nicht mehr GSP-Phot? Für nahe Sterne schätzt Gaias eigene Analyse den Staub systematisch zu hoch (Andrae et al. 2023): in unserer Umgebung im Median A_G ≈ 0,4–0,5 mag, die Karte zeigt in der staubarmen „Lokalen Blase“ 0,02–0,07 mag. Ohne erzeugte Karte wird automatisch GSP-Phot genommen.
- **Analytisches Bahnmodell (Epizykel-Näherung, Binney & Tremaine).** Je Stern: Drehimpuls L_z, Führungszentrum R_g aus R_g · v_c(R_g) = |L_z| mit leicht fallender Rotationskurve v_c(R) = 236,3 km/s − 1,7 km/s/kpc · (R − R₀) (Eilers et al. 2019), Ω = v_c / R_g, Epizykelfrequenz κ² = 2Ω²(1 + dln v_c / dln R), Amplituden a = R − R_g und b = v_R / κ, tangentiale Auslenkung mit γ = 2Ω/κ, vertikale Frequenz ν(R) = ν⊙ · exp(−(R_g − R₀) / 2h_R). Stabilitäts-Rückfall auf Kreisbahnen bei großen Amplituden oder R_g < 1 kpc. Sonnenbewegung in sich stimmig: 248,5 km/s in Drehrichtung aus der Eigenbewegung von Sgr A\* (Reid & Brunthaler 2020) = v_c + 12,2 km/s Eigenbewegung (Schönrich et al. 2010). Die vertikale Schwingung läuft um die **wahre Mittelebene** (durch Sgr A\*, z⊙ unter der Sonne, ~0,1° gegen b = 0 gekippt). Tests prüfen Invarianten: Position bei t = 0 exakt, Kreisbahnen bleiben Kreise, Sonnenumlauf ≈ 225 Mio. Jahre, Exzentrizität der Sonnenbahn ≈ 0,06, vertikale Periode ≈ 85 Mio. Jahre, und dass TypeScript dieselben Bahnen liefert wie Python (Abweichung < 1 cm nach 333 Mio. Jahren).
- **Dieselben Formeln auf drei Ebenen:** Python (Referenz + Tests), TypeScript (Bahnparameter beim Laden) und **GLSL** (Position je Stern und Bild im Vertex-Shader).
- **Numerische Bahnintegration für einzelne Sterne** (`physik.integriere_bahn`): Die schnelle Epizykel-Näherung bewegt Millionen Sterne gleichzeitig; für die *genaue* Bahn eines Sterns integriert [galpy](https://www.galpy.org) (Bovy 2015) die Bewegungsgleichung im Massenmodell von McMillan (2017) – Scheiben, Bulge, Gas, dunkler Halo. Ergebnis in Kartenkoordinaten (Ruhesystem der Milchstraße, sonnenzentriert), geprüft gegen eine unabhängige astropy-Transformation (Abweichung bei t = 0: 10⁻¹² pc). Läuft im Hintergrund mit Zwischenspeicher, mit galpys C-Integrator (`dop853_c`); gegen den Python-Integrator `odeint` geprüft: über ±500 Mio. Jahre höchstens 0,02 pc Unterschied, Bahnkennzahlen gleich auf 5 Stellen.
- **Kinematische Population** (Bensby et al. 2014): Wahrscheinlichkeit für dünne Scheibe, dicke Scheibe, Halo und Hercules-Strom aus der 3D-Geschwindigkeit gegen den lokalen Ruhestandard.
- **Gravitativ gebunden?** (`physik.gebunden_pruefung`, nach El-Badry et al. 2021): gleiche Parallaxe (3σ), Tempo-Unterschied quer zur Blickrichtung bei *gemeinsamer* Entfernung kleiner als die Fluchtgeschwindigkeit √(2GM/s), Abstand innerhalb des Gezeitenradius (Jiang & Tremaine 2010). Die **Perspektive** wird herausgerechnet: Zwei Sterne mit identischer 3D-Bewegung zeigen 1° auseinander verschiedene Eigenbewegungen – naiv wären das 0,6 km/s, fast fünfmal die Fluchtgeschwindigkeit (Test). Massen grob aus M_G (Pecaut & Mamajek 2013).
- **Crossmatch mit Epochen-Korrektur (TESS).** Die TOI-Tabelle hat keine Gaia-ID. Die Gaia-Position (Epoche 2017,5) wird mit der Eigenbewegung auf J2000 zurückgerechnet (μα\* korrekt durch cos δ geteilt) und per Haversine-Abstand (numerisch stabil, mit Deklinations-Vorfilter) innerhalb 2″ zugeordnet. Ohne Korrektur läge ein Stern mit 1″/Jahr nach 17,5 Jahren 17,5″ daneben – als Test festgehalten.

</details>

<details>
<summary><b>3 · Anomalie-Detektion &amp; Verifikation</b> — robuste Statistik, vier Detektoren, automatische Falsch-Positiv-Prüfung</summary>

<br>

**Vier unabhängige Detektoren** (`scanner/detektoren.py`) – Ergebnis als Bitmaske je Stern, Mehrfachtreffer separat. Vergleichswerte als robuste z-Werte: **z = (x − Median) / (1,4826 · MAD)** je BP−RP-Farbklasse (0,25 mag, mindestens 20 Sterne) – Ausreißer verschieben die Referenz nicht, obwohl genau sie gesucht werden.

| Detektor | Kriterium | Wahrscheinlichste natürliche Erklärung |
|---|---|---|
| **Infrarot-Überschuss** | **Ks−W3 / Ks−W4** (2MASS, unabhängig vom oft verfälschten W1) > 5σ über Sternen gleicher staubfreier Farbe; Sterne ohne gutes Ks über W1−W3/W1−W4, jede Gruppe mit eigener Statistik. Erwartung **gleitend** über die Farbe (laufender Median über 401 Sterne), bewertet gegen die echte Streuung *plus* den eigenen WISE/2MASS-Messfehler des Sterns. Nur `ph_qual` A/B, `cc_flags` = 0, ungesättigt; ausgeschlossen, wenn die WISE-Quelle mehrere Gaia-Partner hat, > 1,5″ entfernt liegt, ausgedehnt ist oder der nächste 2MASS-Nachbar näher als 6″ steht (angelehnt an *Project Hephaistos*, Suazo et al. 2024) | Staub-/Trümmerscheibe, junger Stern, Hintergrundgalaxie im unscharfen WISE-Bild |
| **Unsichtbarer Begleiter** | RUWE über max(1,4; Median + 5σ) **je Helligkeitsklasse** (helle Sterne streuen auch als Einzelsterne stärker); nur Sterne, die nicht über der Hauptreihe stehen (sonst leuchtet der Begleiter sichtbar mit); aufgelöste Doppelbilder ausgeschlossen (`ipd_frac_multi_peak` > 10 %, `ipd_gof_harmonic_amplitude` über der 99-%-Grenze vergleichbarer ruhiger Sterne). Hat Gaia selbst eine Doppelstern-Bahn bestimmt, gibt es keinen RUWE mehr – diese Sterne werden direkt gemeldet. Dazu die grobe **Wackel-Amplitude** δθ ≈ σ_AL(G) · √(RUWE² − 1) in mas und AE (nach Belokurov et al. 2020) und, wo Gaia die Massen bestimmt hat (`nss_masses`), die **Art des Begleiters**: Planet, Brauner Zwerg, Stern, oder „schwer, aber dunkel“ – dann meist ein Weißer Zwerg. Gezählt wird vorsichtig die Untergrenze der Masse | Doppelstern, Brauner Zwerg, großer Planet |
| **Schnellläufer** | Tempo **gegen den lokalen Ruhestandard** > 200 km/s (> 500: extrem); mit Radialgeschwindigkeit voll 3D, sonst nur quer (Untergrenze) | Halo-Stern, aus Doppelsystem geschleudert |
| **HR-Sonderling** | **Seltenheit im Farben-Helligkeits-Diagramm** (staubfrei): weniger als 3 von einer Million Sternen in einer Ellipse von ±0,08 mag Farbe / ±0,3 mag Helligkeit (k-d-Baum, `scipy`) – Riesenast, Doppelstern-Band und Weiße Zwerge sind dicht besetzt und zählen nicht. Sterne mit verfälschter BP−RP-Farbe (Farbgüte C\* nach Riello et al. 2021, > 3σ) zählen weder als Kandidat noch als Vergleich | Unterzwerg, unaufgelöster Doppelstern, fehlerhafte Parallaxe |

**Qualitätsfilter für Fehlmessungen.** In DR4 sortiert schon die Abfrage unzuverlässige Astrometrie aus (siehe Abschnitt 1). Für DR3 gab es dafür den Vertrauenswert `fidelity_v2` (Rybizki et al. 2022, `external.gaiaedr3_spurious`): Unter 0,5 wurde ein Stern grau gekennzeichnet und zählte nicht mit. Wie nötig so ein Filter ist, zeigte eine DR3-Kachel Richtung Milchstraßenzentrum:

| | vor dem Filter | glaubwürdiger Rest | übrige Kacheln |
|---|---:|---:|---:|
| Sterne in der Kachel | 83 133 | **20 810** | ~18 200 |
| RUWE (Median) | 1,58 | 1,02 | 1,03 |
| „HR-Sonderlinge“ | 30 % | **2,6 %** | 2 % |

62 323 Sterne (75 %) waren Scheinnachbarn – nach dem Filter verhält sich die Kachel wie alle anderen.

**Bessere Detektoren – Vorher/Nachher auf denselben 925 734 echten Sternen** (Gaia DR3, gemessen vor der Umstellung auf DR4):

| Detektor | vorher | nachher | Änderung |
|---|---:|---:|---|
| HR-Sonderling | 12 642 (1,37 %) | **494** (0,05 %) | Dichte statt σ-Abstand: bekannte Gruppen (Doppelstern-Band, Riesen, Unterzwerge) zählen nicht mehr |
| Unsichtbarer Begleiter | 105 340 (11,4 %) | **89 403** (9,7 %) | Schwelle je Helligkeit |
| Infrarot-Überschuss | 6 490 | 7 697 | 4 609 jetzt über Ks verglichen (unabhängig von W1) |
| Schnellläufer | 2 413 | 2 540 | gegen den LSR; 1 072 mit voller 3D-Geschwindigkeit |

**Stern-Werkzeuge zum Entdecken**

- **Gruppen finden (Sternhaufen & Bewegungsgruppen, `scanner/haufen.py`):** Sucht im Umkreis eines Sterns ohne Vorwissen nach Sternen, die nah beieinander stehen *und* sich gleich bewegen. Stufe 1: [HDBSCAN](https://scikit-learn.org/stable/modules/clustering.html#hdbscan) (Campello et al. 2013) in Ort + Querbewegung – dasselbe Verfahren wie die Haufen-Durchmusterung von Hunt & Reffert (2023). Stufe 2: Für jeden Kandidaten die gemeinsame 3D-Bewegung per **Konvergenzpunkt-Methode** (aus den Querbewegungen allein, weil die Blickrichtungen verschieden sind) und damit perspektivisch richtige Mitglieder. Zwei ehrliche Kontrollen: **Kontrast** (so viel mehr Sterne mit dieser Bewegung, als bei der Dichte dort zu erwarten) und eine **Kontrollprobe mit vertauschten Bewegungen**. Funde werden mit Hunt & Reffert (2023) abgeglichen – „nicht im Katalog“ heißt ausdrücklich *nicht* „neu entdeckt“.

  | Haufen (gemessen an DR3) | Mitglieder | Raumbewegung U, V, W (km/s) | Literatur (gerundet) | Kontrollprobe |
  |---|---:|---|---|---:|
  | Hyaden | 199 | −42,0 · −19,0 · −1,2 | ≈ −42 · −19 · −1 | 0 |
  | Plejaden | 1 166 | −6,8 · −28,2 · −14,2 | ≈ −7 · −28 · −14 | 0 |
  | Coma Berenices (Umgebung) | 43 | −1,5 · −5,3 · −0,8 | ≈ −2 · −5 · −1 | 0 |
- **Messfehler (Monte-Carlo):** Statt so zu rechnen, als wären die Messwerte exakt, werden je Stern viele mögliche wahre Werte gezogen – mit Gaias Fehlern *und* den Korrelationen zwischen Parallaxe und Eigenbewegung. Mitbeweger bekommen eine Wahrscheinlichkeit („94 % bewegt sich mit“, 200 Ziehungen), gebundene Paare ebenso; die Bahn wird zum **Bahnfächer** aus 200 Bahnen (~8 s) mit Spannweiten (16.–84. Perzentil); die Karte zeigt 50 davon. Die Fehlerspalten werden für ältere Kacheln automatisch nachgeladen.
- **Radialgeschwindigkeiten aus Spektroskopie (`scanner/spektren.py`):** APOGEE DR17 und GALAH DR3 füllen Lücken, wo Gaia keinen (oder einen ungenaueren) Wert hat – Zuordnung exakt über die Gaia-Nummer, Nullpunkt-Versatz gegen Gaia gemessen und abgezogen (+0,30 bzw. −0,17 km/s aus 32 561 bzw. 9 870 Vergleichssternen). Die 3D-Bewegung wird dafür nicht neu gerechnet: Der fehlende Anteil zeigt genau in Blickrichtung, `v_neu = v_alt + RV · r̂` direkt in der DuckDB-Sicht. Ehrliche Bilanz: +2 850 Sterne (die nahen, lichtschwachen Zwerge hat keine große Durchmusterung gemessen; die *Survey of Surveys* mit LAMOST brächte nur ~1 % mehr bei 660 MB Download).
- **Genaue Bahn (galpy):** Knopf „Bahn berechnen“ integriert die Bahn des Sterns über ±500 Mio. Jahre numerisch mit [galpy](https://www.galpy.org) (Bovy 2015) im Massenmodell der Milchstraße von McMillan (2017) – Perizentrum, Apozentrum, maximale Höhe, Exzentrizität, Umlaufzeit, Bahn als Linie in der Karte und Position zur gewählten Zeit. Dazu die Zugehörigkeit zu dünner Scheibe, dicker Scheibe, Halo oder Hercules-Strom nach Bensby et al. (2014). Hyaden-Stern HD 25825: 7,3–8,9 kpc, e = 0,10, 98,8 % dünne Scheibe. Rechnung im Hintergrund mit Zwischenspeicher (< 0,1 s je Bahn).
- **Gravitativ gebunden?** Jeder Mitbeweger wird wie bei El-Badry et al. (2021) geprüft: gleiche Parallaxe (3σ), Tempo-Unterschied quer zur Blickrichtung (bei gemeinsamer Entfernung, mit Perspektiven-Korrektur) kleiner als die Fluchtgeschwindigkeit √(2GM/s) mit Massen aus der Helligkeit (Pecaut & Mamajek 2013), Abstand innerhalb des Gezeitenradius. Gegenprobe GJ 338 A/B: 103 AE, 2,85 km/s < 4,5 km/s → gebunden.
- **Mitbeweger:** Sterne im Umkreis mit (fast) gleicher Geschwindigkeit – mit Perspektiv-Korrektur, wenn die Radialgeschwindigkeit fehlt („Kandidat“ statt „bestätigt“), und einer **Kontrollprobe**, wie viele Treffer durch Zufall zu erwarten wären. Gemessen an DR3: zum Hyaden-Stern HD 25825 **132 Mitbeweger bei ~1,3 zufällig erwarteten** – die Hyaden, per Klick wiedergefunden.
- **Lasso:** Gruppe in der 3D-Karte umkreisen (331 000 Sterne in ~0,5 s), Hervorhebung im HR-Diagramm, Kennzahlen, CSV-Export, Übernahme in die Prüfliste.
- **Freies Einfärben:** Farbe und Größe nach Entfernung, Tempo, Leuchtkraft, Farbindex, Infrarot (W1−W3), Höhe, RUWE oder Vertrauen; Skala über das 2.–98. Perzentil.
- **Fokus-Lupe** (zuschaltbar, Taste F): Sterne rund um den Zeiger werden direkt im Vertex-Shader hervorgehoben; in dichten Feldern nur eine feste Auswahl. Standard bleibt der Einzelklick.

**Wie gut sind die Detektoren? – Injection-Recovery** (`python -m scanner.validierung --karte`)

In echte Sterne wird eine künstliche Auffälligkeit bekannter Stärke eingebaut, dann laufen die Detektoren ganz normal. Der wiedergefundene Anteil zeigt die Empfindlichkeit, die Trefferquote ohne Einschleusung die Grundrate. Gemessen am 15.12.2026 an 400 000 Sternen aus 27 von 192 **Gaia-DR4**-Kacheln, 1 000 Testfälle je Stärke (Zählfehler je Quote höchstens ±1,6 Prozentpunkte):

| Detektor | Grundrate | 50 % gefunden ab | was die Messung gezeigt hat |
|---|---:|---|---|
| Schnellläufer | 0,49 ± 0,01 % | +193 ± 1 km/s Querbewegung | verhält sich wie konstruiert (Schwelle 200 km/s gegen den LSR); bei +250 km/s ab 50 pc 92–98 % in jeder Entfernung und Farbe |
| Unsichtbare Begleiter | 4,21 ± 0,03 % | RUWE zwischen 1,4 und 1,6 | ab RUWE 1,6 werden 89–91 % gefunden. Mehr geht nicht: Beim Rest deutet die Bildanalyse auf zwei aufgelöste Sterne, die bewusst nicht gemeldet werden |
| Infrarot-Überschuss | 0,365 ± 0,010 % | 0,90 ± 0,04 mag | empfindlich für heiße und sonnenähnliche Sterne (0,5 mag ab 50 pc: 56–82 %), kaum für späte M-Zwerge (2–4 %) – deren W3-Messung ist zu verrauscht |
| HR-Sonderlinge | 0,052 ± 0,004 % | 2,39 ± 0,03 mag zu dunkel (3 mag: **79 %**) | sonnenähnliche Sterne 2 mag zu dunkel: 78–85 %; späte M-Zwerge jenseits von 200 pc nur 7 % |

**Vom blinden Fleck zum Verdunkelungs-Test:** Der Dichte-Vergleich allein fand eingeschleuste „zu dunkle“ Sterne kaum (3 mag: 5 %): 2–3 mag unter der Hauptreihe stehen im Median 78–152 andere Sterne, er meldet aber nur fast einsame Stellen. Das zweite Kriterium fragt deshalb physikalisch: Steht der Stern tiefer als *jede* Hauptreihe, die Metallgehalt und Alter erlauben (PARSEC-Isochronen, Metall-Untergrenze je nach Bewegung des Sterns)? Zusammen mit einer sauberen Stichprobe nach Gaia Collaboration, Babusiaux et al. (2018) stieg die Quote bei 3 mag von 5 % auf **78 %** (an DR3; an DR4 gemessen: 79 %) – bei weniger Treffern insgesamt (312 statt 633). **Verbliebene Grenze:** Für späte M-Zwerge jenseits von 150 pc bleibt der Detektor schwach (2 mag an DR4: 7–15 %).

**Empfindlichkeitskarte** (`--karte`): dieselbe Messung nach Entfernung × Sternfarbe, als Tabelle in `daten/validierung.json` und in der App unter *Ebenen → Wie gut sind die Detektoren?*.

**Wie viele Treffer wären reiner Zufall?** Jede Auswertung schätzt, wie viele Treffer ohne echte Auffälligkeit zu erwarten wären, und zeigt das neben der Trefferzahl. Infrarot und RUWE: die Verteilung wird am Median gespiegelt – was auf der „falschen“ Seite über der Schwelle liegt, ist Rauschen. Schnellläufer: Monte-Carlo mit Gaias Messfehlern. HR: Poisson-Wahrscheinlichkeit, bei der Dichte der weiteren Umgebung zufällig so wenige Nachbarn zu haben. Auswertung von 510 464 DR4-Sternen (27 von 192 Kacheln):

| Detektor | Treffer | zufällig erwartet | Einordnung |
|---|---:|---:|---|
| Unsichtbare Begleiter | 21 419 | 7 | 18 073 davon sind Gaias eigene Doppelstern-Lösungen. Wo Gaia Massen nennt: 10 638 Sterne, 251 Braune Zwerge, 90 Planeten, 274 „schwer, aber dunkel“ (meist Weiße Zwerge). Zwei Begleiter wären schwerer als jeder Weiße Zwerg – solche Lösungen erweisen sich oft als falsch |
| Infrarot-Überschuss | 1 855 | 56 durch Rauschen, dazu **103 ± 14** durch Hintergrundgalaxien | siehe unten |
| Schnellläufer | 2 512 | 25 | Messfehler spielen kaum eine Rolle |
| HR-Sonderlinge | 228 | 140 | bei den „seltenen“ Stellen ist ein großer Teil erwartbarer Zufall; beim Verdunkelungs-Test wären rechnerisch 0,1 zu erwarten |

**Wie viele Infrarot-Treffer sind nur Galaxien dahinter?** (`scanner/hintergrund.py`) WISE sieht unscharf. Liegt eine ferne, staubige Galaxie im selben Bildpunkt, zählt ihr Licht zum Stern. Für jeden Treffer wird ausgerechnet, wie hell sie sein müsste und wie oft so eine zufällig nah genug steht. Für einen einzelnen Stern ist das selten (bei drei von vier Treffern unter 0,2 %), bei 214 777 geprüften Sternen kommt es trotzdem rund hundertmal vor. Darum zeigt die Infotafel beides.

- **Gezählt, nicht angenommen.** Fast alle in Frage kommenden Galaxien haben W3 = 11,5 bis 13. Normale WISE-Aufnahmen sind dort zu verrauscht und täuschen fast doppelt so viele Quellen vor. Gezählt wurde deshalb am nördlichen Ekliptikpol, wo WISE rund 75 statt 12 Aufnahmen hat (45 Felder), die Höhe kommt aus 56 Feldern über den ganzen Himmel: **416 ± 18** Galaxien heller als W3 = 12 je Quadratgrad, **1 603 ± 76** heller als 13. In der Milchstraßenebene gilt ein Gitter aus 468 Feldern.
- **Geprüft.** In einer Simulation mit einzeln gewürfelten Galaxien meldet der Detektor so viele Fälle, wie die Rechnung vorhersagt (innerhalb des Zählzufalls). Ab welchem Abstand AllWISE zwei Quellen trennt, ist an 103 112 Sternen gemessen.
- **Zweites Indiz:** Liegt die WISE-Quelle auffällig neben dem Stern? Das trifft auf 10 % der Treffer zu statt auf 5 %, die zufällig zu erwarten wären.
- **Grenze:** In der Milchstraßenebene (\|b\| < 5°) ist die Trefferquote mit 4,1 ± 0,2 % achtmal so hoch wie abseits davon (0,50 ± 0,03 %). Einzelne Quellen erklären das nicht (dort sind nur rund 18 Fälle zu erwarten). Flächig leuchtender Staub ist die naheliegende Ursache; er ist in der Rechnung nicht enthalten.

Zusätzlich bekommt **jeder Treffer eine Wahrscheinlichkeit**, dass er bei erneuter Messung wieder über der Schwelle läge (Infrarot: Φ(z − Schwelle); Schnellläufer: 200 Monte-Carlo-Ziehungen; HR: Ziehungen der Parallaxe gegen den k-d-Baum). Die Infotafel zeigt sie als „Sicherheit“.

**Gegen Bekanntes geprüft** (`--goldstandard`, `goldstandard.toml`): In den bisher geladenen DR4-Kacheln liegen erst zwei der Literatur-Objekte, beide werden richtig eingeordnet – die Trümmerscheibe V4046 Sgr als Infrarot-Überschuss, die Gegenprobe Tau Ceti still. Die übrigen (AU Mic, TW Hya, Kapteyns Stern …) werden nicht als Erfolg gezählt. An DR3 waren auch HD 181327, HD 84937 und HD 19445 dabei und richtig. **Hipparcos–Gaia-Anomalie** (Kervella et al. 2022, 25 Jahre Abstand, unabhängig von Gaias Bahnlösungen): Von 267 Sternen mit deutlicher Anomalie und ohne sichtbar hellen Begleiter meldet der Detektor 151 = **57 ± 3 %**. Mehr ist nicht zu erwarten, denn die Anomalie zeigt auch Begleiter mit Umlaufzeiten von Jahrzehnten. **Gaias eigene Bahnen** übernimmt der Detektor direkt (9 648 von 9 658; den zehn übrigen fehlt die Farbe); weitere 4 121 Bahnen stehen nur in der Nebentabelle, weil Gaia sie selbst nicht übernommen hat – sie sind schwach und werden nicht gemeldet.

**Gegen veröffentlichte Infrarot-Listen** (`--literatur`): Von den sieben Dyson-Kandidaten aus *Project Hephaistos* (Suazo et al. 2024) meldet unser Detektor **sechs**; der siebte (F) liegt mit 4,2σ knapp unter der Schwelle (mit DR4-Daten neu gemessen). Das zeigt nur, dass der Detektor anschlägt: Ausgerechnet die beiden stärksten Signale (D und E, 19σ und 18σ) hat das James-Webb-Teleskop als **Hintergrundgalaxien** etwa 1″ neben dem Stern entlarvt (z = 0,92 und 0,41; Zackrisson et al. 2026), neben A, B und G liegt eine Radioquelle (Ren et al. 2024). Für unsere eigenen Infrarot-Treffer ist das die naheliegendste Erklärung, solange nichts anderes gezeigt ist. Von den Trümmerscheiben-Sternen bei Cotten & Song (2016) liegen 157 in den geladenen DR4-Kacheln, 136 davon lassen sich bewerten (die übrigen sind für WISE zu hell oder haben keine saubere Messung), **42 (31 ± 4 %)** werden gemeldet. Die Liste enthält auch viel schwächere Überschüsse, als unsere 5σ-Schwelle zulässt; über 3σ liegen 52 % der sicheren und 74 % der übrigen Einträge.

**Lichtkurven aus Gaia DR4** (`scanner/lichtkurve.py`, Knopf „Lichtkurve laden“): DR4 enthält erstmals für praktisch alle Sterne die Einzelmessungen von 2014–2020. Gesucht werden Einbrüche über 5σ. Die erste Fassung meldete bei 30 laut Gaia *unveränderlichen* Sternen 14 Einbrüche, aber nur eine Aufhellung – ein einseitiger Messeffekt: Dem G-Kanal fehlt gelegentlich Licht. Echte Verdunkelungen müssen auch in BP und RP auftauchen, die mit eigenen Fenstern messen. Mit dieser Bedingung bleibt kein Fehlalarm, auch nicht bei 30 vorher ungesehenen Sternen. Enge Doppelsterne schwanken dauernd; dafür gilt ein zweites Kriterium (Streuung über dem 5-Fachen des Messfehlers und Asymmetrie M > 0,25 nach Cody et al. 2014). Zusammen werden 20 von 20 bekannten Bedeckungsveränderlichen erkannt; 1 von 60 ruhigen Sternen rutscht dabei fälschlich in „dauernd veränderlich“. **Grenze:** 45–90 Messungen in 5,5 Jahren – die bekannten, tagelangen Einbrüche von KIC 8462852 („Tabbys Stern“) hat Gaia nicht erwischt.

**Gruppensuche gegen Hunt & Reffert (2023)** (`--gruppen`): Die Schwelle „Kontrast“ ist **gemessen statt geschätzt**. In 12 Feldern um bekannte Haufen (DR3) wurde dieselbe Suche zusätzlich mit vertauschten Bewegungen ausgeführt: Zufallsgruppen erreichen dort höchstens einen Kontrast von 3,7 (99 %: 3,5). Ab 4 bleibt keine einzige Zufallsgruppe übrig, bei 2 wären es schon 20. Deshalb gilt jetzt `min_kontrast = 4` (vorher 5, gleiche Trefferzahl). Ehrlicher Befund: Die Suche findet viele der bekannten Gruppen als Kandidaten, aber die meisten Einträge bis 250 pc sind große, lockere Bewegungsgruppen (HSC, CWNU mit r50 = 10–35 pc), deren Kontrast im Bereich des Zufalls liegt (1–3). Von ihnen lassen sich mit dieser Methode nur die deutlichen sicher vom Zufall trennen – etwa Chamaeleon I (Kontrast 25), HSC 759, HSC 749, HSC 590, Platais 3. **Trefferquote an DR4:** Von den 12 Haufen, deren Himmelsgegend schon geladen ist, werden 7 gefunden – alle 6 mit mehr als 20 Mitgliedern, aber nur 1 von 6 kleineren. (An DR3 waren es 17 von 39.) Bei nur 12 Haufen ist das noch eine grobe Zahl. Eingeschleuste künstliche Haufen mit 40 und mehr Sternen findet die Suche zu 86–100 %; in 31 Feldern ohne Haufen meldet sie 4 Gruppen, ob echt oder Zufall, ist offen.

**Automatische Falsch-Positiv-Prüfung** (`scanner/pruefung.py`), getrennt von der menschlichen Entscheidung gespeichert (SQLite):

- **Lokal:** Lage zur Milchstraßen-Ebene (|b| < 10°), Entwicklungsstand, Doppelstern (RUWE), WISE-Qualität und die **2MASS-Gegenprobe** – zeigt sich der Überschuss auch in Ks − W3 (≥ 0,5 mag) oder nur gegenüber W1?
- **Archiv – zwei gebündelte ADQL-Abfragen für alle Kandidaten:** (1) Gaia-Klassifikation (DSC-Wahrscheinlichkeit Galaxie/Quasar, `in_galaxy_candidates`), Veränderlichkeit, AllWISE-Zuordnung (Abstand, Nachbarn, Mehrfachpartner), ausgedehnte Quelle (`ext_flag`), Signal/Rauschen W3/W4; (2) helle Gaia-Nachbarn innerhalb der WISE-Auflösung per `CONTAINS(POINT, CIRCLE(…, 15″))`.
- **SIMBAD** über Sesame: bekannte natürliche Infrarotquellen (junge Sterne, AGB-Sterne, Be-Sterne …).
- **Urteil in fester Rangfolge:** Artefakt > natürlich erklärbar > unvollständig > ungeklärt. Fehlen Daten, steht dort ehrlich „unvollständig“.

</details>

<details>
<summary><b>4 · Echtzeit-3D-Rendering</b> — GLSL, Belichtung, Tone Mapping, GPU-Picking, Kamera-Anker</summary>

<br>

- **Eigene Shader-Pipeline** (Three.js, WebGL2): Position (geradlinig über ±300 000 Jahre oder Epizykelbahn), Punktgröße (aus M_G und Entfernung) und Farbe (BP−RP → Temperatur → Schwarzkörperfarbe) entstehen im Vertex-Shader; additive Mischung in Float-Rendertargets, UnrealBloom und **Khronos-PBR-Neutral-Tone-Mapping** (dichte Gebiete werden komprimiert statt weiß abgeschnitten, die Farbe bleibt erhalten).
- **Verdichtung heller Stellen:** Ein eigener Nachbearbeitungs-Durchgang staucht den hellsten Farbkanal sanft (unter 0,4 unverändert, nie über 0,92). Dichte Haufen werden so nicht weiß, während jeder Einzelstern sichtbar bleibt.
- **Belichtungsautomatik** (`belichtung.ts`): Alle 250 ms werden höchstens 8 000 Sterne auf den Bildschirm projiziert und je Zelle eines Rasters ihre Leuchtfläche summiert; das 97-%-Quantil der belegten Zellen bestimmt die Helligkeit pro Stern (weich nachgeführt, τ = 0,35 s) – mit einer Untergrenze, damit einzelne Sterne nie verschwinden. Ab extremer Dichte (1,4 Mio. Sterne aus der Ferne) darf die Untergrenze sinken (bis 0,06) und der Leucht-Effekt wird schwächer – sonst verschwimmt alles zu einem strukturlosen Nebel.
- **Marker-Durchgang auf geteilten Puffern:** Eine zweite `Points`-Geometrie teilt sich alle GPU-Puffer mit den Sternen und zeichnet über einen Index-Puffer nur die markierten – kein doppelter Speicher. Normale Transparenz statt additiv; Größe (9–15 px) und Deckkraft (≥ 55 %) passen sich der Markerdichte an, ein dunkler Saum hebt die Ringe auch vor dichtem Sternfeld ab.
- **GPU-Color-Picking** (`picking.ts`): Nur ein 21 × 21-Pixel-Ausschnitt um den Zeiger wird (per `camera.setViewOffset`) in ein Offscreen-`WebGLRenderTarget` gezeichnet – jeder Stern mit `gl_VertexID + 1` als 24-Bit-RGB-Farbe, ohne Mischung, mit Tiefentest. Ein `readRenderTargetPixels` liefert den Stern nächst der Mitte.

  | Sterne im Bild | CPU-Projektion (vorher) | GPU-Picking | Faktor |
  |---:|---:|---:|---:|
  | 40 491 | 0,50 ms | 0,31 ms | 1,6× |
  | 226 065 | 2,89 ms | 0,34 ms | **8,5×** |

  Der Aufwand auf dem Hauptthread bleibt nahezu konstant. Weil derselbe Vertex-Shader benutzt wird, trifft das Picking auch auf der kosmischen Zeitachse exakt (30/30 Stichproben bei +250 Mio. Jahren).
- **Kamera-Anker** (`kamera.ts`): *mitfliegen*, *mitdrehen* (zusätzlich mit dem Umlauf um das Zentrum – der Anker steht im Bild still, die Galaxis dreht sich vorbei) oder *fest*. Angewendet wird nur die Änderung je Bild, eigene Kamerabewegungen bleiben als Versatz erhalten; einem Stern wird über seine Gaia-Nummer auch über das Nachladen hinweg gefolgt. Gemessen: Bildposition des Ankers über 30 Mio. Jahre konstant auf drei Nachkommastellen.
- **Helligkeitsregler:** Belichtungskorrektur in Blendenstufen zusätzlich zur Automatik – in der Galaxis-Totale bestimmt sonst der dichte Klumpen um die Sonne die Belichtung und die Scheibe bleibt dunkel.
- **Online-Demo ohne Server** (`webapp/statisch.py`, `statisch.ts`): `npm run build:demo` baut dieselbe Oberfläche als statische Seite; `python -m webapp.statisch` exportiert eine repräsentative Auswahl (alle seltenen Treffer + Planetensterne + gleichmäßige Stichprobe) mit allen Werten der Infotafel in **eine** spaltenweise Binärdatei. Der Browser baut die Stern-Details selbst; Funktionen mit Server-Rechnung zeigen „nur lokal“. → **[Demo öffnen](https://voyeger12.github.io/gaia-scanner/demo/)**
- **Gekoppelte 2D/3D-Ansicht:** Ein Rechteck im HR-Diagramm (M_G gegen BP−RP) blendet in der 3D-Karte alle anderen Sterne ab.

</details>

<details>
<summary><b>5 · Qualität, Sicherheit &amp; Betrieb</b> — Tests, CI, Validierung, Ein-Klick-Start</summary>

<br>

- **355 pytest-Tests:** Fehlalarm-Schätzung (gespiegelt, Poisson) und Wahrscheinlichkeit je Treffer, Nullpunkt je Stern, 3D-Staubkarte (FITS-Teil-Download, Aufsummieren, Verkleinern), IPD- und WISE-Ausschlüsse, Goldstandard-Bewertung, Herkunftsangaben, Injection-Recovery (Einschleusen verändert nur die Ziele, Empfindlichkeit steigt mit der Stärke), Infrarot-Vergleich mit Messfehlern (Fehlalarmquote bei verrauschten Sterne wie erwartet, steiler Farbverlauf), Farbgüte nach Riello, RUWE nur für unsichtbare Begleiter, Teil-Abfragen bei zu großen Kacheln, Gruppensuche (künstlicher Haufen, Hyaden-Perspektive, reiner Zufall ergibt keine Gruppe, Kontrollprobe), Monte-Carlo (gezogene Fehler und Korrelationen, 50-%-Grenzfall, Bahnfächer = Einzelbahn), Spektroskopie-Zuordnung samt 3D-Bewegung, Export der Online-Demo, Sprache je Anfrage und vollständige zweisprachige Tabellen, Bahnen (galpy gegen astropy, Sonnenbahn), Gebunden-Prüfung samt Perspektive, Detektor-Methoden, Physik-Invarianten, Koordinaten, Kachelgrenzen, verlustfreie IDs, Binärformat, Detektoren, Prüfregeln, DR4-Brücke, Schema-Evolution, simuliertes Archiv (429-Pause und Fortsetzen, Abbruch mitten in einer Kachel, abgelaufene Sitzung), API-Tests mit `TestClient`, Gleichverhalten von Demo und echten Daten (TESS, 2MASS).
- **50 Vitest-Tests:** Online-Demo (Stern-Details im Browser wie auf dem Server), Belichtung bei Millionen Sternen, Sprachpaket (gleiche Schlüssel, Platzhalter und HTML-Tags in beiden Sprachen), Bahnmodell identisch zu Python (< 1 cm nach 333 Mio. Jahren), Picking-Kodierung, Belichtung, Werkzeuge.
- **CI** (GitHub Actions): Ubuntu/Windows × Python 3.10/3.12, Typprüfung mit **mypy**, und ein Frontend-Job mit Typprüfung, Tests und Produktions-Build.
- **Herkunft jedes Ergebnisses** (`scanner/herkunft.py`): Auswertungen, Validierungsberichte und Exporte nennen den Code-Stand (git-Commit, „geändert“ bei lokalen Änderungen), einen Fingerabdruck der Einstellungen (SHA-256 über config.toml) die Paketversionen und Prüfsummen (SHA-256) der Daten – ein Ergebnis lässt sich so später genau zuordnen.
- **Sicherheit:** Zugangsdaten nur lokal (Anmeldedialog in der App, Datei per `.gitignore` ausgeschlossen), Passwort weder geloggt noch zurückgegeben (getestet). Filterwerte als SQL-Parameter, Spaltennamen nur aus einer Positivliste, Eingaben mit Pydantic validiert.
- **Zweisprachigkeit (i18n):** Die Oberfläche holt jeden Text über `t("schlüssel")` aus `texte/de.ts` bzw. `texte/en.ts`; das englische Wörterbuch ist als `Record<Schluessel, string>` getypt, TypeScript meldet also jeden fehlenden Text. Umschalten per Knopf **DE/EN** (gemerkt im Browser) oder `?lang=en`. Der Server setzt die Sprache je Anfrage in eine `ContextVar` – gleichzeitige Anfragen in verschiedenen Sprachen stören sich nicht, Hintergrund-Threads erben sie. Prüfergebnisse werden zweisprachig gespeichert und erst beim Anzeigen lokalisiert.
- **Betrieb:** `start.bat`/`start.sh` legen die virtuelle Umgebung an, prüfen die Python-Version und öffnen den Browser. Eine Demo-Galaxis (Anomalien, Demo-TESS-Kandidaten, 2MASS-Werte) verhält sich in allen Funktionen wie echte Daten.

</details>

---

## Engineering-Log

Probleme, die im Betrieb mit echten Daten aufgetreten sind – mit Ursache und Lösung:

| Symptom | Ursache | Lösung |
|---|---|---|
| Sterne „verwechselt“ | 19-stellige IDs liefen kurz über `float64` und wurden gerundet | Ganzzahl-Pfad durch die ganze Kette bis `BigInt64Array`, Regressionstest |
| Download blieb stundenlang stehen, „Anhalten“ ohne Wirkung | `astroquery` öffnet Verbindungen ohne Zeitlimit; antwortet das Archiv nicht, wartet der Aufruf endlos | Archiv-Arbeit in einem Hilfs-Thread mit Wächter: Anhalten wirkt sofort, nach 20 min wird die Kachel aufgegeben |
| „Anhalten“ wirkte erst nach Minuten | `job.abort()` greift nur vor dem Start eines Auftrags | Aufträge im Hintergrund starten, regelmäßig abfragen, per UWS `PHASE=ABORT` abbrechen |
| Archiv am Release-Tag überlastet | gemeinsame anonyme Warteschlange (50 Aufträge) | Pause statt Wiederholungsschleife, eigene Warteschlange per Login, Fortsetzen ohne Doppel-Downloads |
| HTTP 401 trotz gültigem Konto | abgebrochene Anmeldung hinterließ ein abgelaufenes Sitzungs-Cookie | Cookie verwerfen, genau ein neuer Versuch (getestet: keine Schleife) |
| DR4 lieferte 137 397 Sterne in 10 pc | Quellen übernehmen in dichten Feldern die Astrometrie eines Nachbarn | Bedingung auf `winning_source_id_astro` / `unreliable_astrometry` → 266 |
| Markierungen erst nach 576 Kacheln | Detektoren liefen nur am Ende des Downloads | Zwischen-Auswertung alle *N* Kacheln und beim Anhalten |
| Geladene Sterne praktisch unsichtbar | die Belichtungsautomatik dunkelte wegen des dichten Zentrums *alle* Sterne ab; sichtbar blieben nur die Markierungs-Ringe | Untergrenze für die Sternhelligkeit + Stauch-Durchgang für dichte Stellen |
| Eine Himmelskachel mit 4,6-mal so vielen „nahen“ Sternen | Fehlmessungen der Parallaxe im überfüllten Feld Richtung Milchstraßenzentrum | Vertrauenswert `fidelity_v2` laden und nachtragen, 62 323 Sterne ausgeklammert – danach unauffällig |
| Dichte Gebiete weiß | additive Überlagerung vieler Punkte, ACES zieht Lichter ins Weiße | Belichtungsautomatik (Raster + 97-%-Quantil) + Neutral-Tone-Mapping |
| Schwarze Vielecke am Himmel | near/far bis 1 : 25 Mio. → Himmelsdreiecke an der Fernebene abgeschnitten; dazu `pow(x, 2.0)` mit x < 0 (in GLSL undefiniert) | Tiefe der Himmelskugel fest setzen, Quadrate als Multiplikation |
| Kamera „verlor“ den Stern auf der Zeitachse | Nachladen beim Zoomen setzte das Folgen zurück | Folgen über die Gaia-Nummer, Kamera-Anker mit Delta-Nachführung |
| Browser-Speicher knapp bei Millionen Sternen | eine zweite Nachschlagetabelle über alle 19-stelligen IDs | Suche statt Tabelle (nur bei Klicks nötig), HR-Diagramm zeichnet eine Stichprobe – Spitze von 3,2 auf 2,7 GB, Start von bis zu 3,2 auf 0,9 GB |
| Hover kostete mit der Sternzahl wachsend Zeit | CPU projizierte alle Sterne pro Mausbewegung | GPU-Color-Picking (8,5× schneller bei 226 000 Sternen) |
| 12 642 „HR-Sonderlinge“ (1,4 %) bei einer 5σ-Schwelle | die Verteilung hat schwere Ränder: Doppelstern-Band, Riesen, Unterzwerge sind *normal*, liegen aber weit vom Median | Seltenheit im Diagramm (k-d-Baum) statt σ-Abstand → 494 |
| Neue Dichte-Methode meldete bei kleinen Stichproben fast alles | feste Nachbarzahl hängt von der Zahl geladener Sterne ab | Grenze relativ zur Stichprobe (3 pro Million), Untergrenze für seltene Paare; σ-Methode unter 20 000 Sternen |
| Bekannter Doppelstern GJ 338 A/B fehlte unter den Mitbewegern | seine Bahnbewegung (3,2 km/s) lag über der Tempo-Grenze für Sternhaufen | gebundene Partner erscheinen unabhängig von der Grenze |
| Sonne pendelte im Bahnmodell zu weit | Kreisgeschwindigkeit (230) und Sonnentempo (245 km/s) stammten aus verschiedenen Quellen | stimmiges Paar aus Reid & Brunthaler 2020 + Schönrich 2010; Exzentrizität 0,07 → 0,06 |
| Ein Testlauf rechnete Kacheln des **echten** Katalogs um | ein Test startete die App mit der echten Konfiguration, die Kataloge beim Start pflegt | Tests laufen nur noch in Wegwerf-Ordnern |
| galpys C-Teil lädt unter Windows nicht (Bahnen ~30-mal langsamer) | Importtabellen selbst ausgelesen: die im galpy-Paket mitgelieferte GSL leitet ihre 108 `cblas_*`-Funktionen an Intels `mkl_rt.3.dll` weiter, die das Paket nicht mitbringt → Windows-Fehler 126 | Paket `mkl` (nur Windows) liefert die Datei; vor dem ersten galpy-Import einmal vorgeladen (galpy sucht mit einer alten Windows-Suchregel). Ein Test bemerkt, falls der C-Teil wieder fehlt |
| Kosmische Zeitachse: grüne Säulen sprangen um das Zentrum | Halo-Sterne auf exzentrischen/steilen Bahnen liefen auf einer Ersatz-Kreisbahn der Epizykel-Näherung | als „nicht darstellbar“ erkannt (auch > 1 kpc senkrechte Schwingung) und ab 2–8 Mio. Jahren ausgeblendet; genaue Bahn per galpy |
| Infrarot-Treffer häuften sich bei schwachen, roten Sternen (bis 11 %) | ein Stern an der W3-Nachweisgrenze (Signal/Rauschen 3) zählte wie ein sauber gemessener | WISE/2MASS-Fehler laden; Erwartung gleitend, Bewertung gegen echte Streuung + eigenen Messfehler |
| HR-Detektor fand eingeschleuste Sterne 3 mag unter der Hauptreihe nur zu 4 % | dort lagen im Median 100 Nachbarn: lichtschwache rote Sterne mit durch Nachbarlicht verfälschter BP-Helligkeit | Farbgüte C* nach Riello et al. (2021), verfälschte Farben zählen nicht mit |
| „Unsichtbare Begleiter“ bei 9,7 % aller Sterne | über der Hauptreihe sind 32 % der Sterne „Wackler“ – gewöhnliche Doppelsterne mit hellem Partner | nur melden, wer nicht über der Hauptreihe steht → 4,5 % |
| Download pausierte mit „Archiv überlastet“, obwohl es ein Speicherfehler war | die 429-Erkennung fand „429“ mitten in einer Gaia-Nummer der Abfrage | nur die alleinstehende Zahl zählt; zu große Kacheln werden in Teilen abgefragt |
| Pflege brach beim Start für alle Kacheln ab | eine sehr alte Kachel hatte die Spalten für den Nullpunkt je Stern noch gar nicht | erst prüfen, ob beide Spalten da sind, sonst Kachel überspringen (Test mit „alten Kacheln“) |
| `dustmaps`/`healpy` ließen sich unter Windows nicht installieren | keine Windows-Pakete (WinError 193) | eigener FITS-Leser mit HTTP-Range-Abfragen + `astropy-healpix`; nur der Teil bis 260 pc wird geladen |
| Staub laut GSP-Phot ~0,45 mag, laut Karte ~0,05 mag | die Sonne sitzt in der staubarmen Lokalen Blase; GSP-Phot überschätzt nahen Staub (Andrae et al. 2023) | 3D-Karte als Standard, GSP-Phot nur als Rückfall |
| Infrarot: nur „gleitend“ statt Farbklassen änderte fast nichts | die Ursache war nicht die Einteilung, sondern fehlende Messfehler | WISE/2MASS-Fehler laden; echte Streuung je Farbe per Bisektion von der Messstreuung trennen |
| Bahnfächer zu grob (12 Ziehungen in 59 s) | ohne C-Teil ~20 s je Bahn | mit C-Teil 200 Ziehungen in ~8 s – so viele wie bei den Mitbewegern |
| Die Kommandozeile lud nach geänderten Einstellungen still die alten Daten | eine feste Cache-Datei für jede Abfrage | Cache je Abfrage (Name aus dem ADQL-Text) mit Metadaten; der Bericht nennt Abfrage, Code-Stand und Einstellungen |
| RUWE-Treffer ohne Fehlalarm-Wahrscheinlichkeit (99 %) | zwei Detektoren lieferten eine gleichnamige Spalte, beim Zusammenführen gewann die erste | eigene Spaltennamen je Detektor; ein Test und eine Sperre verhindern gleichnamige Spalten |
| Infrarot-Detektor fiel für Kacheln ganz ohne WISE-Werte still aus | pandas liefert bei einer leeren Textspalte Text statt Wahrheitswerten | Prüfung als Wahrheitswerte gerechnet; ein abgebrochener Detektor wird jetzt gekennzeichnet und in der Oberfläche gemeldet |
| Haufen-Check zählte richtig gefundene Haufen als verfehlt | bei überlappenden Katalogeinträgen bekam der Nachbareintrag die Gruppe | direkt gegen den Ziel-Haufen abgleichen (Test mit zwei überlappenden Einträgen) |
| Ein NaN in einem Ergebnis hätte die Antwort mit Fehler 500 scheitern lassen | JSON kennt kein NaN | zentrale Absicherung aller Antworten und des Demo-Exports |
| HDBSCAN fand im reinen Zufall „Gruppen“ | trennt auch große, lockere Bereiche ab (Streuung 4–20 km/s) | Kontrast gegen die Dichte + Kontrollprobe mit vertauschten Bewegungen; in Tests mit reinem Zufall: 0 Gruppen |
| DR4-Download brach ab: „Unknown column“ | zwei DR3-Spalten gibt es in DR4 nicht mehr | Spalten je Release in der Konfiguration. Beim Abgleich fielen zwei *stille* Folgefehler auf: Die DR3-Farbgüte läge für fast alle DR4-Sterne 3–15σ daneben, und `ipd_gof_harmonic_amplitude` bedeutet in DR4 etwas anderes |
| In DR4 fehlten gerade die Sterne mit Begleiter | bei Doppelstern-Lösungen ist `unreliable_astrometry` leer; `= 'False'` verwirft leere Werte | Bedingung erweitert: +541 Sterne in der ersten Kachel, gemeldete Begleiter dort 37 → 285 |
| Ruhige Sterne zeigten „Helligkeits-Einbrüche“ | dem G-Kanal fehlt gelegentlich Licht; ein zweiter Durchgang nach 106 min macht denselben Fehler | nur zählen, was BP und RP bestätigen; an neuen Sternen nachgeprüft |
| Einem Drittel des Katalogs fehlten die 2MASS-Helligkeiten | die ersten 23 Kacheln waren älter als die 2MASS-Anbindung, der Nachtrag kannte nur deren Messfehler | Nachtrag ergänzt; ein Test prüft, dass jede heute geladene Spalte auch nachgetragen wird |
| Die Praesepe wurde nie gefunden | eine Gruppe durfte höchstens 25 % aller Sterne im Umkreis stellen; dieser reiche Haufen stellt 34 % | zweiter Versuch mit lockerer Grenze, der Signifikanz *und* Kontrast bestehen muss: 952 Mitglieder; Plejaden 569 → 1 113 |
| Rechnung erwartete mehr Zufallstreffer, als es Treffer gab | die Zählung roter Quellen war als „gezählt minus Galaxien“ gespeichert; wo das um null schwankte, explodierte die Verlängerung zu hellen Quellen | Gesamtzahlen speichern, dünn besetzte Felder zum Mittel ihrer Breite ziehen; ein Test prüft die Obergrenze aus den Zählungen |
| Eine Kachel galt als fertig, aber 20 013 Sterne hatten keine Verbindung zu SIMBAD und Planeten | ein einzelner Serverfehler beim Schritt „alte Nummer“ wurde nur ins Protokoll geschrieben | Abfrage wiederholen, leere Spalten erkennen und nachtragen |
| DR4-Sterne ohne DR3-Partner (5 %) bekamen fremde Nummern | der Ersatzwert „eigene Nummer“ stimmt nur für DR3-Kacheln | in DR4 gilt „keine“; als 0 gespeichert, damit 19-stellige Nummern nicht zu Kommazahlen werden |
| Tests warteten minutenlang | einige fragten unbemerkt echte Archive ab | Verbindungen nach außen sind in allen Tests gesperrt |
| „15 von 234 Haufen gefunden“ | Haufen in noch nicht geladenen Himmelsgegenden zählten als verfehlt | nur Haufen mit ≥ 90 % geladener Umgebung zählen |
| Entfernungen im Mittel 2,2 % zu klein (S/N 10–15) | Kehrwert der Parallaxe ist bei Messfehlern verzerrt | A-posteriori-Verteilung wie bei Bailer-Jones; Abweichung jetzt 0,5 % |
| Hyaden wurden nicht als Haufen erkannt | sie stehen so nah, dass dieselbe Bewegung je nach Blickrichtung bis zu 7 km/s anders aussieht | zweite Stufe mit Konvergenzpunkt-Methode: 199 Mitglieder, Raumbewegung wie in der Literatur |
| Spektroskopie-Werte drohten falschen Sternen zugeordnet zu werden | Gaia-Nummern aus VizieR wurden über `pd.to_numeric` (Kommazahl) gelesen | exakte Ganzzahl-Umwandlung, vom Test gefunden, bevor echte Daten betroffen waren |
| Bahnfächer hätte 4–5 Minuten gedauert | galpy ohne C-Teil braucht je Bahn ~20 s; Mehrfach-Bahnen noch langsamer | Hauptbahn sofort, Fächer im Hintergrund nachgeliefert; ohne C-Teil 6 statt 20 Ziehungen |
| Sterne und Ringe bei 1,4 Mio. Sternen kaum erkennbar | Helligkeits-Untergrenze ließ Hunderte Sterne je Bildpunkt zu Nebel verschmelzen, Ringe verblassten auf 25 % | dichteabhängige Untergrenze, schwächerer Leucht-Effekt, Ringe ≥ 55 % mit dunklem Saum |
| „Die Sterne laufen bei 0 zusammen und danach in die andere Richtung“ | kein Fehler: geladen sind die *heutigen* Nachbarn; durch differentielle Rotation waren sie früher ein Bogen und werden es wieder (gemessen: 7,3 kpc → 186 pc → 7,3 kpc, Geschwindigkeit bei t = 0 stetig) | Erklärung direkt unter der Zeitachse |

---

## Screenshots

<table>
<tr>
<td width="50%"><img src="docs/bilder/02_galaxis_zentrum.png" alt="Galaxis mit Sgr A* im Zentrum"><br><b>Galaxis</b> – Sgr A* als Mittelpunkt; Belichtungsautomatik und Tone Mapping halten dichte Gebiete lesbar</td>
<td width="50%"><img src="docs/bilder/08_tess_2mass.png" alt="TESS-Kandidat und 2MASS in der Infotafel"><br><b>TESS + 2MASS</b> – Planetenkandidat am Ort des Sterns (Abgleich mit Eigenbewegung), Nahinfrarot J/H/Ks</td>
</tr>
<tr>
<td width="50%"><img src="docs/bilder/06_kandidaten_pruefung.png" alt="Kandidaten-Prüfung"><br><b>Kandidaten-Prüfung</b> – Treffer, natürliche Erklärung, Einzelprüfungen inkl. 2MASS-Gegenprobe, Status und Notizen</td>
<td width="50%"><img src="docs/bilder/03_plejaden.png" alt="Infotafel der Plejaden"><br><b>Objekt-Infotafel</b> – die Plejaden aus dem Katalog von Hunt &amp; Reffert (2023)</td>
</tr>
<tr>
<td width="50%"><img src="docs/bilder/05_planetensystem.png" alt="Planetensystem"><br><b>Planetensysteme</b> – anklickbare Planeten (Bahnen schematisch)</td>
<td width="50%"><img src="docs/bilder/07_filter.png" alt="Filter"><br><b>Filter</b> – Vorlagen, Schichten, Wertebereiche, Detektor-Treffer</td>
</tr>
<tr>
<td width="50%"><img src="docs/bilder/09_bahn_galpy.png" alt="Genaue Bahn eines Sterns mit galpy"><br><b>Bahn im Milchstraßen-Potential</b> – BD+13 4571 (echte DR3-Daten): galpy-Bahn über ±500 Mio. Jahre als Rosette um Sgr A*, Kennzahlen und Population nach Bensby</td>
<td width="50%"><img src="docs/bilder/10_doppelstern_bahn.png" alt="Gaia-Doppelsternbahn in der Infotafel" width="60%"><br><b>Gaias eigene Doppelstern-Bahn</b> – 1 164 Tage Umlauf, Massen 0,84 + 0,78 M☉: erklärt den RUWE von 51</td>
</tr>
</table>

<sub>Bilder 01–08 zeigen die Demo-Galaxis mit echten, öffentlichen Objektkatalogen; 09–10 echte Gaia-DR3-Daten.</sub>

---

## Installation

**Voraussetzungen:** [Python 3.10+](https://www.python.org/downloads/) (Windows: *„Add python.exe to PATH“* anhaken) und Internet. **Node.js ist nicht nötig** – die Oberfläche liegt fertig gebaut bei.

1. **Herunterladen:** oben **Code → Download ZIP** und entpacken – oder
   ```bash
   git clone https://github.com/Voyeger12/gaia-scanner.git
   cd gaia-scanner
   ```
2. **Starten:** Windows → Doppelklick auf **`start.bat`** · macOS/Linux → `bash start.sh`
3. **Fertig.** Beim ersten Start wird alles eingerichtet (1–3 Minuten), danach öffnet sich **http://127.0.0.1:8000**.

<details>
<summary>Manuelle Installation</summary>

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python -m webapp --browser
```
</details>

Caches, Kataloge, Prüfliste und Zugangsdaten landen lokal in `daten/` bzw. `zugang_gaia.txt` – beides wird **nie** mit Git hochgeladen.

### Erste Schritte

1. **Ohne Archiv ausprobieren:** Startbildschirm → **Demo**. Künstliche Galaxis mit eingebauten Anomalien, Demo-TESS-Kandidaten und 2MASS-Werten; die Objektkataloge sind echt.
2. **Echte Gaia-Daten:** Startbildschirm → **Galaxis** → Reiter *Daten* → **Gaia DR4** → *Stufe S laden*. 192 Kacheln, jederzeit anhalt- und fortsetzbar; die Detektoren werten schon während des Downloads aus.
3. **Kosmische Zeitachse:** unten *Kosmisch* → ▶. Für Videos die Kamera auf **Mitdrehen** stellen.
4. **Empfohlen: Archiv-Konto.** Ohne Anmeldung teilen sich alle eine Warteschlange (Fehler 429). Kostenlos: [ESA Cosmos](https://www.cosmos.esa.int/web/gaia-users/register), dann oben rechts **Anmelden**.
5. **Kandidaten prüfen:** Treffer anklicken → *Zur Prüfliste* oder Reiter **Prüfung** → *IR übernehmen* → *Prüfen*.

**Sprache:** Knopf **DE/EN** oben rechts oder `?lang=en` in der Adresse.
**Bedienung:** Reiter *Ebenen* → Regler **Helligkeit** (z. B. +3, um bei der kosmischen Zeitachse die Scheibe zu sehen) · linke Maustaste drehen · rechte verschieben · Mausrad zoomen · Klick = Details · Doppelklick = hinfliegen · `/` Suche · `Leertaste` Zeitachse · `F` Fokus-Lupe · `L` Lasso · `R` zurücksetzen · `Esc` Auswahl aufheben.
**Teilbare Ansichten:** `http://127.0.0.1:8000/?quelle=demo&zentrum=sgra&zeitmodus=kosmisch&zeit=250000000` (Parameter: `quelle`, `zentrum`, `demo=1`, `suche`, `reiter`, `zeitmodus`, `zeit`, `drehen=0`, `panel=0`).

---

## Projektaufbau

```
gaia-scanner/
├── start.bat / start.sh      Start mit automatischer Einrichtung
├── main.py                   Kommandozeilen-Pipeline (Bericht als Markdown + Diagramme)
├── config.toml               alle Einstellungen (Gaia DR4) · config_dr3.toml (nur Abweichungen für alte DR3-Kacheln)
├── scanner/                  Domäne – ohne HTTP, gut testbar
│   ├── archiv.py             einziges Modul mit Netzwerkzugriff im Betrieb (Gaia, VizieR, NASA, SIMBAD)
│   ├── physik.py             Koordinaten, Kinematik, Statistik, Epizykel, galpy-Bahnen, Bindung, Crossmatch
│   ├── detektoren.py         die vier Detektoren + Fehlalarm-Schätzung + Wahrscheinlichkeit je Treffer
│   ├── validierung.py        Injection-Recovery, Empfindlichkeitskarte, Goldstandard, Haufen-Abgleich
│   ├── goldstandard.py       bekannte Objekte bewerten (Liste: goldstandard.toml)
│   ├── staubkarte.py         3D-Staubkarte (Edenhofer 2024) erzeugen und lesen
│   ├── haufen.py             Gruppensuche (HDBSCAN + Konvergenzpunkt)
│   ├── herkunft.py           Code-Stand, Einstellungs-Fingerabdruck, Datenstand
│   ├── kachel_dr4.py         eine DR4-Kachel in kleinen Schritten laden (Bahnen, Massen)
│   ├── infrarot_abgleich.py  WISE und 2MASS über Ort und Eigenbewegung zuordnen
│   ├── hintergrund.py        wie oft täuscht eine Galaxie dahinter einen Überschuss vor? (Zählung: hintergrund_zaehlung.py)
│   ├── lichtkurve.py         Einzelmessungen aus DR4, Suche nach Einbrüchen
│   ├── literatur.py          Vergleich mit Cotten & Song (2016) und Project Hephaistos
│   ├── isochronen.py · sternfarben.py   tiefste Hauptreihe (PARSEC), Sternfarben im Infrarot (BT-Settl)
│   ├── extinktion.py · auswahlfunktion.py   Staubkurve, Vollständigkeit von Gaia
│   ├── spektren.py · pma.py  Radialgeschwindigkeiten, Hipparcos–Gaia-Bewegungsanomalie
│   ├── pruefung.py           Regeln der Falsch-Positiv-Prüfung
│   ├── kacheln.py            HEALPix-Kacheln über die source_id
│   ├── katalog.py            Parquet-Katalog + DuckDB-Abfragen
│   └── …                     objekte, demo_daten, pipeline, bericht, sektoren, konfiguration
├── webapp/
│   ├── server.py             HTTP-Schnittstelle (FastAPI, OpenAPI unter /docs)
│   ├── galaxis.py            Auswertung, Sterne, Objekte, TESS, Export
│   ├── galaxis_download.py   Kachel-Download, Nachträge, Teil-Abfragen
│   ├── galaxis_werkzeuge.py  Mitbeweger, Bahnen (Monte-Carlo-Fächer), Gruppensuche je Stern
│   ├── dienst.py             TESS-Abgleich, Live-Daten, Links
│   ├── pruefliste.py         Prüfliste (SQLite) + Prüfläufe
│   ├── binaer.py             spaltenweises Binärformat
│   ├── static/               gebaute Oberfläche (wird mitgeliefert)
│   └── frontend/src/         karte.ts (GLSL) · bahn.ts · i18n.ts + texte/ (de/en) · picking.ts · belichtung.ts · panel.ts …
├── tests/                    355 pytest-Tests (ohne Internet)
└── docs/                     Projektseite (GitHub Pages) + Screenshots
```

---

## Entwicklung

```bash
pip install -r requirements.txt
python -m pytest -v                 # 355 Tests, ohne Internet (Verbindungen nach außen sind gesperrt)
python -m mypy                      # Typprüfung
python -m scanner.staubkarte        # 3D-Staubkarte einmalig erzeugen (~165 MB)
python -m scanner.hintergrund_zaehlung   # Hintergrundgalaxien neu zählen (nur nötig, um das mitgelieferte Ergebnis nachzuprüfen)
python -m scanner.validierung --karte   # Detektoren vermessen (--goldstandard, --gruppen, --literatur)
python -m scanner.lichtkurve <Nummer>    # Lichtkurve eines Sterns (DR4; --release dr3 für DR3-Nummern)
python -m scanner.herkunft --pruefe     # Daten unbeschädigt? (SHA-256)

cd webapp/frontend                  # Oberfläche (Node.js 22 ab 22.12, wie in CI)
npm ci
npm test                            # 50 Vitest-Tests
npm run build:demo                  # Online-Demo bauen (Daten vorher: python -m webapp.statisch)
npm run dev                         # Entwicklungsserver (zusätzlich: python -m webapp)
npm run build                       # Typprüfung + Build nach webapp/static/
```

Kommandozeile ohne Oberfläche: `python main.py --demo` (Probelauf) · `python main.py` (Bericht der Sonnenumgebung) · `python main.py --config config_dr3.toml` (alte DR3-Daten) · `python main.py --spalten` (Tabellen-Spalten anzeigen).

<details>
<summary><b>Häufige Probleme</b></summary>

| Problem | Lösung |
|---|---|
| Fehler **429** / „Archiv überlastet“ | Anonyme Nutzer teilen sich eine Warteschlange. Später erneut versuchen oder mit kostenlosem ESA-Konto anmelden. |
| Download sehr langsam | Am Release-Tag normal. Anhalten/Fortsetzen jederzeit, fertige Kacheln bleiben. |
| „Anmeldung abgelehnt“ | Benutzername/Passwort prüfen; neue Konten erst per E-Mail-Link bestätigen. |
| „Archiv gerade nicht erreichbar“ | Verbindung abgebrochen – kein falsches Passwort; beim nächsten Zugriff wird es erneut versucht. |
| `start.bat` meldet Fehler | Python 3.10+ mit *„Add to PATH“* installieren, `.venv` löschen, neu starten. |
| Objektkataloge fehlen | VizieR kurz nicht erreichbar – Spiegelserver werden probiert, sonst alle 10 Minuten erneut. |
| Ältere DR4-Kacheln ohne Doppelstern-Daten | „Fortsetzen“ klicken: Sie werden nach und nach durch neue ersetzt und bleiben bis dahin nutzbar. |
| „Bahn berechnen“ dauert ~25 s (Windows) | galpys C-Teil fehlt: `pip install -r requirements.txt` erneut ausführen (installiert das Paket `mkl`). Der erste Aufruf nach dem Start braucht ~9 s zum Laden des Potentials, danach < 0,1 s. |

</details>

---

## Grenzen und ehrliche Einordnung

- Gaia sieht nur **~1 % der Sterne der Milchstraße**; genaue Entfernungen gibt es nur in einer „Blase“ von einigen tausend Lichtjahren. Die andere Seite der Galaxis liegt hinter Staub.
- Das **Schema der Milchstraße** (Spiralarme, Balken) ist ein **Modell zur Orientierung, keine Messung**. Gemessene Spiralarme zeigen die Maser.
- Das **Bahnmodell der Karte** (Epizykel) ist eine Näherung für Scheibensterne. Die **genaue Bahn** (galpy) gilt für jeden Stern, das Potential von McMillan (2017) ist aber ebenfalls achsensymmetrisch: Balken, Spiralarme und Begegnungen mit Gaswolken fehlen. Fehlt die Radialgeschwindigkeit, ist die Bahn nur *eine* Möglichkeit.
- **Gebunden** heißt: mit den Messwerten verträglich. Die Massen sind grob geschätzt (±15 %), sehr weite Paare können Zufallsbegegnungen sein.
- Gaias **Doppelstern-Lösungen** mit dunklem, schwerem Begleiter erweisen sich bei Nachbeobachtung oft als fehlerhaft – die App sagt das dazu.
- WISE ist **unscharf** (6–12″): Infrarot-Licht von Nachbarn oder Hintergrundgalaxien kann einem Stern zugeschrieben werden – genau dafür gibt es die Prüfung.
- Der **HR-Detektor** findet Sterne, die 3 mag zu dunkel sind, zu 79 %, bei 2 mag nur noch zu 31 %; ferne, rote Zwerge verpasst er fast immer.
- Die **Staubkarte** reicht bis 260 pc; die Umrechnung in Gaia-Bänder ist auf etwa ±30 % unsicher. Die Wackel-Amplitude aus RUWE ist nur eine grobe Größenordnung.
- **DR4:** Bei rund 3 Mio. Doppelsternen fehlen Parallaxe und Eigenbewegung in der Haupttabelle (bekannter Fehler laut ESA). In der Sonnenumgebung holt die App beides aus den Doppelstern-Tabellen; in den Schichten „Helle Sterne“ und „Zufalls-Stichprobe“ fehlen diese Sterne noch. Einen Vertrauenswert wie `fidelity_v2` gibt es für DR4 noch nicht.
- Rund 5 % der DR4-Sterne haben keinen Partner in DR3. Für sie fehlt alles, was nur unter der alten Nummer zu finden ist (SIMBAD, Planeten, APOGEE/GALAH).
- **Lichtkurven:** „Kein Einbruch gefunden“ heißt nicht, dass es keinen gab – zwischen zwei Messungen liegen oft Wochen.
- Die **Bild-Unrundheit** trennt aufgelöste Doppelsterne in DR4 nur unvollkommen: Sie schließt auch rund 17 % der Sterne mit nachgewiesener Gaia-Bahn aus (die werden trotzdem gemeldet, weil Gaias Lösung Vorrang hat). Von den Sternen mit hohem RUWE ohne Bahnlösung fallen so viele heraus, dass einige echte Begleiter fehlen dürften.
- Alle Validierungen beziehen sich auf den **bisher geladenen Teil** des Himmels (DR4: 27 von 192 Kacheln).
- Lern- und Hobbyprojekt, **nicht mit der ESA verbunden**.

---

## Quellen und Zitierhinweise

- **Gaia:** *This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement.* – Gaia Collaboration, Vallenari et al. 2023, A&A 674, A1 (DR3).
- **AllWISE:** Wright et al. 2010, AJ 140, 1868; Cutri et al. 2013. **2MASS:** Skrutskie et al. 2006, AJ 131, 1163.
- **Entfernungen:** Bailer-Jones et al. 2021, AJ 161, 147. **TESS-TOIs:** Guerrero et al. 2021, ApJS 254, 39; NASA Exoplanet Archive.
- **Sternhaufen:** Hunt & Reffert 2023, A&A 673, A114. **Kugelsternhaufen:** Harris 1996 (2010 edition). **Maser:** Reid et al. 2019, ApJ 885, 131. **Pulsare:** ATNF, Manchester et al. 2005, AJ 129, 1993.
- **Gaia DR4:** Gaia Collaboration 2026 (arXiv:2612.02808) und Katalog-Validierung (arXiv:2612.02792); Parallaxen-Nullpunkt Lindegren et al. 2026 laut DR4-Dokumentation. **Lichtkurven:** Asymmetrie M nach Cody et al. 2014, AJ 147, 82.
- **Infrarot-Vergleich:** Cotten & Song 2016, ApJS 225, 15; Ren et al. 2024 (Radioquellen neben den Hephaistos-Kandidaten); Zackrisson et al. 2026, arXiv:2607.09460 (JWST). **Entfernungs-Vorwissen:** Bailer-Jones 2015, PASP 127, 994. **Isochronen:** PARSEC, Bressan et al. 2012, MNRAS 427, 127. **Auswahlfunktion:** Cantat-Gaudin et al. 2023, A&A 669, A55. **Bewegungsanomalie:** Kervella et al. 2022, A&A 657, A7.
- **Exoplaneten:** NASA Exoplanet Archive (Caltech/IPAC). **Objektnamen:** SIMBAD und Sesame, CDS Strasbourg.
- **Qualität der Astrometrie:** Rybizki et al. 2022, MNRAS 510, 2597 (`fidelity_v2`).
- **Methode Infrarot-Überschuss:** angelehnt an *Project Hephaistos*, Suazo et al. 2024, MNRAS 531, 695. **Bahnmodell:** Binney & Tremaine, *Galactic Dynamics*.
- **Bahnen:** galpy – Bovy 2015, ApJS 216, 29; Potential McMillan 2017, MNRAS 465, 76; Rotationskurve Eilers et al. 2019, ApJ 871, 120; Sonnenbewegung Schönrich et al. 2010, MNRAS 403, 1829 und Reid & Brunthaler 2020, ApJ 892, 39. **Populationen:** Bensby et al. 2014, A&A 562, A71.
- **Weite Doppelsterne:** El-Badry et al. 2021, MNRAS 506, 2269; Gezeitenradius Jiang & Tremaine 2010, MNRAS 401, 977; Massen nach Pecaut & Mamajek 2013, ApJS 208, 9. **Gaia-Doppelsternbahnen:** Gaia Collaboration, Arenou et al. 2023, A&A 674, A34.
- **Parallaxen-Nullpunkt:** Lindegren et al. 2021, A&A 649, A4 (Paket `gaiadr3-zeropoint`). **Staubwerte (GSP-Phot):** Andrae et al. 2023, A&A 674, A27.
- **3D-Staubkarte:** Edenhofer et al. 2024, A&A 685, A82; Umrechnung Casagrande & VandenBerg 2018, MNRAS 479, L102. **Farbgüte C\*:** Riello et al. 2021, A&A 649, A3. **RUWE-Wackeln:** Belokurov et al. 2020, MNRAS 496, 1922. **IPD-Werte:** Lindegren et al. 2021, A&A 649, A2.

---

## Entstehung

Entwickelt mit KI-Unterstützung (Claude Code). Anforderungen, Prioritäten und die Tests an echten Daten kamen von mir; große Teile des Codes hat die KI geschrieben.

---

## English summary

> Full English documentation: **[README.en.md](README.en.md)** · the app itself switches between German and English (button **DE/EN**).

**Gaia Scanner** is a decoupled full-stack platform for exploring ESA Gaia DR4 in an interactive 3D Milky Way and screening stars for anomalies — infrared excess as a possible waste-heat signature, hidden companions, high-velocity and HR-diagram outliers — with automated false-positive vetting (Gaia, AllWISE, 2MASS, SIMBAD) and the most likely natural explanation for every hit.

- **Data engineering:** async TAP/UWS jobs with server-side abort · HEALPix tiling via `source_id` integer ranges · Gaia DR4 tiles in small steps with binary orbits and masses · own AllWISE/2MASS crossmatch from DR4 positions and proper motions · Parquet + DuckDB with window-function dedup, schema evolution and deterministic SplitMix64 sampling · lossless 64-bit columnar binary transport.
- **Science:** numerical orbit integration with **galpy** in the McMillan (2017) potential plus Bensby (2014) population membership · wide-binary boundness test (El-Badry 2021) with perspective correction · CMD outliers by k-d-tree local density instead of σ-clipping (12,642 → 494 false alarms on the same 925,734 stars) · Ks−W3 infrared excess · per-star DR4 parallax zero-point and 3D dust map · Gaia DR4 binary orbits and companion masses · measured rate of chance background galaxies behind infrared hits · epicycle model mirrored in Python, TypeScript and GLSL (±1 Gyr) · TESS TOI matching with proper-motion epoch propagation · batched ADQL vetting.
- **Graphics:** custom GLSL pipeline · GPU colour picking (8.5× faster than CPU at 226k stars, near-constant cost) · density-based auto-exposure with Khronos PBR Neutral tone mapping · camera anchors for stable time-lapse videos.
- **Online demo:** the same UI as a static page on GitHub Pages, no installation – https://voyeger12.github.io/gaia-scanner/demo/
- **Exploration:** cluster and moving-group search (HDBSCAN + convergent-point method; recovers the Hyades' space motion), Monte-Carlo measurement errors, radial velocities from APOGEE/GALAH.
- **Quality:** 355 pytest + 43 Vitest tests (incl. galpy vs. astropy and Python vs. TypeScript orbit agreement < 1 cm), mypy type checking, detector sensitivity measured by injection–recovery plus expected false alarms per detector and a literature gold standard, CI on Ubuntu/Windows × Python 3.10/3.12 plus frontend build; bilingual UI and API (German/English).
- **How it was built:** developed with AI assistance (Claude Code); requirements, priorities and testing against real data were mine, large parts of the code were written by the AI.

---

<div align="center">

[MIT-Lizenz](LICENSE) · Das Repository enthält **keine** astronomischen Daten – sie werden zur Laufzeit von den Archiven geladen; es gelten die Bedingungen der jeweiligen Anbieter.

</div>
