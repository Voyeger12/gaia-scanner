<div align="center">

[Deutsch](../README.md) · **English**

<img src="bilder/banner_en.webp" alt="Gaia Scanner: probabilistic anomaly detection and scientific visualization for Gaia DR4" width="100%">

[![Tests](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml/badge.svg)](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml)
[![Release](https://img.shields.io/badge/Release-Argus_1.0-ff8ad4)](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0)
[![Licence](https://img.shields.io/badge/Licence-MIT-6b7686)](../LICENSE)

[![Python](https://img.shields.io/badge/Python_3.14-171b22?style=flat-square&logo=python&logoColor=4B8BBE)](https://www.python.org)
[![PyTorch](https://img.shields.io/badge/PyTorch-171b22?style=flat-square&logo=pytorch&logoColor=EE4C2C)](https://pytorch.org)
[![NumPy](https://img.shields.io/badge/NumPy-171b22?style=flat-square&logo=numpy&logoColor=4DABCF)](https://numpy.org)
[![DuckDB](https://img.shields.io/badge/DuckDB-171b22?style=flat-square&logo=duckdb&logoColor=FFF000)](https://duckdb.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-171b22?style=flat-square&logo=fastapi&logoColor=00C7A3)](https://fastapi.tiangolo.com)
[![TypeScript](https://img.shields.io/badge/TypeScript-171b22?style=flat-square&logo=typescript&logoColor=3178C6)](https://www.typescriptlang.org)
[![Three.js](https://img.shields.io/badge/Three.js-171b22?style=flat-square&logo=threedotjs&logoColor=FFFFFF)](https://threejs.org)
[![WebGL2](https://img.shields.io/badge/WebGL2-171b22?style=flat-square&logo=webgl&logoColor=E8443A)](https://www.khronos.org/webgl/)

**[Online demo](https://voyeger12.github.io/gaia-scanner/demo/?lang=en)** &nbsp;·&nbsp; **[Video](https://voyeger12.github.io/gaia-scanner/en/#video)** &nbsp;·&nbsp; **[Benchmark Dashboard](https://voyeger12.github.io/gaia-scanner/benchmarks/en/)** &nbsp;·&nbsp; **[Argus 1.0](#argus-10)** &nbsp;·&nbsp; **[Results](#results-and-benchmarks)** &nbsp;·&nbsp; **[Quickstart](#quickstart)** &nbsp;·&nbsp; **[Documentation](#documentation)**

</div>

Gaia Scanner is research software that searches 3.64 million stars of the solar neighbourhood for statistically unusual measurements. It combines a data pipeline for Gaia DR4, 2MASS and AllWISE, four classical detectors with a controlled false-alarm rate, the transformer ensemble **Argus**, and a GPU-accelerated 3D map in which every finding can be examined.

## Scientific & Engineering Highlights

<img src="bilder/highlights_en.webp" alt="Highlights: 3,641,552 stars analysed. Ten transformers with 917,482 parameters each. 64.9 % recall versus 41.3 % with gradient boosting on nine synthetic tasks. 255,546 stars in the final holdout. ROC-AUC 0.975 on 47 debris discs and 0.909 on 90 cataclysmic variables. About 150 FPS with 4.87 million stars. 500,000 orbits in 73 ms. 824 automated tests." width="100%">

Recall at a reporting budget of 0.1 % per question. What each test does and does not show is explained in [How to read the results](#how-to-read-the-results).

## The platform

| | Component | Task | Methods |
|---|---|---|---|
| **1** | **Scientific data engineering** | load Gaia DR4, link it to infrared catalogues, validate it and make it queryable locally | TAP/UWS, epoch crossmatch, HEALPix, Parquet, DuckDB |
| **2** | **Statistical detectors** | four physically motivated tests for infrared excess, companions, space velocity and position in the HR diagram | robust statistics, local false discovery rate, injection–recovery |
| **3** | **Argus 1.0** | learn the joint distribution of all measurements and report deviations from it | self-supervised transformer, mixture density modeling |
| **4** | **Scientific visualization** | explore all stars, orbits and findings interactively | WebGL2, GLSL, GPGPU, HDR rendering |

### Technology stack

|  |  |
|---|---|
| **Data engineering** | [![Python](https://img.shields.io/badge/Python_3.14-171b22?style=flat-square&logo=python&logoColor=4B8BBE)](https://www.python.org) [![DuckDB](https://img.shields.io/badge/DuckDB-171b22?style=flat-square&logo=duckdb&logoColor=FFF000)](https://duckdb.org) [![Apache Parquet](https://img.shields.io/badge/Apache_Parquet-171b22?style=flat-square&logo=apacheparquet&logoColor=50ABF1)](https://parquet.apache.org) [![pandas](https://img.shields.io/badge/pandas-171b22?style=flat-square&logo=pandas&logoColor=E70488)](https://pandas.pydata.org) [![SQLite](https://img.shields.io/badge/SQLite-171b22?style=flat-square&logo=sqlite&logoColor=4FB3E8)](https://sqlite.org) [![FastAPI](https://img.shields.io/badge/FastAPI-171b22?style=flat-square&logo=fastapi&logoColor=00C7A3)](https://fastapi.tiangolo.com) [![Pydantic](https://img.shields.io/badge/Pydantic-171b22?style=flat-square&logo=pydantic&logoColor=E92063)](https://docs.pydantic.dev) |
| **Machine learning** | [![PyTorch](https://img.shields.io/badge/PyTorch-171b22?style=flat-square&logo=pytorch&logoColor=EE4C2C)](https://pytorch.org) [![AMD ROCm](https://img.shields.io/badge/AMD_ROCm-171b22?style=flat-square&logo=amd&logoColor=ED1C24)](https://rocm.docs.amd.com) [![NumPy](https://img.shields.io/badge/NumPy-171b22?style=flat-square&logo=numpy&logoColor=4DABCF)](https://numpy.org) [![SciPy](https://img.shields.io/badge/SciPy-171b22?style=flat-square&logo=scipy&logoColor=8CAAE6)](https://scipy.org) [![scikit-learn](https://img.shields.io/badge/scikit--learn-171b22?style=flat-square&logo=scikitlearn&logoColor=F7931E)](https://scikit-learn.org) |
| **Astrophysics** | [![Astropy](https://img.shields.io/badge/Astropy-171b22?style=flat-square)](https://www.astropy.org) [![galpy](https://img.shields.io/badge/galpy-171b22?style=flat-square)](https://www.galpy.org) [![HEALPix](https://img.shields.io/badge/HEALPix-171b22?style=flat-square)](https://healpix.sourceforge.io) [![ESA Gaia DR4](https://img.shields.io/badge/ESA_Gaia_DR4-171b22?style=flat-square)](https://www.cosmos.esa.int/gaia) [![NASA IRSA](https://img.shields.io/badge/NASA_IRSA-171b22?style=flat-square&logo=nasa&logoColor=E03C31)](https://irsa.ipac.caltech.edu) |
| **Visualization** | [![TypeScript](https://img.shields.io/badge/TypeScript-171b22?style=flat-square&logo=typescript&logoColor=3178C6)](https://www.typescriptlang.org) [![Three.js](https://img.shields.io/badge/Three.js-171b22?style=flat-square&logo=threedotjs&logoColor=FFFFFF)](https://threejs.org) [![WebGL2](https://img.shields.io/badge/WebGL2-171b22?style=flat-square&logo=webgl&logoColor=E8443A)](https://www.khronos.org/webgl/) [![GLSL](https://img.shields.io/badge/GLSL-171b22?style=flat-square&logo=opengl&logoColor=5586A4)](https://www.khronos.org/opengl/) [![Vite](https://img.shields.io/badge/Vite-171b22?style=flat-square&logo=vite&logoColor=9D7BFF)](https://vite.dev) |
| **Engineering** | [![pytest](https://img.shields.io/badge/pytest-171b22?style=flat-square&logo=pytest&logoColor=0A9EDC)](https://pytest.org) [![Vitest](https://img.shields.io/badge/Vitest-171b22?style=flat-square&logo=vitest&logoColor=A6D13A)](https://vitest.dev) [![mypy](https://img.shields.io/badge/mypy-171b22?style=flat-square)](https://mypy-lang.org) [![Ruff](https://img.shields.io/badge/Ruff-171b22?style=flat-square&logo=ruff&logoColor=D7FF64)](https://docs.astral.sh/ruff/) [![uv](https://img.shields.io/badge/uv-171b22?style=flat-square&logo=uv&logoColor=DE5FE9)](https://docs.astral.sh/uv/) [![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-171b22?style=flat-square&logo=githubactions&logoColor=2088FF)](https://github.com/features/actions) |

![Colour–magnitude diagram with 3.5 million stars](bilder/hr_diagramm_en.webp)

---

## Argus 1.0

<img src="bilder/argus_banner_en.webp" alt="Argus 1.0: self-supervised transformer ensemble for probabilistic anomaly detection" width="100%">

**Argus is a model in its own right, with its own architecture, training procedure, validation and inference pipeline.** It learns without labels which combinations of measurements occur in stars. For each value it predicts a probability density from the others. If the measurement lies far in the tail of that density, Argus reports the star and names the measurement that does not fit.

### Neural architecture

![Architecture of Argus: Fourier feature embedding, attention pooling, transformer encoder, Gaussian mixture density head](bilder/argus_architektur_en.webp)

| Technology | Role in Argus |
|---|---|
| **Masked feature modeling** | self-supervised learning: some measurements are masked and reconstructed from the visible ones. Related values such as W3 and W4 are masked together so that neither gives the other away |
| **Fourier feature embedding** | represents each measurement with eight frequencies, so the model resolves differences of a few hundredths of a magnitude |
| **Attention pooling** | three learned queries condense nine context features into three tokens |
| **Transformer encoder** | four layers of multi-head self-attention over 16 tokens |
| **Gaussian mixture density head** | one density of six Gaussians per feature, able to represent multimodal relations |
| **Measurement uncertainty modeling** | each star's measurement error enters the variance, so noise does not count as an anomaly |
| **Grouped cross-validation** | five groups; stars sharing an infrared source stay together, so nothing leaks between training and testing |
| **Out-of-fold ensemble** | every star is judged by two models that have not seen it |
| **Muon & AdamW** | Muon for the encoder's weight matrices, AdamW for all other parameters |
| **NumPy inference** | the app runs without PyTorch or a graphics card and matches the original to 1.5 · 10⁻¹³ |

**Mathematical core.** $G$ is the masked feature group, $\varepsilon_m$ the star's measurement error, $F$ the cumulative distribution of the predicted density:

```math
p(x_m \mid x_{\setminus G}) = \sum_{k=1}^{6} \pi_k\, \mathcal{N}\!\left(x_m;\ \mu_k,\ \sigma_k^2 + \varepsilon_m^2\right), \qquad s_m = -\ln \min\!\left(F(x_m),\ 1 - F(x_m)\right)
```

The anomaly score $s_m$ is converted into a rank against about 675,000 reference stars. The most unusual 0.1 % per question are reported.

### Latent space

![Latent stellar representation, coloured by temperature and metallicity](bilder/latent_space_en.webp)

The encoder's intermediate layer yields an embedding for every star. It orders stars by temperature and metallicity, although Argus never receives these quantities as input. As a 32-dimensional int8 embedding it serves two purposes: **latent similarity search** compares a star exactly with all 3.64 million others in 0.6 s, and the distance to the 20th neighbour reveals rare types of star.

### Integration in the app

![Argus in the app: ranking, 3D map and verdict on TW Hydrae](bilder/14_argus_en.webp)

*TW Hydrae: W4 = 1.52 mag, predicted 7.23 mag (7.09 to 7.36). The info panel shows the measurement, the expected range, possible image artefacts and agreement with the detectors.*

**Models and data:** [Argus 1.0 release](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0) · [Model card](../argus/MODELLKARTE.en.md) · [Test plan](../argus/PRUEFPLAN.md) and [experiments](../argus/README.md) (in German)

---

## Results and benchmarks

### Synthetic benchmark

![Recall of Argus and histogram gradient boosting on nine tasks](bilder/benchmark_en.webp)

The baseline predicts the same features with histogram gradient boosting (scikit-learn) and works with the same reporting budget. Criteria, code and models were frozen by SHA-256 before the test.

| Criterion of the final holdout evaluation | Result (95 % interval) | Limit fixed in advance |
|---|---:|---:|
| Mean recall, nine synthetic tasks | **64.9 %** (64.6–65.2 %) | ≥ 60 % |
| Report rate, four questions | **0.385 %** (0.359–0.410 %) | ≤ 0.5 % |
| Report rate with 30 % missing values | **0.33 %** (0.26–0.41 %) | ≤ 1.5 % |
| Report rate with doubled measurement error | **0.82 %** (0.70–0.94 %) | ≤ 1.5 % |
| ROC-AUC, debris discs | **0.975** (0.958–0.988) | ≥ 0.95 |
| ROC-AUC, cataclysmic variables | **0.909** (0.855–0.955) | ≥ 0.90 |

### Real reference objects

![ROC curve and ROC-AUC for debris discs and cataclysmic variables](bilder/referenzobjekte_en.webp)

### Shortcut learning: tested and quantified

![Recall with original and adjusted measurement precision](bilder/shortcut_en.webp)

The follow-up shows that Argus takes a shortcut for dimmed stars: the precision of the parallax reveals part of the distance and therefore of the luminosity. Argus reliably recognises unusual **colours**. Whether a star is underluminous for its colour is something the question “light” can judge only to a limited extent, and the app displays this note. Without the three dimming tasks, mean recall in the holdout evaluation is 60.4 %; the baseline reaches 42.7 %.

According to the test plan, a report from any of the four questions counts for these tasks. The evaluation code first counted only “light” and was aligned with the plan after the dress rehearsal and before the holdout evaluation. With the first counting method the mean would be 59.4 %. Details: [model card](../argus/MODELLKARTE.en.md).

### Detectors on the full catalogue

As of 17 December 2026, all 192 sky tiles:

| Detector | Reports | Of these expected by chance |
|---|---:|---:|
| Infrared excess, origin confirmed | 1,942 | 114 noise, 299 unrelated light |
| Infrared excess, origin open | 34,967 | cannot be decided individually |
| Astrometric companions (RUWE, Gaia orbits) | 156,809 | 8 |
| High-velocity stars (> 200 km/s) | 10,303 | 202 |
| HR-diagram outliers | 943 | 280 |
| Argus 1.0, at least one question | 16,261 | budget 0.1 % per question |

![Recall of the four detectors for synthetic signals](bilder/empfindlichkeit_en.webp)

<details>
<summary><b>Comparison with the literature</b></summary>

| Comparison | Result |
|---|---|
| Project Hephaistos, 7 Dyson candidates (Suazo et al. 2024) | all 7 with an excess (14 to 55 σ), origin open. For D and E, JWST found a background galaxy (Zackrisson et al. 2026) |
| Debris discs (Cotten & Song 2016) | 298 of 525 assessable stars with an excess; for the others WISE measures at most 5 σ |
| Hipparcos–Gaia anomaly (Kervella et al. 2022) | 535 of 911 stars (59 ± 2 %) |
| Gaia binary orbits | 31,597 of 32,061 adopted (98.6 %) |
| Gold standard (`konfiguration/goldstandard.toml`) | 4 of 6 reported, 2 of 2 control objects without a report |
| Eclipsing variables in light curves | 20 of 20 recognised |
| Synthetic star clusters from 40 stars | 86–100 % recovered, depending on distance |

Injection–recovery and literature comparison: measured on 16 December 2026 with 89 tiles.

</details>

<details>
<summary><b>Breakdown of the reports</b></summary>

- **Infrared excess, origin open:** 26,248 stars would be invisible to WISE without the extra light, 3,707 have a second star in the same pixel, for 2,829 the image does not match a point source, for 2,183 the surroundings glow.
- **Companions with a mass estimate:** 654 in the planetary range, 1,734 in the brown dwarf range, 616 dark companions, 1,768 close pairs of stars or dark.
- **HR-diagram outliers:** 320 candidates for white dwarfs with a red companion, 38 underluminous with normal colours, 120 underluminous without an infrared measurement, 200 isolated, 265 at the edge of known types.
- **Radial velocities:** 9,163 Gaia values are more likely mismeasurements and do not count.
- **Argus:** 3,335,807 stars can be judged. Dust 3,436, near infrared 3,465, visible light 3,232, motion 3,177, rare type 3,368.

</details>

### How to read the results

| Term | Meaning in this project |
|---|---|
| **Synthetic benchmark** | recall for real stars with artificially altered values. Measures sensitivity, not the success rate on the sky |
| **Real reference object** | a known object from the literature. The test is whether it ranks ahead of comparable stars |
| **Statistical anomaly** | a measurement that is improbable given the others. A report from Argus states nothing more |
| **Physical interpretation** | dust, companion, background galaxy or artefact. It requires additional data and individual vetting |
| **Report rate** | fraction of stars reported. It includes genuine anomalies and is therefore not a false-alarm rate |
| **Open research questions** | decoupling precision from luminosity, distances beyond 250 pc, BP/RP spectra, confirmation of individual candidates |

---

## Interactive visualization

<a href="https://voyeger12.github.io/gaia-scanner/en/#video"><img src="video/vorschau.webp" alt="Camera flight: solar neighbourhood, TW Hydrae, planetary system HD 110067, cosmic timeline" width="100%"></a>

<table>
<tr>
<td width="50%" valign="top"><img src="bilder/01_uebersicht_en.webp" alt="Overview of the solar neighbourhood"><br><b>3D map with no star limit</b><br>HDR rendering with automatic exposure, selection by GPU picking, 7,167 star clusters, 2,475 pulsars, 4,849 planetary systems.</td>
<td width="50%" valign="top"><img src="bilder/08_zeitachse_en.webp" alt="Milky Way after 120 million years"><br><b>Cosmic timeline</b><br>Every star's orbit over ±1 billion years, integrated symplectically in the McMillan (2017) potential.</td>
</tr>
<tr>
<td valign="top"><img src="bilder/02_infrarot_en.webp" alt="TW Hydrae with infrared excess"><br><b>Statistical detectors</b><br>Significance, false-alarm probability and likely explanation for every finding. Shown: TW Hydrae, 134.3 σ in K<sub>s</sub>−W4.</td>
<td valign="top"><img src="bilder/03_doppelstern_en.webp" alt="G 203-47 with a dark companion"><br><b>Companion masses</b><br>Classification from orbit and luminosity. Shown: G 203-47 at 7.5 pc, dark companion of 0.60 M<sub>☉</sub>.</td>
</tr>
<tr>
<td valign="top"><img src="bilder/04_bahn_en.webp" alt="Orbit of Kapteyn's Star"><br><b>Monte Carlo orbits</b><br>200 orbits from Gaia's errors and correlations. Shown: Kapteyn's Star, coming within 0.8 kpc of the centre.</td>
<td valign="top"><img src="bilder/06_gruppen_en.webp" alt="Group search in the Pleiades"><br><b>Star clusters and co-movers</b><br>HDBSCAN and the convergent-point method with a control sample. Shown: the Pleiades with 1,326 stars.</td>
</tr>
<tr>
<td valign="top"><img src="bilder/12_lichtkurve_en.webp" alt="Light curve from Gaia DR4"><br><b>Light curves</b><br>Individual measurements 2014–2020. A dip counts from 5 σ in G and with confirmation in BP and RP.</td>
<td valign="top"><img src="bilder/05_planetensystem_en.webp" alt="HD 110067 with six planets"><br><b>Planetary systems</b><br>NASA Exoplanet Archive and TESS candidates, matched with epoch correction.</td>
</tr>
</table>

The app also offers candidate vetting against SIMBAD and Gaia's classification, filters with reproducible export, a lasso with its own HR diagram, shareable views and a fully bilingual interface.

---

## System architecture and technology

![System architecture in five layers](bilder/plattform_en.webp)

| Component | Implementation | Measured |
|---|---|---|
| **Partitioning** | `source_id // 2³⁵` is the HEALPix index at level 12. Each of the 192 tiles is an integer ID range, and the download can be resumed at any time | complete and free of overlap (test) |
| **Crossmatch** | each star's position is propagated by proper motion to the day the infrared source was observed, radius 1.5″ | 14,391 of 14,392 (WISE) and 15,151 of 15,151 (2MASS) as in the ESA match |
| **Transport** | column-wise binary format, readable without copying as `Float32Array` and `BigInt64Array` | 4.87 million stars: 248 MB in 2.1 s |
| **GPU picking** | colour picking via `gl_VertexID` in a 21 × 21 pixel window | 0.34 ms instead of 2.89 ms (226,065 stars) |
| **Orbit integration** | PEFRL scheme in float textures, 512 × 256 force field from galpy | ≤ 1.1 pc deviation after 1 billion years |

---

## Detector methods

**Distance.** Bayesian estimate from the zero-point-corrected parallax with an exponentially decreasing star density as prior (Bailer-Jones 2015). The parallax error is calibrated on 16,388 wide binaries.

```math
P(r \mid \varpi) \;\propto\; r^2\, e^{-r/L}\, \exp\!\left[-\frac{1}{2}\left(\frac{\varpi-\varpi_0-1000/r}{\sigma_\varpi}\right)^{2}\right], \qquad L = 1350\ \mathrm{pc}
```

| Detector | Test statistic | Reported if |
|---|---|---|
| **Infrared excess** | $z = \dfrac{C - C_0(\mathrm{BP-RP})}{\sqrt{\sigma_\star^2+\sigma_\mathrm{meas}^2}}$ with $C = K_s - W3$ or $K_s - W4$; $C_0$ is the running median over 401 stars | $z > 5$ |
| **Astrometric companions** | RUWE per magnitude class or an orbit from Gaia DR4; without stars above the main sequence and without resolved double images | $\mathrm{RUWE} > \max(1.4,\ \mathrm{median}+5\sigma)$ |
| **High-velocity stars** | velocity relative to the local standard of rest, in 3D or as a lower limit from the transverse motion | $v > 200\ \mathrm{km/s}$ |
| **HR-diagram outliers** | density in the dust-corrected HR diagram and distance below the lowest PARSEC main sequence | fewer than 3 in $10^6$ stars similar, or $5\sigma$ underluminous |

**Dark companions** follow the triage of Shahaf et al. (2019): the quantity $\mathcal{A} = \frac{a_0}{\varpi} M_1^{-1/3} P^{-2/3}$ has an upper limit for luminous companions. If the measurement exceeds the limits for single stars and close pairs, the companion counts as dark (Benjamini-Hochberg, FDR < 1 %).

**False alarms** are estimated per hit: local FDR from the mirrored distribution (Efron 2004) for infrared and RUWE, Monte Carlo with Gaia's measurement errors for velocities, an exact conditional test in the HR diagram. Interstellar dust comes from the 3D map of Edenhofer et al. (2024); background galaxies in the WISE beam have been counted in AllWISE.

---

## Reproducibility and engineering

Analyses and exports store the commit, package versions, a fingerprint of the settings and SHA-256 checksums of the data.

| Statement | Independent comparison | Deviation | Recompute |
|---|---|---|---|
| Verdicts of Argus 1.0 | new inference with the published models, 100,000 stars | bit-identical | `python -m argus.release nachrechnen` |
| NumPy inference | PyTorch, 64-bit | ≤ 1.5 · 10⁻¹³ | `tests/test_argus_app.py` |
| Orbits on the GPU | galpy, nine test orbits | ≤ 1.1 pc after 1 billion years | `tests/bahnreferenz.py`, `npm test` |
| Positions at another epoch | astropy | ≤ 0.1 mas over 20.5 years | `tests/test_unabhaengig.py` |
| Parallax error | 16,388 wide binaries | factor 1.089 ± 0.010 | `python -m scanner.fehlereichung` |
| Injection–recovery, literature | synthetic signals, published catalogues | see [Results](#results-and-benchmarks) | `python -m scanner.validierung --karte --sterne 400000 --anzahl 1000` |
| Data unchanged | SHA-256 per file | | `python -m scanner.herkunft --pruefe` |
| Figures on this page | catalogue and test reports | | `python docs/gestaltung/bauen.py` |

- **Continuous integration:** Windows, macOS and Ubuntu with Python 3.14, plus 3.13 on Windows and Ubuntu, the same setup users run, type checking with mypy, tests and build of the interface
- **Dependencies:** pinned versions with SHA-256 checksums for all systems (`uv.lock`), installation without third-party code, software bill of materials (SBOM) in CycloneDX format
- **Security:** measured against OWASP ASVS 5.0.0 and BSI Grundschutz++, packages and runtime are checked for known vulnerabilities on every pull request and weekly ([security policy](../SECURITY.md))
- **Mutation testing:** faults planted in copies of the program reveal gaps in test coverage
- **Data contracts:** columns, types and value ranges are checked at six hand-overs
- **Model release:** weights, calibration, split and reports versioned with checksums, frozen code as tag `argus-1.0-eingefroren`

---

## Quickstart

You need [Python 3.14](https://www.python.org/downloads/) (3.13 works too). The interface is included ready-built. The Python environment takes about 700 MB, plus the catalogues you download.

```bash
git clone https://github.com/Voyeger12/gaia-scanner.git
cd gaia-scanner
```

| System | Start |
|---|---|
| Windows | double-click `start.bat` |
| macOS, Linux | `bash start.sh` |

The first start sets up the environment (1–5 minutes) and opens `http://127.0.0.1:8000`. If an update changes the packages, the next start takes care of it. Every package is compared with its checksum.

1. **Load the star catalogue:** Galaxy → **Data** tab → **Gaia DR4** → start loading. The sky arrives in 192 tiles, about 3–4 minutes each, resumable at any time. A free [ESA account](https://www.cosmos.esa.int/web/gaia-users/register) gives you your own queue.
2. **Activate Argus:** unpack [argus-1.0-app.zip](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0) (231 MB) into the `daten/` folder and restart the app.

Without installation: the **[online demo](https://voyeger12.github.io/gaia-scanner/demo/?lang=en)** with a selection of real stars, without Argus.

<details>
<summary><b>Manual setup</b></summary>

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
python -m pip install --require-hashes --only-binary :all: -r requirements.txt
python -m scanner.blas_weiterleitung   # Windows: fast orbit code
python -m webapp --browser
```

Catalogues, review list and credentials are stored in `daten/` and `zugang_gaia.txt`. Both are listed in `.gitignore`.

</details>

<details>
<summary><b>Controls</b></summary>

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

</details>

<details>
<summary><b>Command line</b></summary>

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
| `python docs/gestaltung/bauen.py` | Draw the measurement charts on this page |

</details>

<details>
<summary><b>Configuration</b></summary>

All thresholds, table names and paths are in `konfiguration/config.toml`.

| Section | Content |
|---|---|
| `[abfrage]` | Gaia tables, quality conditions, parallax zero-point and error factor |
| `[infrarot]`, `[ruwe]`, `[geschwindigkeit]`, `[hr_diagramm]` | Detector thresholds |
| `[haufen]`, `[mitbeweger]`, `[bahnen]` | Group search, neighbours, orbit integration |
| `[galaxis]` | Sky layers, download, position of the Sun, object catalogues |
| `[pruefung]`, `[lichtkurve]` | Candidate vetting, dip search |
| `[argus]` | Folder of the data package |

</details>

<details>
<summary><b>Development</b></summary>

```bash
uv sync                         # environment with all tools; without uv see CONTRIBUTING.md
uv run python -m scanner.blas_weiterleitung   # Windows: fast orbit code
python -m tests.parallel_lauf   # all tests on all cores, offline (one by one: python -m pytest)
python -m mypy
python -m tests.mutationspruefung   # checks the tests with planted faults (~25 min)

cd webapp/frontend        # Node.js 22
npm ci
npm test                  # interface tests
npm run dev               # development server, plus python -m webapp
npm run build             # to webapp/static/
npm run build:demo        # online demo, run python -m webapp.statisch first
```

GitHub Actions checks every push on Windows, macOS and Ubuntu with Python 3.14, plus 3.13 on Windows and Ubuntu, and builds the interface.

</details>

<details>
<summary><b>Troubleshooting</b></summary>

| Message | Solution |
|---|---|
| Error 429, “archive overloaded” | Resume later or sign in with an ESA account |
| “Sign-in rejected” | Check the credentials; confirm new accounts by e-mail first |
| Object catalogues missing | VizieR is unreachable; retried every 10 minutes |
| `start.bat` aborts | Install Python 3.14 with “Add to PATH”, start again |
| “Compute orbit” takes about 25 s (Windows) | Run `python -m scanner.blas_weiterleitung` |

</details>

---

## Documentation

| Document | Content |
|---|---|
| [Technical documentation](technical.md) | data pipeline, astrometry, detectors, rendering, operations |
| [Engineering log](technical.md#engineering-log) | problems from operation with cause and solution |
| [Security architecture](security-architecture.md) | layers, boundaries and checks of the whole system, all internet connections |
| [Data integrity](datenintegritaet.md) (German) | behaviour with missing, damaged or unchecked data |
| [Decisions](entscheidungen.md) (German) | design decisions with reasons and rejected alternatives |
| [Contributing](../CONTRIBUTING.md) (German) | purpose, quality rules, approvals and workflow |
| [Argus: model card](../argus/MODELLKARTE.en.md) | use, range of validity, results, limitations, licence |
| [Argus: test plan](../argus/PRUEFPLAN.md) (German) | criteria of the final holdout evaluation fixed in advance |
| [Argus: experiments](../argus/README.md) (German) | ablations, architecture comparison, building the package |
| [Project page](https://voyeger12.github.io/gaia-scanner/en/) | video, images, overview |

## Data sources

| Source | Use |
|---|---|
| Gaia DR4 (ESA) | Position, parallax, motion, magnitudes, stellar parameters, light curves |
| Gaia DR4 binary tables | Orbits, accelerations, masses; with ESA's corrections of 2 December 2026 |
| AllWISE, 2MASS (IRSA) | Infrared W1–W4, J, H, Ks; matched by position and proper motion |
| APOGEE DR17, GALAH DR3 | Radial velocities, metallicities |
| Edenhofer et al. (2024) | 3D dust map out to 260 pc |
| Hunt & Reffert (2023), Harris (2010), Reid et al. (2019), ATNF | Star clusters, globular clusters, masers, pulsars |
| NASA Exoplanet Archive | Planets, TESS candidates |
| SIMBAD, VizieR (CDS) | Names, object types, catalogues |

The solar neighbourhood contains all stars within 250 pc with parallax/error above 10.

<details>
<summary><b>Sources and citation notes</b></summary>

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

</details>

---

<div align="center">

Code: [MIT licence](../LICENSE). Gaia data by ESA: [CC BY-NC 3.0 IGO](https://www.cosmos.esa.int/web/gaia-users/license), non-commercial only; this covers `scanner/tabellen/esa_dr4_*.json` and the stars of the online demo. · Developed with AI assistance (Claude Code)

</div>
