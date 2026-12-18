# Sicherheit · Security

## Schwachstelle vertraulich melden

Bitte melde Sicherheitsprobleme über [GitHub Security Advisories](https://github.com/Voyeger12/gaia-scanner/security/advisories/new).
Falls das Formular nicht verfügbar ist, nutze den [Kontakt im Verhaltenskodex](CODE_OF_CONDUCT.md) mit dem Betreff „Gaia Scanner Security“.
Bitte veröffentliche keine Details in Issues, Discussions oder Pull Requests, bis wir die Behebung abgestimmt haben.

Nenne die Version oder den Commit, Betriebssystem, betroffene Komponente, mögliche Auswirkungen und eine minimale Anleitung zur Reproduktion mit Testdaten. Entferne Zugangsdaten, lokale Pfade mit Benutzernamen und private Kataloginhalte aus Protokollen und Bildern.

Meldungen zum aktuellen Stand von `main`, zur öffentlichen Demo und zu veröffentlichten Argus-Paketen sind willkommen. Bitte gib bei älteren Versionen den genauen Tag an. Eine Rückportierung auf frühere Versionen ist nicht garantiert.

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
