# Argus 1.0: Modellkarte

Argus findet Sterne, deren Messwerte nicht zueinander passen, und nennt den Wert, der abweicht. Grundlage sind Gaia DR4, 2MASS und AllWISE.

## Dateien

| Paket | Inhalt | Wofür |
|---|---|---|
| `argus-1.0-app.zip` | Urteile für 3 641 552 Sterne, Gewichte ohne PyTorch, innere Sternkarte, Prüfsummen | Argus in der App benutzen |
| `argus-1.0-referenz.zip` | zehn Netze (PyTorch), Eichung der fünf Netzpaare, Aufteilung der Sterne, Berichte, Prüfsummen | nachrechnen, weiterforschen |
| `SHA256SUMS.txt` | Prüfsummen der beiden Pakete | Download kontrollieren |

## In der App benutzen

1. Gaia Scanner installieren und Gaia DR4 laden (siehe README).
2. `argus-1.0-app.zip` in den Ordner `daten/` entpacken. Danach gibt es `daten/argus_app/meta.json`.
3. App neu starten. Der Reiter **Argus** zeigt die Ranglisten, die Infotafel jedes Sterns sein Urteil.

Grafikkarte und PyTorch werden nicht gebraucht.

## Nachrechnen

1. Den eingefrorenen Programmstand `ea392f1` auschecken (Tag `argus-1.0-eingefroren`).
2. Umgebung nach `argus/requirements.txt` einrichten.
3. `argus-1.0-referenz.zip` nach `daten/argus1/` entpacken. Die Messwerte der Sterne erzeugt `argus/aufteilung.py` aus dem Katalog der App.

`netz_argus1_g3a.pt` ist das erste Netz der vierten Sterngruppe. Jede Datei enthält Gewichte, Maßstab der Eingaben (`mitte`, `breite`), Rezept und Herkunft. Die Merkmale und der Plan, welche Werte gemeinsam verdeckt werden, stehen in `argus/merkmale.py`.

## Aufbau

Zehn Transformer mit je 917 482 Parametern, zwei je Sterngruppe. Jedes Netz hat aus vier von fünf Gruppen gelernt (2,7 Millionen Sterne, 30 Durchgänge). Einen Stern beurteilt immer das Paar, das weder ihn noch Sterne mit gemeinsamer Infrarotquelle kennt.

## Gültigkeitsbereich

- Entfernung bis 250 pc, Parallaxe/Fehler über 10
- BP−RP und mindestens drei Infrarotfarben gemessen, für die Staubfrage zusätzlich W3 oder W4
- Begleitwerte zwischen 0,01 und 99,99 % der Lernsterne

Außerhalb lautet die Antwort „nicht beurteilbar“. Das betrifft 305 745 von 3 641 552 Sternen; die Staubfrage beantwortet Argus für 1 950 170.

## Ergebnisse der Schlussprüfung

Einmalig am 17.12.2026 an 255 546 Sternen, die kein Netz gelernt hat. Alle vorab festgelegten Kriterien sind erfüllt.

| Kriterium | Ergebnis (95-%-Bereich) | Grenze |
|---|---:|---:|
| Treffer, Mittel der neun künstlichen Aufgaben | 64,9 % (64,6 bis 65,2 %) | mindestens 60 % |
| Meldungen, vier Fragen | 0,385 % | höchstens 0,5 % |
| Meldungen bei 30 % fehlenden Werten | 0,33 % | höchstens 1,5 % |
| Meldungen bei doppeltem Messfehler | 0,82 % | höchstens 1,5 % |
| ROC-Fläche, 47 bekannte Staubscheiben | 0,975 (0,958 bis 0,988) | mindestens 0,95 |
| ROC-Fläche, 90 kataklysmische Veränderliche | 0,909 (0,855 bis 0,955) | mindestens 0,90 |

Entscheidungsbäume erreichen bei denselben neun Aufgaben 41,3 %.

## Bekannte Einschränkungen

- **Sichtbares Licht:** Argus erkennt ungewöhnliche Farben. Ob ein Stern für seine Farbe zu schwach oder zu hell ist, beurteilt er nur unzuverlässig, weil er die Entfernung aus der Messschärfe der Parallaxe erschließen kann. Mit realistischer Messschärfe findet die Frage „Licht“ allein 27 statt 61 % der um 1 mag verdunkelten Sterne.
- **Zählweise:** Bei den drei Verdunkelungs-Aufgaben zählt eine Meldung aus irgendeiner der vier Fragen, wie im Prüfplan beschrieben. Das Programm zählte zuerst nur „Licht“ und wurde nach der verfehlten ersten Generalprobe berichtigt. Nach der alten Zählung läge die Schlussprüfung bei 59,4 % und damit unter der Grenze. Ohne diese drei Aufgaben beträgt das Mittel 60,4 %.
- **Staub:** Eine Meldung heißt, dass W3 oder W4 nicht passt. Häufige Gründe sind Hintergrundgalaxien und Bildstörungen. 675 von 3 436 gemeldeten Sternen sind dort schwächer statt heller.
- **Meldequote:** Sie enthält echte Auffälligkeiten und ist keine Fehlalarmquote.
- **Kleine Überschüsse** (0,2 mag in allen WISE-Bändern) findet Argus bei 29 % der Sterne, ungewöhnliches Tempo selten.
- **Rechengenauigkeit:** Die Urteile stammen von einer Radeon RX 9070 XT. Gegen die genaue Rechnung mit 64 Bit ändern sich höchstens 5 von 150 000 Meldungen.

## Lizenz und Herkunft der Daten

Programm und Gewichte: MIT-Lizenz.

- **Gaia DR4:** ESA/Gaia/DPAC. Dieses Werk benutzt Daten der ESA-Mission Gaia (https://www.cosmos.esa.int/gaia), verarbeitet vom Gaia Data Processing and Analysis Consortium (DPAC).
- **2MASS:** University of Massachusetts und IPAC/Caltech, gefördert von NASA und NSF.
- **AllWISE:** University of California, Los Angeles, und JPL/Caltech, gefördert von der NASA.
- **Staubscheiben zum Prüfen:** Cotten & Song 2016, ApJS 225, 15.
