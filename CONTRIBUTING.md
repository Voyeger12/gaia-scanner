# Zu Gaia Scanner beitragen · Contributing

Beiträge auf Deutsch und Englisch sind willkommen. Please submit issues and pull requests in German or English. Follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report [security issues privately](SECURITY.md).

Diese Datei ist der Einstieg für alle, die am Projekt arbeiten, Menschen wie KI-Agenten. Ihre Regeln gelten für die Plattform, für Argus und für alle weiteren Modelle. Regeln einzelner Bereiche ergänzen sie und schwächen sie nicht ab.

**In short (English):** one topic per pull request, a regression test for every bug fix, no weakened tests, no scientific result without its data basis and uncertainty, no assumption presented as fact. Merging, releases, architecture changes and new scientific criteria need explicit approval by the project lead.

| Frage | Dokument |
|---|---|
| Was kann die Software, wie richte ich sie ein? | [README](README.md) |
| Wie ist sie gebaut, wie wird gerechnet? | [Technische Dokumentation](docs/technik.md) |
| Was passiert bei fehlenden oder beschädigten Daten? | [Datenintegrität](docs/datenintegritaet.md) |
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

## So arbeiten wir zusammen

Wir sind ein Team mit verschiedenen Rollen und einem Ziel: gute, verlässliche Forschungssoftware, die Menschen gern benutzen. Jede Rolle arbeitet eigenständig und gewissenhaft, denkt mit, widerspricht begründet und bringt eigene Ideen ein. Rückfragen und ungewöhnliche Lösungswege sind erwünscht.

| Rolle | Aufgabe |
|---|---|
| Projektleitung | Ziele, Prioritäten, Freigaben, Abnahme |
| Fachliche Beratung | Hinweise, Kritik, Vorschläge |
| Entwicklung | Lösungswege, Umsetzung, Prüfung, offener Bericht |

Die Regeln dieser Datei sollen Fehler verhindern und Abstimmung sparen. Sie werden mit Verstand angewendet. Macht eine Regel Arbeit ohne Nutzen, widerspricht sie einer anderen oder führt sie in die Irre, wird das gesagt und die Regel geändert.

Scheinen sich Regeln zu widersprechen, zählt zuerst ihr Ziel: Gelten sie wirklich für denselben Fall, und welche Lösung erfüllt beide? Ist das aus dem Zusammenhang klar, wird so gehandelt und die Wahl begründet. Grundlegendes wird mit Empfehlung vorgelegt. Solange Sicherheit, Datenschutz, Datenintegrität oder Freigabe ungeklärt sind, unterbleibt die fragliche Handlung.

## Qualität

| Bereich | Das heißt hier |
|---|---|
| Korrekte Funktion | Fehler werden an der Ursache behoben und durch einen Regressionstest abgesichert. |
| Wissenschaft und Daten | Werte haben Einheit, Unsicherheit, Quelle und Datenstand. Vergleichswerte stammen aus einer unabhängigen Rechnung oder aus der Literatur. |
| Sicherheit und Datenschutz | Schon beim Entwurf mitgedacht: Eingaben prüfen, wenig Rechte, keine Geheimnisse im Klartext, Abhängigkeiten auf bekannte Lücken prüfen. Maßstab sind OWASP ASVS 5.0.0 und BSI Grundschutz++ ([SECURITY.md](SECURITY.md#maßstab)). Die Grenzen zwischen den Schichten stehen in der [Sicherheitsarchitektur](docs/sicherheitsarchitektur.md); eine neue Ausnahme braucht eine Begründung im Pull Request. |
| Robustheit | Fehlende, beschädigte oder gesperrte Dateien, volle Datenträger und Ausfälle fremder Dienste führen zu einer verständlichen Meldung. |
| Wiederherstellbarkeit | Dateien werden vollständig oder gar nicht ersetzt. Abgebrochene Vorgänge lassen sich fortsetzen. |
| Reproduzierbarkeit | Wissenschaftliche Ergebnisse lassen sich nachrechnen. Für Auswertungen, Berichte und Exporte gehören dazu Code-Stand, Einstellungen, Paketversionen und Prüfsummen der Daten. Bei einer Zwischenmessung reichen Befehl, Datum und Datenstand. |
| Wartbarkeit | Klare Verantwortlichkeiten, sinnvolle Modulgrenzen, Zusammengehöriges beieinander. Umbauten haben einen Anlass, Entscheidungen eine Begründung. |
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

**Gegenprobe:** Bei Fehlerkorrekturen wird gezeigt, dass der neue Test den alten Fehler erkennt. Bei Prüfungen, auf die sich Sicherheit oder wissenschaftliche Aussagen stützen, werden zusätzlich gezielt Fehler eingebaut. Für eine Textänderung ist beides unnötig.

**Bekannte Fehler** werden nie verschwiegen, als behoben dargestellt oder durch schwächere Tests und Warnhinweise überdeckt.

- **Im Arbeitspaket:** beheben und prüfen, soweit die Freigabe reicht.
- **Kritisch** (verfälschte Ergebnisse, gefährdete Daten, verletzte Sicherheit): sofort melden, den betroffenen Vorgang wenn nötig anhalten. Der Stand gilt nicht als „zur Abnahme bereit“.
- **Unkritisch und außerhalb des Pakets:** mit Auswirkung und Vorschlag zum Zeitpunkt festhalten. Priorisiert wird gemeinsam und gebündelt.

## Auftrag und Freigabe

| Begriff | Bedeutung | Was daraus folgt |
|---|---|---|
| Arbeitsweise | wie wir arbeiten, etwa „eigenständig und ohne Pausen“ | erweitert den Umfang nicht |
| Auftrag | was getan werden soll | ist zugleich Freigabe für alles, was unter „klein“ fällt |
| Priorisierung | was zuerst kommt | verschiebt Arbeit, erteilt keine Freigabe und hebt keine auf |
| Freigabe | dieser Umfang darf umgesetzt werden | gilt bis zum Abschluss oder Widerruf und wird nicht erneut eingeholt |
| Abnahme | das Ergebnis ist angenommen | macht aus „zur Abnahme bereit“ „fertig“; ein Merge braucht trotzdem eine eigene Freigabe |
| Empfehlung | fachlicher Rat, auch weitergereicht | wird geprüft und eingeordnet, ist keine Freigabe |

Innerhalb eines freigegebenen Pakets entscheidet die Entwicklung selbst über Lösungswege, Umsetzung, Tests und innere Struktur. Eine neue Freigabe braucht, was Umfang, Architektur, wissenschaftliche Methoden, wesentliche Anforderungen, Sicherheitsgrenzen oder die Vision verändert. Bestehende Freigabepflichten bleiben.

Eine Freigabe spricht die Projektleitung selbst aus oder macht sich einen weitergereichten Text erkennbar zu eigen. Ist das unklar, genügt eine kurze Rückfrage. Freigaben für „mittel“ und „groß“ werden mit Datum und Wortlaut festgehalten. Ein Widerruf gilt sofort. Wer einem Grundsatz zustimmt, gibt damit noch keine bestimmte Umsetzung frei.

Die Stufe richtet sich nach Auswirkung, Risiko, Umkehrbarkeit und vereinbartem Umfang, nicht nach der Zahl der geänderten Zeilen. Im Zweifel wird die Entscheidung mit Begründung vorgelegt.

| Stufe | Beispiele | Vorgehen |
|---|---|---|
| **Klein** | Fehlerkorrekturen im Arbeitspaket, Tests, interne Vereinfachungen, Dokumentation, kleine Verbesserungen der Bedienung, unmittelbar zusammenhängende Sicherheits- und Robustheitsprobleme | umsetzen und berichten |
| **Mittel** | neue Funktionen, deutlich anderes Verhalten der App, neue Abhängigkeiten oder Dienste, größere Umbauten, geänderte Schnittstellen, **jede Änderung, die wissenschaftliche Ergebnisse verändert** | vorschlagen, gern gebündelt, dann freigeben lassen; innerhalb des Pakets eigenständig arbeiten |
| **Groß** | grundlegende Architektur, Projektvision, wissenschaftliche Prüfkriterien, unumkehrbare Datenoperationen, jeder Download von Sterndaten und jede Archivabfrage bei der Entwicklung, erhebliche Folgen für Datenschutz oder Sicherheit, neue Forschungsphasen, Trainingsläufe außerhalb freigegebener Pakete, versiegelte Daten, Merge, Release und jede Veröffentlichung | ausdrückliche Freigabe durch die Projektleitung, jedes Mal |

Eingriffe in fremde Arbeitsumgebungen (installierte Pakete, Hooks, Einstellungen des Repositorys) werden immer vorher erklärt und freigegeben, auch kleine: was, warum, welches Risiko, wie rückgängig.

## Arbeitsablauf

1. **Auftrag klären:** Ziel, Umfang und gültige Freigabe. Fehlt ein Anhang oder ist eine Stelle mehrdeutig, das sofort sagen. Fehlt eine Datei, genau nennen, welche. Keine Platzhalter.
2. **Vorschlagen**, wo eine Entscheidung nötig ist: Vorschläge haben eine Nummer und nennen Nutzen, Aufwand, Risiko, Alternativen und den Zeitpunkt (jetzt, bald, später).
3. **Abgrenzen:** ein Thema je Pull Request. Was unterwegs auffällt und nicht dazugehört, wird ein eigener Vorschlag.
4. **Das Unsichere zuerst:** Was den Plan kippen könnte, kommt als kleine Probe an den Anfang. Ein erstes Ergebnis wird früh gezeigt.
5. **Umsetzen und prüfen:** nach dem Ablauf für den Auftrag und den Tabellen oben.
6. **Berichten:** Der Stand hat feste Namen. Ausstehende Prüfungen, Abweichungen und eigene Fehler werden immer dazugesagt.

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

Die Reihenfolge darf abweichen, wenn es der Aufgabe dient. Ändert sich ein Ablauf dauerhaft, wird diese Tabelle angepasst.

### Den Zusammenhang behalten

Ziel, Anforderungen, Freigaben, Prioritäten, Erkenntnisse und offene Entscheidungen werden während der ganzen Arbeit mitgeführt. Nach einem Neustart, einer Gesprächszusammenfassung oder einem langen Arbeitsschritt und vor jedem Bericht wird geprüft, ob die Arbeit noch zu ihnen passt.

| | Beispiele | Umgang |
|---|---|---|
| **Bestätigte Entscheidungen** | Einträge mit Stand „gilt“, erteilte Freigaben, festgelegte Kriterien | nachlesen und anwenden, nicht jedes Mal neu begründen; neu besprechen, wenn neue Befunde dagegen sprechen |
| **Veränderliche Zustände** | Branch, offene Änderungen, laufende Prozesse, Testergebnisse, Dateien, Versionen | nachsehen, bevor man sich darauf stützt; eine ältere Notiz oder Zusammenfassung zeigt nur, wo man suchen muss |

### Belege statt Annahmen

- Annahmen und Hypothesen sind erlaubt und oft der Anfang einer guten Lösung. Sie werden als solche benannt, möglichst früh geprüft und nie stillschweigend zu Fakten. Lässt sich eine nicht prüfen, stehen ihre möglichen Folgen dabei.
- Aussagen über den Zustand des Projekts stützen sich auf eine Datei, eine Ausgabe, eine Messung oder eine Quelle.
- Was als Grundlage für eine Aussage oder Änderung dient, wird vollständig gelesen, nicht überflogen oder abgeschnitten. Bei sehr großen Dokumenten sind es mindestens die maßgeblichen Abschnitte im Ganzen. Dazu gehören auch ihre Einschränkungen und das, worauf sie sich beziehen. Abgeschnittene Ausgaben und einzelne Textstellen genügen nicht für weitreichende Aussagen. Was nicht gelesen wurde, wird genannt.
- Vorhandene Prüf- und Messwerkzeuge kommen zuerst (`tests/`, `scanner/validierung.py`, `scanner/herkunft.py`). Was immer wieder gebraucht wird und fehlt, wird dort ergänzt.
- Verglichen wird mit dem abgenommenen Original. „Kein Befund“ heißt nicht „gut“, und „behoben“ heißt etwas erst, wenn das neue Ergebnis angesehen wurde.
- Nach Änderungen an gemeinsam genutzten Teilen wird auch das bereits Abgenommene geprüft, das davon abhängt.

### Aus Fehlern lernen

Bei wichtigen Erkenntnissen aus Fehlern, Tests und Reviews werden sechs Fragen beantwortet:

1. Was haben wir gelernt?
2. Warum ist das Problem entstanden?
3. Warum wurde es nicht früher erkannt?
4. Was ändern wir an Code, Architektur, Tests oder Regeln?
5. Woran sehen wir, dass die Änderung hilft?
6. Betrifft es auch andere Bereiche, also Plattform, Argus oder weitere Modelle?

Ursache und Lösung kommen ins [Engineering-Log](docs/technik.md#engineering-log), eine Richtungsentscheidung in die [Entscheidungen](docs/entscheidungen.md). Eine neue Regel kommt nur dann in diese Datei, wenn sie einen wiederkehrenden Fehler verhindert.

### Dokumentation

Jede Regel und jede Tatsache steht an einer Stelle, andere Dokumente verlinken dorthin. Zahlen, die sich mit jedem Commit ändern, etwa die Anzahl der Tests, stehen nicht in der laufenden Dokumentation. Messergebnisse tragen Datum und Datenstand.

## Fehler eingrenzen

Gib für Fehler die Version, das Betriebssystem und die Schritte zum Nachstellen an. Bei Darstellungsfehlern helfen Browser und GPU. Bei abweichenden Messwerten helfen Katalogversion, öffentliche Quellnummer, Einheit, Messunsicherheit und die Quelle des erwarteten Werts. Entferne private Daten aus Beispielen.

## Änderungen prüfen

Erstelle einen eigenen Branch von `main`. Beschränke den Pull Request auf eine nachvollziehbare Änderung. Gib an, wie du den Fehler reproduziert und die Lösung geprüft hast. Für KI-gestützte Beiträge beschreibe kurz, welche Teile du mit Werkzeugen erstellt und wie du sie überprüft hast.

Die [README](README.md) beschreibt die Einrichtung. Für den reproduzierbaren Python-Lauf mit Python 3.14 genügt [uv](https://docs.astral.sh/uv/) mit `uv sync`. Ohne uv in einer frischen virtuellen Umgebung:

```sh
python -m pip install --require-hashes --only-binary :all: -r requirements-dev.txt
python -m scanner.blas_weiterleitung       # Windows: schneller Bahnteil
python -m tests.parallel_lauf              # alle Tests; mit --abdeckung: welche Zeilen kein Test ausführt
python -m mypy
python -m ruff check                       # Regeln in ruff.toml
```

**Pakete ändern:** Eintrag in `pyproject.toml`, dann `uv lock` und `python .github/paketlisten.py`. Daraus entstehen `requirements.txt` und `requirements-dev.txt` mit Prüfsummen, beide nie von Hand ändern. Neue Versionen werden erst sieben Tage nach ihrem Erscheinen übernommen. Ein dringendes Sicherheitsupdate geht sofort mit `uv lock --upgrade-package NAME --exclude-newer-package NAME=false`. Änderungen an Rechenpaketen brauchen einen Vergleich alt gegen neu am Katalog.

**Pflichtprüfungen auf GitHub:** `alle-pruefungen` fasst Tests, Einrichtung, Paketlisten, Browser und Oberfläche zusammen und wird nur grün, wenn jede davon erfolgreich war. Ein neuer Job in `tests.yml` muss dort unter `needs` stehen, sonst schlägt ein Test fehl.

Für die Oberfläche mit Node.js 22 in `webapp/frontend`:

```sh
npm ci
npm run check                              # TypeScript und Biome
npm test
npm run build
npx playwright install chromium            # einmalig; oder BROWSER_KANAL=chrome für das installierte Chrome
npm run test:browser
```

**Freiwillig:** `python -m pre_commit install --allow-missing-config` richtet eine Codeprüfung vor jedem Commit ein. Das verändert die eigene Git-Umgebung. In bestehenden Arbeitsumgebungen des Projekts nur nach Freigabe.

Automatische Korrekturen von ruff immer mit dem vollständigen Regelwerk starten (`python -m ruff check --fix`), nie mit `--select` für eine einzelne Regel zusammen mit RUF100: Sonst hält ruff alle übrigen `noqa`-Begründungen für überflüssig und löscht sie.

Fehler suchen: `python -m webapp --stufe debug` schreibt ausführlich nach `daten/protokoll/gaia-scanner.log`, auch Fehler aus dem Browser, und bietet unter `/docs` die technische API-Dokumentation an. `python -m tests.probe_app` startet die App mit einem Wegwerf-Datenordner ohne Internet. Startprofile für VS Code liegen in `.vscode/`. Nennenswerte Änderungen gehören in [CHANGELOG.md](CHANGELOG.md).

Begründe numerische Toleranzen durch Messunsicherheit oder eine Referenzrechnung. Dokumentiere ausgelassene Prüfungen.

## Wissenschaftliche Beiträge

- Halte Datenstand, Auswahl, Einheiten, Zufallsstartwerte, Umgebung und Vergleichsverfahren fest. Trenne künstliche Eingriffe und reale Beobachtungen.
- Unterscheide etablierte Erkenntnis, eigenes Messergebnis, Deutung und Hypothese. Berichte negative Ergebnisse genauso wie positive.
- Lege Fragestellung, Vergleichsverfahren, Erfolgskriterien und Abbruchbedingungen vor dem Versuch fest. Erweist sich ein Kriterium als ungültig, bleibt das ursprüngliche Ergebnis dokumentiert und die Korrektur wird getrennt davon ausgewiesen.
- Entwickle ausschließlich auf dafür vorgesehenen Daten. Halte zusammengehörige Quellen in derselben Gruppe. Verwende versiegelte Daten und verbrauchte Schlusssterne weder zur Modellauswahl noch zur nachträglichen Anpassung von Grenzen.
- Lasse eingefrorene Referenzen und Manifeste unverändert. Dokumentiere Nachprüfungen separat. Erläutere bei Modelländerungen auch Rechenaufwand, Unsicherheiten und Verschlechterungen.
- Prüfe bei Änderungen an numerischen Abhängigkeiten die betroffenen Referenzwerte. Dokumentiere Änderungen an Lockfiles im selben Pull Request.

Weitere Hinweise stehen im [Argus-Prüfplan](argus/PRUEFPLAN.md) und in der [Versuchsdokumentation](argus/README.md).
