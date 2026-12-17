<div align="center">

**Deutsch** · [English](docs/README.en.md)

# Gaia Scanner

**Durchmusterung der Sonnenumgebung mit Gaia DR4: 3,64 Millionen Sterne in 3D,<br>vier statistische Detektoren und ein eigenes neuronales Netz für auffällige Sterne**

[![Tests](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml/badge.svg)](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/Voyeger12/gaia-scanner?label=Release&color=ff8ad4)](https://github.com/Voyeger12/gaia-scanner/releases/latest)
![Lizenz](https://img.shields.io/badge/Lizenz-MIT-2ea44f)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)
![Three.js](https://img.shields.io/badge/Three.js-WebGL2-000000?logo=threedotjs&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?logo=duckdb&logoColor=black)
![PyTorch](https://img.shields.io/badge/PyTorch-Training-EE4C2C?logo=pytorch&logoColor=white)

<a href="https://voyeger12.github.io/gaia-scanner/#video"><img src="docs/video/vorschau.webp" alt="Kamerafahrt: Sonnenumgebung, TW Hydrae, Planetensystem HD 110067, kosmische Zeitachse" width="100%"></a>

**[Online-Demo](https://voyeger12.github.io/gaia-scanner/demo/)** · **[Video (27 s)](https://voyeger12.github.io/gaia-scanner/#video)** · **[Installation](#installation)** · **[Argus 1.0](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0)** · **[Technische Dokumentation](docs/technik.md)**

</div>

| 3 641 552 | 192 / 192 | 4 + 1 | 10 | ~150 fps | 686 |
|:---:|:---:|:---:|:---:|:---:|:---:|
| Sterne bis 250 pc | Himmelskacheln geladen | Detektoren + Argus | trainierte Transformer | bei 4,87 Mio. Sternen | automatische Tests |

## Inhalt

[Überblick](#überblick) · [Funktionen](#funktionen) · [Systemarchitektur](#systemarchitektur) · [Methodik der Detektoren](#methodik-der-detektoren) · [Argus](#argus) · [Ergebnisse](#ergebnisse) · [Nachweise](#nachweise) · [Installation](#installation) · [Bedienung](#bedienung) · [Datenquellen](#datenquellen) · [Kommandozeile](#kommandozeile) · [Konfiguration](#konfiguration) · [Entwicklung](#entwicklung) · [Fehlerbehebung](#fehlerbehebung) · [Quellen](#quellen-und-zitierhinweise)

---

## Überblick

Gaia Scanner lädt Gaia DR4 aus dem ESA-Archiv, ordnet jedem Stern Infrarotmessungen von 2MASS und AllWISE zu und sucht nach Sternen, deren Messwerte von vergleichbaren Sternen abweichen. Das Projekt besteht aus vier Teilen:

| Teil | Aufgabe | Technik |
|---|---|---|
| **Datenpipeline** | Archivabfragen, Crossmatch, Qualitätsprüfung, lokaler Katalog | TAP/UWS, ADQL, HEALPix, Parquet, DuckDB |
| **Detektoren** | vier Tests auf Infrarot-Überschuss, Begleiter, Tempo und Lage im HR-Diagramm, mit Fehlalarmrate | robuste Statistik, lokale FDR, Monte-Carlo, PARSEC-Isochronen |
| **Argus** | lernt den Zusammenhang aller Messwerte und meldet, was nicht dazu passt | Transformer mit Mischverteilungs-Ausgang, PyTorch, Inferenz in NumPy |
| **3D-Karte** | alle Sterne gleichzeitig, Bahnen über ±1 Milliarde Jahre | TypeScript, Three.js, GLSL, GPGPU |

![Farben-Helligkeits-Diagramm mit 3,5 Millionen Sternen](docs/bilder/15_hr_diagramm.webp)

*Alle Sterne des lokalen Katalogs mit gemessener Farbe. Orange: die 943 Treffer des HR-Detektors. Erzeugt mit `python docs/abbildungen.py`.*

---

## Funktionen

<table>
<tr>
<td width="50%" valign="top"><img src="docs/bilder/01_uebersicht.webp" alt="Übersicht der Sonnenumgebung"><br><b>3D-Karte ohne Sternlimit</b><br>Eigene GLSL-Pipeline: Farbe aus BP−RP über die Schwarzkörpertemperatur, Größe aus M<sub>G</sub>, automatische Belichtung, Auswahl per GPU-Picking. Zuschaltbar: 7 167 Sternhaufen, 145 Kugelsternhaufen, 199 Maser, 2 475 Pulsare, 4 840 Planetensysteme.</td>
<td width="50%" valign="top"><img src="docs/bilder/14_argus.webp" alt="Argus beurteilt TW Hydrae"><br><b>Argus</b><br>Fünf Fragen mit Ranglisten, gemessener gegen erwarteten Wert, Suche nach ähnlichen Sternen auf der inneren Karte des Netzes. Im Bild: TW Hydrae, W4 = 1,52 mag statt erwarteter 7,23 mag.</td>
</tr>
<tr>
<td valign="top"><img src="docs/bilder/02_infrarot.webp" alt="TW Hydrae mit Infrarot-Überschuss"><br><b>Vier Detektoren</b><br>Jeder Treffer mit Signifikanz, Fehlalarm-Wahrscheinlichkeit und der wahrscheinlichsten natürlichen Erklärung. Im Bild: die Staubscheibe von TW Hydrae mit 58,7 σ.</td>
<td valign="top"><img src="docs/bilder/03_doppelstern.webp" alt="G 203-47 mit dunklem Begleiter"><br><b>Begleitermassen</b><br>Bahnen aus Gaia DR4, eingeordnet als Planet, Brauner Zwerg, Stern, Sternpaar oder dunkel. Im Bild: G 203-47, 7,5 pc, dunkler Begleiter mit 0,60 M<sub>☉</sub>.</td>
</tr>
<tr>
<td valign="top"><img src="docs/bilder/08_zeitachse.webp" alt="Milchstraße nach 120 Millionen Jahren"><br><b>Kosmische Zeitachse</b><br>Die Grafikkarte integriert die Bahn jedes Sterns im Potential von McMillan (2017), symplektisch in 4. Ordnung. 500 000 Sterne über 1 Milliarde Jahre: 73 ms.</td>
<td valign="top"><img src="docs/bilder/04_bahn.webp" alt="Bahn von Kapteyns Stern"><br><b>Bahnen mit Messfehler</b><br>galpy über ±500 Millionen Jahre, 200 Monte-Carlo-Bahnen aus Gaias Fehlern und Korrelationen. Im Bild: Kapteyns Stern, bis 0,8 kpc ans Zentrum.</td>
</tr>
<tr>
<td valign="top"><img src="docs/bilder/06_gruppen.webp" alt="Gruppensuche in den Plejaden"><br><b>Sternhaufen und Mitbeweger</b><br>HDBSCAN und Konvergenzpunkt-Methode mit Kontrollprobe aus vertauschten Bewegungen. Im Bild: Die Suche um HD 23514 findet die Plejaden mit 1 276 Sternen.</td>
<td valign="top"><img src="docs/bilder/05_planetensystem.webp" alt="HD 110067 mit sechs Planeten"><br><b>Planetensysteme</b><br>NASA Exoplanet Archive und TESS-Kandidaten, zugeordnet mit Epochen-Korrektur der Eigenbewegung. Im Bild: HD 110067 mit sechs Planeten.</td>
</tr>
<tr>
<td valign="top"><img src="docs/bilder/12_lichtkurve.webp" alt="Lichtkurve aus Gaia DR4"><br><b>Lichtkurven</b><br>Einzelmessungen 2014–2020. Ein Einbruch zählt ab 5 σ in G und nur, wenn BP und RP ihn bestätigen.</td>
<td valign="top"><img src="docs/bilder/11_pruefung.webp" alt="Prüfliste"><br><b>Kandidaten-Prüfung</b><br>Automatischer Abgleich mit Gaia, AllWISE, 2MASS und SIMBAD, dazu Status, Notizen und CSV-Export.</td>
</tr>
</table>

Außerdem: Filter und reproduzierbarer Export, freies Einfärben, Lasso mit eigenem HR-Diagramm, Galaxis-Ansicht um Sgr A*, teilbare Links, Oberfläche und Server auf Deutsch und Englisch.

---

## Systemarchitektur

```mermaid
flowchart LR
  subgraph Q["Quellen"]
    GA["ESA Gaia-Archiv<br/>TAP / UWS"]
    IR["IRSA<br/>AllWISE, 2MASS"]
    VZ["VizieR, SIMBAD,<br/>NASA"]
  end
  subgraph S["scanner/ · Python"]
    AR["archiv/<br/>asynchrone Aufträge"]
    XM["infrarot_abgleich.py<br/>Crossmatch je Epoche"]
    KA[("Parquet<br/>192 HEALPix-Kacheln")]
    PH["physik/<br/>Entfernung, Staub, Bahnen"]
    DE["detektoren/<br/>4 Tests + FDR"]
  end
  subgraph A["argus/ · PyTorch, NumPy"]
    TR["10 Transformer<br/>Kreuzvalidierung"]
    PK[("Datenpaket<br/>Urteile, Gewichte, Karte")]
  end
  subgraph W["webapp/"]
    API["FastAPI<br/>DuckDB"]
    BI["Binärprotokoll<br/>Typed Arrays"]
    GL["TypeScript, Three.js<br/>GLSL, GPGPU"]
  end
  GA --> AR
  IR --> XM
  VZ --> AR
  AR --> KA
  XM --> KA
  KA --> PH --> DE --> KA
  KA --> TR --> PK
  KA --> API
  PK --> API
  API --> BI --> GL
```

| Baustein | Umsetzung | Gemessen |
|---|---|---|
| **Partitionierung** | `source_id // 2³⁵` ist der HEALPix-Index auf Stufe 12. Jede der 192 Kacheln ist dadurch ein ganzzahliger ID-Bereich, der Download lässt sich jederzeit unterbrechen | lückenlos und überlappungsfrei (Test) |
| **Crossmatch** | Jeder Stern wird mit seiner Eigenbewegung an den Aufnahmetag der WISE- oder 2MASS-Quelle zurückgerechnet, Radius 1,5″ | 14 391 von 14 392 (WISE) und 15 151 von 15 151 (2MASS) wie die offizielle ESA-Zuordnung |
| **Speicher** | eine Parquet-Datei je Kachel, SQL mit DuckDB direkt darauf, atomares Schreiben, Datenverträge an sechs Übergaben | Verletzung eines Vertrags hält den Vorgang an |
| **Transport** | spaltenweises Binärformat, 8 Byte ausgerichtet, ohne Kopie als `Float32Array` und `BigInt64Array` lesbar | 4,87 Mio. Sterne: 248 MB in 2,1 s |
| **Auswahl mit der Maus** | Color-Picking über `gl_VertexID` in einem 21 × 21 Pixel großen Ausschnitt | 0,34 ms statt 2,89 ms (226 065 Sterne) |
| **Bahnen auf der GPU** | PEFRL-Integrator (4. Ordnung) in Float-Texturen, Kraftfeld 512 × 256 aus galpy | höchstens 1,1 pc Abweichung von galpy nach 1 Mrd. Jahren |

<details>
<summary><b>Ordnerstruktur</b></summary>

| Ordner | Inhalt |
|---|---|
| `scanner/` | Rechnungen, Katalog, Archivzugriff, Messprogramme |
| `scanner/detektoren/`, `scanner/physik/` | Detektoren, Astrometrie, Photometrie, Bahnen |
| `argus/` | [Argus](argus/README.md): Netz, Training, Prüfung, Datenpaket |
| `webapp/` | Server, Download, Werkzeuge, Prüfliste |
| `webapp/frontend/` | Oberfläche in TypeScript und GLSL |
| `webapp/static/` | gebaute Oberfläche |
| `tests/` | Python-Tests |
| `konfiguration/` | Einstellungen, bekannte Sterne zum Prüfen |
| `docs/` | Projektseite, Online-Demo, [technische Dokumentation](docs/technik.md) |

</details>

---

## Methodik der Detektoren

**Entfernung.** Aus der Parallaxe $\varpi$ wird nach Abzug des Nullpunkts $\varpi_0$ je Stern eine Verteilung mit exponentiell abfallender Sterndichte als Vorwissen (Bailer-Jones 2015); angegeben werden Median und 16-/84-%-Grenzen. Der Parallaxenfehler ist an 16 388 weiten Doppelsternen geeicht (Faktor 1,089 ± 0,010).

```math
P(r \mid \varpi) \;\propto\; r^2\, e^{-r/L}\, \exp\!\left[-\frac{1}{2}\left(\frac{\varpi-\varpi_0-1000/r}{\sigma_\varpi}\right)^{2}\right], \qquad L = 1350\ \mathrm{pc}
```

**Interstellarer Staub** kommt aus der 3D-Karte von Edenhofer et al. (2024) und wird von Farbe und Helligkeit abgezogen.

| Detektor | Prüfgröße | Meldung |
|---|---|---|
| **Infrarot-Überschuss** | $z = \dfrac{C - C_0(\mathrm{BP-RP})}{\sqrt{\sigma_\star^2+\sigma_\mathrm{mess}^2}}$ mit $C = K_s - W3$ oder $K_s - W4$; $C_0$ ist der laufende Median über 401 Sterne | $z > 5$ |
| **Unsichtbarer Begleiter** | RUWE je Helligkeitsklasse oder Bahnlösung aus Gaia DR4; ohne Sterne über der Hauptreihe und ohne aufgelöste Doppelbilder | $\mathrm{RUWE} > \max(1{,}4;\ \mathrm{Median}+5\sigma)$ |
| **Schnellläufer** | Geschwindigkeit gegen den lokalen Ruhestandard, in 3D oder als Untergrenze aus der Querbewegung | $v > 200\ \mathrm{km/s}$ |
| **HR-Sonderling** | Dichte im staubfreien HR-Diagramm (k-d-Baum) und Abstand unter der tiefsten PARSEC-Hauptreihe | unter 3 von $10^6$ Sternen ähnlich, oder $5\sigma$ zu dunkel |

**Dunkle Begleiter.** Die Bahn des Lichtschwerpunkts liefert ein Maß, das für leuchtende Begleiter nach oben begrenzt ist (Shahaf et al. 2019). Liegt die Messung über der Grenze für einen Stern und für ein enges Sternpaar, gilt der Begleiter als dunkel. Die Auswahl hält die Falschentdeckungsrate nach Benjamini-Hochberg unter 1 %.

```math
\mathcal{A} \;=\; \frac{a_0}{\varpi}\; M_1^{-1/3}\; P^{-2/3}
```

**Fehlalarme.** Jeder Treffer bekommt eine Fehlalarm-Wahrscheinlichkeit: lokale FDR aus der gespiegelten Verteilung (Efron 2004) bei Infrarot und RUWE, Monte-Carlo mit Gaias Messfehlern beim Tempo, ein exakter bedingter Test im HR-Diagramm. Hintergrundgalaxien im WISE-Bildpunkt sind ausgezählt: 416 ± 18 je Quadratgrad heller als W3 = 12.

---

## Argus

Argus besteht aus zehn Transformern, die ohne Beispiele für „auffällig“ lernen. Im Training wird ein Teil der Messwerte eines Sterns verdeckt, und das Netz sagt aus den übrigen eine Wahrscheinlichkeitsverteilung dafür voraus. Liegt die Messung weit außen, ist der Stern auffällig, und der verdeckte Wert nennt den Grund.

```mermaid
flowchart LR
  B["13 bewertete Messwerte<br/>M_G, BP−RP, 7 Infrarotfarben,<br/>RUWE, Rauschen, Tempo, C*"] --> E["Einbettung<br/>Fourier-Merkmale,<br/>Breite 128"]
  K["9 Begleitwerte<br/>Helligkeit, Messschärfe,<br/>Nachbarn, Bildform"] --> P["Attention Pooling<br/>3 Bausteine"]
  E --> T["4 Transformer-Schichten<br/>8 Köpfe"]
  P --> T
  T --> M["Mischverteilung<br/>6 Normalverteilungen<br/>je Messwert"]
  T --> I["Innere Sternkarte<br/>32 Richtungen, 8 Bit"]
  M --> R["Rang gegen<br/>675 000 Vergleichssterne"]
  R --> F["Staub · Infrarot ·<br/>Licht · Bewegung"]
  I --> G["Seltener Typ ·<br/>ähnliche Sterne"]
```

Vorhergesagt wird die Verteilung der wahren Werte. Der Messfehler $\varepsilon_m$ des einzelnen Sterns kommt danach hinzu, damit Rauschen nicht als Auffälligkeit zählt. $G$ ist die Gruppe der gemeinsam verdeckten Werte:

```math
p(x_m \mid x_{\setminus G}) = \sum_{k=1}^{6} \pi_k\, \mathcal{N}\!\left(x_m;\ \mu_k,\ \sigma_k^2 + \varepsilon_m^2\right), \qquad s_m = -\ln \min\!\left(F(x_m),\ 1 - F(x_m)\right)
```

Ein Stern wird gemeldet, wenn er bei einer Frage unter den auffälligsten 0,1 % seiner Vergleichsgruppe liegt.

| Eigenschaft | Wert |
|---|---|
| Parameter je Netz | 917 482 |
| Training je Netz | 2,70 Mio. Sterne, 30 Durchgänge, 17 Minuten auf einer Radeon RX 9070 XT |
| Optimierer | Muon für die Gewichtsmatrizen, AdamW für den Rest; Lernrate 0,003, Stapel 2048 |
| Aufteilung | fünf Sterngruppen mit je zwei Netzen; Sterne mit gemeinsamer Infrarotquelle liegen immer in derselben Gruppe |
| Urteil | nur von den zwei Netzen, die den Stern nicht gelernt haben |
| Anwendung | reines NumPy, stimmt mit PyTorch (64 Bit) auf 1,5 · 10⁻¹³ überein |
| Ähnliche Sterne | exakte Suche in 3,64 Mio. Sternen, 0,6 s |

### Schlussprüfung

Kriterien, Programm und Netze wurden vorab mit Prüfsummen eingefroren. Danach lief die Prüfung einmal, an 255 546 Sternen, die kein Netz gelernt hat.

![Argus 1.0 gegen Entscheidungsbäume bei neun Aufgaben](docs/bilder/17_argus_pruefung.webp)

| Kriterium | Ergebnis (95-%-Bereich) | Grenze |
|---|---:|---:|
| Treffer, Mittel der neun Aufgaben | **64,9 %** (64,6 bis 65,2 %) | ≥ 60 % |
| Entscheidungsbäume, gleiche Aufgaben | 41,3 % | |
| Meldequote, vier Fragen | **0,385 %** | ≤ 0,5 % |
| Meldequote bei 30 % fehlenden Werten | **0,33 %** | ≤ 1,5 % |
| Meldequote bei doppeltem Messfehler | **0,82 %** | ≤ 1,5 % |
| ROC-Fläche, 47 bekannte Staubscheiben | **0,975** (0,958 bis 0,988) | ≥ 0,95 |
| ROC-Fläche, 90 kataklysmische Veränderliche | **0,909** (0,855 bis 0,955) | ≥ 0,90 |

Bei „Licht“ zählt eine Meldung aus irgendeiner der vier Fragen. Eine Nachprüfung an 20 000 anderen Sternen je Stufe, mit der Messschärfe entsprechend schwächerer Sterne, ergab bei 0,2 / 0,5 / 1 mag 49,0 / 76,6 / 79,9 %. Zählweise, Gültigkeitsbereich und alle Einzelwerte: [Modellkarte](argus/MODELLKARTE.md), [Prüfplan](argus/PRUEFPLAN.md), [Versuchsreihen](argus/README.md).

**Datenpaket für die App:** [argus-1.0-app.zip](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0) in den Ordner `daten/` entpacken und die App neu starten. Grafikkarte und PyTorch werden dafür nicht gebraucht.

---

## Ergebnisse

### Auswertung des Katalogs

Stand 17.12.2026: 3 641 552 Sterne, alle 192 Kacheln bis 250 pc.

| Detektor | Treffer | Durch Zufall zu erwarten |
|---|---:|---:|
| Infrarot-Überschuss, belegt | 1 942 | 114 durch Rauschen, 299 durch fremdes Licht |
| Infrarot-Überschuss, Herkunft offen | 34 967 | siehe Gründe |
| Unsichtbarer Begleiter | 156 809 | 8 |
| Schnellläufer | 10 303 | 202 |
| HR-Sonderling | 943 | 280 |
| **Argus**, mindestens eine Frage | 16 261 | Budget 0,1 % je Frage |

<details>
<summary><b>Aufschlüsselung der Treffer</b></summary>

- **Infrarot, Herkunft offen:** Bei 26 248 Sternen wäre der Stern ohne das zusätzliche Licht für WISE unsichtbar, bei 3 707 steht ein zweiter Stern im selben Bildpunkt, bei 2 829 passt das Bild nicht zu einem Punkt, bei 2 183 leuchtet die Umgebung.
- **Begleiter mit Massenangabe:** 654 Planeten, 1 734 Braune Zwerge, 616 dunkle Begleiter, 1 768 enge Sternpaare oder dunkel.
- **HR-Diagramm:** 320 Weiße Zwerge mit rotem Begleiter, 38 zu dunkel bei normalen Farben, 120 zu dunkel ohne Infrarotmessung, 200 einzeln stehend, 265 seltene Typen am Rand.
- **Radialgeschwindigkeiten:** 9 163 Gaia-Werte sind wahrscheinlicher eine Fehlmessung als echt und zählen nicht mit.
- **Argus:** 3 335 807 Sterne beurteilbar. Meldungen: Staub 3 436, nahes Infrarot 3 465, sichtbares Licht 3 232, Bewegung 3 177, seltener Typ 3 368.

</details>

### Empfindlichkeit der Detektoren

![Wiedergefundener Anteil je Detektor und Stärke](docs/bilder/16_empfindlichkeit.webp)

*Injection-Recovery vom 16.12.2026 auf 89 Kacheln (`python -m scanner.validierung --karte --sterne 400000 --anzahl 1000`).*

| Detektor | 50 % gefunden ab | Grundrate |
|---|---|---:|
| Schnellläufer | +195 ± 2 km/s Querbewegung | 0,278 ± 0,008 % |
| Unsichtbarer Begleiter | RUWE zwischen 1,4 und 1,6 | 4,30 ± 0,03 % |
| Infrarot-Überschuss | Höchstwert 49 %; sonnenähnliche Sterne in 25–150 pc: 73–77 % bei 0,5 mag | 0,048 ± 0,003 % |
| HR-Sonderling | 2,60 mag unter Normal | 0,045 ± 0,003 % |

### Vergleich mit der Literatur

| Vergleich | Ergebnis |
|---|---|
| Project Hephaistos, 7 Dyson-Kandidaten (Suazo et al. 2024) | alle 7 mit Überschuss (14 bis 55 σ), Herkunft offen. Bei D und E hat JWST eine Hintergrundgalaxie gefunden (Zackrisson et al. 2026) |
| Trümmerscheiben (Cotten & Song 2016) | 298 von 525 auswertbaren Sternen mit Überschuss erfasst, bei den übrigen 227 misst WISE höchstens 5 σ |
| Hipparcos–Gaia-Anomalie (Kervella et al. 2022) | 535 von 911 Sternen (59 ± 2 %) |
| Gaias eigene Doppelsternbahnen | 31 597 von 32 061 übernommen (98,6 %) |
| Goldstandard (`konfiguration/goldstandard.toml`) | 4 von 6 gemeldet (TW Hydrae, V4046 Sgr, Kapteyns Stern, HD 84937), 2 von 2 Gegenproben ohne Treffer (Barnards Stern, Tau Ceti) |
| Bedeckungsveränderliche, Lichtkurven | 20 von 20 erkannt |
| Künstliche Sternhaufen ab 40 Sternen | 86–100 % gefunden, je nach Entfernung |

*Gemessen am 16.12.2026 auf 89 Kacheln.*

---

## Nachweise

Die Ergebnisse lassen sich nachrechnen. Auswertungen und Exporte speichern Code-Stand, Paketversionen, einen Fingerabdruck der Einstellungen und SHA-256-Prüfsummen der Daten.

| Aussage | Unabhängiger Vergleich | Abweichung | Nachrechnen |
|---|---|---|---|
| Bahnen auf der Grafikkarte | galpy, neun Testbahnen | ≤ 1,1 pc nach 1 Mrd. Jahren | `tests/bahnreferenz.py`, `npm test` |
| Bahnen in Kartenkoordinaten | astropy | 10⁻¹² pc bei t = 0 | `python -m pytest tests` |
| Himmelsposition zu anderer Epoche | astropy | ≤ 0,1 mas über 20,5 Jahre | `tests/test_unabhaengig.py` |
| Infrarot-Zuordnung | ESA-Tabellen für DR3 | 1 von 14 392 | [Technische Dokumentation](docs/technik.md) |
| Parallaxenfehler | 16 388 weite Doppelsterne | Faktor 1,089 ± 0,010 | `python -m scanner.fehlereichung` |
| Empfindlichkeit, Literatur, Goldstandard | künstliche Signale, Fachkataloge | siehe [Ergebnisse](#ergebnisse) | `python -m scanner.validierung --karte --literatur --goldstandard` |
| Argus in der App | PyTorch, 64 Bit | 1,5 · 10⁻¹³ | `tests/test_argus_app.py` |
| Urteile von Argus 1.0 | neue Rechnung mit den veröffentlichten Netzen, 100 000 Sterne | bitgenau gleich | `python -m argus.release nachrechnen` |
| Daten unverändert | SHA-256 je Datei | | `python -m scanner.herkunft --pruefe` |

582 Python-Tests und 104 Oberflächentests laufen bei jedem Push auf Ubuntu und Windows. Eine Mutationsprüfung baut gezielt Fehler in Kopien des Programms ein und kontrolliert, ob die Tests sie finden. Ursachen und Lösungen aus dem Betrieb stehen im [Engineering-Log](docs/technik.md#engineering-log).

---

## Installation

Voraussetzungen: [Python 3.10+](https://www.python.org/downloads/) und eine Internetverbindung. Die Oberfläche liegt gebaut bei.

```bash
git clone https://github.com/Voyeger12/gaia-scanner.git
cd gaia-scanner
```

| System | Start |
|---|---|
| Windows | Doppelklick auf `start.bat` |
| macOS, Linux | `bash start.sh` |

Der erste Start richtet die Umgebung ein (1–3 Minuten) und öffnet `http://127.0.0.1:8000`.

<details>
<summary>Manuelle Einrichtung</summary>

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python -m webapp --browser
```
</details>

### Erster Datensatz

1. Startbildschirm → **Galaxis** → Reiter **Daten** → **Gaia DR4** → Laden starten.
2. Der Himmel kommt in 192 Kacheln, rund 3–4 Minuten je Kachel. Anhalten und Fortsetzen geht jederzeit.
3. Die Detektoren werten nach jeder Kachel neu aus.
4. Ein kostenloses [ESA-Konto](https://www.cosmos.esa.int/web/gaia-users/register) gibt eine eigene Warteschlange im Archiv (Knopf **Anmelden**).

Kataloge, Prüfliste und Zugangsdaten liegen in `daten/` und `zugang_gaia.txt`. Beide stehen in `.gitignore`.

---

## Bedienung

| Eingabe | Aktion |
|---|---|
| Linke Maustaste | Drehen |
| Rechte Maustaste | Verschieben |
| Mausrad | Zoomen |
| Klick / Doppelklick | Details / Hinfliegen |
| `/` | Suche |
| `Leertaste` | Zeitachse starten und anhalten |
| `F` | Fokus-Lupe |
| `L` | Lasso |
| `R` | Ansicht zurücksetzen |
| `C` | Link zur Ansicht kopieren |
| `Esc` | Auswahl aufheben |

Adress-Parameter für teilbare Ansichten: `quelle`, `zentrum`, `suche`, `reiter`, `zeitmodus`, `zeit`, `drehen=0`, `panel=0`, `lang`.

```
http://127.0.0.1:8000/?zentrum=sgra&zeitmodus=kosmisch&zeit=120000000
```

---

## Datenquellen

| Quelle | Verwendung |
|---|---|
| Gaia DR4 (ESA) | Ort, Parallaxe, Bewegung, Helligkeiten, Sternwerte, Lichtkurven |
| Gaia DR4, Doppelstern-Tabellen | Bahnen, Beschleunigungen, Massen |
| AllWISE, 2MASS (IRSA) | Infrarot W1–W4, J, H, Ks; Zuordnung über Ort und Eigenbewegung |
| APOGEE DR17, GALAH DR3 | Radialgeschwindigkeiten, Metallgehalte |
| Edenhofer et al. (2024) | 3D-Staubkarte bis 260 pc |
| Hunt & Reffert (2023), Harris (2010), Reid et al. (2019), ATNF | Sternhaufen, Kugelsternhaufen, Maser, Pulsare |
| NASA Exoplanet Archive | Planeten, TESS-Kandidaten |
| SIMBAD, VizieR (CDS) | Namen, Objekttypen, Kataloge |

Die Sonnenumgebung umfasst alle Sterne bis 250 pc mit Parallaxe/Fehler über 10.

---

## Kommandozeile

| Befehl | Funktion |
|---|---|
| `python -m webapp --browser` | App starten |
| `python main.py` | Bericht der Sonnenumgebung als Markdown mit Diagrammen |
| `python main.py --demo` | Bericht mit künstlichen Daten |
| `python -m scanner.lichtkurve <Nummer>` | Lichtkurve eines Sterns auswerten |
| `python -m scanner.staubkarte` | 3D-Staubkarte erzeugen (~165 MB) |
| `python -m scanner.kraftfeld` | Kraftfeld der Milchstraße für die Zeitachse neu berechnen (~4 Minuten) |
| `python -m scanner.validierung --karte` | Empfindlichkeit messen; auch `--goldstandard`, `--literatur`, `--gruppen` |
| `python -m scanner.fehlereichung` | Parallaxenfehler an weiten Doppelsternen eichen |
| `python -m scanner.hintergrund_zaehlung` | Hintergrundgalaxien in AllWISE zählen |
| `python -m scanner.herkunft --pruefe` | Prüfsummen des Katalogs kontrollieren |
| `python -m argus.release nachrechnen` | Urteile von Argus mit den Netzen neu berechnen |
| `python docs/abbildungen.py` | Messdiagramme dieser Seite zeichnen |

---

## Konfiguration

Alle Schwellen, Tabellennamen und Pfade stehen in `konfiguration/config.toml`.

| Abschnitt | Inhalt |
|---|---|
| `[abfrage]` | Gaia-Tabellen, Qualitätsbedingungen, Nullpunkt und Fehlerfaktor der Parallaxen |
| `[infrarot]`, `[ruwe]`, `[geschwindigkeit]`, `[hr_diagramm]` | Schwellen der Detektoren |
| `[haufen]`, `[mitbeweger]`, `[bahnen]` | Gruppensuche, Nachbarn, Bahnintegration |
| `[galaxis]` | Himmelsschichten, Download, Lage der Sonne, Objektkataloge |
| `[pruefung]`, `[lichtkurve]` | Kandidaten-Prüfung, Suche nach Einbrüchen |
| `[argus]` | Ordner des Datenpakets |

---

## Entwicklung

```bash
pip install -r requirements.txt
python -m tests.parallel_lauf   # 582 Tests auf allen Kernen, ohne Internet (einzeln: python -m pytest)
python -m mypy
python -m tests.mutationspruefung   # prüft die Tests mit eingebauten Fehlern (~25 min)

cd webapp/frontend        # Node.js 22
npm ci
npm test                  # 104 Tests
npm run dev               # Entwicklungsserver, dazu python -m webapp
npm run build             # nach webapp/static/
npm run build:demo        # Online-Demo, vorher python -m webapp.statisch
```

GitHub Actions prüft jeden Push auf Ubuntu und Windows mit Python 3.10 und 3.12 und baut die Oberfläche.

---

## Fehlerbehebung

| Meldung | Lösung |
|---|---|
| Fehler 429, „Archiv überlastet“ | Später fortsetzen oder mit ESA-Konto anmelden |
| „Anmeldung abgelehnt“ | Zugangsdaten prüfen; neue Konten zuerst per E-Mail bestätigen |
| Objektkataloge fehlen | VizieR ist nicht erreichbar; neuer Versuch alle 10 Minuten |
| `start.bat` bricht ab | Python mit „Add to PATH“ installieren, `.venv` löschen, neu starten |
| „Bahn berechnen“ dauert rund 25 s (Windows) | `pip install -r requirements.txt` erneut ausführen (Paket `mkl`) |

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
- **Methode Infrarot-Überschuss:** angelehnt an *Project Hephaistos*, Suazo et al. 2024, MNRAS 531, 695.
- **Argus:** Attention Pooling, Lee et al. 2019, ICML; Messfehler in Mischverteilungen, Bovy et al. 2011, Ann. Appl. Stat. 5, 1657. **Fehlalarmraten:** Efron 2004, JASA 99, 96; Benjamini & Hochberg 1995, JRSS B 57, 289.
- **Bahnen:** galpy – Bovy 2015, ApJS 216, 29; Potential McMillan 2017, MNRAS 465, 76; Rechenverfahren Omelyan, Mryglod & Folk 2002, Comput. Phys. Commun. 146, 188; Sonnenbewegung Schönrich et al. 2010, MNRAS 403, 1829. **Populationen:** Bensby et al. 2014, A&A 562, A71.
- **Weite Doppelsterne:** El-Badry et al. 2021, MNRAS 506, 2269; Gezeitenradius Jiang & Tremaine 2010, MNRAS 401, 977; Massen nach Mann et al. 2019, ApJ 871, 63. **Positionen zu anderen Epochen:** Butkevich & Lindegren 2014, A&A 570, A62. **Gaia-Doppelsternbahnen:** Gaia Collaboration, Arenou et al. 2023, A&A 674, A34.
- **Parallaxen-Nullpunkt:** Lindegren et al. 2021, A&A 649, A4 (Paket `gaiadr3-zeropoint`). **Staubwerte (GSP-Phot):** Andrae et al. 2023, A&A 674, A27.
- **3D-Staubkarte:** Edenhofer et al. 2024, A&A 685, A82; Extinktionskurve Zhang, Green & Rix 2023, MNRAS 524, 1855; Sternspektren BT-Settl, Allard et al. 2012. **Farbgüte C\*:** Riello et al. 2021, A&A 649, A3. **Dunkle Begleiter:** Shahaf et al. 2019, MNRAS 487, 5610; 2023, MNRAS 518, 2991. **Staub bei 22 µm:** Xue et al. 2016, ApJS 224, 23. **RUWE-Wackeln (DR3):** Belokurov et al. 2020, MNRAS 496, 1922. **IPD-Werte:** Lindegren et al. 2021, A&A 649, A2.

---

<div align="center">

[MIT-Lizenz](LICENSE) · Entwickelt mit KI-Unterstützung (Claude Code)

</div>
