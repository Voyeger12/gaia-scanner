# Lichtkurven: neue Messfehler und Eichung der Schwelle

**Plan, festgelegt am 01.01.2027 vor dem Laden der Vergleichskurven.** Ergebnisse werden darunter ergänzt, der Plan bleibt unverändert.

## Anlass
Die angegebenen Messfehler der DR4-Lichtkurven sind zu klein. Die ESA veröffentlicht je Helligkeit einen [Zusatzfehler](https://www.cosmos.esa.int/web/gaia/dr4-coefficients-for-photometric-error-renormalization), der quadratisch zu addieren ist. Unsere Schwelle für „schwankt dauernd“ (Streuung über dem 5-Fachen des Messfehlers) wurde mit den alten Fehlern bestimmt und gilt danach nicht mehr.

## Fragen
1. Beschreiben die korrigierten Fehler die wirkliche Streuung ruhiger Sterne besser als die alten?
2. Welcher Faktor trennt mit den neuen Fehlern dauernd veränderliche von ruhigen Sternen?
3. Erkennt das neue Verfahren an unbeteiligten Sternen mindestens so viel wie das alte, ohne mehr Fehlalarme?

## Vergleichssterne
Auswahl allein nach Angaben des Gaia-Archivs, Parallaxe über 4 mas, je fünf Helligkeitsstufen (G = 8–11, 11–13, 13–15, 15–17, 17–19):

| Gruppe | Auswahl | je Stufe | gesamt |
|---|---|---:|---:|
| ruhig | `phot_variable_flag = 'NON_VARIABLE'` | 8 | 40 |
| Bedeckungsveränderliche | `vari_eclipsing_binary`, `global_ranking` ≥ 0,6, Haupttiefe ≥ 0,05 mag | 5 | 25 |
| andere Veränderliche | `VARIABLE`, nicht in `vari_eclipsing_binary` | 3 | 15 |

- Innerhalb jeder Zelle entscheidet eine feste Pseudozufallszahl aus der Sternnummer (SplitMix64 wie im Katalog), nicht die Lichtkurve. Die Nummern werden gespeichert.
- Jede Zelle wird nach dieser Reihenfolge abwechselnd in **Eichung** und **Prüfung** geteilt.
- KIC 8462852 („Tabbys Stern“) gehört zu keiner Gruppe. Er wird erst am Ende betrachtet.
- Kurven mit weniger als 20 brauchbaren Messungen zählen nicht mit; ihre Zahl wird genannt.

## Verfahren
- Zusatzfehler zur mittleren Helligkeit des Sterns im jeweiligen Band (Median der Einzelmessungen), dazwischen linear, außerhalb der Tabelle der Randwert. Für G gilt die Tabelle der Durchgänge (`Gfov`).
- Der Faktor wird **nur** an der Eichhälfte bestimmt: der kleinste Wert aus 1,5; 2,0; … 6,0, bei dem höchstens einer der ruhigen Sterne als „Einbruch“ oder „schwankt“ gilt.
- Alle übrigen Grenzen (5 σ, Bestätigung in BP und RP, Asymmetrie 0,25) bleiben unverändert.

## Kriterien für die Übernahme
| Nr. | Kriterium | Grenze |
|---|---|---|
| K1 | Verhältnis Streuung zu Messfehler bei allen ruhigen Sternen, Median mit neuen Fehlern | zwischen 0,67 und 1,5, und näher an 1 als mit den alten |
| K2 | Fehlalarme unter den ruhigen Sternen der Prüfhälfte | höchstens 10 % |
| K3 | erkannte Bedeckungsveränderliche der Prüfhälfte | mindestens 80 %, und höchstens einer weniger als mit dem alten Verfahren |

Wird ein Kriterium verfehlt, wird nichts übernommen. Das Ergebnis steht dann trotzdem hier. Andere Veränderliche werden berichtet, haben aber kein Kriterium: Rotation und Pulsation müssen keine Einbrüche zeigen.

**Grenze:** Bei 20 ruhigen und rund 10 bedeckenden Sternen in der Prüfhälfte sind die Anteile grob. Die 95-%-Bereiche werden angegeben.
