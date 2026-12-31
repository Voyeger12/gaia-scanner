# Änderungen

Alle nennenswerten Änderungen an Gaia Scanner. Aufbau nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/).

## Unveröffentlicht

### Sicherheit
- Das Passwort für das Gaia-Archiv wird nie mehr im Klartext gespeichert: Windows verschlüsselt es (DPAPI), unter Linux und macOS liegt es im Schlüsselbund des Systems. Eine vorhandene Klartextdatei wird nach der nächsten erfolgreichen Anmeldung umgestellt.
- Ungültige Anfragen werden mit 422 beantwortet und die Eingabe nicht mehr zurückgeschickt.
- Der Archiv-Benutzername steht nicht mehr im Protokoll.
- GitHub prüft alle festgelegten Python-Pakete auf bekannte Lücken und ob die gebauten Dateien genau dem Quelltext entsprechen.

### Behoben
- Unter Windows konnte das Lesen einer Kachel scheitern, während ein Download sie ersetzte.
- Eine einzige beschädigte Datei ließ Karte und Status leer. Sie wird jetzt ausgelassen und angezeigt.
- Die Online-Demo lud mit der aktuellen Oberfläche keine Sterne.
- Gleichzeitige Exporte überschritten die Zeitgrenze.

### Geändert
- Abstand der Sonne zum Milchstraßenzentrum: 8275 pc (GRAVITY Collaboration 2021) statt 8178 pc.
- Three.js 0.188, Vite 8.4.6, TypeScript 7.1.2.

### Neu
- Protokolldatei `daten/protokoll/gaia-scanner.log`; mit `python -m webapp --stufe debug` ausführlich.
- Unerwartete Fehler im Browser werden angezeigt und ins Protokoll geschrieben.
- Dauer jeder Anfrage in den Entwicklerwerkzeugen des Browsers (`Server-Timing`).
- Für die Entwicklung: Browsertests, Messung der Testabdeckung, strengere Codeprüfung, Prüfung vor Commits, Editor-Einstellungen.

## Argus 1.0 – 2026-12-17

Erste veröffentlichte Fassung des neuronalen Netzes Argus mit Modellkarte und Referenzpaket: [Release](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0).
