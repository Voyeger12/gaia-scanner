<div align="center">

[Deutsch](../README.md) · **English**

# Gaia Scanner

**A survey of the solar neighbourhood with Gaia DR4: 3.64 million stars in 3D,<br>four statistical detectors and a purpose-built neural network for unusual stars**

[![Tests](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml/badge.svg)](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/Voyeger12/gaia-scanner?label=Release&color=ff8ad4)](https://github.com/Voyeger12/gaia-scanner/releases/latest)
![Licence](https://img.shields.io/badge/Licence-MIT-2ea44f)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)
![Three.js](https://img.shields.io/badge/Three.js-WebGL2-000000?logo=threedotjs&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?logo=duckdb&logoColor=black)
![PyTorch](https://img.shields.io/badge/PyTorch-Training-EE4C2C?logo=pytorch&logoColor=white)

<a href="https://voyeger12.github.io/gaia-scanner/en/#video"><img src="video/vorschau.webp" alt="Camera flight: solar neighbourhood, TW Hydrae, planetary system HD 110067, cosmic timeline" width="100%"></a>

**[Online demo](https://voyeger12.github.io/gaia-scanner/demo/?lang=en)** · **[Video (27 s)](https://voyeger12.github.io/gaia-scanner/en/#video)** · **[Installation](#installation)** · **[Argus 1.0](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0)** · **[Technical documentation](technical.md)**

</div>

| 3,641,552 | 192 / 192 | 4 + 1 | 10 | ~150 fps | 686 |
|:---:|:---:|:---:|:---:|:---:|:---:|
| stars within 250 pc | sky tiles loaded | detectors + Argus | trained transformers | with 4.87 million stars | automated tests |

## Contents

[Overview](#overview) · [Features](#features) · [System architecture](#system-architecture) · [Detector methods](#detector-methods) · [Argus](#argus) · [Results](#results) · [Evidence](#evidence) · [Installation](#installation) · [Controls](#controls) · [Data sources](#data-sources) · [Command line](#command-line) · [Configuration](#configuration) · [Development](#development) · [Troubleshooting](#troubleshooting) · [Sources](#sources-and-citation-notes)

---

## Overview

Gaia Scanner downloads Gaia DR4 from the ESA archive, matches every star with infrared measurements from 2MASS and AllWISE, and searches for stars whose measurements deviate from those of comparable stars. The project has four parts:

| Part | Task | Technology |
|---|---|---|
| **Data pipeline** | archive queries, crossmatch, quality checks, local catalogue | TAP/UWS, ADQL, HEALPix, Parquet, DuckDB |
| **Detectors** | four tests for infrared excess, companions, velocity and position in the HR diagram, with false-alarm rates | robust statistics, local FDR, Monte Carlo, PARSEC isochrones |
| **Argus** | learns how all measurements relate and reports what does not fit | transformer with mixture-density output, PyTorch, inference in NumPy |
| **3D map** | all stars at once, orbits over ±1 billion years | TypeScript, Three.js, GLSL, GPGPU |

![Colour–magnitude diagram with 3.5 million stars](bilder/15_hr_diagramm_en.webp)

*All stars of the local catalogue with a measured colour. Orange: the 943 hits of the HR detector. Generated with `python docs/abbildungen.py`.*

---

## Features

<table>
<tr>
<td width="50%" valign="top"><img src="bilder/01_uebersicht.webp" alt="Overview of the solar neighbourhood"><br><b>3D map with no star limit</b><br>Custom GLSL pipeline: colour from BP−RP via black-body temperature, size from M<sub>G</sub>, automatic exposure, selection by GPU picking. Optional layers: 7,167 star clusters, 145 globular clusters, 199 masers, 2,475 pulsars, 4,840 planetary systems.</td>
<td width="50%" valign="top"><img src="bilder/14_argus.webp" alt="Argus judging TW Hydrae"><br><b>Argus</b><br>Five questions with rankings, measured against expected value, search for similar stars on the network's internal map. Shown: TW Hydrae, W4 = 1.52 mag instead of the expected 7.23 mag.</td>
</tr>
<tr>
<td valign="top"><img src="bilder/02_infrarot.webp" alt="TW Hydrae with infrared excess"><br><b>Four detectors</b><br>Every hit with significance, false-alarm probability and the most likely natural explanation. Shown: the dust disc of TW Hydrae at 58.7 σ.</td>
<td valign="top"><img src="bilder/03_doppelstern.webp" alt="G 203-47 with a dark companion"><br><b>Companion masses</b><br>Orbits from Gaia DR4, classified as planet, brown dwarf, star, pair of stars or dark. Shown: G 203-47 at 7.5 pc, dark companion of 0.60 M<sub>☉</sub>.</td>
</tr>
<tr>
<td valign="top"><img src="bilder/08_zeitachse.webp" alt="Milky Way after 120 million years"><br><b>Cosmic timeline</b><br>The graphics card integrates every star's orbit in the McMillan (2017) potential with a 4th-order symplectic scheme. 500,000 stars over 1 billion years: 73 ms.</td>
<td valign="top"><img src="bilder/04_bahn.webp" alt="Orbit of Kapteyn's Star"><br><b>Orbits with measurement errors</b><br>galpy over ±500 million years, 200 Monte Carlo orbits from Gaia's errors and correlations. Shown: Kapteyn's Star, coming within 0.8 kpc of the centre.</td>
</tr>
<tr>
<td valign="top"><img src="bilder/06_gruppen.webp" alt="Group search in the Pleiades"><br><b>Star clusters and co-movers</b><br>HDBSCAN and the convergent-point method, with a control sample of shuffled motions. Shown: the search around HD 23514 recovers the Pleiades with 1,276 stars.</td>
<td valign="top"><img src="bilder/05_planetensystem.webp" alt="HD 110067 with six planets"><br><b>Planetary systems</b><br>NASA Exoplanet Archive and TESS candidates, matched with epoch correction for proper motion. Shown: HD 110067 with six planets.</td>
</tr>
<tr>
<td valign="top"><img src="bilder/12_lichtkurve.webp" alt="Light curve from Gaia DR4"><br><b>Light curves</b><br>Individual measurements 2014–2020. A dip counts from 5 σ in G and only if BP and RP confirm it.</td>
<td valign="top"><img src="bilder/11_pruefung.webp" alt="Review list"><br><b>Candidate vetting</b><br>Automatic comparison with Gaia, AllWISE, 2MASS and SIMBAD, plus status, notes and CSV export.</td>
</tr>
</table>

Also included: filters and reproducible export, free colouring, lasso with its own HR diagram, Galaxy view around Sgr A*, shareable links, interface and server in German and English.

---

## System architecture

```mermaid
flowchart LR
  subgraph Q["Sources"]
    GA["ESA Gaia archive<br/>TAP / UWS"]
    IR["IRSA<br/>AllWISE, 2MASS"]
    VZ["VizieR, SIMBAD,<br/>NASA"]
  end
  subgraph S["scanner/ · Python"]
    AR["archiv/<br/>asynchronous jobs"]
    XM["infrarot_abgleich.py<br/>crossmatch per epoch"]
    KA[("Parquet<br/>192 HEALPix tiles")]
    PH["physik/<br/>distance, dust, orbits"]
    DE["detektoren/<br/>4 tests + FDR"]
  end
  subgraph A["argus/ · PyTorch, NumPy"]
    TR["10 transformers<br/>cross-validation"]
    PK[("Data package<br/>verdicts, weights, map")]
  end
  subgraph W["webapp/"]
    API["FastAPI<br/>DuckDB"]
    BI["Binary protocol<br/>typed arrays"]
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

| Component | Implementation | Measured |
|---|---|---|
| **Partitioning** | `source_id // 2³⁵` is the HEALPix index at level 12. Each of the 192 tiles is therefore an integer ID range, and the download can be interrupted at any time | complete and free of overlap (test) |
| **Crossmatch** | every star is moved back along its proper motion to the day the WISE or 2MASS source was observed, radius 1.5″ | 14,391 of 14,392 (WISE) and 15,151 of 15,151 (2MASS) as in the official ESA match |
| **Storage** | one Parquet file per tile, SQL with DuckDB directly on top, atomic writes, data contracts at six hand-overs | a violated contract stops the process |
| **Transport** | column-wise binary format, 8-byte aligned, readable without copying as `Float32Array` and `BigInt64Array` | 4.87 million stars: 248 MB in 2.1 s |
| **Mouse selection** | colour picking via `gl_VertexID` in a 21 × 21 pixel window | 0.34 ms instead of 2.89 ms (226,065 stars) |
| **Orbits on the GPU** | PEFRL integrator (4th order) in float textures, 512 × 256 force field from galpy | at most 1.1 pc from galpy after 1 billion years |

<details>
<summary><b>Folder structure</b></summary>

| Folder | Content |
|---|---|
| `scanner/` | calculations, catalogue, archive access, measurement programs |
| `scanner/detektoren/`, `scanner/physik/` | detectors, astrometry, photometry, orbits |
| `argus/` | [Argus](../argus/README.md): network, training, tests, data package |
| `webapp/` | server, download, tools, review list |
| `webapp/frontend/` | interface in TypeScript and GLSL |
| `webapp/static/` | built interface |
| `tests/` | Python tests |
| `konfiguration/` | settings, known stars for checking |
| `docs/` | project page, online demo, [technical documentation](technical.md) |

</details>

---

## Detector methods

**Distance.** After subtracting each star's zero-point $\varpi_0$, the parallax $\varpi$ becomes a distribution with an exponentially decreasing star density as prior (Bailer-Jones 2015); the app gives the median and the 16/84 % limits. The parallax error is calibrated on 16,388 wide binaries (factor 1.089 ± 0.010).

```math
P(r \mid \varpi) \;\propto\; r^2\, e^{-r/L}\, \exp\!\left[-\frac{1}{2}\left(\frac{\varpi-\varpi_0-1000/r}{\sigma_\varpi}\right)^{2}\right], \qquad L = 1350\ \mathrm{pc}
```

**Interstellar dust** is taken from the 3D map of Edenhofer et al. (2024) and removed from colour and brightness.

| Detector | Test statistic | Reported if |
|---|---|---|
| **Infrared excess** | $z = \dfrac{C - C_0(\mathrm{BP-RP})}{\sqrt{\sigma_\star^2+\sigma_\mathrm{meas}^2}}$ with $C = K_s - W3$ or $K_s - W4$; $C_0$ is the running median over 401 stars | $z > 5$ |
| **Invisible companion** | RUWE per magnitude class or an orbit from Gaia DR4; without stars above the main sequence and without resolved double images | $\mathrm{RUWE} > \max(1.4,\ \mathrm{median}+5\sigma)$ |
| **High-velocity star** | velocity relative to the local standard of rest, in 3D or as a lower limit from the transverse motion | $v > 200\ \mathrm{km/s}$ |
| **HR outlier** | density in the dust-free HR diagram (k-d tree) and distance below the lowest PARSEC main sequence | fewer than 3 in $10^6$ stars similar, or $5\sigma$ too faint |

**Dark companions.** The orbit of the photocentre yields a quantity that has an upper limit for luminous companions (Shahaf et al. 2019). If the measurement exceeds the limit for a star and for a close pair of stars, the companion counts as dark. The selection keeps the false discovery rate below 1 % (Benjamini-Hochberg).

```math
\mathcal{A} \;=\; \frac{a_0}{\varpi}\; M_1^{-1/3}\; P^{-2/3}
```

**False alarms.** Every hit has a false-alarm probability: local FDR from the mirrored distribution (Efron 2004) for infrared and RUWE, Monte Carlo with Gaia's measurement errors for velocity, an exact conditional test in the HR diagram. Background galaxies in the WISE pixel have been counted: 416 ± 18 per square degree brighter than W3 = 12.

---

## Argus

Argus consists of ten transformers that learn without any examples of “unusual”. During training some of a star's measurements are hidden, and the network predicts a probability distribution for them from the rest. If the measurement lies far out, the star is unusual, and the hidden value names the reason.

```mermaid
flowchart LR
  B["13 judged measurements<br/>M_G, BP−RP, 7 infrared colours,<br/>RUWE, noise, velocity, C*"] --> E["Embedding<br/>Fourier features,<br/>width 128"]
  K["9 context values<br/>magnitude, precision,<br/>neighbours, image shape"] --> P["Attention pooling<br/>3 tokens"]
  E --> T["4 transformer layers<br/>8 heads"]
  P --> T
  T --> M["Mixture density<br/>6 Gaussians<br/>per measurement"]
  T --> I["Internal star map<br/>32 directions, 8 bit"]
  M --> R["Rank against<br/>675,000 reference stars"]
  R --> F["Dust · infrared ·<br/>light · motion"]
  I --> G["Rare type ·<br/>similar stars"]
```

The network predicts the distribution of true values. The measurement error $\varepsilon_m$ of the individual star is added afterwards, so noise does not count as unusual. $G$ is the group of values hidden together:

```math
p(x_m \mid x_{\setminus G}) = \sum_{k=1}^{6} \pi_k\, \mathcal{N}\!\left(x_m;\ \mu_k,\ \sigma_k^2 + \varepsilon_m^2\right), \qquad s_m = -\ln \min\!\left(F(x_m),\ 1 - F(x_m)\right)
```

A star is reported if it ranks among the most unusual 0.1 % of its reference group for one of the questions.

| Property | Value |
|---|---|
| Parameters per network | 917,482 |
| Training per network | 2.70 million stars, 30 epochs, 17 minutes on a Radeon RX 9070 XT |
| Optimiser | Muon for the weight matrices, AdamW for the rest; learning rate 0.003, batch 2048 |
| Split | five groups of stars with two networks each; stars sharing an infrared source are always in the same group |
| Verdict | only from the two networks that did not learn the star |
| Inference | plain NumPy, agrees with PyTorch (64-bit) to 1.5 · 10⁻¹³ |
| Similar stars | exact search among 3.64 million stars, 0.6 s |

### Final test

Criteria, code and networks were frozen in advance with checksums. The test then ran once, on 255,546 stars that no network had learned.

![Argus 1.0 against decision trees on nine tasks](bilder/17_argus_pruefung_en.webp)

| Criterion | Result (95 % interval) | Limit |
|---|---:|---:|
| Recovered, mean of the nine tasks | **64.9 %** (64.6 to 65.2 %) | ≥ 60 % |
| Decision trees, same tasks | 41.3 % | |
| Report rate, four questions | **0.385 %** | ≤ 0.5 % |
| Report rate with 30 % missing values | **0.33 %** | ≤ 1.5 % |
| Report rate with doubled measurement error | **0.82 %** | ≤ 1.5 % |
| ROC area, 47 known dust discs | **0.975** (0.958 to 0.988) | ≥ 0.95 |
| ROC area, 90 cataclysmic variables | **0.909** (0.855 to 0.955) | ≥ 0.90 |

For “light”, a report from any of the four questions counts. A follow-up on 20,000 other stars per step, with the measurement precision of correspondingly fainter stars, gave 49.0 / 76.6 / 79.9 % at 0.2 / 0.5 / 1 mag. Counting method, range of validity and all individual values (in German): [model card](../argus/MODELLKARTE.md), [test plan](../argus/PRUEFPLAN.md), [experiments](../argus/README.md).

**Data package for the app:** unpack [argus-1.0-app.zip](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0) into the `daten/` folder and restart the app. No graphics card or PyTorch is needed.

---

## Results

### Catalogue analysis

As of 17 December 2026: 3,641,552 stars, all 192 tiles within 250 pc.

| Detector | Hits | Expected by chance |
|---|---:|---:|
| Infrared excess, confirmed | 1,942 | 114 from noise, 299 from unrelated light |
| Infrared excess, origin open | 34,967 | see reasons |
| Invisible companion | 156,809 | 8 |
| High-velocity star | 10,303 | 202 |
| HR outlier | 943 | 280 |
| **Argus**, at least one question | 16,261 | budget 0.1 % per question |

<details>
<summary><b>Breakdown of the hits</b></summary>

- **Infrared, origin open:** 26,248 stars would be invisible to WISE without the extra light, 3,707 have a second star in the same pixel, for 2,829 the image does not match a point source, for 2,183 the surroundings glow.
- **Companions with a mass:** 654 planets, 1,734 brown dwarfs, 616 dark companions, 1,768 close pairs of stars or dark.
- **HR diagram:** 320 white dwarfs with a red companion, 38 too faint with normal colours, 120 too faint without an infrared measurement, 200 isolated, 265 rare types at the edge.
- **Radial velocities:** 9,163 Gaia values are more likely a mismeasurement than real and do not count.
- **Argus:** 3,335,807 stars can be judged. Reports: dust 3,436, near infrared 3,465, visible light 3,232, motion 3,177, rare type 3,368.

</details>

### Detector sensitivity

![Recovered fraction per detector and strength](bilder/16_empfindlichkeit_en.webp)

*Injection–recovery of 16 December 2026 on 89 tiles (`python -m scanner.validierung --karte --sterne 400000 --anzahl 1000`).*

| Detector | 50 % recovered from | Base rate |
|---|---|---:|
| High-velocity star | +195 ± 2 km/s transverse motion | 0.278 ± 0.008 % |
| Invisible companion | RUWE between 1.4 and 1.6 | 4.30 ± 0.03 % |
| Infrared excess | maximum 49 %; Sun-like stars at 25–150 pc: 73–77 % at 0.5 mag | 0.048 ± 0.003 % |
| HR outlier | 2.60 mag below normal | 0.045 ± 0.003 % |

### Comparison with the literature

| Comparison | Result |
|---|---|
| Project Hephaistos, 7 Dyson candidates (Suazo et al. 2024) | all 7 with an excess (14 to 55 σ), origin open. For D and E, JWST found a background galaxy (Zackrisson et al. 2026) |
| Debris discs (Cotten & Song 2016) | 298 of 525 assessable stars recorded with an excess; for the other 227 WISE measures at most 5 σ |
| Hipparcos–Gaia anomaly (Kervella et al. 2022) | 535 of 911 stars (59 ± 2 %) |
| Gaia's own binary orbits | 31,597 of 32,061 adopted (98.6 %) |
| Gold standard (`konfiguration/goldstandard.toml`) | 4 of 6 reported (TW Hydrae, V4046 Sgr, Kapteyn's Star, HD 84937), 2 of 2 control objects without a hit (Barnard's Star, Tau Ceti) |
| Eclipsing variables, light curves | 20 of 20 recognised |
| Synthetic star clusters from 40 stars | 86–100 % recovered, depending on distance |

*Measured on 16 December 2026 with 89 tiles.*

---

## Evidence

The results can be recomputed. Analyses and exports store the code version, package versions, a fingerprint of the settings and SHA-256 checksums of the data.

| Statement | Independent comparison | Deviation | Recompute |
|---|---|---|---|
| Orbits on the graphics card | galpy, nine test orbits | ≤ 1.1 pc after 1 billion years | `tests/bahnreferenz.py`, `npm test` |
| Orbits in map coordinates | astropy | 10⁻¹² pc at t = 0 | `python -m pytest tests` |
| Sky position at another epoch | astropy | ≤ 0.1 mas over 20.5 years | `tests/test_unabhaengig.py` |
| Infrared match | ESA tables for DR3 | 1 of 14,392 | [technical documentation](technical.md) |
| Parallax error | 16,388 wide binaries | factor 1.089 ± 0.010 | `python -m scanner.fehlereichung` |
| Sensitivity, literature, gold standard | synthetic signals, published catalogues | see [Results](#results) | `python -m scanner.validierung --karte --literatur --goldstandard` |
| Argus in the app | PyTorch, 64-bit | 1.5 · 10⁻¹³ | `tests/test_argus_app.py` |
| Verdicts of Argus 1.0 | new run with the published networks, 100,000 stars | bit-identical | `python -m argus.release nachrechnen` |
| Data unchanged | SHA-256 per file | | `python -m scanner.herkunft --pruefe` |

582 Python tests and 104 interface tests run on every push on Ubuntu and Windows. A mutation check plants faults in copies of the program and verifies that the tests find them. Causes and solutions from operation are in the [engineering log](technical.md#engineering-log).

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
| `python -m argus.release nachrechnen` | Recompute the verdicts of Argus from the networks |
| `python docs/abbildungen.py` | Draw the measurement charts on this page |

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
- **Argus:** attention pooling, Lee et al. 2019, ICML; measurement errors in mixture densities, Bovy et al. 2011, Ann. Appl. Stat. 5, 1657. **False-alarm rates:** Efron 2004, JASA 99, 96; Benjamini & Hochberg 1995, JRSS B 57, 289.
- **Orbits:** galpy – Bovy 2015, ApJS 216, 29; potential McMillan 2017, MNRAS 465, 76; integration scheme Omelyan, Mryglod & Folk 2002, Comput. Phys. Commun. 146, 188; solar motion Schönrich et al. 2010, MNRAS 403, 1829. **Populations:** Bensby et al. 2014, A&A 562, A71.
- **Wide binaries:** El-Badry et al. 2021, MNRAS 506, 2269; tidal radius Jiang & Tremaine 2010, MNRAS 401, 977; masses after Mann et al. 2019, ApJ 871, 63. **Positions at other epochs:** Butkevich & Lindegren 2014, A&A 570, A62. **Gaia binary orbits:** Gaia Collaboration, Arenou et al. 2023, A&A 674, A34.
- **Gaia DR4:** Gaia Collaboration 2026 (arXiv:2612.02808) and catalogue validation (arXiv:2612.02792); parallax zero point Lindegren et al. 2026 according to the DR4 documentation. **Light curves:** asymmetry M from Cody et al. 2014, AJ 147, 82.
- **Infrared comparison:** Cotten & Song 2016, ApJS 225, 15; Ren et al. 2024 (radio sources next to the Hephaistos candidates); Zackrisson et al. 2026, arXiv:2607.09460 (JWST). **Distance prior:** Bailer-Jones 2015, PASP 127, 994. **Isochrones:** PARSEC, Bressan et al. 2012, MNRAS 427, 127. **Selection function:** Cantat-Gaudin et al. 2023, A&A 669, A55. **Proper-motion anomaly:** Kervella et al. 2022, A&A 657, A7.
- **Parallax zero-point:** Lindegren et al. 2021, A&A 649, A4 (`gaiadr3-zeropoint` package). **Extinction (GSP-Phot):** Andrae et al. 2023, A&A 674, A27.
- **3D dust map:** Edenhofer et al. 2024, A&A 685, A82; extinction curve Zhang, Green & Rix 2023, MNRAS 524, 1855; model spectra BT-Settl, Allard et al. 2012. **Colour quality C\*:** Riello et al. 2021, A&A 649, A3. **Dark companions:** Shahaf et al. 2019, MNRAS 487, 5610; 2023, MNRAS 518, 2991. **Dust at 22 µm:** Xue et al. 2016, ApJS 224, 23. **RUWE wobble (DR3):** Belokurov et al. 2020, MNRAS 496, 1922. **IPD values:** Lindegren et al. 2021, A&A 649, A2.

<div align="center">

[MIT licence](../LICENSE) · Developed with AI assistance (Claude Code)

</div>
