# Änderungen

Alle nennenswerten Änderungen an Gaia Scanner. Aufbau nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/).

## Unveröffentlicht

### Sicherheit
- Alle Abrufe aus dem Internet laufen durch eine gemeinsame Stelle: nur bekannte Server, nur HTTPS auch nach Umleitungen, feste Grenzen für Größe, Entpacken und Zeit. Das gilt auch für die Anmeldung beim Gaia-Archiv.
- Keine Bibliothek kann sich mehr unbemerkt mit anderen Servern verbinden.
- Die [Sicherheitsarchitektur](docs/sicherheitsarchitektur.md) beschreibt Schichten, Grenzen und alle Verbindungen. Tests prüfen sie am gesamten Quelltext.
- Die technische API-Dokumentation (`/docs`, `/redoc`, `/openapi.json`) lädt Skripte von einem fremden Server. Es gibt sie nur noch mit `--stufe debug`.
- Der Export der Prüfliste enthält keine ausführbaren Formeln mehr: Notizen und Namen, die mit `=`, `+`, `-` oder `@` beginnen, bekommen ein Hochkomma vorangestellt.
- Text aus fremden Quellen kann im Protokoll keine eigenen Zeilen vortäuschen, Steuerzeichen werden sichtbar gemacht.
- Gaia Scanner läuft mit Python 3.14 (3.13 geht auch) und einem OpenSSL, das Sicherheitsupdates bekommt. **Ältere Python-Versionen werden nicht mehr unterstützt.** Die App warnt, wenn Python oder OpenSSL nicht mehr versorgt werden.
- Jedes Paket muss unter Windows, macOS und Linux zu seiner Prüfsumme passen. Beim Installieren läuft kein fremder Code.
- [SECURITY.md](SECURITY.md) nennt Ziele für Sicherheitsupdates, GitHub erzeugt eine Bestandsliste (SBOM).
- [SECURITY.md](SECURITY.md) beschreibt Angriffswege, Schutz und Grenzen.
- Das Passwort für das Gaia-Archiv wird nie mehr im Klartext gespeichert: Windows verschlüsselt es (DPAPI), unter Linux und macOS liegt es im Schlüsselbund des Systems. Eine vorhandene Klartextdatei wird nach der nächsten erfolgreichen Anmeldung umgestellt.
- Ungültige Anfragen werden mit 422 beantwortet und die Eingabe nicht mehr zurückgeschickt.
- Der Archiv-Benutzername steht nicht mehr im Protokoll.
- GitHub prüft alle festgelegten Python-Pakete auf bekannte Lücken und ob die gebauten Dateien genau dem Quelltext entsprechen.

### Behoben
- Eine falsche Längenangabe in der Staubkarten-Datei führte beim Laden in eine Endlosschleife.
- Doppelsterne: Berichtigungen der ESA zu Gaia DR4 übernommen. In der Sonnenumgebung ändern sich 36 Sterne: vertauschte Massen, unhaltbare Begleitermassen und zurückgezogene Bahnen. Markierungen ändern sich erst mit der nächsten Auswertung.
- 79 Sterne ohne Farbe hatten eine falsche Helligkeit G, im Extremfall um 5,8 Größenklassen. Sie ist nach Angabe der ESA ersetzt.
- Nach einer abgebrochenen Einrichtung hielt der nächste Start die halbe Python-Umgebung für fertig. Jetzt entsteht die neue daneben und ersetzt die alte erst nach einer Prüfung.
- Nach einem Update fehlten neue Pakete, weil nur der allererste Start sie installierte. Jeder Start gleicht sie jetzt ab.
- Unter Windows konnte das Lesen einer Kachel scheitern, während ein Download sie ersetzte.
- Eine einzige beschädigte Datei ließ Karte und Status leer. Sie wird jetzt ausgelassen, und jedes betroffene Ergebnis nennt die Lücke.
- Ein ausgefallener Detektor stand im Bericht als „0 Treffer“. Dort steht jetzt „ausgefallen“.
- Bei vollem Datenträger lud der Download weiter und verwarf jede Kachel. Er hält jetzt an.
- Die Online-Demo lud mit der aktuellen Oberfläche keine Sterne.
- Gleichzeitige Exporte überschritten die Zeitgrenze.
- Die Wahrscheinlichkeiten von Schnellläufern, Mitbewegern und gebundenen Paaren schwankten von Mal zu Mal, bei Schnellläufern um bis zu 0,08. Sie sind jetzt bei gleichen Daten immer gleich und sechs- bis zehnmal genauer ([Technik](docs/technik.md)).
- Ein Stern mit widersprüchlichen Messfehler-Korrelationen beeinflusste die Wahrscheinlichkeit anderer Sterne.

### Geändert
- Windows: Schnelle Bahnen brauchen Intels MKL nicht mehr, sondern nutzen das quelloffene OpenBLAS aus SciPy. Das spart rund 600 MB.
- Entwicklerwerkzeuge werden nicht mehr bei Anwendern installiert.
- Lichtkurven: Die Messfehler enthalten jetzt den Zusatzfehler der ESA. Die Schwelle für „dauernd veränderlich“ ist dafür neu geeicht (2-fach statt 5-fach), Plan und Ergebnis stehen in [docs/eichung_lichtkurven.md](docs/eichung_lichtkurven.md).
- Abstand der Sonne zum Milchstraßenzentrum: 8275 pc (GRAVITY Collaboration 2021) statt 8178 pc.
- Three.js 0.188, Vite 8.4.6, TypeScript 7.1.2.

### Neu
- Jedes Ergebnis und jeder Export nennt seine Datengrundlage: vollständig, unvollständig mit Ursache und Auswirkung, oder nicht auswertbar ([Datenintegrität](docs/datenintegritaet.md)).
- Eine beschädigte Auswertung wird einmal aus den lokalen Daten neu gerechnet.
- Protokolldatei `daten/protokoll/gaia-scanner.log`; mit `python -m webapp --stufe debug` ausführlich.
- Unerwartete Fehler im Browser werden angezeigt und ins Protokoll geschrieben.
- Dauer jeder Anfrage in den Entwicklerwerkzeugen des Browsers (`Server-Timing`).
- Für die Entwicklung: Browsertests, Messung der Testabdeckung, strengere Codeprüfung, Prüfung vor Commits, Editor-Einstellungen.

## Argus 1.0 – 2026-12-17

Erste veröffentlichte Fassung des neuronalen Netzes Argus mit Modellkarte und Referenzpaket: [Release](https://github.com/Voyeger12/gaia-scanner/releases/tag/argus-1.0).
