# Prüfplan für Argus 1.0

Festgelegt am 17.12.2026, vor dem endgültigen Training. Die Regeln stehen als Programm in `argus/schluss.py`; gilt dort etwas anderes als hier, zählt das Programm.

## Daten

- Katalog: Gaia DR4 bis 250 pc, 3 641 552 Sterne. Aufteilung: `argus/aufteilung.py`, Prüfsummen in `daten/argus1/aufteilung.json`.
- Fünf Sterngruppen mit je rund 675 100 Sternen. Je Gruppe zwei Netze, die nur aus den vier anderen lernen.
- 255 546 Schlusssterne. Sie und 10 259 Sterne mit gemeinsamer Infrarotquelle kommen in keinem Training und keiner Eichung vor.
- Sterne mit gemeinsamer Infrarotquelle, auch über Dritte, liegen immer im selben Teil.

## Training

Attention Pooling mit drei Kontextbausteinen, Muon, Lernrate 0,003 mit 5 % Aufwärmen und Cosinus, Stapel 2048, 30 Durchgänge, Messfehler, sechs Glockenkurven je Merkmal. Startwerte 1000 + 10 · Gruppe + Nummer.

## Beurteilung

- Geprüft wird genau das System, das die App später benutzt: ein festes Netzpaar je Stern, nie alle zehn Netze und nie das beste.
- Jeden Stern beurteilt genau ein Netzpaar, das weder ihn noch seine Verwandten kennt. Schlusssterne werden den fünf Paaren über ihre Nummer zugeteilt.
- Die Vorhersagen beider Netze eines Paares werden zu einer Verteilung gemischt. Die Staubfrage nutzt beide Auffälligkeitsmaße.
- Geeicht wird je Netzpaar an dessen eigener Sterngruppe, jeder Stern gegen alle übrigen. Budget: 0,1 % je Frage.
- Seltenheit: Abstand zum 20. Nachbarn auf der inneren Karte (32 Richtungen), Rang unter Sternen gleicher Messlage, geometrisches Mittel der Ränge beider Netze.

## Gültigkeitsbereich

Argus urteilt nur, wenn die Begleitwerte im gelernten Bereich liegen (0,01 bis 99,99 % der Lernsterne) und BP−RP sowie mindestens drei Infrarotfarben gemessen sind. Die Staubfrage braucht zusätzlich W3 oder W4, die Seltenheit mindestens 1 000 Sterne gleicher Messlage. Sonst lautet die Antwort „nicht beurteilbar“, weder „gewöhnlich“ noch „auffällig“. Der Bericht nennt den Anteil je Frage.

## Verbindliche Kriterien

| Kriterium | Grenze | Berechnung |
|---|---:|---|
| Treffer bei den neun künstlichen Aufgaben | mindestens 60 % | ungewichtetes Mittel; je Aufgabe die ersten 20 000 geeigneten Schlusssterne, Staub-, Infrarot- oder alle vier Fragen wie bisher |
| Meldungen insgesamt, vier Fragen | höchstens 0,5 % | beurteilbare Schlusssterne; der Wert für alle Schlusssterne steht daneben |
| Meldungen bei 30 % fehlenden Werten | höchstens 1,5 % | vier Fragen, 20 000 Sterne, auch nicht beurteilbare |
| Meldungen bei doppeltem Messfehler | höchstens 1,5 % | vier Fragen, 20 000 Sterne |
| ROC-Fläche bei Staubscheiben mit WISE-Überschuss | mindestens 0,95 | Cotten & Song (2016), Rang der Staubfrage gegen je 200 ähnliche gewöhnliche Schlusssterne |

Entscheidend ist der gemessene Wert. Der 95-%-Bereich wird mit angegeben; gezogen werden dafür ganze Verwandtschaften. Weniger als 30 echte Objekte gelten als nicht ausreichend beurteilbar. In der Schlussprüfung liegen 46 geeignete Staubscheiben.

Schlusssterne sind nicht vollständig klassifiziert. Der Anteil gemeldeter Schlusssterne ist darum eine Meldequote und enthält auch echte Auffälligkeiten. Sie begrenzt nach oben, wie viele Sterne der gesamten Population fälschlich gemeldet werden. Die False Positive Rate bezieht sich dagegen nur auf die tatsächlich gewöhnlichen Sterne, deren Zahl unbekannt ist; sie wird nicht angegeben.

Der Bericht nennt außerdem alle neun Aufgaben einzeln, je Sterngruppe, für jedes Netz allein, für das Paar und für das mehrstufige Verfahren. Liegt eine Aufgabe mehr als 10 Prozentpunkte unter dem Entwicklungswert, wird sie ausdrücklich genannt. Zum Vergleich lösen Entscheidungsbäume dieselben Aufgaben mit demselben Budget; sie lernen dieselben Sterne wie die Netze der ersten Sterngruppe und werden an dieser geeicht.

## Folgen

| Ergebnis | Folge |
|---|---|
| Alle Kriterien erfüllt | Argus 1.0 kommt vollständig in die App |
| Nur die Staubprüfung verfehlt oder nicht beurteilbar | kommt in die App, die Staubfrage ist dort sichtbar als experimentell gekennzeichnet |
| Nur der fünfte Blick verfehlt oder nicht beurteilbar | kommt in die App, die Seltenheit ist dort sichtbar als experimentell gekennzeichnet |
| Staubprüfung und fünfter Blick verfehlt | kommt in die App, beide sind sichtbar als experimentell gekennzeichnet |
| Treffer, Meldequote, fehlende Werte oder Messrauschen verfehlt | keine Veröffentlichung, erst die Ursache suchen |
| Leck oder Methodenfehler gefunden | die betroffene Prüfung ist ungültig, ihre Schlussfolgerungen ruhen |

Ein knapp verfehltes Kriterium ist verfehlt. Der 95-%-Bereich steht daneben, weil ein verfehlter Grenzwert bei wenigen Sternen nicht beweist, dass Argus darunter liegt.

## Ergänzende Ziele

| Ziel | Grenze |
|---|---:|
| Mehrstufige Bewertung, 5 % Weiterleitung | höchstens 1 Prozentpunkt weniger Treffer als das volle Paar |
| Alle fünf Fragen gemeinsam | höchstens 0,5 % Meldungen |
| Seltenheit: kataklysmische Veränderliche | ROC-Fläche mindestens 0,90 |
| Verwandte in Training und Prüfung | keine |

Unter den Schlusssternen gibt es zu wenige bekannte seltene Sterne. Die Seltenheit wird darum getrennt bestätigt, mit 90 kataklysmischen Veränderlichen und 16 heißen Unterzwergen aus den Sterngruppen (`argus/seltene_sterne.json`). Sie wurden bei der Wahl des Verfahrens nicht benutzt, sind mit keinem Entwicklungsstern verwandt, und es urteilt immer das Netzpaar der eigenen Sterngruppe, das weder sie noch ihre Verwandten kennt; das Programm prüft das für jeden dieser Sterne und bricht sonst ab. Verbindlich sind die Veränderlichen, denn 16 Unterzwerge sind zu wenige. Wird das Verfahren nach dieser Bestätigung noch geändert, verliert sie ihren Wert als unabhängige Prüfung.

## Ablauf

**Freigabe A: Training.** Die Schlusssterne bleiben unberührt.

1. `.venv-ki: python -m argus.endgueltig trainieren`, dann `bewerten`
2. `python -m argus.schluss baeume`
3. Generalprobe mit Ersatzsternen aus den Sterngruppen: `schluss vorbereiten ersatz`, `.venv-ki: endgueltig schluss ersatz`, `schluss auswerten ersatz`
4. `python -m argus.schluss seltenheit`
5. `python -m argus.schluss einfrieren`: Prüfsummen von Netzen, Eichung, Meldegrenzen, inneren Karten, Daten, Programm und diesem Plan

**Generalprobe nicht bestanden?** Verfehlt Argus bei Treffern, Meldequote, fehlenden Werten oder Messrauschen eine Grenze, gibt es keine Schlussprüfung, sondern zuerst eine Suche nach der Ursache. Programmfehler dürfen behoben und die Generalprobe wiederholt werden; beides wird dokumentiert. Die Entwicklungswerte von 64 bis 67 % sind eine Erwartung, die verbindliche Grenze ist 60 %.

**Freigabe B: einmalige Schlussprüfung**, nach gemeinsamer Auswertung der Generalprobe.

6. `python -m argus.schluss vorbereiten schluss FREIGABE-B`
7. `.venv-ki: python -m argus.endgueltig schluss schluss`
8. `python -m argus.schluss auswerten schluss`

Ohne eingefrorenen Stand, ohne Freigabe B oder nach der Änderung irgendeiner eingefrorenen Datei bricht das Programm ab. Die Bewertung der Schlusssterne läuft nur einmal. Der eingefrorene Stand bleibt die Referenz für Argus Research. Änderungen an Argus gehören danach in eine neue Version mit neuen Prüfsternen.

Nicht Teil der Schlussprüfung sind die Literaturfälle, die schon in der Entwicklung benutzt wurden: Dyson-Kandidaten, Weiße Zwerge mit Staubscheibe und Detektor-Treffer.

## Korrektur vom 17.12.2026, nach der ersten Generalprobe

**Fehler:** Das Prüfprogramm wertete die drei Verdunkelungs-Aufgaben nur mit der Frage „Licht“. Die Tabelle der Kriterien verlangt dafür alle vier Fragen wie in der Entwicklung; so entstanden auch die Entwicklungswerte und die Grenze von 60 %. Entdeckt wurde der Fehler erst, nachdem die Generalprobe die Grenze verfehlt hatte.

| Generalprobe, gleiche Modelle und gleiche Sterne | Treffer |
|---|---:|
| erste Auswertung, Verdunkelung nur mit „Licht“ | 59,64 % |
| nach der Korrektur, Verdunkelung mit allen vier Fragen | 65,12 % |

**Entscheidung:** Duncan hat die Angleichung des Programms an die Tabelle am 17.12.2026 in Kenntnis beider Werte freigegeben. Geändert wurde nur diese Zählung, für Argus und die Entscheidungsbäume gleich. Modelle, Eichung, Meldegrenzen, Aufgaben und Erfolgsgrenzen sind unverändert. Der Satz am Anfang, nach dem im Zweifel das Programm zählt, gilt für diesen Punkt nicht.

Jeder Bericht nennt beide Zählweisen. Die drei Verdunkelungs-Aufgaben stehen außerdem unter Vorbehalt: Die künstlich verdunkelten Sterne behalten ihre alte Messschärfe, und die Begleitwerte verraten einen Teil der absoluten Helligkeit. Wie stark das wirkt, ist noch nicht bestimmt.

## Veröffentlichung

Nach bestandener Prüfung und mit Duncans Zustimmung als versionierter GitHub-Release „Argus 1.0“: zehn Modellgewichte mit Konfiguration und Normalisierung, Merkmale und Verdeckungsplan, Eichung oder die nötigen Referenzstatistiken, Versionsangaben und SHA-256-Prüfsummen, Trainings- und Prüfbericht, Gültigkeitsbereich und bekannte Einschränkungen, Anleitung zur lokalen Nutzung, Lizenz der Gewichte und Herkunft der Daten.
