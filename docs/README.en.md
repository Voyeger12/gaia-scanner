<div align="center">

[Deutsch](../README.md) · **English**

# Gaia Scanner

**3D map of the Milky Way built from Gaia DR4, with four detectors for unusual stars**

[![Tests](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml/badge.svg)](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml)
![Licence](https://img.shields.io/badge/Licence-MIT-2ea44f)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)
![Three.js](https://img.shields.io/badge/Three.js-WebGL2-000000?logo=threedotjs&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?logo=duckdb&logoColor=black)
![Languages](https://img.shields.io/badge/UI-Deutsch%20%7C%20English-555)

<a href="https://voyeger12.github.io/gaia-scanner/en/#video"><img src="video/vorschau.webp" alt="Camera flight: solar neighbourhood, TW Hydrae, planetary system HD 110067, cosmic timeline" width="100%"></a>

**[Online demo](https://voyeger12.github.io/gaia-scanner/demo/?lang=en)** · **[Video (27 s)](https://voyeger12.github.io/gaia-scanner/en/#video)** · **[Installation](#installation)** · **[Technical documentation](technical.md)**

</div>

## Contents

[Features](#features) · [Installation](#installation) · [Controls](#controls) · [Data sources](#data-sources) · [Detectors](#detectors) · [Architecture](#architecture) · [Command line](#command-line) · [Configuration](#configuration) · [Development](#development) · [Troubleshooting](#troubleshooting) · [Sources](#sources-and-citation-notes)

---

## Features

### 3D map of the solar neighbourhood

![Overview with 1.8 million stars](bilder/01_uebersicht.webp)

All loaded stars at once in WebGL2, with no upper limit. A load test with 4.9 million stars ran at about 150 frames per second. Optional layers: 7,167 star clusters, 145 globular clusters, 199 masers, 2,475 pulsars and 4,840 planetary systems.

### Four detectors

![TW Hydrae with infrared excess](bilder/02_infrarot.webp)

Infrared excess, invisible companions, high-velocity stars and rare stars in the HR diagram. For every hit the info panel lists measurements, false-alarm probability and the most likely natural explanation. Shown: TW Hydrae at 60 pc, dust disc at 58.7 σ.

### Argus

![Argus judging TW Hydrae](bilder/14_argus.webp)

Argus consists of ten neural networks built for this project. Each learned from 2.7 million stars which measurements belong together and predicts hidden values from the others. A star is judged only by the two networks that did not learn it. The **Argus** tab asks five questions: dust, near infrared, visible light, motion and rare type. Each has a ranking, optionally without the hits of the four detectors. The info panel shows the measured and the expected value, possible image artefacts and, if a star cannot be judged, the reason. **Find similar stars** compares a star with all others on the network's internal star map. Shown: TW Hydrae, 5.72 mag brighter than expected at 22 µm.

The app needs neither a graphics card nor PyTorch for this. Unpack [argus-1.0-app.zip](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0) into the `daten/` folder and restart the app. Design, tests and how to build the package: [argus/README.md](../argus/README.md) (in German).

### Binary stars and companion masses

![G 203-47 with a dark companion](bilder/03_doppelstern.webp)

Orbits, periods and masses from the Gaia DR4 binary tables. Companions are classified as planet, brown dwarf, star, close pair of stars, or “massive but dark”. A companion counts as dark only if neither a star nor a pair of stars can explain the measured orbit. Shown: G 203-47 at 7.5 pc, a 0.27 solar-mass star with a dark companion of 0.60 solar masses.

### Orbits through the Milky Way

![Orbit of Kapteyn's Star](bilder/04_bahn.webp)

Numerical orbit over ±500 million years in the McMillan (2017) potential, computed with galpy. 200 Monte Carlo orbits show the uncertainty from measurement errors. Shown: Kapteyn's Star, a halo star that comes within 0.8 kpc of the centre.

### Cosmic timeline

![Milky Way after 120 million years](bilder/08_zeitachse.webp)

±300,000 years in straight lines or ±1 billion years around the centre of the Milky Way. The graphics card solves the equation of motion for every star in the mass model of McMillan (2017).

### Planetary systems

![HD 110067 with six planets](bilder/05_planetensystem.webp)

Known planets from the NASA Exoplanet Archive and TESS candidates at the position of the star. Planets are clickable.

### Star clusters and co-moving stars

![Group search around a Pleiades star](bilder/06_gruppen.webp)

Group search around any star with HDBSCAN and the convergent-point method, matched against the Hunt & Reffert (2023) catalogue. Co-moving stars get a probability, neighbours a check for gravitational binding. Shown: the search around HD 23514 recovers the Pleiades (Melotte 22) with 1,276 stars.

<table>
<tr>
<td width="50%" valign="top"><img src="bilder/12_lichtkurve.webp" alt="Light curve from Gaia DR4"><br><b>Light curves</b><br>Individual measurements 2014–2020 from Gaia DR4 with a search for dips. A dip counts when BP and RP confirm it.</td>
<td width="50%" valign="top"><img src="bilder/11_pruefung.webp" alt="Review list"><br><b>Candidate vetting</b><br>Automatic cross-check with Gaia, AllWISE, 2MASS and SIMBAD. Status, notes and CSV export per candidate.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="bilder/09_filter.webp" alt="Filters"><br><b>Filters and export</b><br>Presets, layers, value ranges and detector hits. ZIP export with settings, code version and data version.</td>
<td width="50%" valign="top"><img src="bilder/10_farben.webp" alt="Stars coloured by velocity"><br><b>Colouring</b><br>Colour and size by distance, velocity, luminosity, colour index, infrared, height or RUWE.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="bilder/07_galaxis.webp" alt="Galaxy centred on Sgr A*"><br><b>Galaxy view</b><br>Centred on Sgr A*, with star clusters, pulsars and masers. Optional spiral-arm scheme.</td>
<td width="50%" valign="top"><b>More features</b><br>
Search by name (SIMBAD) and Gaia number<br>
Lasso selection with its own HR diagram<br>
Focus lens under the mouse pointer<br>
Shareable views by link<br>
Interface and server texts in German and English<br>
Online demo without installation<br>
Synthetic demo galaxy for use without the archive</td>
</tr>
</table>

---

## Installation

Requirements: [Python 3.10+](https://www.python.org/downloads/) and an internet connection. The built interface is included.

```bash
git clone https://github.com/Voyeger12/gaia-scanner.git
cd gaia-scanner
```

| System | Start |
|---|---|
| Windows | Double-click `start.bat` |
| macOS, Linux | `bash start.sh` |

The first start sets up the environment (1–3 minutes) and opens `http://127.0.0.1:8000`.

<details>
<summary>Manual setup</summary>

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python -m webapp --browser
```
</details>

### First data set

1. Start screen → **Galaxy** → tab **Data** → **Gaia DR4** → start loading.
2. The sky arrives in 192 tiles, about 3–4 minutes per tile. Pause and resume at any time.
3. The detectors run again after every tile.
4. A free [ESA account](https://www.cosmos.esa.int/web/gaia-users/register) gives you your own archive queue (button **Sign in**).

Catalogues, review list and credentials are stored in `daten/` and `zugang_gaia.txt`. Both are listed in `.gitignore`.

---

## Controls

| Input | Action |
|---|---|
| Left mouse button | Rotate |
| Right mouse button | Pan |
| Mouse wheel | Zoom |
| Click / double-click | Details / fly there |
| `/` | Search |
| `Space` | Start and stop the timeline |
| `F` | Focus lens |
| `L` | Lasso |
| `R` | Reset view |
| `C` | Copy link to this view |
| `Esc` | Clear selection |

Address parameters for shareable views: `quelle`, `zentrum`, `suche`, `reiter`, `zeitmodus`, `zeit`, `drehen=0`, `panel=0`, `lang`.

```
http://127.0.0.1:8000/?lang=en&zentrum=sgra&zeitmodus=kosmisch&zeit=120000000
```

---

## Data sources

| Source | Use |
|---|---|
| Gaia DR4 (ESA) | Position, parallax, motion, magnitudes, stellar parameters, light curves |
| Gaia DR4 binary tables | Orbits, accelerations, masses |
| AllWISE, 2MASS (IRSA) | Infrared W1–W4, J, H, Ks; matched by position and proper motion |
| APOGEE DR17, GALAH DR3 | Radial velocities, metallicities |
| Edenhofer et al. (2024) | 3D dust map out to 260 pc |
| Hunt & Reffert (2023), Harris (2010), Reid et al. (2019), ATNF | Star clusters, globular clusters, masers, pulsars |
| NASA Exoplanet Archive | Planets, TESS candidates |
| SIMBAD, VizieR (CDS) | Names, object types, catalogues |

The solar neighbourhood contains all stars within 250 pc with parallax/error above 10.

---

## Detectors

| Detector | Criterion | Most common cause |
|---|---|---|
| Infrared excess | Ks−W3 or Ks−W4 more than 5 σ above stars of the same colour; per-star errors, dust removed, neighbouring stars, stars too faint for WISE and unrelated light marked as “origin open” | Dust disc, young star, background galaxy |
| Invisible companion | RUWE above max(1.4; median + 5 σ) per magnitude bin, or an orbit solution from Gaia DR4; excluding stars above the main sequence and SB2 systems | Red dwarf, white dwarf, brown dwarf |
| High-velocity star | More than 200 km/s relative to the local standard of rest | Halo star |
| HR outlier | Fewer than 3 in a million stars are similar, or 5 σ below every possible main sequence (PARSEC) | White dwarf with red dwarf, subdwarf |

### Results

As of 16 December 2026: 2,802,920 stars from 148 of 192 tiles.

| Detector | Hits | Of these expected to be false |
|---|---:|---:|
| Infrared excess, confirmed | 1,570 | 91 from noise, 236 from unrelated light |
| Infrared excess, origin open | 26,656 | cannot be decided individually |
| Invisible companion | 120,553 | 6 |
| High-velocity star | 8,023 | 156 |
| HR outlier | 778 | see below |

**Infrared:** as in published catalogues, two questions are answered separately: is there an excess (more than 5 σ)? And does it come from the star? “Confirmed” means both are settled. For the rest the app states the reservation: 19,995 stars would be invisible to WISE without the extra light, 2,865 have a second star in the same pixel, for 2,137 the image does not match a point, and for 1,659 the surroundings glow themselves. This is measured on the 300 nearest stars that should be invisible at 12 µm.

**Companions:** 462 are demonstrably dark, 1,354 are either a close pair of stars or dark. There are also 482 planets and 1,318 brown dwarfs. The rest are ordinary stars or have no mass estimate yet.

**HR diagram:** 29 stars are too faint for any main sequence while having normal colours. For 251 the infrared light reveals a white dwarf with a red companion, 96 remain open without an infrared measurement. 168 stand alone in the diagram, 234 are rare types at its edge.

6,979 Gaia radial velocities are treated as mismeasured and ignored. Without this check, four out of ten high-velocity stars would be false.

### Sensitivity

Synthetic anomalies of known strength in 400,000 real stars, 1,000 test cases per step (`python -m scanner.validierung --karte`):

| Detector | 50 % recovered from | Base rate |
|---|---|---:|
| High-velocity star | +195 km/s transverse motion | 0.28 % |
| Invisible companion | RUWE between 1.4 and 1.6 | 4.30 % |
| Infrared excess | at most 49 %, the other stars are too faint for WISE or have disturbing neighbours. Sun-like stars at 25–150 pc: 73–77 % at 0.5 mag | 0.05 % |
| HR outlier | 2.60 mag below normal | 0.05 % |

Measured on 16 December 2026 with 89 tiles. The app shows a map by distance and star colour under **Layers → How good are the detectors?**

### Comparison with the literature

| Comparison | Result |
|---|---|
| Project Hephaistos, 7 Dyson candidates (Suazo et al. 2024) | all 7 with a clear excess (14 to 55 σ), origin open. For D and E JWST found a galaxy behind the star |
| Cotten & Song (2016), debris discs | 298 of 525 assessable stars recorded with an excess: 157 confirmed, 141 with open origin. For 227 WISE measures no excess above 5 σ. 42 % of our bright confirmed hits (G < 11) are known discs |
| Hipparcos–Gaia anomaly (Kervella et al. 2022) | 535 of 911 stars (59 ± 2 %) |
| Gold standard, single objects (`konfiguration/goldstandard.toml`) | 4 of 6 reported (TW Hydrae, V4046 Sgr, Kapteyn's Star, HD 84937) |
| Gold standard, control objects | 2 of 2 without a hit (Barnard's Star, Tau Ceti) |
| Group search, synthetic clusters from 40 stars | 86–100 % recovered, depending on distance |

---

## Architecture

```mermaid
flowchart LR
  subgraph Sources["Data sources"]
    GA["ESA Gaia archive"]
    IR["IRSA: AllWISE, 2MASS"]
    VZ["VizieR, SIMBAD, NASA"]
  end
  subgraph Domain["scanner/"]
    AR["archiv/<br/>network"]
    KA["katalog.py<br/>Parquet, DuckDB"]
    DE["detektoren/, physik/<br/>analysis"]
  end
  subgraph Web["webapp/"]
    GD["galaxis*.py, server.py<br/>FastAPI"]
    BI["binaer.py<br/>binary format"]
  end
  GL["Browser<br/>TypeScript, GLSL"]
  GA & IR & VZ --> AR --> KA <--> DE
  KA --> GD --> BI --> GL
```

| Folder | Content |
|---|---|
| `scanner/` | Calculations, catalogue, archive access, measurement programs |
| `argus/` | [Argus](../argus/README.md): network, training, tests, data package for the app |
| `webapp/` | Server, download, tools, review list |
| `webapp/frontend/` | Interface in TypeScript and GLSL |
| `webapp/static/` | Built interface |
| `tests/` | Python tests |
| `konfiguration/` | Settings, differences for Gaia DR3, known stars for checking |
| `docs/` | Project page, online demo, [technical documentation](technical.md) |

---

## Command line

| Command | Function |
|---|---|
| `python -m webapp --browser` | Start the app |
| `python main.py` | Report on the solar neighbourhood as Markdown with charts |
| `python main.py --demo` | Report with synthetic data |
| `python -m scanner.lichtkurve <number>` | Analyse the light curve of a star |
| `python -m scanner.staubkarte` | Build the 3D dust map (~165 MB) |
| `python -m scanner.validierung --karte` | Measure sensitivity; also `--goldstandard`, `--literatur`, `--gruppen` |
| `python -m scanner.fehlereichung` | Calibrate parallax errors with wide binaries |
| `python -m scanner.hintergrund_zaehlung` | Count background galaxies in AllWISE |
| `python -m scanner.herkunft --pruefe` | Verify catalogue checksums |

---

## Configuration

All thresholds, table names and paths are in `konfiguration/config.toml`.

| Section | Content |
|---|---|
| `[abfrage]` | Gaia tables, quality conditions, parallax zero-point and error factor |
| `[infrarot]`, `[ruwe]`, `[geschwindigkeit]`, `[hr_diagramm]` | Detector thresholds |
| `[haufen]`, `[mitbeweger]`, `[bahnen]` | Group search, neighbours, orbit integration |
| `[galaxis]` | Sky layers, download, position of the Sun, object catalogues |
| `[pruefung]`, `[lichtkurve]` | Candidate vetting, dip search |
| `[argus]` | Folder of the data package |

---

## Development

```bash
pip install -r requirements.txt
python -m tests.parallel_lauf   # 582 tests on all cores, offline (one by one: python -m pytest)
python -m mypy
python -m tests.mutationspruefung   # checks the tests with planted faults (~25 min)

cd webapp/frontend        # Node.js 22
npm ci
npm test                  # 104 tests
npm run dev               # development server, plus python -m webapp
npm run build             # to webapp/static/
npm run build:demo        # online demo, run python -m webapp.statisch first
```

GitHub Actions checks every push on Ubuntu and Windows with Python 3.10 and 3.12 and builds the interface.

---

## Troubleshooting

| Message | Solution |
|---|---|
| Error 429, “archive overloaded” | Resume later or sign in with an ESA account |
| “Sign-in rejected” | Check the credentials; confirm new accounts by e-mail first |
| Object catalogues missing | VizieR is unreachable; retried every 10 minutes |
| `start.bat` aborts | Install Python with “Add to PATH”, delete `.venv`, start again |
| “Compute orbit” takes about 25 s (Windows) | Run `pip install -r requirements.txt` again (package `mkl`) |

---

## Sources and citation notes

- **Gaia:** *This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement.* – Gaia Collaboration, Vallenari et al. 2023, A&A 674, A1 (DR3).
- **AllWISE:** Wright et al. 2010, AJ 140, 1868; Cutri et al. 2013. **2MASS:** Skrutskie et al. 2006, AJ 131, 1163.
- **Distances:** Bailer-Jones et al. 2021, AJ 161, 147. **TESS TOIs:** Guerrero et al. 2021, ApJS 254, 39; NASA Exoplanet Archive.
- **Star clusters:** Hunt & Reffert 2023, A&A 673, A114. **Globular clusters:** Harris 1996 (2010 edition). **Masers:** Reid et al. 2019, ApJ 885, 131. **Pulsars:** ATNF, Manchester et al. 2005, AJ 129, 1993.
- **Exoplanets:** NASA Exoplanet Archive (Caltech/IPAC). **Object names:** SIMBAD and Sesame, CDS Strasbourg.
- **Astrometric quality:** Rybizki et al. 2022, MNRAS 510, 2597 (`fidelity_v2`).
- **Infrared-excess method:** inspired by *Project Hephaistos*, Suazo et al. 2024, MNRAS 531, 695.
- **Orbits:** galpy – Bovy 2015, ApJS 216, 29; potential McMillan 2017, MNRAS 465, 76; integration scheme Omelyan, Mryglod & Folk 2002, Comput. Phys. Commun. 146, 188; solar motion Schönrich et al. 2010, MNRAS 403, 1829. **Populations:** Bensby et al. 2014, A&A 562, A71.
- **Wide binaries:** El-Badry et al. 2021, MNRAS 506, 2269; tidal radius Jiang & Tremaine 2010, MNRAS 401, 977; masses after Mann et al. 2019, ApJ 871, 63. **Positions at other epochs:** Butkevich & Lindegren 2014, A&A 570, A62. **Gaia binary orbits:** Gaia Collaboration, Arenou et al. 2023, A&A 674, A34.
- **Gaia DR4:** Gaia Collaboration 2026 (arXiv:2612.02808) and catalogue validation (arXiv:2612.02792); parallax zero point Lindegren et al. 2026 according to the DR4 documentation. **Light curves:** asymmetry M from Cody et al. 2014, AJ 147, 82.
- **Infrared comparison:** Cotten & Song 2016, ApJS 225, 15; Ren et al. 2024 (radio sources next to the Hephaistos candidates); Zackrisson et al. 2026, arXiv:2607.09460 (JWST). **Distance prior:** Bailer-Jones 2015, PASP 127, 994. **Isochrones:** PARSEC, Bressan et al. 2012, MNRAS 427, 127. **Selection function:** Cantat-Gaudin et al. 2023, A&A 669, A55. **Proper-motion anomaly:** Kervella et al. 2022, A&A 657, A7.
- **Parallax zero-point:** Lindegren et al. 2021, A&A 649, A4 (`gaiadr3-zeropoint` package). **Extinction (GSP-Phot):** Andrae et al. 2023, A&A 674, A27.
- **3D dust map:** Edenhofer et al. 2024, A&A 685, A82; extinction curve Zhang, Green & Rix 2023, MNRAS 524, 1855; model spectra BT-Settl, Allard et al. 2012. **Colour quality C\*:** Riello et al. 2021, A&A 649, A3. **Dark companions:** Shahaf et al. 2019, MNRAS 487, 5610; 2023, MNRAS 518, 2991. **Dust at 22 µm:** Xue et al. 2016, ApJS 224, 23. **RUWE wobble (DR3):** Belokurov et al. 2020, MNRAS 496, 1922. **IPD values:** Lindegren et al. 2021, A&A 649, A2.

<div align="center">

[MIT licence](../LICENSE) · Developed with AI assistance (Claude Code)

</div>
