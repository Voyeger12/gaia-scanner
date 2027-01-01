# Sicherheit · Security

## Schwachstelle vertraulich melden

Bitte melde Sicherheitsprobleme über [GitHub Security Advisories](https://github.com/Voyeger12/gaia-scanner/security/advisories/new).
Falls das Formular nicht verfügbar ist, nutze den [Kontakt im Verhaltenskodex](CODE_OF_CONDUCT.md) mit dem Betreff „Gaia Scanner Security“.
Bitte veröffentliche keine Details in Issues, Discussions oder Pull Requests, bis wir die Behebung abgestimmt haben.

Nenne die Version oder den Commit, Betriebssystem, betroffene Komponente, mögliche Auswirkungen und eine minimale Anleitung zur Reproduktion mit Testdaten. Entferne Zugangsdaten, lokale Pfade mit Benutzernamen und private Kataloginhalte aus Protokollen und Bildern.

Meldungen zum aktuellen Stand von `main`, zur öffentlichen Demo und zu veröffentlichten Argus-Paketen sind willkommen. Bitte gib bei älteren Versionen den genauen Tag an. Eine Rückportierung auf frühere Versionen ist nicht garantiert.

## Wovor die App schützt

Gaia Scanner läuft auf dem eigenen Rechner und hat keine Benutzerverwaltung. Aufbau und Grenzen des ganzen Systems beschreibt die [Sicherheitsarchitektur](docs/sicherheitsarchitektur.md). Schützenswert sind die Zugangsdaten zum Gaia-Archiv, die Prüfliste mit eigenen Notizen und die Richtigkeit der Ergebnisse.

| Angriffsweg | Schutz | Ort |
|---|---|---|
| Eine fremde Webseite im selben Browser schickt Anfragen an die App (CSRF, DNS-Rebinding) | Prüfung von `Host`, `Origin` und `Sec-Fetch-Site`, strenge Content-Security-Policy | `webapp/schutz.py` |
| Jemand kopiert die Zugangsdaten-Datei | Windows: DPAPI; Linux und macOS: Schlüsselbund. Nie im Klartext, nie im Protokoll | `scanner/archiv/tresor.py` |
| Präparierte Eingaben an die Schnittstelle | geprüfte Typen, Parameter statt Text in Datenbankabfragen, Spaltennamen aus einer festen Liste | `webapp/server.py`, `scanner/katalog.py` |
| Gestörte oder manipulierte Server: Umleitung, riesige oder gepackte Antworten, endloses Warten | erlaubte Server, nur HTTPS, Grenzen für Größe und Zeit | `scanner/archiv/tor.py` |
| Eine Bibliothek lädt ungefragt etwas aus dem Internet | Verbindungen außerhalb der Liste werden im ganzen Programm gesperrt | `scanner/netzwache.py` |
| Schadtext in Antworten fremder Archive | Ausgabe als Text statt HTML, keine Formeln im Export der Prüfliste, keine vorgetäuschten Protokollzeilen | `webapp/frontend/src/format.ts`, `webapp/pruefliste.py`, `scanner/protokoll.py` |
| Fremde Skripte auf der technischen API-Seite `/docs` | nur mit `--stufe debug` vorhanden, sonst abgeschaltet | `webapp/server.py` |
| Beschädigte oder unvollständige Daten verfälschen Ergebnisse | jedes Ergebnis nennt seine Datengrundlage | [Datenintegrität](docs/datenintegritaet.md) |
| Ausgetauschte Pakete | feste Versionen mit Prüfsummen für alle Systeme (`uv.lock`, `requirements.txt`, `package-lock.json`); beim Installieren läuft kein fremder Code; GitHub-Aktionen auf feste Commits gesetzt | `einrichten.py`, `.github/` |
| Bekannte Lücken in Paketen, Python oder OpenSSL | Prüfung bei jedem Pull Request und wöchentlich; die App warnt, wenn Python oder OpenSSL nicht mehr versorgt werden | `.github/paketpruefung.py`, `scanner/laufzeit.py` |
| Eine abgebrochene Einrichtung hinterlässt eine halbe Umgebung | die neue entsteht daneben und wird erst nach einer Prüfung benutzt | `einrichten.py` |
| Gebaute Dateien enthalten anderen Code als der Quelltext | automatischer Vergleich bei jedem Pull Request | `.github/workflows/tests.yml` |

**Nicht abgedeckt:**

- Programme, die unter demselben Benutzerkonto laufen, können die App bedienen und das Archiv-Passwort abfragen.
- Die App ist nicht für den Betrieb im Netzwerk gedacht. Die Einstellung `host` in `konfiguration/config.toml` deshalb auf `127.0.0.1` lassen.
- Unter Linux hängt OpenSSL von der Distribution ab. Ob sie ältere Versionen noch versorgt, kann die App nicht erkennen.

## Sicherheitsupdates

Ziele für `main`, gerechnet ab dem Tag, an dem eine Korrektur verfügbar ist:

| Schwere | Beispiel | Ziel |
|---|---|---|
| kritisch | wird ausgenutzt, oder fremder Code ohne Zutun | 7 Tage |
| hoch | betrifft eine Funktion, die Gaia Scanner benutzt | 30 Tage |
| mittel, niedrig | nur unter besonderen Umständen | 90 Tage |

Betrifft eine Lücke nur Teile eines Pakets, die Gaia Scanner nicht benutzt, steht die Begründung in `.github/paketpruefung.py`. Gaia Scanner ist ein ehrenamtliches Projekt. Die Fristen sind Ziele nach Risiko und keine Garantie.

- **Unmittelbar ausnutzbar:** Schutz kommt sofort, nicht erst zum Fristende, zum Beispiel durch Abschalten der betroffenen Funktion oder eine Warnung an Anwender.
- **Frist nicht einzuhalten:** Ursache, verbleibendes Risiko und vorübergehender Schutz werden dokumentiert. Was vor einer Korrektur nicht öffentlich sein darf, steht in einem vertraulichen Security Advisory.

Python wird gewechselt, bevor die benutzte Version keine fertigen Installationsdateien mit Korrekturen mehr bekommt.

**Bestandsliste (SBOM):** GitHub erzeugt bei jedem Push eine Liste aller Anwenderpakete (Python und die Bibliotheken der Oberfläche) im Format CycloneDX. Lokal: `python .github/paketlisten.py --sbom gaia-scanner.cdx.json`.

## Maßstab

Grundlage für Entwurf und Prüfung sind der [OWASP Application Security Verification Standard 5.0.0](https://owasp.org/www-project-application-security-verification-standard/) (Stufe 2) und [Grundschutz++](https://github.com/BSI-Bund/Stand-der-Technik-Bibliothek) des BSI. Jede zutreffende Anforderung wird einzeln bewertet. Noch sind nicht alle erfüllt, eine Zertifizierung gibt es nicht.

## Argus-Pakete prüfen

Lade die Dateien aus dem [offiziellen Release](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0).
Vergleiche vor dem Entpacken den SHA-256-Wert des Downloads mit dem Wert für genau diese Datei. Die folgenden Werte stammen aus den GitHub-Release-Metadaten für Argus 1.0.

```text
3be1b0e4fb0207642f3483f27938e03ae42edbb79bfb9d3dd2ad9d119a0b3bc9  argus-1.0-app.zip
36dc51b58b999cf5aabf05ae44b86c03f2e651ae9a9e24586271786d308687e9  argus-1.0-referenz.zip
```

PowerShell nutzt `Get-FileHash .\argus-1.0-app.zip -Algorithm SHA256`, Linux `sha256sum argus-1.0-app.zip`.
Für die vollständige Paketprüfung beide ZIP-Dateien, die Modellkarte und `SHA256SUMS.txt` im selben Verzeichnis ablegen. Aus dem Projektordner mit installierten Python-Abhängigkeiten und aktivierten Assertions ausführen:

```sh
python -m argus.release pruefen PFAD_ZUM_DOWNLOADORDNER
```

Bei einer Abweichung die Dateien nicht laden. Prüfsummen allein belegen keine Urheberschaft. Verwende nur vertrauenswürdige Modellquellen, insbesondere bei PyTorch-Checkpoints. Für die App genügt das App-Paket.

## Private reporting

Please use [private reporting](https://github.com/Voyeger12/gaia-scanner/security/advisories/new) or, if unavailable, the [Code of Conduct contact](CODE_OF_CONDUCT.md). German and English are welcome. Include the affected version, environment, impact and minimal steps using synthetic data. Remove credentials and personal information. Coordinate disclosure privately before sharing details publicly. Verify downloads against the SHA-256 values above before extraction.

**Security updates:** Targets for `main`, counted from the day a fix is available: critical 7 days, high 30 days, medium and low 90 days. These are risk-based targets, not a guarantee. Directly exploitable vulnerabilities get immediate protective measures. If a deadline cannot be met, cause, remaining risk and temporary protection are documented. Supported runtimes are Python 3.14 and 3.13. Every push produces a software bill of materials (SBOM) in CycloneDX format.

**Architecture:** Layers, boundaries and all internet connections are described in the [security architecture](docs/security-architecture.md).

**Standards:** Design and review follow OWASP ASVS 5.0.0 (level 2) and BSI Grundschutz++. Every applicable requirement is assessed individually. Not all of them are met yet, and there is no certification.
