# Sicherheitsarchitektur

**Deutsch** · [English](security-architecture.md)

Wie Gaia Scanner als Ganzes geschützt ist: von der Oberfläche über die Berechnung bis zur Auslieferung. Maßstab sind OWASP ASVS 5.0.0 (Stufe 2) und BSI Grundschutz++. Meldewege und Fristen stehen in der [Sicherheitsrichtlinie](../SECURITY.md).

## Grundsätze

- **Jede Schicht hat eine Aufgabe und eine Grenze.** Was sie nicht darf, ist im Programm gesperrt oder wird von einem Test verhindert.
- **Sicher ab Werk.** Die App ist nur auf dem eigenen Rechner erreichbar. Wer das ändern will, muss es selbst einstellen.
- **Fällt ein Schutz aus, hält der nächste.** Beispiel: Das Tor prüft jede Adresse. Umgeht eine Bibliothek das Tor, greift die Netzwache.
- **Im Zweifel nein.** Lässt sich eine Verbindung oder eine Datei nicht prüfen, wird sie nicht benutzt.

## Schichten

| Schicht | Aufgabe | Darf nicht | Umsetzung | Geprüft durch |
|---|---|---|---|---|
| Oberfläche | anzeigen und bedienen | Skripte von fremden Servern ausführen, fremden Text als HTML ausgeben | `webapp/frontend/`, Content-Security-Policy | `tests/test_architektur.py`, Browsertests |
| Lokale Schnittstelle | Anfragen prüfen und weitergeben | fremde Webseiten bedienen, im Netzwerk erreichbar sein | `webapp/schutz.py`, `webapp/server.py` | `tests/test_schutz.py`, `tests/test_architektur.py` |
| Rechenkern | Detektoren, Physik, Argus | ins Internet, an Zugangsdaten, fremden Code laden | `scanner/detektoren/`, `scanner/physik/`, `argus/anwenden.py` | `tests/test_architektur.py` |
| Tor nach außen | jeder Abruf aus dem Internet | andere Server, unverschlüsselt, ohne Grenzen | `scanner/archiv/tor.py` | `tests/test_tor.py` |
| Netzwache | gilt für jede Bibliothek im ganzen Prozess | Server außerhalb der Liste | `scanner/netzwache.py` | `tests/test_architektur.py` |
| Tresor | Archiv-Passwort aufbewahren | Klartext, Protokoll, Zugriff durch andere Programmteile | `scanner/archiv/tresor.py` | `tests/test_architektur.py`, `tests/test_scanner.py` |
| Datenhaltung | Kataloge, Ergebnisse, Prüfliste | Lücken verschweigen | `scanner/katalog.py` | [Datenintegrität](datenintegritaet.md) |
| Protokoll | Fehler und Ablehnungen festhalten | Passwörter, vorgetäuschte Zeilen | `scanner/protokoll.py` | `tests/test_protokoll.py` |
| Lieferkette | Pakete, Python, GitHub-Abläufe | ungeprüfte Pakete, fremder Installationscode | `uv.lock`, `einrichten.py`, `.github/` | `tests/test_fundament.py`, `tests/test_architektur.py` |

Die Architekturtests lesen den gesamten Quelltext. Öffnet eine Datei eine eigene Verbindung, greift auf den Tresor zu oder startet ein Programm, ohne in der Liste der Ausnahmen zu stehen, schlägt der Test fehl.

## Womit sich die App verbindet

Nur mit diesen Servern, immer über HTTPS:

<!-- verbindungen -->
| Server | Wofür | Wann |
|---|---|---|
| `gea.esac.esa.int` | Gaia-Archiv der ESA: Sterne, Lichtkurven, Anmeldung | Download, Stern-Details, Anmelden; Statusmeldung beim ersten Zugriff |
| `irsa.ipac.caltech.edu` | AllWISE und 2MASS | Download |
| `exoplanetarchive.ipac.caltech.edu` | Planeten und TESS-Kandidaten | beim Start, höchstens einmal je Woche |
| `cds.unistra.fr` | SIMBAD-Namenssuche | Suche nach einem Namen, Prüfung eines Sterns |
| `vizier.cds.unistra.fr` | VizieR: Sternhaufen, Pulsare, Spektroskopie | beim Start, danach aus dem Zwischenspeicher |
| `vizier.cfa.harvard.edu` | VizieR, Spiegelserver | beim Start, danach aus dem Zwischenspeicher |
| `zenodo.org` | Staubkarte, Auswahlfunktion, Extinktionskurve | nur auf eigenen Befehl |
| `svo2.cab.inta-csic.es` | Filterkurven und Modellspektren | nur zum Erzeugen mitgelieferter Tabellen |
| `stev.oapd.inaf.it` | PARSEC-Isochronen | nur zum Erzeugen mitgelieferter Tabellen |
<!-- /verbindungen -->

Übertragen werden nur die Abfrage selbst und beim Anmelden Benutzername und Passwort für das Gaia-Archiv. Eine Nutzungsstatistik gibt es nicht. Der Browser lädt außerdem Schriften von `fonts.googleapis.com` und `fonts.gstatic.com`. Beim Einrichten holt `pip` die Pakete von PyPI.

**Regeln für jeden Abruf:**

| Regel | Eigene Abrufe | Gaia-Archiv über astroquery |
|---|---|---|
| Server | nur die Liste, auch nach Umleitungen | fest ein Server, keine Umleitung auf andere |
| Verschlüsselung | TLS 1.2 oder neuer, gültiges Zertifikat, nur Verfahren mit Forward Secrecy und Echtheitsprüfung (BSI TR-02102-2) | gleich |
| Größe | Grenze je Abruf, gemessen nach dem Entpacken | 500 MB, entpackt 2 GB |
| Zeit | Grenze je Abruf für Stillstand und insgesamt | 5 Minuten Stillstand, 30 Minuten je Antwort; Kacheln zusätzlich 20 Minuten insgesamt |
| Ablehnung | steht mit Grund im Protokoll, ohne Suchbegriffe | gleich |

Lässt sich eine neue Fassung von astroquery nicht absichern, verbindet sich die App nicht mit dem Gaia-Archiv.

## Grenzen

- Die Netzwache schützt vor Versehen und vor Bibliotheken, die selbst etwas nachladen. Gegen Schadcode im selben Prozess hilft sie nicht.
- Programme unter demselben Benutzerkonto können die App bedienen und das Archiv-Passwort abfragen.
- Ob ein Zertifikat widerrufen wurde, wird nicht geprüft.
- Zwischen Browser und App wird auf dem eigenen Rechner nicht verschlüsselt. Ein eigenes Zertifikat müsste in das Betriebssystem eingetragen werden und wäre dort selbst ein Risiko.
- Die App ist nicht für den Betrieb im Netzwerk gedacht.
