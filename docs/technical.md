# Technical documentation

[Back to the README](README.en.md) · [Deutsch](technik.md)

## Key figures

| Quantity | Value |
|---|---|
| Solar neighbourhood | 250 pc, parallax/error > 10, 192 HEALPix tiles |
| Reference epoch | J2017.5 |
| Parallax zero-point | per star from Gaia DR4, otherwise −0.056 mas |
| Parallax error | archive value × 1.09 (16,388 wide binaries: 1.089 ± 0.010) |
| WISE resolution | 6.5″ (W3), 12″ (W4) |
| Range of the dust map | 260 pc |
| DR4 stars without a DR3 number | about 5 %; no SIMBAD names, planets or APOGEE/GALAH values |
| Milky Way potential | McMillan (2017), axisymmetric; the same for “Compute orbit” and the cosmic timeline |
| Accuracy of the cosmic timeline | largest deviation from galpy over nine test orbits: 0.04 pc after 57 Myr, 0.21 pc after 333 Myr, 1.1 pc after 1 Gyr |
| Stellar masses in the binding test | Gaia DR4 (binaries), Mann et al. 2019 from M_Ks (red dwarfs, 2.1–2.5 %), otherwise the median Gaia mass per M_G (scatter 7–15 %) |
| Light-curve coverage | 45–130 measurements, 2014–2020 |
| Background calculation in the Galactic plane | point sources from 468 fields, without extended dust |

## Detector methods (as of 16 December 2026)

| Method | Implementation |
|---|---|
| Wobble per single measurement | measured: `astrometric_excess_noise` from Gaia DR4 (mas) |
| Dark companion | orbit measure A = (a₀/ϖ) · M₁^(−1/3) · P^(−2/3) after Shahaf et al. (2019, 2023) against the largest A a luminous star or a close pair of stars can reach; light of the primary measured, light of the companion from the faintest PARSEC main sequence at its mass; errors from orbit size, parallax and M₁; at most 1 % false among those reported (Benjamini-Hochberg) |
| Infrared dust | A_Ks = 0.078, A_W1 = 0.039, A_W3 = 0.040 · A_V (Wang & Chen 2019), A_W4 = 0.364 · A_Ks (Xue et al. 2016) |
| Spectroscopic orbits | SB1 from significance 10 and period 1–200 days; APOGEE confirms 132 of 136. SB2 excluded |
| Local false-discovery rate | mirrored distribution, isotonic regression; infrared without blended WISE sources |
| Expected chance HR outliers | exact conditional test: probability of so few close neighbours given the number and positions of the stars in the wider surroundings (density profile, no assumption about its level); checked against simulated samples |
| p-value of high-velocity stars | integral of the disc velocities (Bensby et al. 2014) beyond the measured speed; without radial velocity along the star's own line of sight |
| Wrong radial velocities | Bayes' theorem per star: uniformly distributed mismeasurement (rate measured on the catalogue, by quoted error) against the velocity distribution of the stellar populations given the measured transverse motion; from 50 % the value counts as unknown |
| Sky position at another epoch | uniform motion in space (Butkevich & Lindegren 2014); agrees with astropy to 0.1 mas over 20.5 years |
| Matching AllWISE and 2MASS | observation date per source, search radius 3″ + proper motion × 0.7 or 2.2 years |
| Zero-point of APOGEE and GALAH | median per magnitude group, linear in between; APOGEE +0.22 km/s at G = 8–9, −0.04 km/s at G = 10–11 |
| Bailer-Jones distances | two-sided normal distribution with the published 16 % and 84 % limits |

## Technical deep dive

<details open>
<summary><b>1 · System architecture &amp; data pipeline</b> — TAP/UWS, crossmatch, HEALPix, Parquet/DuckDB, binary transport</summary>

<br>

- **Strict separation of concerns.** `scanner/` contains the pure domain logic, `webapp/server.py` only translates between HTTP and the service layer, and the frontend talks to the server exclusively through `api.ts`. The data source is Gaia DR4 (`konfiguration/config.toml`); for old DR3 tiles `konfiguration/config_dr3.toml` lists only the differences.
- **Checked data hand-overs** (`scanner/vertraege.py`). Every table is verified when it is passed on: columns, type, allowed range, uniqueness. If it breaks its contract, processing stops right there.

  | Hand-over | Contract | Example conditions |
  |---|---|---|
  | archive → preparation | `KACHEL_ROH` | Gaia ID as an integer, sky position within range |
  | preparation → catalogue | `KACHEL` | every star once, (x, y, z) matches the distance, lower ≤ best ≤ upper distance |
  | preparation → detectors | `DETEKTOR_EINGANG` | dust-free colour and magnitude present |
  | detector → evaluation | `DETEKTOR_ERGEBNIS` | p-values between 0 and 1, only stars from the input |
  | evaluation → catalogue | `FLAGS` | known bits only |
  | catalogue → UI | `STERNE_BINAER` | 16 columns of fixed type, verified on both sides |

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
- **ESA corrections** (`scanner/esa_korrekturen.py`, [known issues](https://www.cosmos.esa.int/web/gaia/dr4-known-issues)). For 686 eclipsing binaries the primary and secondary are swapped, and ESA has withdrawn 560 solutions. ESA only names the orbit table; in the catalogue (within 250 pc) the swap also affects the masses: in the 15 listed SB2 solutions the companion is always heavier than the primary, in the other 58 never. SB2 masses are swapped back. For SB1 only one star is measured, so the companion mass is treated as unknown. This affects 36 of 315,155 stars with binary data. In addition, 79 stars without a colour have a wrong G magnitude, by up to 5.8 mag; it is replaced by `raw_g_mean_mag` as named by ESA. The scatter of G − Ks drops from 1.54 to 0.78 mag. Corrections are applied on reading and only for DR4; the tiles keep Gaia's values. **Limit:** the 79 stars were determined for the solar neighbourhood and the bright stars loaded so far; for newly loaded tiles of other layers the query has to be repeated.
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
<summary><b>2 · Astrometric &amp; kinematic engine</b> — coordinates, orbits on the GPU, galpy, epoch correction</summary>

<br>

- **Vectorised coordinate transformation** (`scanner/physik/grundlagen.py`, NumPy): ICRS position (α, δ), parallax ϖ, proper motion (μα\*, μδ) and radial velocity → heliocentric Cartesian (X, Y, Z) and space velocity (U, V, W) via the ICRS→Galactic rotation matrix; v_tan = 4.74047 · μ · d. Galactocentric frame: R₀ = 8,275 pc (GRAVITY Collaboration 2021, A&A 647, A59), z⊙ = 20.8 pc (Bennett & Bovy 2019), Sgr A\* at l = 359.944°, b = −0.046°.
- **Parallax zero-point per star.** Gaia parallaxes are slightly too small; by how much depends on magnitude, colour and sky position. DR4 provides the value per star (`tentative_parallax_bias`, Lindegren et al. 2026); where it is missing the median of −0.056 mas applies (measured on 2,987 nearby stars). The correction is applied before every distance computation: ϖ_corr = ϖ − ϖ₀. The raw value is kept, the applied zero point is stored per star in the catalogue. Old DR3 tiles still use the formula of Lindegren et al. (2021) from the `gaiadr3-zeropoint` package.
- **Extinction from a 3D dust map (Edenhofer et al. 2024).** `python -m scanner.staubkarte` downloads only the needed part of the map once (HTTP range requests into the large FITS file, out to 260 pc, downsampled to HEALPix nside 128, ~165 MB) and turns it into the cumulative dust per direction and distance. A_G and E(BP−RP) are computed for the colour and dust column of every star from the extinction curve of Zhang, Green & Rix (2023) and BT-Settl model spectra (`scanner/extinktion.py`); checked against the reddening of 932,936 Gaia stars. Why not GSP-Phot any more? For nearby stars Gaia's own analysis systematically overestimates extinction (Andrae et al. 2023): around us the median is A_G ≈ 0.4–0.5 mag, while the map shows 0.02–0.07 mag in the dust-poor “Local Bubble”. Without a generated map, GSP-Phot is used automatically.
- **Cosmic timeline: orbits of all stars on the GPU** (`bahnfeld.ts`, `bahngpu.ts`, `zeitachse.ts`). The equation of motion in the McMillan (2017) potential is solved numerically for every star, halo stars included. `scanner/kraftfeld.py` uses galpy once to compute the acceleration (a_R, a_z) on 512 × 256 points, spaced more finely towards the centre and the disc, with cubic interpolation in between. Position and velocity of every star live in float textures; a fragment shader advances them with a 4th-order symplectic scheme (PEFRL, Omelyan et al. 2002) in steps of 0.5 Myr. The stored state always lies on this time grid, so a position depends only on the time and not on how the slider was moved. 500,000 stars over 1 Gyr: 73 ms (Radeon RX 9070 XT).
- **Checked against galpy:** `tests/bahnreferenz.py` computes nine orbits (thin and thick disc, halo down to 0.8 kpc from the centre, 12 kpc above the disc, the Sun) with galpy's own integrator; TypeScript has to reproduce them. Further tests: angular momentum conserved to 9 digits, integration reversible, circular orbits stay circular, the Sun takes 200–240 Myr per revolution and 70–100 Myr per vertical oscillation.
- **Numerical orbit integration for individual stars** (`physik.integriere_bahn`, “Compute orbit”): [galpy](https://www.galpy.org) (Bovy 2015) integrates the orbit of one star, including an orbit fan from the measurement errors, in the same mass model – discs, bulge, gas, dark halo. Result in map coordinates (Milky Way rest frame, heliocentric), checked against an independent astropy transformation (deviation at t = 0: 10⁻¹² pc). Runs in the background with a cache, using galpy's C integrator (`dop853_c`); checked against the Python integrator `odeint`: at most 0.02 pc difference over ±500 Myr, orbital parameters identical to 5 digits.
- **Kinematic population** (Bensby et al. 2014): probability of thin disc, thick disc, halo and Hercules stream from the 3D velocity relative to the local standard of rest.
- **Gravitationally bound?** (`physik.gebunden_pruefung`, after El-Badry et al. 2021): equal parallax (3σ), transverse velocity difference at a *common* distance below the escape velocity √(2GM/s), separation within the tidal radius (Jiang & Tremaine 2010). **Perspective** is removed: two stars with identical 3D motion 1° apart show different proper motions – naively that would be 0.6 km/s, almost five times the escape velocity (test). Masses roughly from M_G (Pecaut & Mamajek 2013).
- **Crossmatch with epoch correction (TESS).** The TOI table has no Gaia ID. The Gaia position (epoch 2017.5) is propagated back to J2000 with the proper motion (μα\* correctly divided by cos δ) and matched within 2″ by haversine distance (numerically stable, with a declination pre-filter). Without the correction a star moving 1″/yr would be 17.5″ off after 17.5 years – captured as a test.

</details>

<details>
<summary><b>3 · Anomaly detection &amp; verification</b> — robust statistics, four detectors, automatic false-positive vetting</summary>

<br>

**Four independent detectors** (`scanner/detektoren/`) – result as a bit mask per star, multiple hits reported separately. Comparison values as robust z-scores: **z = (x − median) / (1.4826 · MAD)** per BP−RP colour bin (0.25 mag, at least 20 stars) – outliers don't shift the reference, even though they are exactly what we're looking for.

| Detector | Criterion | Most likely natural explanation |
|---|---|---|
| **Infrared excess** | **Ks−W3 / Ks−W4** (2MASS, independent of the often distorted W1) > 5σ above stars of the same dust-free colour; stars without good Ks via W1−W3/W1−W4, each group with its own statistics. The expectation is a **running** median over colour (401 stars), assessed against the intrinsic scatter *plus* the star's own WISE/2MASS error. Only `ph_qual` A/B, `cc_flags` = 0, unsaturated; **origin open** instead of confirmed if the WISE source has several Gaia mates, lies > 1.5″ away, is extended or the nearest 2MASS neighbour is closer than 6″ (8″ from Ks = 10). Only stars that WISE would see with at least 99 % certainty without any excess are assessed (W3 brighter than 11.25 to 12.0 depending on ecliptic latitude); fainter ones only if at most 5 % of such cases can be chance. Unrelated light is measured locally, on the 300 nearest stars that should be invisible there (inspired by *Project Hephaistos*, Suazo et al. 2024) | dust/debris disc, young star, background galaxy in the blurry WISE image |
| **Invisible companion** | RUWE above max(1.4; median + 5σ) **per magnitude bin** (bright stars scatter more even when single); only stars not above the main sequence (otherwise the companion visibly adds light); resolved double images excluded (`ipd_frac_multi_peak` > 10 %, `ipd_gof_harmonic_amplitude` above the 99 % limit of comparable quiet stars). Where Gaia itself solved a binary orbit there is no RUWE any more – those stars are reported directly. Plus the measured **wobble** (`astrometric_excess_noise`) in mas and AU and the **kind of companion**: planet, brown dwarf, star, close pair of stars or “massive but dark”. Dark means that neither a star nor a pair of stars can explain the measured orbit (triage after Shahaf et al. 2019), only for well-fitting orbits (`nss_gof` ≤ 5) | binary, brown dwarf, giant planet |
| **High-velocity star** | speed **relative to the local standard of rest** > 200 km/s (> 500: extreme); with radial velocity fully 3D, otherwise transverse only (lower limit) | halo star, ejected from a binary |
| **HR outlier** | **rarity in the colour–magnitude diagram** (dust-free): fewer than 3 in a million stars within an ellipse of ±0.08 mag colour / ±0.3 mag brightness (k-d tree, `scipy`) – the giant branch, binary sequence and white dwarfs are densely populated and don't count. Stars with a distorted BP−RP colour (colour quality C\* after Riello et al. 2021, > 3σ) count neither as candidates nor as comparison stars. For every star that is too faint, G−Ks checks whether a white dwarf with a red dwarf is behind it | white dwarf with red dwarf, subdwarf, wrong parallax |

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

- **Find groups (star clusters & moving groups, `scanner/haufen.py`):** searches around a star, without prior knowledge, for stars that are close together *and* move alike. Stage 1: [HDBSCAN](https://scikit-learn.org/stable/modules/clustering.html#hdbscan) (Campello et al. 2013) in position + transverse motion – the same method as the cluster census of Hunt & Reffert (2023). Stage 2: for every candidate the common 3D motion via the **convergent-point method** (from the transverse motions alone, because the lines of sight differ) and with it perspective-correct members. Two controls: **contrast** (how many times more stars with this motion than expected at that density) and a **control sample with shuffled motions**. Finds are matched against Hunt & Reffert (2023) – “not in the catalogue” explicitly does *not* mean “newly discovered”.

  | Cluster (measured on DR3) | Members | Space motion U, V, W (km/s) | Literature (rounded) | Control sample |
  |---|---:|---|---|---:|
  | Hyades | 199 | −42.0 · −19.0 · −1.2 | ≈ −42 · −19 · −1 | 0 |
  | Pleiades | 1,166 | −6.8 · −28.2 · −14.2 | ≈ −7 · −28 · −14 | 0 |
  | Coma Berenices (surroundings) | 43 | −1.5 · −5.3 · −0.8 | ≈ −2 · −5 · −1 | 0 |
- **Measurement errors (Monte Carlo):** instead of treating the measurements as exact, many possible true values are drawn per star – using Gaia's errors *and* the correlations between parallax and proper motion. Co-movers get a probability (“94 % co-moving”, 1024 points), bound pairs as well; the orbit becomes an **orbit fan** of 200 orbits (~8 s) with ranges (16th–84th percentile); the map shows 50 of them. The error columns are added to older tiles automatically.
- **Radial velocities from spectroscopy (`scanner/spektren.py`):** APOGEE DR17 and GALAH DR3 fill gaps where Gaia has no (or a less precise) value – matched exactly via the Gaia ID, zero-point offset measured against Gaia and removed (+0.30 and −0.17 km/s from 32,561 and 9,870 comparison stars). The 3D motion is not recomputed for this: the missing component points exactly along the line of sight, `v_new = v_old + RV · r̂` directly in the DuckDB view. Balance: +2,850 stars (no large survey measured the nearby faint dwarfs; the *Survey of Surveys* including LAMOST would add only ~1 % for a 660 MB download).
- **Exact orbit (galpy):** the “Compute orbit” button integrates the star's orbit numerically over ±500 Myr with [galpy](https://www.galpy.org) (Bovy 2015) in the McMillan (2017) Milky Way mass model – pericentre, apocentre, maximum height, eccentricity, orbital period, the orbit as a line on the map and the position at the selected time. Plus membership of thin disc, thick disc, halo or Hercules stream after Bensby et al. (2014). Hyades star HD 25825: 7.3–8.9 kpc, e = 0.10, 98.8 % thin disc. Computed in the background with a cache (< 0.1 s per orbit).
- **Gravitationally bound?** Every co-moving star is tested as in El-Badry et al. (2021): equal parallax (3σ), transverse velocity difference (at a common distance, with perspective correction) below the escape velocity √(2GM/s) with masses from the luminosity (Pecaut & Mamajek 2013), separation within the tidal radius. Check with GJ 338 A/B: 103 au, 2.85 km/s < 4.5 km/s → bound.
- **Co-moving stars:** stars within a radius with (nearly) the same velocity – with perspective correction when the radial velocity is missing (“candidate” instead of “confirmed”), and a **control sample** of how many hits to expect by chance. Measured on DR3: for the Hyades star HD 25825 **132 co-moving stars against ~1.3 expected by chance** – the Hyades, rediscovered with one click.
- **Lasso:** encircle a group in the 3D map (331,000 stars in ~0.5 s), highlighting in the HR diagram, key figures, CSV export, transfer to the vetting list.
- **Free colouring:** colour and size by distance, speed, luminosity, colour index, infrared (W1−W3), height, RUWE or fidelity; scale over the 2nd–98th percentile.
- **Focus magnifier** (optional, key F): stars around the pointer are highlighted directly in the vertex shader; in crowded fields only a fixed subset. Single click stays the default.

**How good are the detectors? – Injection–recovery** (`python -m scanner.validierung --karte`)

An artificial anomaly of known strength is built into real stars, then the detectors run as usual. The recovered fraction shows the sensitivity, the hit rate without injection the base rate. Measured on 16 December 2026 on 400,000 stars from 89 of 192 **Gaia DR4** tiles, 1,000 test cases per strength (counting error per fraction at most ±1.6 percentage points):

| Detector | Base rate | 50 % recovered from | what the measurement showed |
|---|---:|---|---|
| Fast movers | 0.278 ± 0.008 % | +195 ± 2 km/s transverse | behaves as designed (threshold 200 km/s relative to the LSR); at +250 km/s beyond 50 pc 95–100 % at every distance and colour |
| Invisible companions | 4.30 ± 0.03 % | RUWE between 1.4 and 1.6 | from RUWE 1.6 on 91 % are found. More is not possible: for the rest the image analysis points to two resolved stars, which are deliberately not reported |
| Infrared excess | 0.048 ± 0.003 % | never: at most 49 %, because every other star is too faint for WISE or has disturbing neighbours | sensitive for hot and Sun-like stars (0.5 mag beyond 50 pc: 52–89 %), hardly for distant late M dwarfs (1–6 % beyond 100 pc) – their W3 measurement is too noisy |
| HR outliers | 0.045 ± 0.003 % | 2.60 mag too faint (3 mag: **66 %**) | Sun-like stars 2 mag too faint: 76–84 % beyond 50 pc; late M dwarfs beyond 200 pc only 2 % |

**From blind spot to obscuration test:** the density comparison alone hardly found injected “too faint” stars (3 mag: 5 %): 2–3 mag below the main sequence the median star has 78–152 neighbours, but it only reports almost lonely places. The second criterion therefore asks a physical question: is the star fainter than *every* main sequence allowed by metallicity and age (PARSEC isochrones, metallicity floor depending on the star's motion)? Together with a clean sample following Gaia Collaboration, Babusiaux et al. (2018), recovery at 3 mag rose from 5 % to **78 %** (on DR3; measured on DR4: 79 %) – with fewer hits overall (312 instead of 633). **Remaining limit:** for late M dwarfs beyond 150 pc the detector stays weak (2 mag on DR4: 7–15 %).

**Sensitivity map** (`--karte`): the same measurement by distance × stellar colour, stored as a table in `daten/validierung.json` and shown in the app under *Layers → How good are the detectors?*.

**How many hits would be pure chance?** Every evaluation estimates how many hits would be expected without any real anomaly and shows that next to the hit count. Infrared and RUWE: the distribution is mirrored at the median – whatever lies above the threshold on the “wrong” side is noise. Fast movers: Monte Carlo with Gaia's errors. HR: exact probability of so few neighbours, conditional on the stars in the wider surroundings (`scanner/diagramm.py`). Hit counts: [README](README.en.md#results-and-benchmarks).

**How many infrared hits are just galaxies behind the star?** (`scanner/hintergrund.py`) WISE is blurry. If a distant dusty galaxy lies within the same resolution element, its light is added to the star. For every hit the app works out how bright that galaxy would have to be and how often one like it happens to be close enough. For a single star this is rare (below 0.2 % for three out of four hits), but among 777,828 assessed stars (all 192 tiles) it still happens about 300 times. That is why the info panel shows both numbers.

- **Counted, not assumed.** Almost all relevant galaxies have W3 = 11.5 to 13. Normal WISE images are too noisy there and fake almost twice as many sources. The counts therefore come from the north ecliptic pole, where WISE has about 75 instead of 12 exposures (45 fields), and the level from 56 fields across the whole sky: **416 ± 18** galaxies brighter than W3 = 12 per square degree, **1,603 ± 76** brighter than 13. Near the Galactic plane a grid of 468 fields applies.
- **Checked.** In a simulation with individually drawn galaxies the detector reports as many cases as the calculation predicts (within counting noise). The separation from which AllWISE splits two sources was measured on 103,112 stars.
- **Second clue:** is the WISE source noticeably offset from the star? This is the case for 10 % of the hits instead of the 5 % expected by chance.
- **Limit:** in the Galactic plane (\|b\| < 5°) the hit rate is 4.1 ± 0.2 %, eight times that elsewhere (0.50 ± 0.03 %). Individual sources do not explain this (only about 18 cases are expected there). Diffuse glowing dust is the obvious cause; it is not part of the calculation.

In addition, **every hit gets a probability** of staying above the threshold if measured again (infrared: Φ(z − threshold); fast movers: 1024 points within the measurement errors; HR: parallax draws against the k-d tree). The info panel shows it as “confidence”.

**How the probabilities are computed.** For fast movers, co-movers and bound pairs each star is taken as “true” at 1024 evenly spread points within its measurement errors (quasi-Monte Carlo, [SciPy's Sobol sequence](https://docs.scipy.org/doc/scipy/tutorial/stats/quasi_monte_carlo.html)), counting how often it meets the condition. All stars get the same points, so a result depends on the star alone.

| Measured 2027-01-01 | mean error | largest error | different order of stars |
|---|---:|---:|---|
| Fast movers, before: 1000 random numbers | 0.011 | 0.068 | up to 0.08 different |
| Fast movers, now | 0.001 | 0.006 | identical |
| Co-movers, before: 200 random numbers | 0.019 | 0.095 | different |
| Co-movers, now | 0.003 | 0.012 | identical |

The reference uses 2 × 16,384 differently spread points for 1149 uncertain fast movers (from just above the threshold to far beyond, uncertainties from below 1 to above 30 km/s), and for 40 borderline cases a separately written calculation with 400,000 random numbers (largest difference 0.003).

**Contradictory correlations.** Gaia gives three correlations per star between parallax and proper motion. If they do not fit together, no distribution has them; rounding, damaged data or mixed sources can cause this. Previously one such star switched off the correlations of up to 2000 stars. Now only that star gets the nearest valid matrix. No fast mover in the catalogue of 2027-01-01 was affected.

**Limit: preselection.** The probability accounts for measurement errors only. But only stars already measured above 200 km/s are examined, and slow stars are far more common than fast ones, so more stars scatter up across the threshold than down (Eddington 1913). In a test with known truth 161 stars were reported wrongly while the calculation expected 144; a displayed 50–60 % was really 51 %, above 90 % the difference is small. These figures are exploratory. The remedy is to use the actual frequency of velocities as prior knowledge, estimated from the catalogue after removing measurement errors. A simple approximation overshot (180 instead of 161) and is not used. It needs a plan fixed in advance with separate calibration and test stars, as for the [light curves](eichung_lichtkurven.md).

**Checked against known objects** (`--goldstandard`, `konfiguration/goldstandard.toml`; measured on 16 December 2026 on 89 of 192 DR4 tiles): six of the literature objects for which a detector should respond are in the catalogue, and **four** are reported – the discs around TW Hydrae and V4046 Sgr as infrared excess, Kapteyn's Star and HD 84937 as high-velocity stars. The debris discs AU Mic and HD 107146 are missed. The control stars Barnard's Star and Tau Ceti stay silent. **Hipparcos–Gaia anomaly** (Kervella et al. 2022, 25-year baseline, independent of Gaia's orbit solutions): of 911 stars with a clear anomaly and no visibly bright companion the detector reports 535 = **59 ± 2 %**. More cannot be expected, because the anomaly also reveals companions with periods of decades. **Gaia's own orbits** are taken over directly: 31,597 of 32,061 (98.6 %), not counting stars above the main sequence. Another 13,953 orbits exist only in the side table because Gaia itself did not adopt them – they are not reported.

**Against published infrared lists** (`--literatur`; measured on 16 December 2026 on 89 of 192 DR4 tiles): all seven Dyson candidates from *Project Hephaistos* (Suazo et al. 2024) show a clear excess (14 to 55σ), and for all seven the **origin stays open**: without the extra light the star would be invisible to WISE. For D and E (25σ and 19σ) the James Webb telescope found **background galaxies** about 1″ from the star (z = 0.92 and 0.41; Zackrisson et al. 2026), and A, B and G have a radio source next to them (Ren et al. 2024). Of the debris-disc stars in Cotten & Song (2016), 598 are in the catalogue and 525 of them can be assessed. The detector finds an excess for **298**, 157 confirmed and 141 of open origin; for the other 227 it lies below the 5σ threshold. 64 % of the prime and 78 % of the reserve entries lie above 3σ.

**Gaia DR4 light curves** (`scanner/lichtkurve.py`, button “Load light curve”): for the first time DR4 contains the individual 2014–2020 measurements of practically every star. We search for dips above 5σ. The first version reported 14 dips but only one brightening among 30 stars that Gaia calls *non-variable* – a one-sided instrumental effect: the G channel occasionally loses light. Real obscuration must also show up in BP and RP, which use their own windows. With that condition no false alarm remains, not even among 30 previously unseen stars. Close binaries vary constantly, so a second criterion applies (scatter above 2× the measurement error and asymmetry M > 0.25, Cody et al. 2014). The errors include [ESA's additional error](https://www.cosmos.esa.int/web/gaia/dr4-coefficients-for-photometric-error-renormalization): without it quiet stars scattered 1.77 times as much as stated (median), with it 1.08 times. The factor 2 was calibrated following a plan fixed in advance; on stars not used for it, 10 of 10 eclipsing binaries are recognised and 1 of 19 quiet stars stands out ([calibration](eichung_lichtkurven.md), German). **Limit:** 45–90 measurements in 5.5 years – Gaia missed the known, days-long dips of KIC 8462852 (“Tabby's Star”).

**Group search against Hunt & Reffert (2023)** (`--gruppen`): the “contrast” threshold is **measured, not guessed**. In 12 fields around known clusters (DR3) the same search was also run with shuffled motions: random groups reach a contrast of at most 3.7 there (99 %: 3.5). From 4 upwards not a single random group remains; at 2 there would already be 20. Hence `min_kontrast = 4` (previously 5, same number of recoveries). the search finds many of the known groups as candidates, but most entries out to 250 pc are large, loose moving groups (HSC, CWNU with r50 = 10–35 pc) whose contrast lies in the range of chance (1–3). Only the clear ones can be separated from chance with this method – e.g. Chamaeleon I (contrast 25), HSC 759, HSC 749, HSC 590, Platais 3. **Recovery rate on DR4:** of the 12 clusters whose part of the sky is already loaded, 7 are found – all 6 with more than 20 members but only 1 of 6 smaller ones. (On DR3 it was 17 of 39.) With only 12 clusters this is still a rough number. Injected artificial clusters with 40 or more stars are recovered at 86–100 %; in 31 fields without a cluster it reports 4 groups, and whether those are real or chance is open.

**Automatic false-positive vetting** (`scanner/pruefung.py`), stored separately from the human decision (SQLite):

- **Local:** position relative to the Galactic plane (|b| < 10°), evolutionary stage, binarity (RUWE), WISE quality and the **2MASS cross-check** – does the excess also show in Ks − W3 (≥ 0.5 mag) or only relative to W1?
- **Archive – two batched ADQL queries for all candidates:** (1) Gaia classification (DSC galaxy/quasar probability, `in_galaxy_candidates`), variability, AllWISE match (separation, neighbours, multiple mates), extended source (`ext_flag`), W3/W4 signal-to-noise; (2) bright Gaia neighbours within the WISE resolution via `CONTAINS(POINT, CIRCLE(…, 15″))`.
- **SIMBAD** via Sesame: known natural infrared sources (young stars, AGB stars, Be stars …).
- **Verdict in a fixed ranking:** artefact > naturally explained > incomplete > unexplained. If data are missing, it says “incomplete”.

- **Argus in the app** (`argus/anwenden.py`, `webapp/galaxis_argus.py`): The verdicts for all 3,641,552 stars are precomputed, each by the pair of networks that learned neither the star nor its infrared relatives. Only the reasoning is computed on the server when a star is clicked, with the network in plain NumPy; it agrees with PyTorch (64-bit, CPU) to 1.5 · 10⁻¹³. 3,335,807 stars can be judged, 16,261 are reported for at least one question. The similarity search compares exactly with all stars (32 directions, 8 bit); stars sharing an infrared source do not count. Measured: verdict with reasoning 0.5 s, similar stars 0.6 s.

</details>

<details>
<summary><b>4 · Real-time 3D rendering</b> — GLSL, exposure, tone mapping, GPU picking, camera anchors</summary>

<br>

- **Custom shader pipeline** (Three.js, WebGL2): position (straight line over ±300,000 years or from the orbit computation), point size (from M_G and distance) and colour (BP−RP → temperature → black-body colour) are computed in the vertex shader; additive blending in float render targets, UnrealBloom and **Khronos PBR Neutral tone mapping** (dense regions are compressed instead of clipped to white, colour is preserved).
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

- **Python tests with pytest** (`python -m tests.parallel_lauf` spreads them over all cores)**:** false-alarm estimates (mirrored, exact conditional) and per-hit probability, per-star zero-point, 3D dust map (partial FITS download, cumulation, downsampling), IPD and WISE exclusions, gold-standard scoring, provenance, injection–recovery (injection changes only the targets, sensitivity rises with strength), infrared comparison with errors (false-alarm rate for noisy stars as expected, steep colour trend), colour quality after Riello, RUWE only for invisible companions, split queries for oversized tiles, group search (synthetic cluster, Hyades perspective, pure chance yields no group, control sample), Monte Carlo (drawn errors and correlations, 50 % borderline case, orbit fan = single orbit), spectroscopic matching incl. 3D motion, online-demo export, language per request and complete bilingual tables, orbits (galpy against astropy, solar orbit, force-field table against galpy), data hand-overs, protection against foreign websites, boundness test incl. perspective, detector methods, physics invariants, coordinates, tile boundaries, lossless IDs, binary format, detectors, vetting rules, DR4 bridge, schema evolution, simulated archive (429 pause and resume, abort in the middle of a tile, expired session), API tests with `TestClient`, identical behaviour of demo and real data (TESS, 2MASS).
- **Interface tests with Vitest:** online demo (star details in the browser identical to the server), stellar orbits against galpy, exposure and focus against three.js' own projection, camera when following and co-rotating, rings and filters, shareable links, binary format, language bundle (same keys, placeholders and HTML tags in both languages), picking encoding, tools.
- **Testing the tests** (`python -m tests.mutationspruefung`)**:** single faults are planted in copies of the project (swapped comparisons and operators, numbers changed by 10 %). If no test fails, one is missing.
- **CI** (GitHub Actions): Windows/macOS/Ubuntu with Python 3.14, plus 3.13 on Windows and Ubuntu; user setup on all three; type checking with **mypy**, plus a frontend job with type check, tests and production build. `alle-pruefungen` combines them all and only turns green if every job succeeded.
- **Runtime and packages:** shipped for Python 3.14, 3.13 works too. `uv.lock` pins all versions; `requirements.txt` (68 packages) and `requirements-dev.txt` are generated from it with SHA-256 checksums for all systems. `einrichten.py` builds the environment alongside the old one, checks it and only then swaps. `scanner/laufzeit.py` warns when Python or OpenSSL no longer receive security updates. Reasons: [E14 and E15](entscheidungen.md#e14) (German).
- **Modernization verified (2027-01-01, old against new):** Python 3.12 with Intel MKL against Python 3.14 with OpenBLAS and updated packages, same catalogue of 3,641,552 stars. No flag changes. 1,120 stored probabilities and expected counts differ in the last digits, by at most 7.5 · 10⁻¹⁵ relative. The evaluation takes the same time: 136 and 140 s before, 131 and 138 s now (two alternating runs each, Windows). The Python environment shrinks from about 1.4 GB to 0.7 GB.
- **Provenance of every result** (`scanner/herkunft.py`): evaluations, validation reports and exports name the code version (git commit, “modified” for local changes), a fingerprint of the settings (SHA-256 over config.toml) the package versions and SHA-256 checksums of the data – so a result can later be matched exactly.
- **Security:** credentials stay local (login dialog in the app, file excluded via `.gitignore`; never stored in plain text: encrypted with DPAPI on Windows, kept in the system keyring on Linux and macOS, `scanner/archiv/tresor.py`), password neither logged nor returned (tested). Filter values as SQL parameters, column names only from an allow-list, input validated with Pydantic. The local server only accepts requests addressed to this computer and coming from its own UI (`webapp/schutz.py`: `Host`, `Origin` and `Sec-Fetch-Site` checks against CSRF and DNS rebinding); a Content Security Policy forbids foreign scripts and embedding. All internet requests go through `scanner/archiv/tor.py`, and `scanner/netzwache.py` blocks every other server in the whole process. Structure and limits: [security architecture](security-architecture.md).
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
| The Sun swung too far on the timeline | circular velocity (230) and solar velocity (245 km/s) came from different sources | all basic values from one model: McMillan (2017) with the solar motion of Schönrich et al. (2010) |
| A test run recomputed tiles of the **real** catalogue | one test started the app with the real configuration, which maintains catalogues at start-up | tests only run in throw-away folders |
| Encryption without security updates although every package was current | Python for Windows ships its own OpenSSL. Version 3.0 in Python 3.12 has been unmaintained since September 2026, and the vulnerability check only looked at packages | Python 3.14 with OpenSSL 3.5; GitHub checks Python and OpenSSL too, the app warns at start |
| galpy's C extension doesn't load on Windows (orbits ~30× slower) | read the import tables ourselves: the GSL bundled in the galpy package forwards its 108 `cblas_*` functions to Intel's `mkl_rt.3.dll`, which the package doesn't ship → Windows error 126 | at first Intel's `mkl` package provided the file (about 600 MB, not open source). Since 2027-01-01 `scanner/blas_weiterleitung.py` forwards the names to the open-source OpenBLAS shipped with SciPy: 14 KB, no executable code, checked before every load. A test orbit over ±500 Myr gives the same numbers. A test notices if the C part goes missing again |
| Cosmic timeline: halo stars moved on wrong orbits or were missing | the former model (oscillation about a circular orbit) only holds for disc stars; after 1 Gyr it was 3,300–40,000 pc off galpy | equation of motion solved for every star on the GPU |
| Epoch display froze between 1 Myr and 1 Gyr | a text key was missing, a forced type hid it from the checker | key added, type cast removed, test for every order of magnitude |
| Tests for exposure and camera rotation passed even with planted faults | they only covered the limiting cases | new tests against three.js' own projection and geometric properties |
| A wrong sign in the perspective of binaries would have gone unnoticed | the test used the same direction vectors as the code under test | reference values now come from astropy (`tests/test_unabhaengig.py`) |
| Separation of very close pairs off by up to 0.8 % | arccos loses digits for angles below 0.1″ | angle from cross and dot product |
| Five DR3 stars appeared twice in the catalogue | two 2MASS sources matched equally well and the archive returned both rows | merged into one row, contradicting values count as unknown |
| 4,300 of 10,300 high-velocity stars were not real; on the timeline they shot out of the Milky Way | for faint stars Gaia sometimes locks onto the wrong line and the radial velocity ends up anywhere within ±1000 km/s. The direction gave it away: 64 % of the high-velocity stars moved almost exactly along the line of sight | probability of a mismeasurement per star (`scanner/rv_pruefung.py`); afterwards all directions are equally common (20/20/20/19/21 %) |
| 40 % of the “dark” companions were not proven | rule of thumb luminosity ∝ mass⁴ and a comparison with the main sequence instead of the orbit | triage after Shahaf et al. (2019): the largest orbit a luminous companion could show is computed for every star. The dark companions found this way have a median of 0.59 solar masses, like white dwarfs |
| Wobble 1.38 times too large in the median | computed from RUWE and tabulated averages | Gaia's own measurement per star |
| 11,210 infrared hits, including 13–35 % of all very faint stars | WISE only sees these stars if something unrelated adds light; the chance calculation only counted the visible ones | visibility limit by sky region, local measurement of unrelated light; graded as confirmed or “origin open” instead of discarded. All 298 known dust discs with an excess in WISE are recorded (previously 195) |
| Hot stars counted as “below every main sequence” | stellar models started at 300 million years | models from 30 million years, model error of 0.085 mag included |
| The map took 8.6 s to show the stars | requests one after another, answer rebuilt every time, 2.6 million IDs converted to text | in parallel, answer kept in memory, conversion only on demand: 1.8 s |
| Evaluation took 9 minutes for 2.2 million stars | the same position was computed 1,752 times, search on one core | once per star, all cores: 85 s with the same result |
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
| Two security alerts appeared only after merging to `main` | a stricter rule set arrived with the same pull request; there GitHub only shows findings in changed code, the full code base is checked on `main` | taken as an occasion to look closer: contrary to its description, the log did not neutralise line breaks, now covered by a test. After new checking rules, always look at `main` too |
| With a damaged tile, counts and hits were too low without anyone noticing | damaged files were skipped so that the map would not stay empty, but the result did not say so. The tests only checked that the app kept running | data basis stated on every result and in the export ([data integrity](datenintegritaet.md), German); tests inject damage and check the result itself |
| “Planets” of 5 Jupiter masses on orbits below 14 hours | for some eclipsing binaries Gaia DR4 swaps primary and secondary; the companion mass was derived from the wrong star | ESA's lists applied, companion mass unknown there |
| The orbit fan would have taken 4–5 minutes | galpy without its C part needs ~20 s per orbit; multi-orbit integration was even slower | main orbit immediately, fan delivered later in the background; without the C part 6 instead of 20 draws |
| Stars and rings hardly visible with 1.4 million stars | the brightness floor let hundreds of stars per pixel merge into haze, rings faded to 25 % | density-dependent floor, weaker glow, rings ≥ 55 % with a dark rim |
| “The stars converge at 0 and then run the other way” | not a bug: the loaded stars are *today's* neighbours; due to differential rotation they were an arc in the past and will be again (measured: 7.3 kpc → 186 pc → 7.3 kpc, velocity continuous at t = 0) | explanation right below the timeline |
| Value outside its own error range (Kapteyn's Star: 0.81 with 0.84–0.85 kpc) | the 200 orbits of the fan were sampled at only 201 points, the main orbit at 1001; the point closest to the centre usually lay in between | all orbits computed equally finely, turning points from a parabola through the neighbouring samples: 0.805 kpc with 0.803–0.807, same computing time |
