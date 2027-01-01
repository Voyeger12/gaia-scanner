<div align="center">

**Deutsch** · [English](docs/README.en.md)

<img src="docs/bilder/banner.webp" alt="Gaia Scanner: Probabilistische Anomalieerkennung und wissenschaftliche Visualisierung für Gaia DR4" width="100%">

[![Tests](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml/badge.svg)](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml)
[![Release](https://img.shields.io/badge/Release-Argus_1.0-ff8ad4)](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0)
[![Lizenz](https://img.shields.io/badge/Lizenz-MIT-6b7686)](LICENSE)

[![Python](https://img.shields.io/badge/Python_3.14-171b22?style=flat-square&logo=python&logoColor=4B8BBE)](https://www.python.org)
[![PyTorch](https://img.shields.io/badge/PyTorch-171b22?style=flat-square&logo=pytorch&logoColor=EE4C2C)](https://pytorch.org)
[![NumPy](https://img.shields.io/badge/NumPy-171b22?style=flat-square&logo=numpy&logoColor=4DABCF)](https://numpy.org)
[![DuckDB](https://img.shields.io/badge/DuckDB-171b22?style=flat-square&logo=duckdb&logoColor=FFF000)](https://duckdb.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-171b22?style=flat-square&logo=fastapi&logoColor=00C7A3)](https://fastapi.tiangolo.com)
[![TypeScript](https://img.shields.io/badge/TypeScript-171b22?style=flat-square&logo=typescript&logoColor=3178C6)](https://www.typescriptlang.org)
[![Three.js](https://img.shields.io/badge/Three.js-171b22?style=flat-square&logo=threedotjs&logoColor=FFFFFF)](https://threejs.org)
[![WebGL2](https://img.shields.io/badge/WebGL2-171b22?style=flat-square&logo=webgl&logoColor=E8443A)](https://www.khronos.org/webgl/)

**[Online-Demo](https://voyeger12.github.io/gaia-scanner/demo/)** &nbsp;·&nbsp; **[Video](https://voyeger12.github.io/gaia-scanner/#video)** &nbsp;·&nbsp; **[Benchmark Dashboard](https://voyeger12.github.io/gaia-scanner/benchmarks/)** &nbsp;·&nbsp; **[Argus 1.0](#argus-10)** &nbsp;·&nbsp; **[Ergebnisse](#ergebnisse-und-benchmarks)** &nbsp;·&nbsp; **[Quickstart](#quickstart)** &nbsp;·&nbsp; **[Dokumentation](#dokumentation)**

</div>

Gaia Scanner ist eine Forschungssoftware, die 3,64 Millionen Sterne der Sonnenumgebung auf statistisch auffällige Messwerte untersucht. Sie verbindet eine Datenpipeline für Gaia DR4, 2MASS und AllWISE, vier klassische Detektoren mit kontrollierter Fehlalarmrate, das Transformer-Ensemble **Argus** und eine GPU-beschleunigte 3D-Karte, in der sich jeder Fund nachprüfen lässt.

## Scientific & Engineering Highlights

<img src="docs/bilder/highlights.webp" alt="Highlights: 3 641 552 analysierte Sterne. Zehn Transformer mit je 917 482 Parametern. 64,9 % Recall statt 41,3 % mit Gradient Boosting bei neun synthetischen Aufgaben. 255 546 Sterne im Final Holdout. ROC-AUC 0,975 bei 47 Staubscheiben und 0,909 bei 90 kataklysmischen Veränderlichen. Rund 150 FPS bei 4,87 Millionen Sternen. 500 000 Bahnen in 73 ms. 824 automatisierte Tests." width="100%">

Recall bei einem Meldebudget von 0,1 % je Frage. Was die einzelnen Prüfungen aussagen, steht unter [Wie die Ergebnisse zu lesen sind](#wie-die-ergebnisse-zu-lesen-sind).

## Die Plattform

| | Komponente | Aufgabe | Methoden |
|---|---|---|---|
| **1** | **Scientific Data Engineering** | Gaia DR4 laden, mit Infrarotkatalogen verknüpfen, prüfen und lokal abfragbar machen | TAP/UWS, Epochen-Crossmatch, HEALPix, Parquet, DuckDB |
| **2** | **Statistische Detektoren** | vier physikalisch motivierte Tests auf Infrarot-Überschuss, Begleiter, Raumgeschwindigkeit und Lage im HR-Diagramm | robuste Statistik, lokale False Discovery Rate, Injection-Recovery |
| **3** | **Argus 1.0** | gemeinsame Verteilung aller Messwerte lernen und Abweichungen davon melden | Self-Supervised Transformer, Mixture Density Modeling |
| **4** | **Scientific Visualization** | alle Sterne, Bahnen und Funde interaktiv untersuchen | WebGL2, GLSL, GPGPU, HDR-Rendering |

### Technologie-Stack

|  |  |
|---|---|
| **Data Engineering** | [![Python](https://img.shields.io/badge/Python_3.14-171b22?style=flat-square&logo=python&logoColor=4B8BBE)](https://www.python.org) [![DuckDB](https://img.shields.io/badge/DuckDB-171b22?style=flat-square&logo=duckdb&logoColor=FFF000)](https://duckdb.org) [![Apache Parquet](https://img.shields.io/badge/Apache_Parquet-171b22?style=flat-square&logo=apacheparquet&logoColor=50ABF1)](https://parquet.apache.org) [![pandas](https://img.shields.io/badge/pandas-171b22?style=flat-square&logo=pandas&logoColor=E70488)](https://pandas.pydata.org) [![SQLite](https://img.shields.io/badge/SQLite-171b22?style=flat-square&logo=sqlite&logoColor=4FB3E8)](https://sqlite.org) [![FastAPI](https://img.shields.io/badge/FastAPI-171b22?style=flat-square&logo=fastapi&logoColor=00C7A3)](https://fastapi.tiangolo.com) [![Pydantic](https://img.shields.io/badge/Pydantic-171b22?style=flat-square&logo=pydantic&logoColor=E92063)](https://docs.pydantic.dev) |
| **Machine Learning** | [![PyTorch](https://img.shields.io/badge/PyTorch-171b22?style=flat-square&logo=pytorch&logoColor=EE4C2C)](https://pytorch.org) [![AMD ROCm](https://img.shields.io/badge/AMD_ROCm-171b22?style=flat-square&logo=amd&logoColor=ED1C24)](https://rocm.docs.amd.com) [![NumPy](https://img.shields.io/badge/NumPy-171b22?style=flat-square&logo=numpy&logoColor=4DABCF)](https://numpy.org) [![SciPy](https://img.shields.io/badge/SciPy-171b22?style=flat-square&logo=scipy&logoColor=8CAAE6)](https://scipy.org) [![scikit-learn](https://img.shields.io/badge/scikit--learn-171b22?style=flat-square&logo=scikitlearn&logoColor=F7931E)](https://scikit-learn.org) |
| **Astrophysik** | [![Astropy](https://img.shields.io/badge/Astropy-171b22?style=flat-square)](https://www.astropy.org) [![galpy](https://img.shields.io/badge/galpy-171b22?style=flat-square)](https://www.galpy.org) [![HEALPix](https://img.shields.io/badge/HEALPix-171b22?style=flat-square)](https://healpix.sourceforge.io) [![ESA Gaia DR4](https://img.shields.io/badge/ESA_Gaia_DR4-171b22?style=flat-square)](https://www.cosmos.esa.int/gaia) [![NASA IRSA](https://img.shields.io/badge/NASA_IRSA-171b22?style=flat-square&logo=nasa&logoColor=E03C31)](https://irsa.ipac.caltech.edu) |
| **Visualisierung** | [![TypeScript](https://img.shields.io/badge/TypeScript-171b22?style=flat-square&logo=typescript&logoColor=3178C6)](https://www.typescriptlang.org) [![Three.js](https://img.shields.io/badge/Three.js-171b22?style=flat-square&logo=threedotjs&logoColor=FFFFFF)](https://threejs.org) [![WebGL2](https://img.shields.io/badge/WebGL2-171b22?style=flat-square&logo=webgl&logoColor=E8443A)](https://www.khronos.org/webgl/) [![GLSL](https://img.shields.io/badge/GLSL-171b22?style=flat-square&logo=opengl&logoColor=5586A4)](https://www.khronos.org/opengl/) [![Vite](https://img.shields.io/badge/Vite-171b22?style=flat-square&logo=vite&logoColor=9D7BFF)](https://vite.dev) |
| **Engineering** | [![pytest](https://img.shields.io/badge/pytest-171b22?style=flat-square&logo=pytest&logoColor=0A9EDC)](https://pytest.org) [![Vitest](https://img.shields.io/badge/Vitest-171b22?style=flat-square&logo=vitest&logoColor=A6D13A)](https://vitest.dev) [![mypy](https://img.shields.io/badge/mypy-171b22?style=flat-square)](https://mypy-lang.org) [![Ruff](https://img.shields.io/badge/Ruff-171b22?style=flat-square&logo=ruff&logoColor=D7FF64)](https://docs.astral.sh/ruff/) [![uv](https://img.shields.io/badge/uv-171b22?style=flat-square&logo=uv&logoColor=DE5FE9)](https://docs.astral.sh/uv/) [![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-171b22?style=flat-square&logo=githubactions&logoColor=2088FF)](https://github.com/features/actions) |

![Farben-Helligkeits-Diagramm mit 3,5 Millionen Sternen](docs/bilder/hr_diagramm.webp)

---

## Argus 1.0

<img src="docs/bilder/argus_banner.webp" alt="Argus 1.0: Self-Supervised Transformer-Ensemble für probabilistische Anomalieerkennung" width="100%">

**Argus ist ein eigenständiges Modell mit eigener Architektur, eigenem Trainingsverfahren, eigener Validierung und eigener Inferenz.** Es lernt ohne Labels, welche Kombinationen von Messwerten bei Sternen vorkommen. Für jeden Wert sagt es aus den übrigen eine Wahrscheinlichkeitsdichte voraus. Liegt die Messung weit im Rand dieser Dichte, meldet Argus den Stern und nennt den Messwert, der nicht passt.

### Neuronale Architektur

![Architektur von Argus: Fourier Feature Embedding, Attention Pooling, Transformer Encoder, Gaussian Mixture Density Head](docs/bilder/argus_architektur.webp)

| Technologie | Funktion in Argus |
|---|---|
| **Masked Feature Modeling** | Self-Supervised Learning: Ein Teil der Messwerte wird maskiert und aus den sichtbaren rekonstruiert. Zusammengehörige Werte wie W3 und W4 werden gemeinsam maskiert, damit keiner den anderen verrät |
| **Fourier Feature Embedding** | bildet jeden Messwert mit acht Frequenzen ab, damit das Modell auch Unterschiede von wenigen hundertstel Magnituden auflöst |
| **Attention Pooling** | drei gelernte Queries verdichten neun Kontextmerkmale zu drei Tokens |
| **Transformer Encoder** | vier Schichten mit Multi-Head Self-Attention über 16 Tokens |
| **Gaussian Mixture Density Head** | je Merkmal eine Dichte aus sechs Normalverteilungen, auch für mehrgipflige Zusammenhänge |
| **Measurement Uncertainty Modeling** | der Messfehler jedes Sterns geht in die Varianz ein, Rauschen gilt dadurch nicht als Anomalie |
| **Grouped Cross-Validation** | fünf Gruppen; Sterne mit gemeinsamer Infrarotquelle bleiben zusammen, damit nichts zwischen Training und Prüfung überläuft |
| **Out-of-Fold Ensemble** | jeden Stern beurteilen zwei Modelle, die ihn nicht kennen |
| **Muon & AdamW** | Muon für die Gewichtsmatrizen des Encoders, AdamW für alle übrigen Parameter |
| **NumPy Inference** | die App rechnet ohne PyTorch und ohne Grafikkarte, auf 1,5 · 10⁻¹³ genau wie das Original |

**Mathematischer Kern.** $G$ ist die maskierte Merkmalsgruppe, $\varepsilon_m$ der Messfehler des Sterns, $F$ die Verteilungsfunktion der vorhergesagten Dichte:

```math
p(x_m \mid x_{\setminus G}) = \sum_{k=1}^{6} \pi_k\, \mathcal{N}\!\left(x_m;\ \mu_k,\ \sigma_k^2 + \varepsilon_m^2\right), \qquad s_m = -\ln \min\!\left(F(x_m),\ 1 - F(x_m)\right)
```

Der Anomaliewert $s_m$ wird in einen Rang gegen rund 675 000 Vergleichssterne übersetzt. Gemeldet werden die auffälligsten 0,1 % je Frage.

### Latent Space

![Latent Stellar Representation, eingefärbt nach Temperatur und Metallgehalt](docs/bilder/latent_space.webp)

Die Zwischenschicht des Encoders liefert für jeden Stern ein Embedding. Es ordnet Sterne nach Temperatur und Metallgehalt, obwohl Argus diese Größen nie als Eingabe erhält. Als 32-dimensionales int8-Embedding dient es zwei Aufgaben: **Latent Similarity Search** vergleicht einen Stern in 0,6 s exakt mit allen 3,64 Millionen anderen, und der Abstand zum 20. Nachbarn zeigt seltene Sterntypen.

### Integration in die App

![Argus in der App: Rangliste, 3D-Karte und Urteil zu TW Hydrae](docs/bilder/14_argus.webp)

*TW Hydrae: W4 = 1,52 mag, vorhergesagt 7,23 mag (7,09 bis 7,36). Die Infotafel zeigt Messwert, Erwartungsbereich, mögliche Bildstörungen und die Übereinstimmung mit den Detektoren.*

**Modelle und Daten:** [Release Argus 1.0](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0) · [Modellkarte](argus/MODELLKARTE.md) · [Prüfplan](argus/PRUEFPLAN.md) · [Versuchsreihen](argus/README.md)

---

## Ergebnisse und Benchmarks

### Synthetischer Benchmark

![Recall von Argus und Histogram Gradient Boosting bei neun Aufgaben](docs/bilder/benchmark.webp)

Die Baseline sagt dieselben Merkmale mit Histogram Gradient Boosting (scikit-learn) voraus und arbeitet mit demselben Meldebudget. Kriterien, Programm und Modelle waren vor der Prüfung per SHA-256 eingefroren.

| Kriterium der Final Holdout Evaluation | Ergebnis (95-%-Bereich) | Vorab festgelegte Grenze |
|---|---:|---:|
| Mittlerer Recall, neun synthetische Aufgaben | **64,9 %** (64,6–65,2 %) | ≥ 60 % |
| Meldequote, vier Fragen | **0,385 %** (0,359–0,410 %) | ≤ 0,5 % |
| Meldequote bei 30 % fehlenden Werten | **0,33 %** (0,26–0,41 %) | ≤ 1,5 % |
| Meldequote bei doppeltem Messfehler | **0,82 %** (0,70–0,94 %) | ≤ 1,5 % |
| ROC-AUC, Staubscheiben | **0,975** (0,958–0,988) | ≥ 0,95 |
| ROC-AUC, kataklysmische Veränderliche | **0,909** (0,855–0,955) | ≥ 0,90 |

### Reale Referenzobjekte

![ROC-Kurve und ROC-AUC für Staubscheiben und kataklysmische Veränderliche](docs/bilder/referenzobjekte.webp)

### Shortcut Learning: geprüft und beziffert

![Recall mit ursprünglicher und angepasster Messschärfe](docs/bilder/shortcut.webp)

Die Nachprüfung zeigt, dass Argus bei abgeschwächten Sternen einen Umweg nutzt: Die Messschärfe der Parallaxe verrät einen Teil der Entfernung und damit der Leuchtkraft. Argus erkennt ungewöhnliche **Farben** zuverlässig. Ob ein Stern für seine Farbe zu leuchtschwach ist, beurteilt die Frage „Licht“ nur eingeschränkt, und die App zeigt diesen Hinweis an. Ohne die drei Abschwächungs-Aufgaben beträgt der mittlere Recall der Holdout Evaluation 60,4 %, die Baseline erreicht 42,7 %.

Bei diesen Aufgaben zählt laut Prüfplan eine Meldung aus irgendeiner der vier Fragen. Das Auswertungsprogramm zählte zuerst nur „Licht“ und wurde nach der Generalprobe, vor der Holdout Evaluation, angeglichen. Mit der ersten Zählweise läge der Mittelwert bei 59,4 %. Details: [Modellkarte](argus/MODELLKARTE.md).

### Detektoren auf dem vollständigen Katalog

Stand 17.12.2026, alle 192 Himmelskacheln:

| Detektor | Meldungen | Davon durch Zufall erwartet |
|---|---:|---:|
| Infrared Excess, Herkunft belegt | 1 942 | 114 Rauschen, 299 fremdes Licht |
| Infrared Excess, Herkunft offen | 34 967 | im Einzelfall nicht entscheidbar |
| Astrometric Companions (RUWE, Gaia-Bahnen) | 156 809 | 8 |
| High-Velocity Stars (> 200 km/s) | 10 303 | 202 |
| HR-Diagram Outliers | 943 | 280 |
| Argus 1.0, mindestens eine Frage | 16 261 | Budget 0,1 % je Frage |

![Recall der vier Detektoren bei künstlichen Signalen](docs/bilder/empfindlichkeit.webp)

<details>
<summary><b>Vergleich mit der Literatur</b></summary>

| Vergleich | Ergebnis |
|---|---|
| Project Hephaistos, 7 Dyson-Kandidaten (Suazo et al. 2024) | alle 7 mit Überschuss (14 bis 55 σ), Herkunft offen. Bei D und E hat JWST eine Hintergrundgalaxie gefunden (Zackrisson et al. 2026) |
| Trümmerscheiben (Cotten & Song 2016) | 298 von 525 auswertbaren Sternen mit Überschuss, bei den übrigen misst WISE höchstens 5 σ |
| Hipparcos–Gaia-Anomalie (Kervella et al. 2022) | 535 von 911 Sternen (59 ± 2 %) |
| Gaia-Doppelsternbahnen | 31 597 von 32 061 übernommen (98,6 %) |
| Goldstandard (`konfiguration/goldstandard.toml`) | 4 von 6 gemeldet, 2 von 2 Gegenproben ohne Meldung |
| Bedeckungsveränderliche in Lichtkurven | 20 von 20 erkannt |
| Künstliche Sternhaufen ab 40 Sternen | 86–100 % gefunden, je nach Entfernung |

Injection-Recovery und Literaturvergleich: gemessen am 16.12.2026 auf 89 Kacheln.

</details>

<details>
<summary><b>Aufschlüsselung der Meldungen</b></summary>

- **Infrared Excess, Herkunft offen:** 26 248 Sterne wären ohne das zusätzliche Licht für WISE unsichtbar, bei 3 707 steht ein zweiter Stern im selben Bildpunkt, bei 2 829 passt das Bild nicht zu einer Punktquelle, bei 2 183 leuchtet die Umgebung.
- **Begleiter mit Massenabschätzung:** 654 im Planetenbereich, 1 734 im Bereich Brauner Zwerge, 616 dunkle Begleiter, 1 768 enge Sternpaare oder dunkel.
- **HR-Diagram Outliers:** 320 Kandidaten für Weiße Zwerge mit rotem Begleiter, 38 zu leuchtschwach bei normalen Farben, 120 zu leuchtschwach ohne Infrarotmessung, 200 isoliert, 265 am Rand bekannter Typen.
- **Radialgeschwindigkeiten:** 9 163 Gaia-Werte sind wahrscheinlicher Fehlmessungen und zählen nicht mit.
- **Argus:** 3 335 807 Sterne beurteilbar. Staub 3 436, nahes Infrarot 3 465, sichtbares Licht 3 232, Bewegung 3 177, seltener Typ 3 368.

</details>

### Wie die Ergebnisse zu lesen sind

| Begriff | Bedeutung in diesem Projekt |
|---|---|
| **Synthetischer Benchmark** | Recall für künstlich veränderte echte Sterne. Misst Empfindlichkeit, nicht die Trefferquote am Himmel |
| **Reales Referenzobjekt** | bekanntes Objekt aus der Literatur. Geprüft wird, ob es vor vergleichbaren Sternen eingeordnet wird |
| **Statistische Auffälligkeit** | ein Messwert, der unter den übrigen unwahrscheinlich ist. Mehr sagt eine Meldung von Argus nicht aus |
| **Physikalische Interpretation** | Staub, Begleiter, Hintergrundgalaxie oder Messartefakt. Sie braucht zusätzliche Daten und eine Einzelprüfung |
| **Meldequote** | Anteil gemeldeter Sterne. Darin stecken auch echte Auffälligkeiten, sie ist deshalb keine Fehlalarmrate |
| **Offene Forschungsfragen** | Entkopplung von Messschärfe und Leuchtkraft, Entfernungen über 250 pc, BP/RP-Spektren, Bestätigung einzelner Kandidaten |

---

## Interaktive Visualisierung

<a href="https://voyeger12.github.io/gaia-scanner/#video"><img src="docs/video/vorschau.webp" alt="Kamerafahrt: Sonnenumgebung, TW Hydrae, Planetensystem HD 110067, kosmische Zeitachse" width="100%"></a>

<table>
<tr>
<td width="50%" valign="top"><img src="docs/bilder/01_uebersicht.webp" alt="Übersicht der Sonnenumgebung"><br><b>3D-Karte ohne Sternlimit</b><br>HDR-Rendering mit automatischer Belichtung, Auswahl per GPU-Picking, 7 167 Sternhaufen, 2 475 Pulsare, 4 849 Planetensysteme.</td>
<td width="50%" valign="top"><img src="docs/bilder/08_zeitachse.webp" alt="Milchstraße nach 120 Millionen Jahren"><br><b>Kosmische Zeitachse</b><br>Bahn jedes Sterns über ±1 Milliarde Jahre, symplektisch integriert im Potential von McMillan (2017).</td>
</tr>
<tr>
<td valign="top"><img src="docs/bilder/02_infrarot.webp" alt="TW Hydrae mit Infrarot-Überschuss"><br><b>Statistische Detektoren</b><br>Signifikanz, Fehlalarm-Wahrscheinlichkeit und naheliegende Erklärung zu jedem Fund. Im Bild: TW Hydrae, 134,3 σ in K<sub>s</sub>−W4.</td>
<td valign="top"><img src="docs/bilder/03_doppelstern.webp" alt="G 203-47 mit dunklem Begleiter"><br><b>Begleitermassen</b><br>Einordnung über Bahn und Leuchtkraft. Im Bild: G 203-47 in 7,5 pc, dunkler Begleiter mit 0,60 M<sub>☉</sub>.</td>
</tr>
<tr>
<td valign="top"><img src="docs/bilder/04_bahn.webp" alt="Bahn von Kapteyns Stern"><br><b>Monte-Carlo-Bahnen</b><br>200 Bahnen aus Gaias Fehlern und Korrelationen. Im Bild: Kapteyns Stern, bis 0,8 kpc ans Zentrum.</td>
<td valign="top"><img src="docs/bilder/06_gruppen.webp" alt="Gruppensuche in den Plejaden"><br><b>Sternhaufen und Mitbeweger</b><br>HDBSCAN und Konvergenzpunkt-Methode mit Kontrollprobe. Im Bild: die Plejaden mit 1 326 Sternen.</td>
</tr>
<tr>
<td valign="top"><img src="docs/bilder/12_lichtkurve.webp" alt="Lichtkurve aus Gaia DR4"><br><b>Lichtkurven</b><br>Einzelmessungen 2014–2020. Ein Einbruch zählt ab 5 σ in G und mit Bestätigung in BP und RP.</td>
<td valign="top"><img src="docs/bilder/05_planetensystem.webp" alt="HD 110067 mit sechs Planeten"><br><b>Planetensysteme</b><br>NASA Exoplanet Archive und TESS-Kandidaten, zugeordnet mit Epochen-Korrektur.</td>
</tr>
</table>

Dazu kommen Kandidaten-Prüfung gegen SIMBAD und Gaia-Klassifikation, Filter mit reproduzierbarem Export, Lasso mit eigenem HR-Diagramm, teilbare Ansichten und eine vollständig zweisprachige Oberfläche.

---

## Systemarchitektur und Technologie

![Systemarchitektur in fünf Ebenen](docs/bilder/plattform.webp)

| Baustein | Umsetzung | Gemessen |
|---|---|---|
| **Partitionierung** | `source_id // 2³⁵` ist der HEALPix-Index auf Stufe 12. Jede der 192 Kacheln ist ein ganzzahliger ID-Bereich, der Download jederzeit fortsetzbar | lückenlos und überlappungsfrei (Test) |
| **Crossmatch** | Position jedes Sterns per Eigenbewegung auf den Aufnahmetag der Infrarotquelle gerechnet, Radius 1,5″ | 14 391 von 14 392 (WISE) und 15 151 von 15 151 (2MASS) wie die ESA-Zuordnung |
| **Transport** | spaltenweises Binärformat, ohne Kopie als `Float32Array` und `BigInt64Array` lesbar | 4,87 Mio. Sterne: 248 MB in 2,1 s |
| **GPU-Picking** | Color-Picking über `gl_VertexID` in einem 21 × 21 Pixel großen Ausschnitt | 0,34 ms statt 2,89 ms (226 065 Sterne) |
| **Bahnintegration** | PEFRL-Verfahren in Float-Texturen, Kraftfeld 512 × 256 aus galpy | ≤ 1,1 pc Abweichung nach 1 Mrd. Jahren |

---

## Methodik der Detektoren

**Entfernung.** Bayes-Schätzung aus der nullpunktkorrigierten Parallaxe mit exponentiell abfallender Sterndichte als Prior (Bailer-Jones 2015). Der Parallaxenfehler ist an 16 388 weiten Doppelsternen geeicht.

```math
P(r \mid \varpi) \;\propto\; r^2\, e^{-r/L}\, \exp\!\left[-\frac{1}{2}\left(\frac{\varpi-\varpi_0-1000/r}{\sigma_\varpi}\right)^{2}\right], \qquad L = 1350\ \mathrm{pc}
```

| Detektor | Prüfgröße | Meldung |
|---|---|---|
| **Infrared Excess** | $z = \dfrac{C - C_0(\mathrm{BP-RP})}{\sqrt{\sigma_\star^2+\sigma_\mathrm{mess}^2}}$ mit $C = K_s - W3$ oder $K_s - W4$; $C_0$ ist der laufende Median über 401 Sterne | $z > 5$ |
| **Astrometric Companions** | RUWE je Helligkeitsklasse oder Bahnlösung aus Gaia DR4; ohne Sterne über der Hauptreihe und ohne aufgelöste Doppelbilder | $\mathrm{RUWE} > \max(1\text{,}4;\ \mathrm{Median}+5\sigma)$ |
| **High-Velocity Stars** | Geschwindigkeit gegen den Local Standard of Rest, in 3D oder als Untergrenze aus der Querbewegung | $v > 200\ \mathrm{km/s}$ |
| **HR-Diagram Outliers** | Dichte im staubkorrigierten HR-Diagramm und Abstand unter der tiefsten PARSEC-Hauptreihe | unter 3 von $10^6$ Sternen ähnlich, oder $5\sigma$ zu leuchtschwach |

**Dunkle Begleiter** folgen der Triage von Shahaf et al. (2019): Das Maß $\mathcal{A} = \frac{a_0}{\varpi} M_1^{-1/3} P^{-2/3}$ ist für leuchtende Begleiter nach oben begrenzt. Liegt die Messung über der Grenze für Einzelsterne und enge Sternpaare, gilt der Begleiter als dunkel (Benjamini-Hochberg, FDR < 1 %).

**Fehlalarme** werden je Treffer geschätzt: lokale FDR aus der gespiegelten Verteilung (Efron 2004) für Infrarot und RUWE, Monte-Carlo mit Gaias Messfehlern für Geschwindigkeiten, ein exakter bedingter Test im HR-Diagramm. Interstellarer Staub stammt aus der 3D-Karte von Edenhofer et al. (2024), Hintergrundgalaxien im WISE-Beam sind in AllWISE ausgezählt.

---

## Reproduzierbarkeit und Engineering

Auswertungen und Exporte speichern Commit, Paketversionen, einen Fingerabdruck der Einstellungen und SHA-256-Prüfsummen der Daten.

| Aussage | Unabhängiger Vergleich | Abweichung | Nachrechnen |
|---|---|---|---|
| Urteile von Argus 1.0 | neue Inferenz mit den veröffentlichten Modellen, 100 000 Sterne | bitgenau gleich | `python -m argus.release nachrechnen` |
| NumPy-Inferenz | PyTorch, 64 Bit | ≤ 1,5 · 10⁻¹³ | `tests/test_argus_app.py` |
| Bahnen auf der GPU | galpy, neun Testbahnen | ≤ 1,1 pc nach 1 Mrd. Jahren | `tests/bahnreferenz.py`, `npm test` |
| Positionen zu anderer Epoche | astropy | ≤ 0,1 mas über 20,5 Jahre | `tests/test_unabhaengig.py` |
| Parallaxenfehler | 16 388 weite Doppelsterne | Faktor 1,089 ± 0,010 | `python -m scanner.fehlereichung` |
| Injection-Recovery, Literatur | künstliche Signale, Fachkataloge | siehe [Ergebnisse](#ergebnisse-und-benchmarks) | `python -m scanner.validierung --karte --sterne 400000 --anzahl 1000` |
| Daten unverändert | SHA-256 je Datei | | `python -m scanner.herkunft --pruefe` |
| Grafiken dieser Seite | Katalog und Prüfberichte | | `python docs/gestaltung/bauen.py` |

- **Continuous Integration:** Windows, macOS und Ubuntu mit Python 3.14, dazu 3.13 auf Windows und Ubuntu, Einrichtung wie beim Anwender, Typprüfung mit mypy, Tests und Build der Oberfläche
- **Abhängigkeiten:** feste Versionen mit SHA-256-Prüfsummen für alle Systeme (`uv.lock`), Installation ohne fremden Code, Bestandsliste (SBOM) im Format CycloneDX
- **Sicherheit:** Maßstab sind OWASP ASVS 5.0.0 und BSI Grundschutz++, Pakete und Laufzeit werden bei jedem Pull Request und wöchentlich auf bekannte Lücken geprüft ([Sicherheitsrichtlinie](SECURITY.md))
- **Mutation Testing:** eingebaute Fehler in Kopien des Programms zeigen Lücken in der Testabdeckung
- **Datenverträge:** Spalten, Typen und Wertebereiche werden an sechs Übergaben geprüft
- **Modell-Release:** Gewichte, Kalibrierung, Aufteilung und Berichte versioniert mit Prüfsummen, eingefrorener Code als Tag `argus-1.0-eingefroren`

---

## Quickstart

Voraussetzung ist [Python 3.14](https://www.python.org/downloads/) (3.13 geht auch). Die Oberfläche liegt gebaut bei. Die Python-Umgebung belegt rund 700 MB, dazu kommen die geladenen Kataloge.

```bash
git clone https://github.com/Voyeger12/gaia-scanner.git
cd gaia-scanner
```

| System | Start |
|---|---|
| Windows | Doppelklick auf `start.bat` |
| macOS, Linux | `bash start.sh` |

Der erste Start richtet die Umgebung ein (1–5 Minuten) und öffnet `http://127.0.0.1:8000`. Ändern sich die Pakete durch ein Update, macht der nächste Start das von selbst. Jedes Paket wird mit seiner Prüfsumme verglichen.

1. **Sternkatalog laden:** Galaxis → Reiter **Daten** → **Gaia DR4** → Laden starten. Der Himmel kommt in 192 Kacheln, rund 3–4 Minuten je Kachel, jederzeit fortsetzbar. Ein kostenloses [ESA-Konto](https://www.cosmos.esa.int/web/gaia-users/register) gibt eine eigene Warteschlange.
2. **Argus aktivieren:** [argus-1.0-app.zip](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0) (231 MB) in den Ordner `daten/` entpacken und die App neu starten.

Ohne Installation: **[Online-Demo](https://voyeger12.github.io/gaia-scanner/demo/)** mit einer Auswahl echter Sterne, ohne Argus.

<details>
<summary><b>Manuelle Einrichtung</b></summary>

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
python -m pip install --require-hashes --only-binary :all: -r requirements.txt
python -m scanner.blas_weiterleitung   # Windows: schneller Bahnteil
python -m webapp --browser
```

Kataloge, Prüfliste und Zugangsdaten liegen in `daten/` und `zugang_gaia.txt`. Beide stehen in `.gitignore`.

</details>

<details>
<summary><b>Bedienung</b></summary>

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

</details>

<details>
<summary><b>Kommandozeile</b></summary>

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
| `python docs/gestaltung/bauen.py` | Messdiagramme dieser Seite zeichnen |

</details>

<details>
<summary><b>Konfiguration</b></summary>

Alle Schwellen, Tabellennamen und Pfade stehen in `konfiguration/config.toml`.

| Abschnitt | Inhalt |
|---|---|
| `[abfrage]` | Gaia-Tabellen, Qualitätsbedingungen, Nullpunkt und Fehlerfaktor der Parallaxen |
| `[infrarot]`, `[ruwe]`, `[geschwindigkeit]`, `[hr_diagramm]` | Schwellen der Detektoren |
| `[haufen]`, `[mitbeweger]`, `[bahnen]` | Gruppensuche, Nachbarn, Bahnintegration |
| `[galaxis]` | Himmelsschichten, Download, Lage der Sonne, Objektkataloge |
| `[pruefung]`, `[lichtkurve]` | Kandidaten-Prüfung, Suche nach Einbrüchen |
| `[argus]` | Ordner des Datenpakets |

</details>

<details>
<summary><b>Entwicklung</b></summary>

```bash
uv sync                         # Umgebung mit allen Werkzeugen; ohne uv siehe CONTRIBUTING.md
uv run python -m scanner.blas_weiterleitung   # Windows: schneller Bahnteil
python -m tests.parallel_lauf   # alle Tests auf allen Kernen, ohne Internet (einzeln: python -m pytest)
python -m mypy
python -m tests.mutationspruefung   # prüft die Tests mit eingebauten Fehlern (~25 min)

cd webapp/frontend        # Node.js 22
npm ci
npm test                  # Tests der Oberfläche
npm run dev               # Entwicklungsserver, dazu python -m webapp
npm run build             # nach webapp/static/
npm run build:demo        # Online-Demo, vorher python -m webapp.statisch
```

GitHub Actions prüft jeden Push auf Windows, macOS und Ubuntu mit Python 3.14, dazu 3.13 auf Windows und Ubuntu, und baut die Oberfläche.

</details>

<details>
<summary><b>Fehlerbehebung</b></summary>

| Meldung | Lösung |
|---|---|
| Fehler 429, „Archiv überlastet“ | Später fortsetzen oder mit ESA-Konto anmelden |
| „Anmeldung abgelehnt“ | Zugangsdaten prüfen; neue Konten zuerst per E-Mail bestätigen |
| Objektkataloge fehlen | VizieR ist nicht erreichbar; neuer Versuch alle 10 Minuten |
| `start.bat` bricht ab | Python 3.14 mit „Add to PATH“ installieren, neu starten |
| „Bahn berechnen“ dauert rund 25 s (Windows) | `python -m scanner.blas_weiterleitung` ausführen |

</details>

---

## Dokumentation

| Dokument | Inhalt |
|---|---|
| [Technische Dokumentation](docs/technik.md) | Datenpipeline, Astrometrie, Detektoren, Rendering, Betrieb |
| [Engineering-Log](docs/technik.md#engineering-log) | Probleme aus dem Betrieb mit Ursache und Lösung |
| [Sicherheitsarchitektur](docs/sicherheitsarchitektur.md) | Schichten, Grenzen und Prüfungen des ganzen Systems, alle Internetverbindungen |
| [Datenintegrität](docs/datenintegritaet.md) | Verhalten bei fehlenden, beschädigten oder ungeprüften Daten |
| [Entscheidungen](docs/entscheidungen.md) | Richtungsentscheidungen mit Begründung und verworfenen Alternativen |
| [Mitarbeit](CONTRIBUTING.md) | Zweck, Qualitätsregeln, Freigaben und Arbeitsablauf |
| [Argus: Modellkarte](argus/MODELLKARTE.md) | Nutzung, Gültigkeitsbereich, Ergebnisse, Einschränkungen, Lizenz |
| [Argus: Prüfplan](argus/PRUEFPLAN.md) | vorab festgelegte Kriterien der Final Holdout Evaluation |
| [Argus: Versuchsreihen](argus/README.md) | Ablationen, Architekturvergleich, Paketbau |
| [Projektseite](https://voyeger12.github.io/gaia-scanner/) | Video, Bilder, Überblick |

## Datenquellen

| Quelle | Verwendung |
|---|---|
| Gaia DR4 (ESA) | Ort, Parallaxe, Bewegung, Helligkeiten, Sternwerte, Lichtkurven |
| Gaia DR4, Doppelstern-Tabellen | Bahnen, Beschleunigungen, Massen; mit den Berichtigungen der ESA vom 02.12.2026 |
| AllWISE, 2MASS (IRSA) | Infrarot W1–W4, J, H, Ks; Zuordnung über Ort und Eigenbewegung |
| APOGEE DR17, GALAH DR3 | Radialgeschwindigkeiten, Metallgehalte |
| Edenhofer et al. (2024) | 3D-Staubkarte bis 260 pc |
| Hunt & Reffert (2023), Harris (2010), Reid et al. (2019), ATNF | Sternhaufen, Kugelsternhaufen, Maser, Pulsare |
| NASA Exoplanet Archive | Planeten, TESS-Kandidaten |
| SIMBAD, VizieR (CDS) | Namen, Objekttypen, Kataloge |

Die Sonnenumgebung umfasst alle Sterne bis 250 pc mit Parallaxe/Fehler über 10.

<details>
<summary><b>Quellen und Zitierhinweise</b></summary>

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

</details>

---

<div align="center">

Programm: [MIT-Lizenz](LICENSE). Gaia-Daten der ESA: [CC BY-NC 3.0 IGO](https://www.cosmos.esa.int/web/gaia-users/license), nur nicht kommerziell. Das betrifft `scanner/tabellen/esa_dr4_*.json` und die Sterne der Online-Demo. · Entwickelt mit KI-Unterstützung (Claude Code)

</div>
