# Security architecture

[Deutsch](sicherheitsarchitektur.md) · **English**

How Gaia Scanner is protected as a whole: from the interface through the calculations to delivery. The benchmarks are OWASP ASVS 5.0.0 (level 2) and BSI Grundschutz++. Reporting and deadlines are in the [security policy](../SECURITY.md).

## Principles

- **Every layer has one task and one boundary.** What it must not do is blocked in the program or prevented by a test.
- **Secure by default.** The app is only reachable on your own computer. Changing that takes a deliberate setting.
- **If one protection fails, the next one holds.** Example: the gateway checks every address. If a library bypasses the gateway, the network guard steps in.
- **When in doubt, no.** A connection or file that cannot be checked is not used.

## Layers

| Layer | Task | Must not | Implementation | Checked by |
|---|---|---|---|---|
| Interface | display and operate | run scripts from other servers, output foreign text as HTML | `webapp/frontend/`, Content Security Policy | `tests/test_architektur.py`, browser tests |
| Local API | check and pass on requests | serve other websites, be reachable from the network | `webapp/schutz.py`, `webapp/server.py` | `tests/test_schutz.py`, `tests/test_architektur.py` |
| Computing core | detectors, physics, Argus | access the internet or credentials, load foreign code | `scanner/detektoren/`, `scanner/physik/`, `argus/anwenden.py` | `tests/test_architektur.py` |
| Gateway | every request to the internet | other servers, unencrypted, without limits | `scanner/archiv/tor.py` | `tests/test_tor.py` |
| Network guard | applies to every library in the whole process | servers outside the list | `scanner/netzwache.py` | `tests/test_architektur.py` |
| Vault | store the archive password | plain text, log, access by other parts of the program | `scanner/archiv/tresor.py` | `tests/test_architektur.py`, `tests/test_scanner.py` |
| Data storage | catalogues, results, vetting list | conceal gaps | `scanner/katalog.py` | [Data integrity](datenintegritaet.md) (German) |
| Log | record errors and refusals | passwords, forged lines | `scanner/protokoll.py` | `tests/test_protokoll.py` |
| Supply chain | packages, Python, GitHub workflows | unchecked packages, foreign installation code | `uv.lock`, `einrichten.py`, `.github/` | `tests/test_fundament.py`, `tests/test_architektur.py` |

The architecture tests read the entire source code. If a file opens its own connection, accesses the vault or starts a program without being on the list of exceptions, the test fails.

## What the app connects to

Only these servers, always over HTTPS:

<!-- verbindungen -->
| Server | Purpose | When |
|---|---|---|
| `gea.esac.esa.int` | ESA Gaia archive: stars, light curves, login | download, star details, login; status message on first access |
| `irsa.ipac.caltech.edu` | AllWISE and 2MASS | download |
| `exoplanetarchive.ipac.caltech.edu` | planets and TESS candidates | at start, at most once a week |
| `cds.unistra.fr` | SIMBAD name search | searching for a name, vetting a star |
| `vizier.cds.unistra.fr` | VizieR: star clusters, pulsars, spectroscopy | at start, then from the cache |
| `vizier.cfa.harvard.edu` | VizieR, mirror | at start, then from the cache |
| `zenodo.org` | dust map, selection function, extinction curve | only on your own command |
| `svo2.cab.inta-csic.es` | filter curves and model spectra | only to generate bundled tables |
| `stev.oapd.inaf.it` | PARSEC isochrones | only to generate bundled tables |
<!-- /verbindungen -->

Only the query itself is transmitted, plus user name and password for the Gaia archive when logging in. There are no usage statistics. The browser also loads fonts from `fonts.googleapis.com` and `fonts.gstatic.com`. During setup, `pip` fetches the packages from PyPI.

**Rules for every request:**

| Rule | Own requests | Gaia archive via astroquery |
|---|---|---|
| Server | only the list, also after redirects | one fixed server, no redirect to others |
| Encryption | TLS 1.2 or newer, valid certificate, only cipher suites with forward secrecy and authenticated encryption (BSI TR-02102-2) | same |
| Size | limit per request, measured after decompression | 500 MB, 2 GB decompressed |
| Time | limit per request for stalls and in total | 5 minutes stalled, 30 minutes per response; tiles also 20 minutes in total |
| Refusal | logged with the reason, without search terms | same |

If a new version of astroquery cannot be secured, the app does not connect to the Gaia archive.

## Limits

- The network guard protects against mistakes and against libraries that fetch things on their own. It does not help against malicious code in the same process.
- Programs running under the same user account can operate the app and retrieve the archive password.
- Certificate revocation is not checked.
- Traffic between browser and app on your own computer is not encrypted. A custom certificate would have to be added to the operating system and would be a risk there.
- The app is not intended for use over a network.
