<div align="center">

**Deutsch** · [English](docs/README.en.md)

# Gaia Scanner

**3D-Karte der Milchstraße aus Gaia DR4 mit vier Detektoren für auffällige Sterne**

[![Tests](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml/badge.svg)](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml)
![Lizenz](https://img.shields.io/badge/Lizenz-MIT-2ea44f)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)
![Three.js](https://img.shields.io/badge/Three.js-WebGL2-000000?logo=threedotjs&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?logo=duckdb&logoColor=black)
![Sprachen](https://img.shields.io/badge/UI-Deutsch%20%7C%20English-555)

<a href="https://voyeger12.github.io/gaia-scanner/#video"><img src="docs/video/vorschau.webp" alt="Kamerafahrt: Sonnenumgebung, TW Hydrae, Planetensystem HD 110067, kosmische Zeitachse" width="100%"></a>

**[Online-Demo](https://voyeger12.github.io/gaia-scanner/demo/)** · **[Video (27 s)](https://voyeger12.github.io/gaia-scanner/#video)** · **[Installation](#installation)** · **[Technische Dokumentation](docs/technik.md)**

</div>

## Inhalt

[Funktionen](#funktionen) · [Installation](#installation) · [Bedienung](#bedienung) · [Datenquellen](#datenquellen) · [Detektoren](#detektoren) · [Architektur](#architektur) · [Kommandozeile](#kommandozeile) · [Konfiguration](#konfiguration) · [Entwicklung](#entwicklung) · [Fehlerbehebung](#fehlerbehebung) · [Quellen](#quellen-und-zitierhinweise)

---

## Funktionen

### 3D-Karte der Sonnenumgebung

![Übersicht mit 1,8 Millionen Sternen](docs/bilder/01_uebersicht.webp)

Alle geladenen Sterne gleichzeitig in WebGL2, ohne Obergrenze. Ein Lasttest mit 4,9 Millionen Sternen lief mit rund 150 Bildern pro Sekunde. Zuschaltbar sind 7 167 Sternhaufen, 145 Kugelsternhaufen, 199 Maser, 2 475 Pulsare und 4 840 Planetensysteme.

### Vier Detektoren

![TW Hydrae mit Infrarot-Überschuss](docs/bilder/02_infrarot.webp)

Infrarot-Überschuss, unsichtbare Begleiter, Schnellläufer und seltene Sterne im HR-Diagramm. Die Infotafel nennt zu jedem Treffer Messwerte, Fehlalarm-Wahrscheinlichkeit und die wahrscheinlichste natürliche Erklärung. Im Bild: TW Hydrae, 60 pc entfernt, Staubscheibe mit 58,7 σ.

### Argus

![Argus beurteilt TW Hydrae](docs/bilder/14_argus.webp)

Argus besteht aus zehn eigenen neuronalen Netzen. Jedes hat an 2,7 Millionen Sternen gelernt, welche Messwerte zusammenpassen, und sagt verdeckte Werte aus den übrigen voraus. Einen Stern beurteilen nur die zwei Netze, die ihn nicht gelernt haben. Der Reiter **Argus** stellt fünf Fragen: Staub, nahes Infrarot, sichtbares Licht, Bewegung und seltener Typ. Zu jeder gibt es eine Rangliste, auf Wunsch ohne die Treffer der vier Detektoren. Die Infotafel nennt den gemessenen und den erwarteten Wert, mögliche Bildstörungen und den Grund, falls ein Stern nicht beurteilbar ist. **Ähnliche Sterne finden** vergleicht einen Stern mit allen anderen auf der inneren Sternkarte des Netzes. Im Bild: TW Hydrae, bei 22 µm 5,72 mag heller als erwartet.

Die App rechnet ohne Grafikkarte und ohne PyTorch. Dafür [argus-1.0-app.zip](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0) in den Ordner `daten/` entpacken und die App neu starten. Aufbau, Prüfung und Bau des Pakets: [argus/README.md](argus/README.md).

### Doppelsterne und Begleitermassen

![G 203-47 mit dunklem Begleiter](docs/bilder/03_doppelstern.webp)

Bahnen, Umlaufzeiten und Massen aus den Doppelstern-Tabellen von Gaia DR4. Begleiter werden als Planet, Brauner Zwerg, Stern, enges Sternpaar oder „schwer, aber dunkel“ eingeordnet. Als dunkel gilt ein Begleiter nur, wenn weder ein Stern noch ein Sternpaar die gemessene Bahn erklären kann. Im Bild: G 203-47 in 7,5 pc Entfernung, ein Stern mit 0,27 Sonnenmassen und einem dunklen Begleiter von 0,60 Sonnenmassen.

### Bahnen durch die Milchstraße

![Bahn von Kapteyns Stern](docs/bilder/04_bahn.webp)

Numerische Bahn über ±500 Millionen Jahre im Potential von McMillan (2017), berechnet mit galpy. 200 Monte-Carlo-Bahnen zeigen die Unsicherheit durch Messfehler. Im Bild: Kapteyns Stern, ein Halo-Stern, der sich dem Zentrum auf 0,8 kpc nähert.

### Kosmische Zeitachse

![Milchstraße nach 120 Millionen Jahren](docs/bilder/08_zeitachse.webp)

±300 000 Jahre geradlinig oder ±1 Milliarde Jahre um das Zentrum der Milchstraße. Die Grafikkarte löst für jeden Stern die Bewegungsgleichung im Massenmodell von McMillan (2017).

### Planetensysteme

![HD 110067 mit sechs Planeten](docs/bilder/05_planetensystem.webp)

Bekannte Planeten aus dem NASA Exoplanet Archive und TESS-Kandidaten am Ort des Sterns. Planeten sind anklickbar.

### Sternhaufen und Mitbeweger

![Gruppensuche um einen Plejadenstern](docs/bilder/06_gruppen.webp)

Gruppensuche um jeden Stern mit HDBSCAN und Konvergenzpunkt-Methode, abgeglichen mit dem Katalog von Hunt & Reffert (2023). Mitbeweger erhalten eine Wahrscheinlichkeit, Nachbarn eine Prüfung auf gravitative Bindung. Im Bild: Die Suche um HD 23514 findet die Plejaden (Melotte 22) mit 1 276 Sternen.

<table>
<tr>
<td width="50%" valign="top"><img src="docs/bilder/12_lichtkurve.webp" alt="Lichtkurve aus Gaia DR4"><br><b>Lichtkurven</b><br>Einzelmessungen 2014–2020 aus Gaia DR4 mit Suche nach Helligkeitseinbrüchen. Ein Einbruch zählt, wenn BP und RP ihn bestätigen.</td>
<td width="50%" valign="top"><img src="docs/bilder/11_pruefung.webp" alt="Prüfliste"><br><b>Kandidaten-Prüfung</b><br>Automatischer Abgleich mit Gaia, AllWISE, 2MASS und SIMBAD. Status, Notizen und CSV-Export je Kandidat.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/bilder/09_filter.webp" alt="Filter"><br><b>Filter und Export</b><br>Vorlagen, Schichten, Wertebereiche und Detektor-Treffer. Export als ZIP mit Einstellungen, Code-Stand und Datenstand.</td>
<td width="50%" valign="top"><img src="docs/bilder/10_farben.webp" alt="Sterne nach Geschwindigkeit eingefärbt"><br><b>Einfärben</b><br>Farbe und Größe nach Entfernung, Geschwindigkeit, Leuchtkraft, Farbindex, Infrarot, Höhe oder RUWE.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/bilder/07_galaxis.webp" alt="Galaxis mit Sgr A* als Mittelpunkt"><br><b>Galaxis-Ansicht</b><br>Sgr A* als Mittelpunkt, mit Sternhaufen, Pulsaren und Masern. Zuschaltbares Spiralarm-Schema.</td>
<td width="50%" valign="top"><b>Weitere Funktionen</b><br>
Suche nach Namen (SIMBAD) und Gaia-Nummern<br>
Lasso-Auswahl mit eigenem HR-Diagramm<br>
Fokus-Lupe unter dem Mauszeiger<br>
Teilbare Ansichten per Link<br>
Oberfläche und Server-Texte auf Deutsch und Englisch<br>
Online-Demo ohne Installation<br>
Künstliche Demo-Galaxis für den Betrieb ohne Archiv</td>
</tr>
</table>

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

## Detektoren

| Detektor | Kriterium | Häufigste Ursache |
|---|---|---|
| Infrarot-Überschuss | Ks−W3 oder Ks−W4 mehr als 5 σ über Sternen gleicher Farbe; Messfehler je Stern, Staub abgezogen, Nachbarsterne, zu schwache Sterne und fremdes Licht als „Herkunft offen“ gekennzeichnet | Staubscheibe, junger Stern, Hintergrundgalaxie |
| Unsichtbarer Begleiter | RUWE über max(1,4; Median + 5 σ) je Helligkeitsklasse, oder eine Bahnlösung aus Gaia DR4; ohne Sterne über der Hauptreihe und ohne SB2-Systeme | Roter Zwerg, Weißer Zwerg, Brauner Zwerg |
| Schnellläufer | Über 200 km/s gegen den lokalen Ruhestandard | Halo-Stern |
| HR-Sonderling | Unter 3 von einer Million Sternen ähnlich, oder 5 σ unter jeder möglichen Hauptreihe (PARSEC) | Weißer Zwerg mit rotem Zwerg, Unterzwerg |

### Auswertung

Stand 16.12.2026: 2 802 920 Sterne aus 148 von 192 Kacheln.

| Detektor | Treffer | Davon als falsch zu erwarten |
|---|---:|---:|
| Infrarot-Überschuss, belegt | 1 570 | 91 durch Rauschen, 236 durch fremdes Licht |
| Infrarot-Überschuss, Herkunft offen | 26 656 | nicht einzeln entscheidbar |
| Unsichtbarer Begleiter | 120 553 | 6 |
| Schnellläufer | 8 023 | 156 |
| HR-Sonderling | 778 | siehe unten |

**Infrarot:** Wie in den Fachkatalogen werden zwei Fragen getrennt beantwortet: Gibt es einen Überschuss (mehr als 5 σ)? Und kommt er vom Stern? „Belegt“ heißt, beides ist geklärt. Bei den übrigen nennt die App den Grund für den Vorbehalt: 19 995 Sterne wären ohne das zusätzliche Licht für WISE unsichtbar, bei 2 865 steht ein zweiter Stern im selben Bildpunkt, bei 2 137 passt das Bild nicht zu einem Punkt, und bei 1 659 leuchtet die Umgebung selbst. Das wird an den 300 nächsten Sternen gemessen, die bei 12 µm unsichtbar sein müssten.

**Begleiter:** 462 sind nachweislich dunkel, 1 354 entweder ein enges Sternpaar oder dunkel. Dazu kommen 482 Planeten und 1 318 Braune Zwerge. Die übrigen sind gewöhnliche Sterne oder noch ohne Massenangabe.

**HR-Diagramm:** 29 Sterne sind zu dunkel für jede Hauptreihe und haben dabei normale Farben. Bei 251 verrät das Infrarotlicht einen Weißen Zwerg mit rotem Begleiter, 96 sind ohne Infrarotmessung offen. 168 stehen allein im Diagramm, 234 sind seltene Typen an seinem Rand.

6 979 Radialgeschwindigkeiten aus Gaia gelten als Fehlmessung und zählen nicht mit. Ohne diese Prüfung wären vier von zehn Schnellläufern falsch.

### Empfindlichkeit

Künstliche Auffälligkeiten bekannter Stärke in 400 000 echten Sternen, 1 000 Testfälle je Stufe (`python -m scanner.validierung --karte`):

| Detektor | 50 % gefunden ab | Grundrate |
|---|---|---:|
| Schnellläufer | +195 km/s Querbewegung | 0,28 % |
| Unsichtbarer Begleiter | RUWE zwischen 1,4 und 1,6 | 4,30 % |
| Infrarot-Überschuss | höchstens 49 %, die übrigen Sterne sind für WISE zu schwach oder haben störende Nachbarn. Sonnenähnliche Sterne in 25–150 pc: 73–77 % bei 0,5 mag | 0,05 % |
| HR-Sonderling | 2,60 mag unter Normal | 0,05 % |

Gemessen am 16.12.2026 auf 89 Kacheln. Eine Karte nach Entfernung und Sternfarbe zeigt die App unter **Ebenen → Wie gut sind die Detektoren?**

### Vergleich mit der Literatur

| Vergleich | Ergebnis |
|---|---|
| Project Hephaistos, 7 Dyson-Kandidaten (Suazo et al. 2024) | alle 7 mit klarem Überschuss (14 bis 55 σ), Herkunft offen. Bei D und E hat JWST eine Galaxie dahinter gefunden |
| Cotten & Song (2016), Trümmerscheiben | 298 von 525 auswertbaren Sternen mit Überschuss erfasst: 157 belegt, 141 mit offener Herkunft. Bei 227 misst WISE keinen Überschuss über 5 σ. Von unseren hellen belegten Treffern (G < 11) sind 42 % bekannte Scheiben |
| Hipparcos–Gaia-Anomalie (Kervella et al. 2022) | 535 von 911 Sternen (59 ± 2 %) |
| Goldstandard, Einzelobjekte (`konfiguration/goldstandard.toml`) | 4 von 6 gemeldet (TW Hydrae, V4046 Sgr, Kapteyns Stern, HD 84937) |
| Goldstandard, Gegenproben | 2 von 2 ohne Treffer (Barnards Stern, Tau Ceti) |
| Gruppensuche, künstliche Haufen ab 40 Sternen | 86–100 % gefunden, je nach Entfernung |

---

## Architektur

```mermaid
flowchart LR
  subgraph Quellen["Datenquellen"]
    GA["ESA Gaia-Archiv"]
    IR["IRSA: AllWISE, 2MASS"]
    VZ["VizieR, SIMBAD, NASA"]
  end
  subgraph Domaene["scanner/"]
    AR["archiv/<br/>Netzwerk"]
    KA["katalog.py<br/>Parquet, DuckDB"]
    DE["detektoren/, physik/<br/>Auswertung"]
  end
  subgraph Web["webapp/"]
    GD["galaxis*.py, server.py<br/>FastAPI"]
    BI["binaer.py<br/>Binärformat"]
  end
  GL["Browser<br/>TypeScript, GLSL"]
  GA & IR & VZ --> AR --> KA <--> DE
  KA --> GD --> BI --> GL
```

| Ordner | Inhalt |
|---|---|
| `scanner/` | Rechnungen, Katalog, Archivzugriff, Messprogramme |
| `argus/` | [Argus](argus/README.md): Netz, Training, Prüfung, Datenpaket für die App |
| `webapp/` | Server, Download, Werkzeuge, Prüfliste |
| `webapp/frontend/` | Oberfläche in TypeScript und GLSL |
| `webapp/static/` | Gebaute Oberfläche |
| `tests/` | Python-Tests |
| `konfiguration/` | Einstellungen, Abweichungen für Gaia DR3, bekannte Sterne zum Prüfen |
| `docs/` | Projektseite, Online-Demo, [technische Dokumentation](docs/technik.md) |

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
- **Bahnen:** galpy – Bovy 2015, ApJS 216, 29; Potential McMillan 2017, MNRAS 465, 76; Rechenverfahren Omelyan, Mryglod & Folk 2002, Comput. Phys. Commun. 146, 188; Sonnenbewegung Schönrich et al. 2010, MNRAS 403, 1829. **Populationen:** Bensby et al. 2014, A&A 562, A71.
- **Weite Doppelsterne:** El-Badry et al. 2021, MNRAS 506, 2269; Gezeitenradius Jiang & Tremaine 2010, MNRAS 401, 977; Massen nach Mann et al. 2019, ApJ 871, 63. **Positionen zu anderen Epochen:** Butkevich & Lindegren 2014, A&A 570, A62. **Gaia-Doppelsternbahnen:** Gaia Collaboration, Arenou et al. 2023, A&A 674, A34.
- **Parallaxen-Nullpunkt:** Lindegren et al. 2021, A&A 649, A4 (Paket `gaiadr3-zeropoint`). **Staubwerte (GSP-Phot):** Andrae et al. 2023, A&A 674, A27.
- **3D-Staubkarte:** Edenhofer et al. 2024, A&A 685, A82; Extinktionskurve Zhang, Green & Rix 2023, MNRAS 524, 1855; Sternspektren BT-Settl, Allard et al. 2012. **Farbgüte C\*:** Riello et al. 2021, A&A 649, A3. **Dunkle Begleiter:** Shahaf et al. 2019, MNRAS 487, 5610; 2023, MNRAS 518, 2991. **Staub bei 22 µm:** Xue et al. 2016, ApJS 224, 23. **RUWE-Wackeln (DR3):** Belokurov et al. 2020, MNRAS 496, 1922. **IPD-Werte:** Lindegren et al. 2021, A&A 649, A2.

---

<div align="center">

[MIT-Lizenz](LICENSE) · Entwickelt mit KI-Unterstützung (Claude Code)

</div>
