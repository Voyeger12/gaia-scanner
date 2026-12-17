# Argus 1.0: Model card

[Deutsch](MODELLKARTE.md) · **English**

Argus finds stars whose measurements do not fit together and names the value that deviates. It is based on Gaia DR4, 2MASS and AllWISE.

## Files

| Package | Content | Purpose |
|---|---|---|
| `argus-1.0-app.zip` | verdicts for 3,641,552 stars, weights without PyTorch, latent star map, checksums | use Argus in the app |
| `argus-1.0-referenz.zip` | ten networks (PyTorch), calibration of the five model pairs, split of the stars, reports, checksums | recompute, build on it |
| `SHA256SUMS.txt` | checksums of both packages | verify the download |

## Use in the app

1. Install Gaia Scanner and load Gaia DR4 (see the README).
2. Unpack `argus-1.0-app.zip` into the `daten/` folder. This creates `daten/argus_app/meta.json`.
3. Restart the app. The **Argus** tab shows the rankings, the info panel of each star its verdict.

No graphics card or PyTorch is needed.

## Recompute

1. Check out the frozen code `ea392f1` (tag `argus-1.0-eingefroren`).
2. Set up the environment from `argus/requirements.txt`.
3. Unpack `argus-1.0-referenz.zip` into `daten/argus1/`. `argus/aufteilung.py` creates the stars' measurements from the app's catalogue.

`netz_argus1_g3a.pt` is the first network of the fourth group of stars. Each file contains weights, input scaling (`mitte`, `breite`), recipe and provenance. The features and the plan of which values are masked together are in `argus/merkmale.py`.

## Design

Ten transformers with 917,482 parameters each, two per group of stars. Each network learned from four of five groups (2.7 million stars, 30 epochs). A star is always judged by the pair that knows neither the star nor any star sharing its infrared source.

## Range of validity

- Distance up to 250 pc, parallax/error above 10
- BP−RP and at least three infrared colours measured, for the dust question also W3 or W4
- Context values between 0.01 and 99.99 % of the training stars

Outside this range the answer is “cannot be judged”. This applies to 305,745 of 3,641,552 stars; Argus answers the dust question for 1,950,170.

## Results of the final holdout evaluation

Executed once on 17 December 2026 on 255,546 stars no network had learned. All criteria fixed in advance are met.

| Criterion | Result (95 % interval) | Limit |
|---|---:|---:|
| Recall, mean of the nine synthetic tasks | 64.9 % (64.6 to 65.2 %) | at least 60 % |
| Report rate, four questions | 0.385 % | at most 0.5 % |
| Report rate with 30 % missing values | 0.33 % | at most 1.5 % |
| Report rate with doubled measurement error | 0.82 % | at most 1.5 % |
| ROC-AUC, 47 known debris discs | 0.975 (0.958 to 0.988) | at least 0.95 |
| ROC-AUC, 90 cataclysmic variables | 0.909 (0.855 to 0.955) | at least 0.90 |

Histogram gradient boosting reaches 41.3 % on the same nine tasks.

## Known limitations

- **Visible light:** Argus recognises unusual colours. Whether a star is too faint or too bright for its colour is judged only unreliably, because Argus can infer the distance from the precision of the parallax. With realistic precision, the question “light” alone finds 27 instead of 61 % of stars dimmed by 1 mag.
- **Counting method:** For the three dimming tasks, a report from any of the four questions counts, as described in the test plan. The code first counted only “light” and was corrected after the first dress rehearsal had missed the limit. With the old counting method the final evaluation would be at 59.4 % and therefore below the limit. Without these three tasks the mean is 60.4 %.
- **Dust:** A report means that W3 or W4 does not fit. Common reasons are background galaxies and image artefacts. 675 of 3,436 reported stars are fainter there instead of brighter.
- **Report rate:** It includes genuine anomalies and is not a false-alarm rate.
- **Small excesses** (0.2 mag in all WISE bands) are found in 29 % of the stars, unusual velocities rarely.
- **Numerical precision:** The verdicts were computed on a Radeon RX 9070 XT. Against the exact 64-bit computation, at most 5 of 150,000 reports change.

## Licence and data provenance

Code and weights: MIT licence.

- **Gaia DR4:** ESA/Gaia/DPAC. This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC).
- **2MASS:** University of Massachusetts and IPAC/Caltech, funded by NASA and the NSF.
- **AllWISE:** University of California, Los Angeles, and JPL/Caltech, funded by NASA.
- **Debris discs used for testing:** Cotten & Song 2016, ApJS 225, 15.
