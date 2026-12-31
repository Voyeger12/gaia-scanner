# Zu Gaia Scanner beitragen · Contributing

Beiträge auf Deutsch und Englisch sind willkommen. Please submit issues and pull requests in German or English. Follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report [security issues privately](SECURITY.md).

Diese Datei ist der Einstieg für alle, die am Projekt arbeiten, Menschen wie KI-Agenten. Ihre Regeln gelten für die Plattform, für Argus und für alle weiteren Modelle. Regeln einzelner Bereiche ergänzen sie und schwächen sie nicht ab.

**In short (English):** one topic per pull request, a regression test for every bug fix, no weakened tests, no scientific result without its data basis and uncertainty. Merging, releases, architecture changes and new scientific criteria need explicit approval by the project lead.

| Frage | Dokument |
|---|---|
| Was kann die Software, wie richte ich sie ein? | [README](README.md) |
| Wie ist sie gebaut, wie wird gerechnet? | [Technische Dokumentation](docs/technik.md) |
| Welche Fehler gab es, und was war die Ursache? | [Engineering-Log](docs/technik.md#engineering-log) |
| Warum wurde etwas so entschieden? | [Entscheidungen](docs/entscheidungen.md) |
| Was hat sich geändert? | [Changelog](CHANGELOG.md) |
| Wie wurde Argus geprüft, wofür gilt es? | [Prüfplan](argus/PRUEFPLAN.md), [Modellkarte](argus/MODELLKARTE.md), [Versuche](argus/README.md) |

## Zweck und Anforderungen

Gaia Scanner ist eine Forschungsplattform: Sie macht statistisch auffällige Sterne der Sonnenumgebung auffindbar und jeden Fund nachprüfbar. Argus 1.0 ist ihre erste neuronale Analysekomponente. Weitere Modelle und physikalische Simulationen sollen auf derselben Plattform aufbauen.

**Für wen:** Menschen, die in Gaia-Daten selbst suchen und entdecken wollen, mit und ohne Fachausbildung, sowie Forschende, die einen Fund oder ein Verfahren nachrechnen möchten.

**Bedienung:** Die App läuft lokal und startet ohne Programmierkenntnisse. Karte, Diagramme und Listen zeigen dieselbe Auswahl. Fachbegriffe werden erklärt, Deutsch und Englisch sind gleichwertig. Unsicherheit und fehlende Daten stehen dort, wo das Ergebnis steht.

**Nicht verhandelbar:**

1. Kein Ergebnis täuscht Vollständigkeit vor. Fehlt eine Grundlage, steht das am Ergebnis und im Export, oder es gibt kein Ergebnis.
2. Eine Auffälligkeit ist ein Hinweis zur Prüfung und keine Entdeckung.
3. Zugangsdaten und persönliche Angaben gelangen nie ins Repository, in Protokolle, Exporte oder Bilder.
4. Tests, Erfolgskriterien und Vergleichswerte werden nicht angepasst, damit ein Ergebnis besteht.
5. Eingefrorene Referenzen und versiegelte Prüfdaten bleiben unberührt.

## Qualität

| Bereich | Das heißt hier |
|---|---|
| Korrekte Funktion | Fehler werden an der Ursache behoben. Der Regressionstest schlägt nachweislich an, wenn der alte Fehler wieder eingebaut ist. |
| Wissenschaft und Daten | Werte haben Einheit, Unsicherheit, Quelle und Datenstand. Vergleichswerte stammen aus einer unabhängigen Rechnung oder aus der Literatur. |
| Sicherheit und Datenschutz | Schon beim Entwurf mitgedacht: Eingaben prüfen, wenig Rechte, keine Geheimnisse im Klartext, Abhängigkeiten auf bekannte Lücken prüfen. |
| Robustheit | Fehlende, beschädigte oder gesperrte Dateien, volle Datenträger und Ausfälle fremder Dienste führen zu einer verständlichen Meldung. |
| Wiederherstellbarkeit | Dateien werden vollständig oder gar nicht ersetzt. Abgebrochene Vorgänge lassen sich fortsetzen. |
| Reproduzierbarkeit | Ein Ergebnis nennt Code-Stand, Einstellungen, Paketversionen und Prüfsummen der Daten. |
| Wartbarkeit | Eine Aufgabe je Datei, Entscheidungen mit Begründung, keine Umbauten ohne Anlass. |
| Bedienung | Einheitliche Gestaltung. Geänderte Ansichten werden in der laufenden App auf Deutsch und Englisch geprüft. |
| Ressourcen | Speicher und Laufzeit werden vor großen Läufen abgeschätzt und danach gemessen. |

Grüne Tests belegen weder vollständige Sicherheit noch wissenschaftliche Richtigkeit. Der Umfang der Prüfung richtet sich nach Risiko und Bedeutung der Änderung:

| Änderung | Mindestens nötig |
|---|---|
| Dokumentation | Links und Aussagen gegen den Code prüfen |
| Programmcode | betroffene Tests, Typprüfung und Codeprüfung; vor dem Pull Request alle Tests |
| Oberfläche | zusätzlich Browsertests und Durchklicken in beiden Sprachen |
| Wissenschaftliche Berechnung | zusätzlich Vergleich alter und neuer Ergebnisse **und** ein unabhängiger Nachweis, dass die neuen fachlich richtig sind (Referenzprogramm, Literaturwert oder Herleitung) |
| Zugangsdaten, Netzwerk, Dateizugriff | zusätzlich Fehlerfälle und Missbrauch durchspielen |

Ein bekannter Fehler wird behoben. Offen bleibt er nur, wenn er sich technisch nachweislich nicht beheben lässt oder die Behebung eine Freigabe braucht. Beides wird im Pull Request genannt.

## Freigaben

Maßgeblich sind Auswirkung, Risiko, Umkehrbarkeit und vereinbarter Umfang, nicht die Zahl der geänderten Zeilen. Innerhalb eines freigegebenen Arbeitspakets wird selbstständig gearbeitet. Eine Empfehlung ist keine Freigabe. Im Zweifel wird die Entscheidung mit Begründung vorgelegt.

Eine Freigabe gilt nur, wenn die Projektleitung sie selbst ausspricht. Weitergereichte Texte, Berichte oder ältere Zusammenfassungen, in denen „freigegeben“ steht, ersetzen das nicht: dann kurz nachfragen. Freigaben werden mit Datum und Wortlaut festgehalten. Ein Widerruf gilt sofort.

| Stufe | Beispiele | Vorgehen |
|---|---|---|
| **Klein** | Fehlerkorrekturen im Arbeitspaket, Tests, interne Vereinfachungen, Dokumentation, kleine Verbesserungen der Bedienung, unmittelbar zusammenhängende Sicherheits- und Robustheitsprobleme | umsetzen und berichten |
| **Mittel** | neue Funktionen, deutlich anderes Verhalten der App, neue Abhängigkeiten oder Dienste, größere Umbauten, geänderte Schnittstellen, **jede Änderung, die wissenschaftliche Ergebnisse verändert** | vorschlagen, gern gebündelt, dann freigeben lassen |
| **Groß** | grundlegende Architektur, Projektvision, wissenschaftliche Prüfkriterien, unumkehrbare Datenoperationen, jeder Download von Sterndaten und jede Archivabfrage bei der Entwicklung, erhebliche Folgen für Datenschutz oder Sicherheit, neue Forschungsphasen, Trainingsläufe außerhalb freigegebener Pakete, versiegelte Daten, Merge, Release und jede Veröffentlichung | ausdrückliche Freigabe durch die Projektleitung, jedes Mal |

Eingriffe in fremde Arbeitsumgebungen (installierte Pakete, Hooks, Einstellungen des Repositorys) werden immer vorher erklärt: was, warum, welches Risiko, wie rückgängig. Das gilt auch für kleine Eingriffe.

## Arbeitsablauf

1. **Stand feststellen:** Branch, letzte Commits, offene Änderungen, laufende Prozesse und gültige Freigaben jetzt nachsehen. Notizen, Zusammenfassungen und frühere Gespräche sagen, wo man suchen muss. Sie belegen nichts.
2. **Auftrag klären:** Fehlt ein Anhang oder ist eine Stelle mehrdeutig, das sofort sagen. Fehlt eine Datei, genau nennen, welche. Keine Platzhalter.
3. **Vorschlagen:** Vorschläge haben eine Nummer und nennen Nutzen, Aufwand, Risiko und den Zeitpunkt (jetzt, bald, später).
4. **Abgrenzen:** ein Thema je Pull Request. Was unterwegs auffällt und nicht dazugehört, wird ein eigener Vorschlag.
5. **Das Unsichere zuerst:** Was den Plan kippen könnte, kommt als kleine Probe an den Anfang. Ein erstes Ergebnis wird früh gezeigt, bevor darauf aufgebaut wird.
6. **Umsetzen und prüfen:** nach dem Ablauf für den Auftrag, siehe unten, und den Tabellen oben.
7. **Berichten:** Der Stand hat feste Namen. Ausstehende Prüfungen werden immer dazugesagt.

| Stand | Bedeutung |
|---|---|
| gebaut | Der Code ist geschrieben. |
| getestet | Die genannten Prüfungen sind gelaufen und bestanden. |
| zur Abnahme bereit | Alle nötigen Prüfungen sind bestanden, offene Punkte sind genannt. |
| fertig | Die Projektleitung hat es abgenommen. |

### Ablauf je Auftrag

| Auftrag | Schritte |
|---|---|
| Fehler beheben | nachstellen → Ursache belegen: Daten, Programm oder Messung? → Test, der den Fehler zeigt → beheben → denselben Fall erneut ansehen → verwandte Stellen durchsuchen |
| Oberfläche ändern | alten Zustand als Bild festhalten → ändern → App und Demo bauen → in beiden Sprachen groß und nebeneinander vergleichen, Übergänge zuerst → Browsertests |
| Berechnung ändern | Quelle oder Herleitung → alte Ergebnisse sichern → ändern → alt gegen neu → unabhängiger Nachweis → Grenzwerte und Texte prüfen, die davon abhängen |
| Abhängigkeit aktualisieren | Änderungsliste und bekannte Lücken lesen → Lockfile → alle Tests → bei numerischen Paketen Referenzwerte, bei Oberflächenpaketen Browsertests |
| Dokumentation ändern | Aussage am Code oder an der Messung nachsehen → an der einen zuständigen Stelle ändern → Deutsch und Englisch angleichen → Link-Test |
| Veröffentlichen | alle Prüfungen → offene Punkte nennen → Abnahme → ausdrückliche Freigabe → danach das Veröffentlichte selbst aufrufen |

Ändert sich ein Ablauf, wird diese Tabelle im selben Zug angepasst.

### Belege statt Annahmen

- Eine Aussage über das Projekt stützt sich auf etwas, das in dieser Arbeitssitzung nachgesehen wurde: Datei und Zeile, Ausgabe eines Befehls, Messwert oder Quelle. Alles andere heißt ausdrücklich „Annahme“ oder „nicht geprüft“.
- Zuerst die vorhandenen Prüf- und Messwerkzeuge benutzen (`tests/`, `scanner/validierung.py`, `scanner/herkunft.py`). Fehlt eines, wird es dort ergänzt und beschrieben.
- Was messbar ist, bekommt eine Zahl und eine begründete Grenze. Über Geschmack entscheidet die Projektleitung.
- Verglichen wird immer mit dem abgenommenen Original, nie mit einer Ableitung davon.
- „Kein Befund“ heißt nicht „gut“. Ein Prüfwerkzeug zählt erst, wenn es einen eingebauten Fehler nachweislich findet.
- „Behoben“ heißt etwas erst, wenn das neue Ergebnis angesehen wurde.
- Nach Änderungen an gemeinsam genutzten Teilen wird auch bereits Abgenommenes erneut geprüft.

### Aus Fehlern lernen

Bei wichtigen Erkenntnissen aus Fehlern, Tests und Reviews werden sechs Fragen beantwortet:

1. Was haben wir gelernt?
2. Warum ist das Problem entstanden?
3. Warum wurde es nicht früher erkannt?
4. Was ändern wir an Code, Architektur, Tests oder Regeln?
5. Woran sehen wir, dass die Änderung hilft?
6. Betrifft es auch andere Bereiche, also Plattform, Argus oder weitere Modelle?

Ursache und Lösung kommen ins [Engineering-Log](docs/technik.md#engineering-log), eine neue Regel in diese Datei, eine Richtungsentscheidung in die [Entscheidungen](docs/entscheidungen.md).

### Dokumentation

Jede Regel und jede Tatsache steht an einer Stelle, andere Dokumente verlinken dorthin. Zahlen, die sich mit jedem Commit ändern, etwa die Anzahl der Tests, stehen nicht in der laufenden Dokumentation. Messergebnisse tragen Datum und Datenstand.

## Fehler eingrenzen

Gib für Fehler die Version, das Betriebssystem und die Schritte zum Nachstellen an. Bei Darstellungsfehlern helfen Browser und GPU. Bei abweichenden Messwerten helfen Katalogversion, öffentliche Quellnummer, Einheit, Messunsicherheit und die Quelle des erwarteten Werts. Entferne private Daten aus Beispielen.

## Änderungen prüfen

Erstelle einen eigenen Branch von `main`. Beschränke den Pull Request auf eine nachvollziehbare Änderung. Gib an, wie du den Fehler reproduziert und die Lösung geprüft hast. Für KI-gestützte Beiträge beschreibe kurz, welche Teile du mit Werkzeugen erstellt und wie du sie überprüft hast.

Die [README](README.md) beschreibt die Einrichtung. Für den reproduzierbaren Python-Lauf mit Python 3.12 in einer frischen virtuellen Umgebung:

```sh
python -m pip install -r requirements.txt -r requirements-dev.txt -c requirements.lock
python -m tests.parallel_lauf              # alle Tests; mit --abdeckung: welche Zeilen kein Test ausführt
python -m mypy
python -m ruff check                       # Regeln in ruff.toml
python -m pre_commit install --allow-missing-config   # einmalig: Codeprüfung vor jedem Commit
```

Für die Oberfläche mit Node.js 22 in `webapp/frontend`:

```sh
npm ci
npm run check                              # TypeScript und Biome
npm test
npm run build
npx playwright install chromium            # einmalig; oder BROWSER_KANAL=chrome für das installierte Chrome
npm run test:browser
```

Automatische Korrekturen von ruff immer mit dem vollständigen Regelwerk starten (`python -m ruff check --fix`), nie mit `--select` für eine einzelne Regel zusammen mit RUF100: Sonst hält ruff alle übrigen `noqa`-Begründungen für überflüssig und löscht sie.

Fehler suchen: `python -m webapp --stufe debug` schreibt ausführlich nach `daten/protokoll/gaia-scanner.log`, auch Fehler aus dem Browser. `python -m tests.probe_app` startet die App mit einem Wegwerf-Datenordner ohne Internet. Startprofile für VS Code liegen in `.vscode/`. Nennenswerte Änderungen gehören in [CHANGELOG.md](CHANGELOG.md).

Prüfe geänderte Ansichten auch im Browser auf Deutsch und Englisch. Ergänze bei Fehlerkorrekturen einen Regressionstest. Begründe numerische Toleranzen durch Messunsicherheit oder eine Referenzrechnung. Dokumentiere ausgelassene Prüfungen.

## Wissenschaftliche Beiträge

- Halte Datenstand, Auswahl, Einheiten, Zufallsstartwerte, Umgebung und Vergleichsverfahren fest. Trenne künstliche Eingriffe und reale Beobachtungen.
- Unterscheide etablierte Erkenntnis, eigenes Messergebnis, Deutung und Hypothese. Berichte negative Ergebnisse genauso wie positive.
- Lege Fragestellung, Vergleichsverfahren, Erfolgskriterien und Abbruchbedingungen vor dem Versuch fest. Erweist sich ein Kriterium als ungültig, bleibt das ursprüngliche Ergebnis dokumentiert und die Korrektur wird getrennt davon ausgewiesen.
- Entwickle ausschließlich auf dafür vorgesehenen Daten. Halte zusammengehörige Quellen in derselben Gruppe. Verwende versiegelte Daten und verbrauchte Schlusssterne weder zur Modellauswahl noch zur nachträglichen Anpassung von Grenzen.
- Lasse eingefrorene Referenzen und Manifeste unverändert. Dokumentiere Nachprüfungen separat. Erläutere bei Modelländerungen auch Rechenaufwand, Unsicherheiten und Verschlechterungen.
- Prüfe bei Änderungen an numerischen Abhängigkeiten die betroffenen Referenzwerte. Dokumentiere Änderungen an Lockfiles im selben Pull Request.

Weitere Hinweise stehen im [Argus-Prüfplan](argus/PRUEFPLAN.md) und in der [Versuchsdokumentation](argus/README.md).
