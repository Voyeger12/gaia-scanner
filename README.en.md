<div align="center">

[🇩🇪 Deutsch](README.md) · **🇬🇧 English**

<img src="docs/bilder/04_kosmische_zeitachse.png" alt="Gaia Scanner – the Milky Way after 250 million years in the orbit model" width="100%">

# Gaia Scanner

**The Milky Way in 3D – from real measurements of ESA's Gaia spacecraft.**<br>
A full-stack platform that moves hundreds of thousands of stars in real time on the GPU and uses robust statistics to search for anomalies that *could* hint at technosignatures – automatically checking every hit for its most likely natural explanation.

[![Tests](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml/badge.svg)](https://github.com/Voyeger12/gaia-scanner/actions/workflows/tests.yml)
![License](https://img.shields.io/badge/License-MIT-2ea44f)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-355%20pytest%20%2B%2050%20Vitest-f2a93b)
![galpy](https://img.shields.io/badge/galpy-orbit%20integration-6a5acd)
![Languages](https://img.shields.io/badge/UI-Deutsch%20%7C%20English-555)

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

**[▶ Online demo – no installation](https://voyeger12.github.io/gaia-scanner/demo/?lang=en)** · **[Project page](https://voyeger12.github.io/gaia-scanner/en/)** · **[Technical deep dive](#technical-deep-dive)** · **[Engineering log](#engineering-log)** · **[Screenshots](#screenshots)** · **[Installation](#installation)**

<br><br>

<a href="https://voyeger12.github.io/gaia-scanner/en/#video"><img src="docs/video/vorschau.webp" alt="Camera flight: 500 million years in time-lapse and real Gaia DR3 stars in motion" width="100%"></a>

**[▶ Watch the full video (27 s)](https://voyeger12.github.io/gaia-scanner/en/#video)** · <sub>time-lapse of the demo galaxy, then real Gaia DR3 measurements (partial catalogue)</sub>

</div>

> [!IMPORTANT]
> A hit means *“statistically unusual”* – not *“unexplained”*, and certainly not *“alien”*. Almost every infrared excess has a natural cause (dust disc, young star, background galaxy, measurement artefact). The tool helps to **systematically weed out** candidates.

---

## At a glance

<table>
<tr>
<td align="center" width="16%"><h3>4.9 M</h3>stars at once in WebGL, ~150 fps<br><sub>load test, synthetic data</sub></td>
<td align="center" width="16%"><h3>0.34 ms</h3>GPU picking per mouse move<br><sub>CPU before: 2.89 ms</sub></td>
<td align="center" width="16%"><h3>±1 Gyr</h3>time travel in the orbit model, computed in the vertex shader</td>
<td align="center" width="16%"><h3>12,642 → 494</h3>HR false alarms after a method change<br><sub>same 925,734 real stars (DR3)</sub></td>
<td align="center" width="16%"><h3>6 of 7</h3>published Dyson candidates recovered<br><sub>Project Hephaistos; mostly background galaxies</sub></td>
<td align="center" width="16%"><h3>405</h3>automated tests<br><sub>CI: Ubuntu + Windows, mypy, ruff</sub></td>
</tr>
</table>

**What's behind it, in a few sentences:** A custom data pipeline loads the sky asynchronously from the ESA archive in 192 HEALPix tiles – stoppable, resumable, with Gaia's binary orbits and its own crossmatch to AllWISE and 2MASS. The tiles are stored as Parquet files and filtered, de-duplicated and deterministically thinned with DuckDB. A columnar binary format brings the stars into the browser losslessly (19-digit IDs as 64-bit integers), where custom GLSL shaders compute every stellar orbit in the epicycle model. Four detectors with robust statistics flag anomalies, and an automatic vetting step with Gaia, AllWISE, 2MASS and SIMBAD data weeds out false alarms. For individual stars, gravity comes in: numerical orbits in the Milky Way potential (galpy, McMillan 2017), a test whether two stars are bound to each other, and Gaia's own binary orbits. For your own discoveries there is a **group search** (HDBSCAN + convergent-point method) that finds star clusters without prior knowledge – on real data it recovers the space motion of the Hyades and Pleiades to about 0.5 km/s – and every statement accounts for the **measurement errors** (Monte Carlo). The whole app – and this README – is available in German and English.

---

## Highlights

<table>
<tr>
<td width="50%" valign="top">

**Data engineering**
- Asynchronous TAP/UWS jobs with server-side abort (`PHASE=ABORT`)
- HEALPix tiling purely via integer ranges of the `source_id`
- Gaia DR4 in small steps: one sky tile in about 3 instead of 20 minutes, with binary orbits and masses
- Own WISE and 2MASS crossmatch (DR4 position and proper motion) – identical to the official one on the test tile
- Parquet + DuckDB, schema evolution without re-download, atomic writes
- Deterministic SplitMix64 sampling → level of detail without duplicates

</td>
<td width="50%" valign="top">

**Graphics & performance**
- Orbit model (epicycles) identical in Python, TypeScript **and GLSL**
- GPU colour picking: constant cost instead of O(N) on the CPU
- Auto-exposure + Khronos PBR Neutral tone mapping
- Marker pass sharing the GPU buffers with the stars
- Camera anchors for smooth videos over millions of years

</td>
</tr>
<tr>
<td width="50%" valign="top">

**Scientific methodology**
- **Group search without prior knowledge:** HDBSCAN in position + transverse motion, then the convergent-point method for perspective-correct members; contrast and chance controls
- **Detectors measured (injection–recovery, `scanner/validierung.py`):** inject artificial anomalies of known strength into real stars and measure at which strength each detector triggers – plus its base rate and a **sensitivity map** by distance × stellar colour
- **How many hits would be pure chance?** Every evaluation estimates the expected false alarms (mirrored distribution, Poisson, Monte Carlo) and gives **every hit a probability**
- **Checked against known objects:** a gold standard from the literature (debris discs, halo stars, control stars), the Hipparcos–Gaia proper-motion anomaly, the cluster catalogue of Hunt & Reffert (2023)
- **Gaia DR4 light curves:** searches each star for dips; a dip only counts if the BP and RP colour channels confirm it – 20 of 20 known eclipsing systems recognised, no false dip among 60 quiet stars
- **Measured against published infrared lists:** 6 of the 7 Project Hephaistos candidates (Suazo et al. 2024) and 31 ± 4 % of the testable Cotten & Song (2016) stars
- **Background galaxies counted, not guessed:** how many infrared hits are just galaxies that happen to lie behind a star? Own counts in AllWISE, with errors, checked against a simulation
- **Distances with a prior** (Bailer-Jones) instead of inverting the parallax, also in the Monte Carlo draws
- **Obscuration test:** fainter than *every* main sequence allowed by metallicity and age (PARSEC isochrones)
- **Joint false-alarm control** across all detectors (Benjamini–Hochberg) and Gaia's selection function for fractions
- **Infrared with measurement errors:** running expectation per colour, intrinsic scatter and each star's own WISE/2MASS error assessed separately; colour quality after Riello et al. (2021) for the HR diagram
- **Measurement errors via Monte Carlo:** draws using Gaia's errors *and* correlations → “94 % co-moving”, orbit fans
- Radial velocities from **APOGEE DR17 / GALAH DR3** (exact Gaia IDs, zero point measured against Gaia)
- Numerical orbits with **galpy** in the McMillan (2017) potential, classification after Bensby et al. (2014)
- Boundness test for wide binaries (El-Badry et al. 2021) with perspective correction
- HR outliers via **rarity** in the diagram (k-d tree) instead of σ distance – 25× fewer false alarms
- Parallax zero-point **per star** (from DR4) and extinction from the **3D dust map** of Edenhofer et al. (2024)
- Contaminants filtered out: resolved double images (compared per magnitude and number of observations), blended WISE sources
- Position matching with proper-motion back-propagation (TESS, J2000)
- False-positive vetting: two batched ADQL queries + SIMBAD
- Infrared via Ks − W3 (2MASS), independent of W1 measurement errors
- Fixed verdict ranking, honestly “incomplete” when data are missing

</td>
<td width="50%" valign="top">

**Quality & operations**
- 355 pytest + 50 Vitest tests, incl. a simulated archive and Python ↔ TypeScript orbits to < 1 cm; type checking with mypy
- **Traceable:** every report and export names the code version (git), a fingerprint of the settings and the data state
- **[Online demo](https://voyeger12.github.io/gaia-scanner/demo/?lang=en)** on GitHub Pages: the same UI without a server, 150,000 real stars (still Gaia DR3; the DR4 version follows once enough sky tiles are loaded)
- CI matrix Ubuntu/Windows × Python 3.10/3.12 + frontend build
- Lossless 64-bit IDs with a regression test across the whole chain
- **Bilingual (German/English):** 578 UI strings, the server answers in the language of the request
- Credentials stay local, password never logged (verified by a test)
- One-click start, pre-built UI included (no Node.js needed)

</td>
</tr>
</table>

---

## Architecture

```mermaid
flowchart LR
  subgraph Quellen["Public data sources"]
    GA["ESA Gaia archive · TAP/ADQL<br/>Gaia DR4, Bailer-Jones"]
    IR["IRSA (Caltech) · TAP<br/>AllWISE, 2MASS"]
    EX["NASA Exoplanet Archive<br/>planets + TESS TOIs"]
    VZ["VizieR · SIMBAD/Sesame"]
  end
  subgraph Domaene["scanner/ – domain (no HTTP)"]
    AR["archiv.py<br/>the only network access"]
    KA["kacheln.py + katalog.py<br/>HEALPix · Parquet · DuckDB"]
    PH["physik.py<br/>coordinates · epicycles · galpy · crossmatch"]
    DE["detektoren.py · pruefung.py<br/>robust statistics · vetting"]
  end
  subgraph Web["webapp/ – FastAPI"]
    GD["galaxis.py<br/>download · evaluation · TESS"]
    BI["binaer.py<br/>columnar binary format"]
    PL["pruefliste.py<br/>SQLite"]
  end
  subgraph Browser["Browser – TypeScript / WebGL2"]
    GL["karte.ts · GLSL<br/>orbit model on the GPU"]
    PK["picking.ts · belichtung.ts · kamera.ts · i18n.ts"]
  end
  GA & IR & EX & VZ --> AR --> KA --> DE --> KA
  PH --> KA
  KA --> GD --> BI -- "BigInt64 / Float32" --> GL
  GD --> PL
  GL <--> PK
```

**Principles:** at run time, network access only in `archiv.py` (three one-off helper scripts fetch their own tables) · computations in `physik.py` (plus `haufen.py` for the group search, `spektren.py` for radial velocities) – never in the web layer · all thresholds and table names in `config.toml` · a failing detector or catalogue never stops the rest · Gaia IDs never pass through floating-point numbers. *(The code itself is written in German – identifiers, comments and commit messages.)*

---

## Technical deep dive

<details open>
<summary><b>1 · System architecture &amp; data pipeline</b> — TAP/UWS, crossmatch, HEALPix, Parquet/DuckDB, binary transport</summary>

<br>

- **Strict separation of concerns.** `scanner/` contains the pure domain logic, `webapp/server.py` only translates between HTTP and the service layer, and the frontend talks to the server exclusively through `api.ts`. The data source is Gaia DR4 (`config.toml`); for old DR3 tiles `config_dr3.toml` lists only the differences.
- **Asynchronous TAP/ADQL jobs with a real abort.** Tiles run as UWS background jobs (`launch_job_async(background=True)`) polled every 5 s; “Stop” sends `PHASE=ABORT` to the archive – effective within seconds instead of after up to 30 minutes. HTTP 429 (queue full) → **pause instead of retry**, so the shared queue isn't clogged. HTTP 401 “Credentials expiration” → drop the session cookie, **exactly one** retry.
- **One tile in small steps** (`scanner/kachel_dr4.py`). A single large query across seven tables took about 20 minutes per tile. Asked one by one it is about 3 minutes:

  | Step | Source | Result |
  |---|---|---|
  | **Gaia values** | `gaiadr4.gaia_source` | position, parallax, motion, magnitudes, stellar parameters |
  | **Forgotten binaries** | `gaiadr4.nss_two_body_orbit`, `nss_acceleration_astro` | stars whose parallax is missing from the main table (known DR4 issue) |
  | **Infrared** | AllWISE and 2MASS directly from the IRSA archive (Caltech) | W1–W4, J, H, Ks with quality and distance to the nearest neighbour |
  | **Orbits and masses** | `nss_two_body_orbit`, `nss_acceleration_astro`, `nss_masses` | period, eccentricity, mass of both stars |
  | **Old ID** | `gaiadr4.dr3_neighbourhood` | only to look things up in catalogues that do not know DR4 yet; if this step fails the tile stays valid |

- **Own WISE and 2MASS crossmatch** (`scanner/infrarot_abgleich.py`). There is no ready-made crossmatch for DR4. Every star is moved back with its proper motion to where the catalogue saw it (WISE 2010, 2MASS 1997–2001, using each source's observation date); the nearest source within 1.5″ counts. Cross-check on one tile against ESA's official DR3 crossmatch: WISE **14,391 of 14,392** identical, 2MASS **15,151 of 15,151** – and 1,333 and 712 stars gained values.
  The DR4 quality condition was determined empirically: without it **137,397** “stars” within 10 pc (DR3: 315), because many sources in crowded fields inherit a neighbour's astrometry. Required are `winning_source_id_astro = source_id` and `unreliable_astrometry = 'False'` **or** a binary solution (`astrometry_origin LIKE 'nss_%'`) – for those stars the flag is empty, and a naive query loses all of them.
- **DR4 as the only data source.** DR4 measures parallaxes 1.5× and proper motions 3× more precisely than DR3 (measured on 2,370 common stars within 125 pc). DR3 limits are not carried over unchecked: the colour quality C\* comes from the official DR4 calibration, the per-star parallax zero point from Gaia itself (`tentative_parallax_bias`), and the image asymmetry `ipd_gof_harmonic_amplitude` is compared per magnitude and number of observations. A fixed limit does not work in DR4: **34 %** of perfectly quiet stars at G = 11.5–12 lay above 0.3, but only 1 % at G > 19 (283,734 stars). Gaia's metallicity from the colour spectra was checked too: compared with APOGEE on 29,381 stars it often reports metal-poor stars as normal. It may therefore only lower the metallicity limit of the obscuration test, never raise it.
- **HEALPix partitioning via the `source_id`.** Gaia encodes the sky position in the ID: `source_id // 2^35` is the HEALPix index at level 12. A level-2 tile (192 = 12·4²) is therefore a plain integer range
  `source_id BETWEEN k·4¹⁰·2³⁵ AND (k+1)·4¹⁰·2³⁵ − 1` – no spherical polygon queries, no overlap, interruptible and resumable at any time (gap-free coverage tested).
- **Distributed loading order.** Tiles are loaded across the whole sky (base pixels alternating north/equator/south, sub-pixels by reversed base-4 digits): after just 12 of 192 tiles every HEALPix base pixel is represented, so the detector statistics rest on the whole sky early on.
- **Local catalogue: Parquet + DuckDB.** One Parquet file per tile; DuckDB queries them directly via `read_parquet(…, union_by_name = true)`. Stars from several layers are de-duplicated with `QUALIFY row_number() OVER (PARTITION BY source_id ORDER BY <priority>) = 1`. **Schema evolution:** columns that older tiles lack (e.g. 2MASS) are added by the view as typed `NULL`. Atomic writes (temporary file + `replace`), statistics cache keyed by a file fingerprint.
- **Deterministic sampling & level of detail.** Every star gets a fixed pseudo-random value from its ID when it is read (**SplitMix64**, vectorised in NumPy). Overview = `ORDER BY zufall LIMIT N` (uniform, reproducible); when zooming in, exactly the stars with `zufall > limit` are loaded in a box around the view target – no duplicates, no gaps. **No star limit:** the overview shows all loaded stars (load test with 4.87 M on the development machine: 5 s load time, ~150 fps, browser memory below 2.7 GB of 4.4 GB). On weaker machines `max_punkte_global` can be set – sampling and progressive loading then take over.
- **Binary transport.** `[u32 header length][JSON header][columns, 8-byte aligned]` with `f4/i8/u1/i4`; the browser lays `Float32Array`/`BigInt64Array`/`Uint8Array` directly over the buffer. 4.87 M stars are 248 MB, delivered by the server in 2.1 s – deliberately without GZip, which would take longer to compute locally than sending. 19-digit IDs stay **lossless** (JavaScript numbers are inexact beyond 2⁵³).
- **Incremental evaluation.** The detectors run after every new tile (configurable) and when stopping (388,750 stars in ~1.5 s); the UI labels this an “interim result”, because the comparison statistics still shift with more data.

</details>

<details>
<summary><b>2 · Astrometric &amp; kinematic engine</b> — coordinates, epicycle orbits, galpy, epoch correction</summary>

<br>

- **Vectorised coordinate transformation** (`scanner/physik.py`, NumPy): ICRS position (α, δ), parallax ϖ, proper motion (μα\*, μδ) and radial velocity → heliocentric Cartesian (X, Y, Z) and space velocity (U, V, W) via the ICRS→Galactic rotation matrix; v_tan = 4.74047 · μ · d. Galactocentric frame: R₀ = 8,178 pc (GRAVITY 2019), z⊙ = 20.8 pc (Bennett & Bovy 2019), Sgr A\* at l = 359.944°, b = −0.046°.
- **Parallax zero-point per star.** Gaia parallaxes are slightly too small; by how much depends on magnitude, colour and sky position. DR4 provides the value per star (`tentative_parallax_bias`, Lindegren et al. 2026); where it is missing the median of −0.056 mas applies (measured on 2,987 nearby stars). The correction is applied before every distance computation: ϖ_corr = ϖ − ϖ₀. The raw value is kept, the applied zero point is stored per star in the catalogue. Old DR3 tiles still use the formula of Lindegren et al. (2021) from the `gaiadr3-zeropoint` package.
- **Extinction from a 3D dust map (Edenhofer et al. 2024).** `python -m scanner.staubkarte` downloads only the needed part of the map once (HTTP range requests into the large FITS file, out to 260 pc, downsampled to HEALPix nside 128, ~165 MB) and turns it into the cumulative dust per direction and distance. Conversion to A_G = 2.740 · E and E(BP−RP) = 1.339 · E after Casagrande & VandenBerg (2018) – these factors are uncertain by about ±30 %. Why not GSP-Phot any more? For nearby stars Gaia's own analysis systematically overestimates extinction (Andrae et al. 2023): around us the median is A_G ≈ 0.4–0.5 mag, while the map shows 0.02–0.07 mag in the dust-poor “Local Bubble”. Without a generated map, GSP-Phot is used automatically.
- **Analytic orbit model (epicycle approximation, Binney & Tremaine).** Per star: angular momentum L_z, guiding centre R_g from R_g · v_c(R_g) = |L_z| with a slightly falling rotation curve v_c(R) = 236.3 km/s − 1.7 km/s/kpc · (R − R₀) (Eilers et al. 2019), Ω = v_c / R_g, epicycle frequency κ² = 2Ω²(1 + dln v_c / dln R), amplitudes a = R − R_g and b = v_R / κ, tangential displacement with γ = 2Ω/κ, vertical frequency ν(R) = ν⊙ · exp(−(R_g − R₀) / 2h_R). Stars the approximation cannot represent (strongly eccentric, or vertical excursions > 1 kpc – mostly halo stars, ~2 %) are flagged and faded out on the cosmic timeline instead of moving on made-up orbits. Consistent solar motion: 248.5 km/s in the direction of rotation from the proper motion of Sgr A\* (Reid & Brunthaler 2020) = v_c + 12.2 km/s peculiar motion (Schönrich et al. 2010). The vertical oscillation runs about the **true mid-plane** (through Sgr A\*, z⊙ below the Sun, tilted ~0.1° against b = 0). Tests check invariants: position exact at t = 0, circular orbits stay circular, solar orbital period ≈ 225 Myr, eccentricity of the solar orbit ≈ 0.06, vertical period ≈ 85 Myr, and that TypeScript yields the same orbits as Python (deviation < 1 cm after 333 Myr).
- **The same formulas on three levels:** Python (reference + tests), TypeScript (orbit parameters on load) and **GLSL** (position per star and frame in the vertex shader).
- **Numerical orbit integration for individual stars** (`physik.integriere_bahn`): the fast epicycle approximation moves millions of stars at once; for the *exact* orbit of one star, [galpy](https://www.galpy.org) (Bovy 2015) integrates the equations of motion in the McMillan (2017) mass model – discs, bulge, gas, dark halo. Result in map coordinates (Milky Way rest frame, heliocentric), checked against an independent astropy transformation (deviation at t = 0: 10⁻¹² pc). Runs in the background with a cache, using galpy's C integrator (`dop853_c`); checked against the Python integrator `odeint`: at most 0.02 pc difference over ±500 Myr, orbital parameters identical to 5 digits.
- **Kinematic population** (Bensby et al. 2014): probability of thin disc, thick disc, halo and Hercules stream from the 3D velocity relative to the local standard of rest.
- **Gravitationally bound?** (`physik.gebunden_pruefung`, after El-Badry et al. 2021): equal parallax (3σ), transverse velocity difference at a *common* distance below the escape velocity √(2GM/s), separation within the tidal radius (Jiang & Tremaine 2010). **Perspective** is removed: two stars with identical 3D motion 1° apart show different proper motions – naively that would be 0.6 km/s, almost five times the escape velocity (test). Masses roughly from M_G (Pecaut & Mamajek 2013).
- **Crossmatch with epoch correction (TESS).** The TOI table has no Gaia ID. The Gaia position (epoch 2017.5) is propagated back to J2000 with the proper motion (μα\* correctly divided by cos δ) and matched within 2″ by haversine distance (numerically stable, with a declination pre-filter). Without the correction a star moving 1″/yr would be 17.5″ off after 17.5 years – captured as a test.

</details>

<details>
<summary><b>3 · Anomaly detection &amp; verification</b> — robust statistics, four detectors, automatic false-positive vetting</summary>

<br>

**Four independent detectors** (`scanner/detektoren.py`) – result as a bit mask per star, multiple hits reported separately. Comparison values as robust z-scores: **z = (x − median) / (1.4826 · MAD)** per BP−RP colour bin (0.25 mag, at least 20 stars) – outliers don't shift the reference, even though they are exactly what we're looking for.

| Detector | Criterion | Most likely natural explanation |
|---|---|---|
| **Infrared excess** | **Ks−W3 / Ks−W4** (2MASS, independent of the often distorted W1) > 5σ above stars of the same dust-free colour; stars without good Ks via W1−W3/W1−W4, each group with its own statistics. The expectation is a **running** median over colour (401 stars), assessed against the intrinsic scatter *plus* the star's own WISE/2MASS error. Only `ph_qual` A/B, `cc_flags` = 0, unsaturated; excluded if the WISE source has several Gaia mates, lies > 1.5″ away or is extended (inspired by *Project Hephaistos*, Suazo et al. 2024) | dust/debris disc, young star, background galaxy in the blurry WISE image |
| **Invisible companion** | RUWE above max(1.4; median + 5σ) **per magnitude bin** (bright stars scatter more even when single); only stars not above the main sequence (otherwise the companion visibly adds light); resolved double images excluded (`ipd_frac_multi_peak` > 10 %, `ipd_gof_harmonic_amplitude` above the 99 % limit of comparable quiet stars). Where Gaia itself solved a binary orbit there is no RUWE any more – those stars are reported directly. Plus a rough **wobble amplitude** δθ ≈ σ_AL(G) · √(RUWE² − 1) in mas and AU (after Belokurov et al. 2020); where Gaia determined masses (`nss_masses`), also the **kind of companion**: planet, brown dwarf, star, or “massive but dark” – then usually a white dwarf. The lower mass limit is what counts | binary, brown dwarf, giant planet |
| **High-velocity star** | speed **relative to the local standard of rest** > 200 km/s (> 500: extreme); with radial velocity fully 3D, otherwise transverse only (lower limit) | halo star, ejected from a binary |
| **HR outlier** | **rarity in the colour–magnitude diagram** (dust-free): fewer than 3 in a million stars within an ellipse of ±0.08 mag colour / ±0.3 mag brightness (k-d tree, `scipy`) – the giant branch, binary sequence and white dwarfs are densely populated and don't count. Stars with a distorted BP−RP colour (colour quality C\* after Riello et al. 2021, > 3σ) count neither as candidates nor as comparison stars | subdwarf, unresolved binary, wrong parallax |

**Quality filter for spurious measurements.** For DR4 the query itself already rejects unreliable astrometry (see section 1). For DR3 this was the job of the fidelity value `fidelity_v2` (Rybizki et al. 2022, `external.gaiaedr3_spurious`): below 0.5 a star was marked grey and did not count. A DR3 tile towards the Galactic centre showed how necessary such a filter is:

| | before the filter | plausible remainder | other tiles |
|---|---:|---:|---:|
| Stars in the tile | 83,133 | **20,810** | ~18,200 |
| RUWE (median) | 1.58 | 1.02 | 1.03 |
| “HR outliers” | 30 % | **2.6 %** | 2 % |

62,323 stars (75 %) were spurious neighbours – after the filter the tile behaves like all the others.

**Better detectors – before/after on the same 925,734 real stars:**

| Detector | before | after | Change |
|---|---:|---:|---|
| HR outlier | 12,642 (1.37 %) | **494** (0.05 %) | density instead of σ distance: known groups (binary sequence, giants, subdwarfs) no longer count |
| Invisible companion | 105,340 (11.4 %) | **89,403** (9.7 %) | threshold per magnitude |
| Infrared excess | 6,490 | 7,697 | 4,609 now compared via Ks (independent of W1) |
| High-velocity star | 2,413 | 2,540 | relative to the LSR; 1,072 with full 3D velocity |

**Star tools for exploration**

- **Find groups (star clusters & moving groups, `scanner/haufen.py`):** searches around a star, without prior knowledge, for stars that are close together *and* move alike. Stage 1: [HDBSCAN](https://scikit-learn.org/stable/modules/clustering.html#hdbscan) (Campello et al. 2013) in position + transverse motion – the same method as the cluster census of Hunt & Reffert (2023). Stage 2: for every candidate the common 3D motion via the **convergent-point method** (from the transverse motions alone, because the lines of sight differ) and with it perspective-correct members. Two honest controls: **contrast** (how many times more stars with this motion than expected at that density) and a **control sample with shuffled motions**. Finds are matched against Hunt & Reffert (2023) – “not in the catalogue” explicitly does *not* mean “newly discovered”.

  | Cluster (measured on DR3) | Members | Space motion U, V, W (km/s) | Literature (rounded) | Control sample |
  |---|---:|---|---|---:|
  | Hyades | 199 | −42.0 · −19.0 · −1.2 | ≈ −42 · −19 · −1 | 0 |
  | Pleiades | 1,166 | −6.8 · −28.2 · −14.2 | ≈ −7 · −28 · −14 | 0 |
  | Coma Berenices (surroundings) | 43 | −1.5 · −5.3 · −0.8 | ≈ −2 · −5 · −1 | 0 |
- **Measurement errors (Monte Carlo):** instead of treating the measurements as exact, many possible true values are drawn per star – using Gaia's errors *and* the correlations between parallax and proper motion. Co-movers get a probability (“94 % co-moving”, 200 draws), bound pairs as well; the orbit becomes an **orbit fan** of 200 orbits (~8 s) with ranges (16th–84th percentile); the map shows 50 of them. The error columns are added to older tiles automatically.
- **Radial velocities from spectroscopy (`scanner/spektren.py`):** APOGEE DR17 and GALAH DR3 fill gaps where Gaia has no (or a less precise) value – matched exactly via the Gaia ID, zero-point offset measured against Gaia and removed (+0.30 and −0.17 km/s from 32,561 and 9,870 comparison stars). The 3D motion is not recomputed for this: the missing component points exactly along the line of sight, `v_new = v_old + RV · r̂` directly in the DuckDB view. Honest balance: +2,850 stars (no large survey measured the nearby faint dwarfs; the *Survey of Surveys* including LAMOST would add only ~1 % for a 660 MB download).
- **Exact orbit (galpy):** the “Compute orbit” button integrates the star's orbit numerically over ±500 Myr with [galpy](https://www.galpy.org) (Bovy 2015) in the McMillan (2017) Milky Way mass model – pericentre, apocentre, maximum height, eccentricity, orbital period, the orbit as a line on the map and the position at the selected time. Plus membership of thin disc, thick disc, halo or Hercules stream after Bensby et al. (2014). Hyades star HD 25825: 7.3–8.9 kpc, e = 0.10, 98.8 % thin disc. Computed in the background with a cache (< 0.1 s per orbit).
- **Gravitationally bound?** Every co-moving star is tested as in El-Badry et al. (2021): equal parallax (3σ), transverse velocity difference (at a common distance, with perspective correction) below the escape velocity √(2GM/s) with masses from the luminosity (Pecaut & Mamajek 2013), separation within the tidal radius. Check with GJ 338 A/B: 103 au, 2.85 km/s < 4.5 km/s → bound.
- **Co-moving stars:** stars within a radius with (nearly) the same velocity – with perspective correction when the radial velocity is missing (“candidate” instead of “confirmed”), and a **control sample** of how many hits to expect by chance. Measured on DR3: for the Hyades star HD 25825 **132 co-moving stars against ~1.3 expected by chance** – the Hyades, rediscovered with one click.
- **Lasso:** encircle a group in the 3D map (331,000 stars in ~0.5 s), highlighting in the HR diagram, key figures, CSV export, transfer to the vetting list.
- **Free colouring:** colour and size by distance, speed, luminosity, colour index, infrared (W1−W3), height, RUWE or fidelity; scale over the 2nd–98th percentile.
- **Focus magnifier** (optional, key F): stars around the pointer are highlighted directly in the vertex shader; in crowded fields only a fixed subset. Single click stays the default.

**How good are the detectors? – Injection–recovery** (`python -m scanner.validierung --karte`)

An artificial anomaly of known strength is built into real stars, then the detectors run as usual. The recovered fraction shows the sensitivity, the hit rate without injection the base rate. Measured on 15 December 2026 on 400,000 stars from 27 of 192 **Gaia DR4** tiles, 1,000 test cases per strength (counting error per fraction at most ±1.6 percentage points):

| Detector | Base rate | 50 % recovered from | what the measurement showed |
|---|---:|---|---|
| Fast movers | 0.49 ± 0.01 % | +193 ± 1 km/s transverse | behaves as designed (threshold 200 km/s relative to the LSR); at +250 km/s beyond 50 pc 92–98 % at every distance and colour |
| Invisible companions | 4.21 ± 0.03 % | RUWE between 1.4 and 1.6 | from RUWE 1.6 on 89–91 % are found. More is not possible: for the rest the image analysis points to two resolved stars, which are deliberately not reported |
| Infrared excess | 0.365 ± 0.010 % | 0.90 ± 0.04 mag | sensitive for hot and Sun-like stars (0.5 mag beyond 50 pc: 56–82 %), hardly for late M dwarfs (2–4 %) – their W3 measurement is too noisy |
| HR outliers | 0.052 ± 0.004 % | 2.39 ± 0.03 mag too faint (3 mag: **79 %**) | Sun-like stars 2 mag too faint: 78–85 %; late M dwarfs beyond 200 pc only 7 % |

**From blind spot to obscuration test:** the density comparison alone hardly found injected “too faint” stars (3 mag: 5 %): 2–3 mag below the main sequence the median star has 78–152 neighbours, but it only reports almost lonely places. The second criterion therefore asks a physical question: is the star fainter than *every* main sequence allowed by metallicity and age (PARSEC isochrones, metallicity floor depending on the star's motion)? Together with a clean sample following Gaia Collaboration, Babusiaux et al. (2018), recovery at 3 mag rose from 5 % to **78 %** (on DR3; measured on DR4: 79 %) – with fewer hits overall (312 instead of 633). **Remaining limit:** for late M dwarfs beyond 150 pc the detector stays weak (2 mag on DR4: 7–15 %).

**Sensitivity map** (`--karte`): the same measurement by distance × stellar colour, stored as a table in `daten/validierung.json` and shown in the app under *Layers → How good are the detectors?*.

**How many hits would be pure chance?** Every evaluation estimates how many hits would be expected without any real anomaly and shows that next to the hit count. Infrared and RUWE: the distribution is mirrored at the median – whatever lies above the threshold on the “wrong” side is noise. Fast movers: Monte Carlo with Gaia's errors. HR: Poisson probability of having so few neighbours by chance, given the density of the wider surroundings. Evaluation of 510,464 DR4 stars (27 of 192 tiles):

| Detector | Hits | expected by chance | interpretation |
|---|---:|---:|---|
| Invisible companions | 21,419 | 7 | 18,073 of them are Gaia's own binary solutions. Where Gaia gives masses: 10,638 stars, 251 brown dwarfs, 90 planets, 274 “massive but dark” (mostly white dwarfs). Two companions would be heavier than any white dwarf – such solutions often turn out to be wrong |
| Infrared excess | 1,855 | 56 from noise, plus **103 ± 14** from background galaxies | see below |
| Fast movers | 2,512 | 25 | measurement errors hardly matter |
| HR outliers | 228 | 140 | for “rare” places a large part is expected chance; for the obscuration test only 0.1 would be expected |

**How many infrared hits are just galaxies behind the star?** (`scanner/hintergrund.py`) WISE is blurry. If a distant dusty galaxy lies within the same resolution element, its light is added to the star. For every hit the app works out how bright that galaxy would have to be and how often one like it happens to be close enough. For a single star this is rare (below 0.2 % for three out of four hits), but among 214,777 tested stars it still happens about a hundred times. That is why the info panel shows both numbers.

- **Counted, not assumed.** Almost all relevant galaxies have W3 = 11.5 to 13. Normal WISE images are too noisy there and fake almost twice as many sources. The counts therefore come from the north ecliptic pole, where WISE has about 75 instead of 12 exposures (45 fields), and the level from 56 fields across the whole sky: **416 ± 18** galaxies brighter than W3 = 12 per square degree, **1,603 ± 76** brighter than 13. Near the Galactic plane a grid of 468 fields applies.
- **Checked.** In a simulation with individually drawn galaxies the detector reports as many cases as the calculation predicts (within counting noise). The separation from which AllWISE splits two sources was measured on 103,112 stars.
- **Second clue:** is the WISE source noticeably offset from the star? This is the case for 10 % of the hits instead of the 5 % expected by chance.
- **Limit:** in the Galactic plane (\|b\| < 5°) the hit rate is 4.1 ± 0.2 %, eight times that elsewhere (0.50 ± 0.03 %). Individual sources do not explain this (only about 18 cases are expected there). Diffuse glowing dust is the obvious cause; it is not part of the calculation.

In addition, **every hit gets a probability** of staying above the threshold if measured again (infrared: Φ(z − threshold); fast movers: 200 Monte Carlo draws; HR: parallax draws against the k-d tree). The info panel shows it as “confidence”.

**Checked against known objects** (`--goldstandard`, `goldstandard.toml`): only two of the literature objects lie in the DR4 tiles loaded so far, and both are classified correctly – the debris disc V4046 Sgr as infrared excess, the control star Tau Ceti silent. The others (AU Mic, TW Hya, Kapteyn's star …) are not counted as successes. On DR3, HD 181327, HD 84937 and HD 19445 were covered too and correct. **Hipparcos–Gaia anomaly** (Kervella et al. 2022, 25-year baseline, independent of Gaia's orbit solutions): of 267 stars with a clear anomaly and no visibly bright companion the detector reports 151 = **57 ± 3 %**. More cannot be expected, because the anomaly also reveals companions with periods of decades. **Gaia's own orbits** are taken over directly (9,648 of 9,658; the remaining ten lack a colour); another 4,121 orbits exist only in the side table because Gaia itself did not adopt them – they are weak and not reported.

**Against published infrared lists** (`--literatur`): of the seven Dyson candidates from *Project Hephaistos* (Suazo et al. 2024) our detector reports **six**; the seventh (F) sits just below the threshold at 4.2σ (re-measured with DR4 data). That only shows the detector responds: the two strongest signals of all (D and E, 19σ and 18σ) were resolved by the James Webb telescope as **background galaxies** about 1″ from the star (z = 0.92 and 0.41; Zackrisson et al. 2026), and A, B and G have a radio source next to them (Ren et al. 2024). For our own infrared hits this is the most plausible explanation until shown otherwise. Of the debris-disc stars in Cotten & Song (2016), 157 lie in the DR4 tiles loaded so far, 136 of them can be assessed (the rest are too bright for WISE or lack a clean measurement) and **42 (31 ± 4 %)** are reported. That list also contains much weaker excesses than our 5σ threshold allows; 52 % of the prime and 74 % of the reserve entries lie above 3σ.

**Gaia DR4 light curves** (`scanner/lichtkurve.py`, button “Load light curve”): for the first time DR4 contains the individual 2014–2020 measurements of practically every star. We search for dips above 5σ. The first version reported 14 dips but only one brightening among 30 stars that Gaia calls *non-variable* – a one-sided instrumental effect: the G channel occasionally loses light. Real obscuration must also show up in BP and RP, which use their own windows. With that condition no false alarm remains, not even among 30 previously unseen stars. Close binaries vary constantly, so a second criterion applies (scatter above 5× the measurement error and asymmetry M > 0.25, Cody et al. 2014). Together they recognise 20 of 20 known eclipsing binaries; 1 of 60 quiet stars is wrongly called “constantly variable”. **Limit:** 45–90 measurements in 5.5 years – Gaia missed the known, days-long dips of KIC 8462852 (“Tabby's Star”).

**Group search against Hunt & Reffert (2023)** (`--gruppen`): the “contrast” threshold is **measured, not guessed**. In 12 fields around known clusters (DR3) the same search was also run with shuffled motions: random groups reach a contrast of at most 3.7 there (99 %: 3.5). From 4 upwards not a single random group remains; at 2 there would already be 20. Hence `min_kontrast = 4` (previously 5, same number of recoveries). Honest finding: the search finds many of the known groups as candidates, but most entries out to 250 pc are large, loose moving groups (HSC, CWNU with r50 = 10–35 pc) whose contrast lies in the range of chance (1–3). Only the clear ones can be separated from chance with this method – e.g. Chamaeleon I (contrast 25), HSC 759, HSC 749, HSC 590, Platais 3. **Recovery rate on DR4:** of the 12 clusters whose part of the sky is already loaded, 7 are found – all 6 with more than 20 members but only 1 of 6 smaller ones. (On DR3 it was 17 of 39.) With only 12 clusters this is still a rough number. Injected artificial clusters with 40 or more stars are recovered at 86–100 %; in 31 fields without a cluster it reports 4 groups, and whether those are real or chance is open.

**Automatic false-positive vetting** (`scanner/pruefung.py`), stored separately from the human decision (SQLite):

- **Local:** position relative to the Galactic plane (|b| < 10°), evolutionary stage, binarity (RUWE), WISE quality and the **2MASS cross-check** – does the excess also show in Ks − W3 (≥ 0.5 mag) or only relative to W1?
- **Archive – two batched ADQL queries for all candidates:** (1) Gaia classification (DSC galaxy/quasar probability, `in_galaxy_candidates`), variability, AllWISE match (separation, neighbours, multiple mates), extended source (`ext_flag`), W3/W4 signal-to-noise; (2) bright Gaia neighbours within the WISE resolution via `CONTAINS(POINT, CIRCLE(…, 15″))`.
- **SIMBAD** via Sesame: known natural infrared sources (young stars, AGB stars, Be stars …).
- **Verdict in a fixed ranking:** artefact > naturally explained > incomplete > unexplained. If data are missing, it honestly says “incomplete”.

</details>

<details>
<summary><b>4 · Real-time 3D rendering</b> — GLSL, exposure, tone mapping, GPU picking, camera anchors</summary>

<br>

- **Custom shader pipeline** (Three.js, WebGL2): position (straight line over ±300,000 years or epicycle orbit), point size (from M_G and distance) and colour (BP−RP → temperature → black-body colour) are computed in the vertex shader; additive blending in float render targets, UnrealBloom and **Khronos PBR Neutral tone mapping** (dense regions are compressed instead of clipped to white, colour is preserved).
- **Compression of bright areas:** a custom post-processing pass gently compresses the brightest colour channel (unchanged below 0.4, never above 0.92). Dense clusters thus don't turn white while every single star stays visible.
- **Auto-exposure** (`belichtung.ts`): every 250 ms at most 8,000 stars are projected onto the screen and their luminous area is summed per cell of a grid; the 97 % quantile of the occupied cells sets the brightness per star (smoothly tracked, τ = 0.35 s) – with a lower bound so that single stars never vanish. At extreme density (1.4 million stars seen from afar) the bound may drop (down to 0.06) and the glow weakens – otherwise everything blurs into a featureless haze.
- **Marker pass on shared buffers:** a second `Points` geometry shares all GPU buffers with the stars and draws only the marked ones via an index buffer – no duplicate memory. Normal transparency instead of additive; size (9–15 px) and opacity (≥ 55 %) adapt to the marker density; a dark rim keeps the rings visible even against dense star fields.
- **GPU colour picking** (`picking.ts`): only a 21 × 21 pixel window around the pointer is rendered (via `camera.setViewOffset`) into an off-screen `WebGLRenderTarget` – every star with `gl_VertexID + 1` as a 24-bit RGB colour, without blending, with depth test. One `readRenderTargetPixels` returns the star closest to the centre.

  | Stars in view | CPU projection (before) | GPU picking | Factor |
  |---:|---:|---:|---:|
  | 40,491 | 0.50 ms | 0.31 ms | 1.6× |
  | 226,065 | 2.89 ms | 0.34 ms | **8.5×** |

  The cost on the main thread stays nearly constant. Because the same vertex shader is used, picking is exact on the cosmic timeline as well (30/30 samples at +250 Myr).
- **Camera anchors** (`kamera.ts`): *follow*, *co-rotate* (additionally rotating with the orbit around the centre – the anchor stays still in the frame, the Galaxy turns past it) or *fixed*. Only the change per frame is applied, so your own camera moves are kept as an offset; a star is followed by its Gaia ID even across progressive loading. Measured: the anchor's screen position stays constant to three decimals over 30 Myr.
- **Brightness slider:** exposure correction in stops on top of the automatic exposure – in the full-Galaxy view the dense clump around the Sun would otherwise set the exposure and leave the disc dark.
- **Online demo without a server** (`webapp/statisch.py`, `statisch.ts`): `npm run build:demo` builds the same UI as a static page; `python -m webapp.statisch` exports a representative selection (all rare hits + planet hosts + a uniform sample) with every value of the info panel into **one** columnar binary file. The browser builds the star details itself; features that need server-side computation show “local only”. → **[Open the demo](https://voyeger12.github.io/gaia-scanner/demo/?lang=en)**
- **Linked 2D/3D view:** a rectangle in the HR diagram (M_G vs. BP−RP) dims all other stars in the 3D map.

</details>

<details>
<summary><b>5 · Quality, security &amp; operations</b> — tests, CI, validation, i18n, one-click start</summary>

<br>

- **355 pytest tests:** false-alarm estimates (mirrored, Poisson) and per-hit probability, per-star zero-point, 3D dust map (partial FITS download, cumulation, downsampling), IPD and WISE exclusions, gold-standard scoring, provenance, injection–recovery (injection changes only the targets, sensitivity rises with strength), infrared comparison with errors (false-alarm rate for noisy stars as expected, steep colour trend), colour quality after Riello, RUWE only for invisible companions, split queries for oversized tiles, group search (synthetic cluster, Hyades perspective, pure chance yields no group, control sample), Monte Carlo (drawn errors and correlations, 50 % borderline case, orbit fan = single orbit), spectroscopic matching incl. 3D motion, online-demo export, language per request and complete bilingual tables, orbits (galpy against astropy, solar orbit), boundness test incl. perspective, detector methods, physics invariants, coordinates, tile boundaries, lossless IDs, binary format, detectors, vetting rules, DR4 bridge, schema evolution, simulated archive (429 pause and resume, abort in the middle of a tile, expired session), API tests with `TestClient`, identical behaviour of demo and real data (TESS, 2MASS).
- **50 Vitest tests:** online demo (star details in the browser identical to the server), exposure with millions of stars, language bundle (same keys, placeholders and HTML tags in both languages), orbit model identical to Python (< 1 cm after 333 Myr), picking encoding, exposure, tools.
- **CI** (GitHub Actions): Ubuntu/Windows × Python 3.10/3.12, type checking with **mypy**, plus a frontend job with type check, tests and production build.
- **Provenance of every result** (`scanner/herkunft.py`): evaluations, validation reports and exports name the code version (git commit, “modified” for local changes), a fingerprint of the settings (SHA-256 over config.toml) the package versions and SHA-256 checksums of the data – so a result can later be matched exactly.
- **Security:** credentials stay local (login dialog in the app, file excluded via `.gitignore`), password neither logged nor returned (tested). Filter values as SQL parameters, column names only from an allow-list, input validated with Pydantic.
- **Bilingual UI (i18n):** the UI takes every string via `t("key")` from `texte/de.ts` or `texte/en.ts`; the English dictionary is typed as `Record<Schluessel, string>`, so TypeScript reports every missing string. Switch with the **DE/EN** button (remembered in the browser) or `?lang=en`. The server stores the language per request in a `ContextVar` – concurrent requests in different languages don't interfere, background threads inherit it. Vetting results are stored bilingually and localised only when displayed.
- **Operations:** `start.bat`/`start.sh` create the virtual environment, check the Python version and open the browser. A demo galaxy (anomalies, demo TESS candidates, 2MASS values) behaves like real data in every feature.

</details>

---

## Engineering log

Problems that came up while running on real data – with cause and fix:

| Symptom | Cause | Fix |
|---|---|---|
| Stars “mixed up” | 19-digit IDs briefly passed through `float64` and were rounded | integer path through the whole chain up to `BigInt64Array`, regression test |
| Download stuck for hours, “Stop” without effect | `astroquery` opens connections without a timeout; if the archive doesn't answer, the call waits forever | archive work in a helper thread with a watchdog: stop takes effect immediately, a tile is given up after 20 min |
| “Stop” only took effect after minutes | `job.abort()` only works before a job has started | start jobs in the background, poll regularly, abort via UWS `PHASE=ABORT` |
| Archive overloaded on release day | shared anonymous queue (50 jobs) | pause instead of a retry loop, own queue via login, resume without duplicate downloads |
| HTTP 401 despite a valid account | an aborted login left an expired session cookie | drop the cookie, exactly one retry (tested: no loop) |
| DR4 returned 137,397 stars within 10 pc | sources in crowded fields inherit the astrometry of a neighbour | condition on `winning_source_id_astro` / `unreliable_astrometry` → 266 |
| Markers only after 576 tiles | detectors only ran at the end of the download | interim evaluation every *N* tiles and when stopping |
| Loaded stars practically invisible | the auto-exposure darkened *all* stars because of the dense centre; only the marker rings remained visible | lower bound for star brightness + compression pass for dense areas |
| A sky tile with 4.6× as many “nearby” stars | spurious parallaxes in the crowded field towards the Galactic centre | download and back-fill `fidelity_v2`, 62,323 stars excluded – unremarkable afterwards |
| Dense regions white | additive overlap of many points, ACES pulls highlights to white | auto-exposure (grid + 97 % quantile) + Neutral tone mapping |
| Black polygons in the sky | near/far up to 1 : 25 M → sky triangles clipped at the far plane; plus `pow(x, 2.0)` with x < 0 (undefined in GLSL) | fix the sky sphere's depth, squares as multiplication |
| Camera “lost” the star on the timeline | progressive loading reset the follow target | follow by Gaia ID, camera anchor with delta tracking |
| Browser memory tight with millions of stars | a second lookup table over all 19-digit IDs | search instead of a table (only needed on clicks), HR diagram draws a sample – peak from 3.2 to 2.7 GB, start-up from up to 3.2 to 0.9 GB |
| Hover cost grew with the number of stars | the CPU projected all stars on every mouse move | GPU colour picking (8.5× faster at 226,000 stars) |
| 12,642 “HR outliers” (1.4 %) at a 5σ threshold | the distribution has heavy tails: binary sequence, giants and subdwarfs are *normal* but far from the median | rarity in the diagram (k-d tree) instead of σ distance → 494 |
| The new density method flagged almost everything in small samples | a fixed neighbour count depends on the number of loaded stars | threshold relative to the sample (3 per million), a floor for rare pairs; σ method below 20,000 stars |
| Known binary GJ 338 A/B missing among the co-moving stars | its orbital motion (3.2 km/s) exceeded the velocity limit for clusters | bound partners appear regardless of the limit |
| The Sun swung too far in the orbit model | circular velocity (230) and solar velocity (245 km/s) came from different sources | consistent pair from Reid & Brunthaler 2020 + Schönrich 2010; eccentricity 0.07 → 0.06 |
| A test run recomputed tiles of the **real** catalogue | one test started the app with the real configuration, which maintains catalogues at start-up | tests only run in throw-away folders |
| galpy's C extension doesn't load on Windows (orbits ~30× slower) | read the import tables ourselves: the GSL bundled in the galpy package forwards its 108 `cblas_*` functions to Intel's `mkl_rt.3.dll`, which the package doesn't ship → Windows error 126 | the `mkl` package (Windows only) provides the file; it is preloaded once before the first galpy import (galpy searches with an old Windows search rule). A test notices if the C part goes missing again |
| Cosmic timeline: green columns jumping around the centre | halo stars on eccentric/steep orbits ran on a fallback circular orbit of the epicycle approximation | flagged as “not representable” (also > 1 kpc vertical oscillation) and faded out from 2–8 Myr; exact orbit via galpy |
| Infrared hits piled up for faint red stars (up to 11 %) | a star at the W3 detection limit (S/N 3) counted like a well-measured one | load WISE/2MASS errors; running expectation, assessed against intrinsic scatter + own measurement error |
| HR detector recovered stars injected 3 mag below the main sequence only 4 % of the time | that region held a median of 100 neighbours: faint red stars whose BP flux is contaminated by neighbours | colour quality C* after Riello et al. (2021), corrupted colours are ignored |
| “Invisible companions” for 9.7 % of all stars | above the main sequence 32 % of stars “wobble” – ordinary binaries with a bright partner | only report stars not above the main sequence → 4.5 % |
| Download paused with “archive overloaded” although it was a memory error | the 429 detection found “429” inside a Gaia ID in the query | only the standalone number counts; oversized tiles are queried in parts |
| Start-up maintenance aborted for all tiles | one very old tile didn't yet have the columns for the per-star zero-point | check that both columns exist, otherwise skip the tile (test with “old tiles”) |
| `dustmaps`/`healpy` wouldn't install on Windows | no Windows packages (WinError 193) | own FITS reader with HTTP range requests + `astropy-healpix`; only the part out to 260 pc is downloaded |
| Extinction ~0.45 mag according to GSP-Phot, ~0.05 mag according to the map | the Sun sits in the dust-poor Local Bubble; GSP-Phot overestimates nearby extinction (Andrae et al. 2023) | 3D map as default, GSP-Phot only as fallback |
| Infrared: a running expectation instead of colour bins changed almost nothing | the cause wasn't the binning but missing measurement errors | load WISE/2MASS errors; separate intrinsic scatter from measurement scatter per colour by bisection |
| Orbit fan too coarse (12 draws in 59 s) | ~20 s per orbit without the C part | with the C part 200 draws in ~8 s – as many as for the co-movers |
| The command line silently loaded old data after settings changed | one fixed cache file for every query | cache per query (name from the ADQL text) with metadata; the report names query, code version and settings |
| RUWE hits without false-alarm probability (99 %) | two detectors returned a column with the same name; when merging, the first won | separate column names per detector; a test and a guard prevent identical names |
| Infrared detector silently failed for tiles without any WISE values | pandas returns text instead of booleans for an empty text column | check computed as booleans; an aborted detector is now flagged and reported in the UI |
| Cluster check counted correctly found clusters as missed | with overlapping catalogue entries the neighbouring entry got the group | match directly against the target cluster (test with two overlapping entries) |
| One NaN in a result would have failed the response with error 500 | JSON has no NaN | central safeguard for all responses and the demo export |
| HDBSCAN found “groups” in pure noise | it also splits off large, loose regions (dispersion 4–20 km/s) | contrast against the density + control sample with shuffled motions; tests with pure noise: 0 groups |
| DR4 download failed: “Unknown column” | two DR3 columns no longer exist in DR4 | columns per release in the configuration. The comparison exposed two *silent* follow-up errors: the DR3 colour quality would be off by 3–15σ for almost all DR4 stars, and `ipd_gof_harmonic_amplitude` means something different in DR4 |
| DR4 was missing precisely the stars with companions | `unreliable_astrometry` is empty for binary solutions; `= 'False'` rejects empty values | condition extended: +541 stars in the first tile, companions reported there 37 → 285 |
| Quiet stars showed “dips” | the G channel occasionally loses light; a second transit 106 min later makes the same error | only count what BP and RP confirm; re-checked on new stars |
| A third of the catalogue lacked 2MASS magnitudes | the first 23 tiles predate the 2MASS join, and the backfill only knew their errors | backfill extended; a test checks that every column loaded today is also backfilled |
| Praesepe was never found | a group could hold at most 25 % of all stars in the search radius; this rich cluster holds 34 % | second attempt with a looser limit that must pass significance *and* contrast: 952 members; Pleiades 569 → 1,113 |
| “15 of 234 clusters found” | clusters in parts of the sky not loaded yet counted as missed | only clusters with ≥ 90 % of their surroundings loaded count |
| Distances too small by 2.2 % on average (S/N 10–15) | inverting a noisy parallax is biased | posterior distribution as in Bailer-Jones; deviation now 0.5 % |
| The Hyades were not recognised as a cluster | they are so close that the same motion looks up to 7 km/s different depending on the line of sight | second stage with the convergent-point method: 199 members, space motion as in the literature |
| Spectroscopic values risked being assigned to the wrong stars | Gaia IDs from VizieR were parsed via `pd.to_numeric` (floating point) | exact integer conversion, caught by a test before real data were affected |
| The orbit fan would have taken 4–5 minutes | galpy without its C part needs ~20 s per orbit; multi-orbit integration was even slower | main orbit immediately, fan delivered later in the background; without the C part 6 instead of 20 draws |
| Stars and rings hardly visible with 1.4 million stars | the brightness floor let hundreds of stars per pixel merge into haze, rings faded to 25 % | density-dependent floor, weaker glow, rings ≥ 55 % with a dark rim |
| “The stars converge at 0 and then run the other way” | not a bug: the loaded stars are *today's* neighbours; due to differential rotation they were an arc in the past and will be again (measured: 7.3 kpc → 186 pc → 7.3 kpc, velocity continuous at t = 0) | explanation right below the timeline |

---

## Screenshots

<table>
<tr>
<td width="50%"><img src="docs/bilder/02_galaxis_zentrum.png" alt="Galaxy with Sgr A* at the centre"><br><b>Galaxy</b> – Sgr A* as the centre; auto-exposure and tone mapping keep dense regions readable</td>
<td width="50%"><img src="docs/bilder/08_tess_2mass.png" alt="TESS candidate and 2MASS in the info panel"><br><b>TESS + 2MASS</b> – planet candidate at the star's position (matched with proper motion), near infrared J/H/Ks</td>
</tr>
<tr>
<td width="50%"><img src="docs/bilder/06_kandidaten_pruefung.png" alt="Candidate vetting"><br><b>Candidate vetting</b> – hit, natural explanation, individual checks incl. the 2MASS cross-check, status and notes</td>
<td width="50%"><img src="docs/bilder/03_plejaden.png" alt="Info panel of the Pleiades"><br><b>Object info panel</b> – the Pleiades from the Hunt &amp; Reffert (2023) catalogue</td>
</tr>
<tr>
<td width="50%"><img src="docs/bilder/05_planetensystem.png" alt="Planetary system"><br><b>Planetary systems</b> – clickable planets (orbits schematic)</td>
<td width="50%"><img src="docs/bilder/07_filter.png" alt="Filters"><br><b>Filters</b> – presets, layers, value ranges, detector hits</td>
</tr>
<tr>
<td width="50%"><img src="docs/bilder/09_bahn_galpy.png" alt="Exact orbit of a star with galpy"><br><b>Orbit in the Milky Way potential</b> – BD+13 4571 (real DR3 data): galpy orbit over ±500 Myr as a rosette around Sgr A*, key figures and Bensby population</td>
<td width="50%"><img src="docs/bilder/10_doppelstern_bahn.png" alt="Gaia binary orbit in the info panel" width="60%"><br><b>Gaia's own binary orbit</b> – 1,164-day period, masses 0.84 + 0.78 M☉: explains the RUWE of 51</td>
</tr>
</table>

<sub>The screenshots show the German UI (switchable to English with the DE/EN button). Images 01–08 show the demo galaxy with real, public object catalogues; 09–10 real Gaia DR3 data.</sub>

---

## Installation

**Requirements:** [Python 3.10+](https://www.python.org/downloads/) (Windows: tick *“Add python.exe to PATH”*) and internet. **Node.js is not needed** – the UI comes pre-built.

1. **Download:** **Code → Download ZIP** above and unzip – or
   ```bash
   git clone https://github.com/Voyeger12/gaia-scanner.git
   cd gaia-scanner
   ```
2. **Start:** Windows → double-click **`start.bat`** · macOS/Linux → `bash start.sh`
3. **Done.** The first start sets everything up (1–3 minutes), then **http://127.0.0.1:8000** opens.

<details>
<summary>Manual installation</summary>

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python -m webapp --browser
```
</details>

Caches, catalogues, the vetting list and credentials are stored locally in `daten/` and `zugang_gaia.txt` – both are **never** uploaded with Git.

### First steps

1. **Language:** button **DE/EN** at the top right (or `?lang=en` in the address).
2. **Try it without the archive:** start screen → **Demo**. A synthetic galaxy with built-in anomalies, demo TESS candidates and 2MASS values; the object catalogues are real.
3. **Real Gaia data:** start screen → **Galaxy** → *Data* tab → **Gaia DR4** → *Load tier S*. 192 tiles, stoppable and resumable at any time; the detectors already evaluate during the download.
4. **Cosmic timeline:** *Cosmic* at the bottom → ▶. For videos set the camera to **Co-rotate**.
5. **Recommended: an archive account.** Without logging in everyone shares one queue (error 429). Free: [ESA Cosmos](https://www.cosmos.esa.int/web/gaia-users/register), then **Log in** at the top right.
6. **Vet candidates:** click a hit → *Add to vetting list*, or *Vetting* tab → *Add IR hits* → *Vet*.

**Controls:** *Layers* tab → **Brightness** slider (e.g. +3 to see the disc on the cosmic timeline) · left mouse button rotate · right pan · mouse wheel zoom · click = details · double click = fly there · `/` search · `Space` timeline · `F` focus magnifier · `L` lasso · `R` reset · `Esc` clear selection.
**Shareable views:** `http://127.0.0.1:8000/?lang=en&quelle=demo&zentrum=sgra&zeitmodus=kosmisch&zeit=250000000` (parameters: `lang`, `quelle`, `zentrum`, `demo=1`, `suche`, `reiter`, `zeitmodus`, `zeit`, `drehen=0`, `panel=0`).

---

## Project layout

```
gaia-scanner/
├── start.bat / start.sh      start with automatic setup
├── main.py                   command-line pipeline (report as Markdown + plots)
├── config.toml               all settings (Gaia DR4) · config_dr3.toml (only the differences for old DR3 tiles)
├── scanner/                  domain – no HTTP, easy to test
│   ├── archiv.py             the only module with network access at run time (Gaia, VizieR, NASA, SIMBAD)
│   ├── physik.py             coordinates, kinematics, statistics, epicycles, galpy orbits, boundness, crossmatch
│   ├── detektoren.py         the four detectors + false-alarm estimate + per-hit probability
│   ├── validierung.py        injection–recovery, sensitivity map, gold standard, cluster comparison
│   ├── goldstandard.py       score known objects (list: goldstandard.toml)
│   ├── staubkarte.py         build and read the 3D dust map (Edenhofer 2024)
│   ├── haufen.py             group search (HDBSCAN + convergent point)
│   ├── herkunft.py           code version, settings fingerprint, data state
│   ├── kachel_dr4.py         load one DR4 tile in small steps (orbits, masses)
│   ├── infrarot_abgleich.py  match WISE and 2MASS by position and proper motion
│   ├── hintergrund.py        how often does a galaxy behind the star mimic an excess? (counts: hintergrund_zaehlung.py)
│   ├── lichtkurve.py         individual DR4 measurements, search for dips
│   ├── literatur.py          comparison with Cotten & Song (2016) and Project Hephaistos
│   ├── isochronen.py · sternfarben.py   lowest main sequence (PARSEC), infrared stellar colours (BT-Settl)
│   ├── extinktion.py · auswahlfunktion.py   extinction curve, Gaia completeness
│   ├── spektren.py · pma.py  radial velocities, Hipparcos–Gaia proper-motion anomaly
│   ├── pruefung.py           rules of the false-positive vetting
│   ├── kacheln.py            HEALPix tiles via the source_id
│   ├── katalog.py            Parquet catalogue + DuckDB queries
│   ├── sprache.py            language per request (de/en)
│   └── …                     objekte, objekttypen, demo_daten, pipeline, bericht, sektoren, konfiguration
├── webapp/
│   ├── server.py             HTTP interface (FastAPI, OpenAPI at /docs)
│   ├── galaxis.py            evaluation, stars, objects, TESS, export
│   ├── galaxis_download.py   tile download, back-fills, split queries
│   ├── galaxis_werkzeuge.py  co-movers, orbits (Monte Carlo fan), group search per star
│   ├── dienst.py             TESS matching, live data, links
│   ├── pruefliste.py         vetting list (SQLite) + vetting runs
│   ├── binaer.py             columnar binary format
│   ├── static/               pre-built UI (shipped)
│   └── frontend/src/         karte.ts (GLSL) · bahn.ts · i18n.ts + texte/ (de/en) · picking.ts · belichtung.ts · panel.ts …
├── tests/                    355 pytest tests (no internet)
└── docs/                     project page (GitHub Pages, de + en) + screenshots
```

---

## Development

```bash
pip install -r requirements.txt
python -m pytest -v                 # 355 tests, no internet (outgoing connections are blocked)
python -m mypy                      # type checking
python -m scanner.staubkarte        # build the 3D dust map once (~165 MB)
python -m scanner.validierung --karte   # measure the detectors (--goldstandard, --gruppen, --literatur)
python -m scanner.lichtkurve <id>        # light curve of one star (DR4; --release dr3 for DR3 IDs)
python -m scanner.herkunft --pruefe     # data intact? (SHA-256)
cd webapp/frontend                  # UI (Node.js 22, at least 22.12, as in CI)
npm ci
npm test                            # 50 Vitest tests
npm run build:demo                  # build the online demo (data first: python -m webapp.statisch)
npm run dev                         # dev server (plus: python -m webapp)
npm run build                       # type check + build into webapp/static/
```

Command line without the UI: `python main.py --demo` (trial run) · `python main.py` (report on the solar neighbourhood) · `python main.py --config config_dr3.toml` (old DR3 data) · `python main.py --spalten` (show table columns).

<details>
<summary><b>Common problems</b></summary>

| Problem | Solution |
|---|---|
| Error **429** / “archive overloaded” | Anonymous users share one queue. Try again later or log in with a free ESA account. |
| Download very slow | Normal on release days. Stop/resume at any time, finished tiles are kept. |
| “Login rejected” | Check username/password; new accounts must first be confirmed via the e-mail link. |
| “Archive currently unreachable” | Connection dropped – not a wrong password; it is retried on the next access. |
| `start.bat` reports an error | Install Python 3.10+ with *“Add to PATH”*, delete `.venv`, restart. |
| Object catalogues missing | VizieR briefly unreachable – mirror servers are tried, otherwise again every 10 minutes. |
| Older tiles without 2MASS | Tiles from before 2MASS show “–”; newly loaded tiles contain J/H/Ks. |
| “Compute orbit” takes ~25 s (Windows) | galpy's C part is missing: run `pip install -r requirements.txt` again (installs the `mkl` package). The first call after start-up needs ~9 s to load the potential, then < 0.1 s. |

</details>

---

## Limitations and honest assessment

- Gaia sees only **~1 % of the stars in the Milky Way**; precise distances exist only within a “bubble” of a few thousand light years. The far side of the Galaxy is hidden behind dust.
- The **Milky Way schematic** (spiral arms, bar) is a **model for orientation, not a measurement**. The masers show measured spiral arms.
- The **map's orbit model** (epicycles) is an approximation for disc stars; stars it can't represent are faded out. The **exact orbit** (galpy) applies to every star, but the McMillan (2017) potential is also axisymmetric: bar, spiral arms and encounters with gas clouds are missing. Without a radial velocity the orbit is only *one* possibility.
- **Bound** means: consistent with the measurements. Masses are rough estimates (±15 %), very wide pairs can be chance alignments.
- Gaia's **binary solutions** with a dark, massive companion often turn out to be spurious on follow-up – the app says so.
- WISE is **blurry** (6–12″): infrared light from neighbours or background galaxies can be attributed to a star – that's exactly what the vetting is for.
- The **HR detector** recovers 79 % of stars that are 3 mag too faint but only 31 % at 2 mag; it almost always misses distant red dwarfs.
- The **dust map** reaches out to 260 pc; the conversion to Gaia bands is uncertain by about ±30 %. The wobble amplitude from RUWE is only a rough order of magnitude.
- **DR4:** parallax and proper motion are missing from the main table for about 3 million binaries (a known issue according to ESA). In the solar neighbourhood the app takes both from the binary tables; in the “bright stars” and “random sample” layers these stars are still missing. There is no fidelity value like `fidelity_v2` for DR4 yet.
- About 5 % of the DR4 stars have no partner in DR3. For them everything that can only be looked up under the old ID is missing (SIMBAD, planets, APOGEE/GALAH).
- **Light curves:** “no dip found” does not mean there was none – weeks often lie between two measurements.
- The **image asymmetry** separates resolved double stars only imperfectly in DR4: it also rejects about 17 % of the stars with a proven Gaia orbit (those are still reported because Gaia's solution takes precedence). So many stars with high RUWE but no orbit solution are dropped that some real companions are probably missing.
- All validations refer to the **part of the sky loaded so far** (DR4: 27 of 192 tiles).
- A learning and hobby project, **not affiliated with ESA**.

---

## Sources and citation notes

- **Gaia:** *This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement.* – Gaia Collaboration, Vallenari et al. 2023, A&A 674, A1 (DR3).
- **AllWISE:** Wright et al. 2010, AJ 140, 1868; Cutri et al. 2013. **2MASS:** Skrutskie et al. 2006, AJ 131, 1163.
- **Distances:** Bailer-Jones et al. 2021, AJ 161, 147. **TESS TOIs:** Guerrero et al. 2021, ApJS 254, 39; NASA Exoplanet Archive.
- **Star clusters:** Hunt & Reffert 2023, A&A 673, A114. **Globular clusters:** Harris 1996 (2010 edition). **Masers:** Reid et al. 2019, ApJ 885, 131. **Pulsars:** ATNF, Manchester et al. 2005, AJ 129, 1993.
- **Exoplanets:** NASA Exoplanet Archive (Caltech/IPAC). **Object names:** SIMBAD and Sesame, CDS Strasbourg.
- **Astrometric quality:** Rybizki et al. 2022, MNRAS 510, 2597 (`fidelity_v2`).
- **Infrared-excess method:** inspired by *Project Hephaistos*, Suazo et al. 2024, MNRAS 531, 695. **Orbit model:** Binney & Tremaine, *Galactic Dynamics*.
- **Orbits:** galpy – Bovy 2015, ApJS 216, 29; potential McMillan 2017, MNRAS 465, 76; rotation curve Eilers et al. 2019, ApJ 871, 120; solar motion Schönrich et al. 2010, MNRAS 403, 1829 and Reid & Brunthaler 2020, ApJ 892, 39. **Populations:** Bensby et al. 2014, A&A 562, A71.
- **Wide binaries:** El-Badry et al. 2021, MNRAS 506, 2269; tidal radius Jiang & Tremaine 2010, MNRAS 401, 977; masses after Pecaut & Mamajek 2013, ApJS 208, 9. **Gaia binary orbits:** Gaia Collaboration, Arenou et al. 2023, A&A 674, A34.
- **Gaia DR4:** Gaia Collaboration 2026 (arXiv:2612.02808) and catalogue validation (arXiv:2612.02792); parallax zero point Lindegren et al. 2026 according to the DR4 documentation. **Light curves:** asymmetry M from Cody et al. 2014, AJ 147, 82.
- **Infrared comparison:** Cotten & Song 2016, ApJS 225, 15; Ren et al. 2024 (radio sources next to the Hephaistos candidates); Zackrisson et al. 2026, arXiv:2607.09460 (JWST). **Distance prior:** Bailer-Jones 2015, PASP 127, 994. **Isochrones:** PARSEC, Bressan et al. 2012, MNRAS 427, 127. **Selection function:** Cantat-Gaudin et al. 2023, A&A 669, A55. **Proper-motion anomaly:** Kervella et al. 2022, A&A 657, A7.
- **Parallax zero-point:** Lindegren et al. 2021, A&A 649, A4 (`gaiadr3-zeropoint` package). **Extinction (GSP-Phot):** Andrae et al. 2023, A&A 674, A27.
- **3D dust map:** Edenhofer et al. 2024, A&A 685, A82; conversion Casagrande & VandenBerg 2018, MNRAS 479, L102. **Colour quality C\*:** Riello et al. 2021, A&A 649, A3. **RUWE wobble:** Belokurov et al. 2020, MNRAS 496, 1922. **IPD values:** Lindegren et al. 2021, A&A 649, A2.

---

## How it was built

Developed with AI assistance (Claude Code). Requirements, priorities and the testing against real data were mine; large parts of the code were written by the AI.

---

<div align="center">

[MIT License](LICENSE) · The repository contains **no** astronomical data – it is loaded from the archives at runtime; the terms of the respective providers apply.

</div>
