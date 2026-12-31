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

---

# Ergebnis vom 01.01.2027

80 von 80 Kurven geladen, eine hat zu wenige Messungen (ruhig, Prüfhälfte). Nummern und Einzelwerte: [eichung_lichtkurven.csv](eichung_lichtkurven.csv). Nachrechnen: `python -m scanner.lichtkurve_eichung`.

**Faktor aus der Eichhälfte: 2,0** (1 von 20 ruhigen Sternen auffällig; bei 1,5 wären es 3).

| Kriterium | Grenze | Ergebnis | |
|---|---|---|---|
| K1 Streuung zu Messfehler, ruhige Sterne | 0,67 bis 1,5 und näher an 1 | 1,08 (alt 1,77) | erfüllt |
| K2 Fehlalarme, Prüfhälfte | höchstens 10 % | 1 von 19 = 5 % (95 %: 0 bis 26 %) | erfüllt |
| K3 Bedeckungsveränderliche, Prüfhälfte | mindestens 80 % und höchstens einer weniger | 10 von 10 (95 %: 69 bis 100 %; alt 9 von 10) | erfüllt |

Das neue Verfahren wird übernommen.

| Auffällig („Einbruch“ oder „schwankt“) | alt | neu |
|---|---:|---:|
| ruhig, Eichung | 0 von 20 | 1 von 20 |
| ruhig, Prüfung | 1 von 19 | 1 von 19 |
| Bedeckungsveränderliche, Eichung | 15 von 15 | 15 von 15 |
| Bedeckungsveränderliche, Prüfung | 9 von 10 | 10 von 10 |
| andere Veränderliche, beide Hälften | 1 von 15 | 1 von 15 |

## Einordnung
- **Gesichert:** Die korrigierten Fehler beschreiben die Streuung ruhiger Sterne deutlich besser. Das ist zugleich ein unabhängiger Beleg, dass Einheit und Tabelle richtig angewandt sind.
- **Nicht gesichert:** Ob das neue Verfahren mehr findet oder mehr Fehlalarme hat. Zwei von 79 Urteilen haben sich geändert, ein Treffer und ein Fehlalarm. Das liegt im Bereich des Zufalls.
- **Helle Sterne** (G = 8 bis 11): Dort liegt das Verhältnis bei 0,63. Die Zusatzfehler sind für diese ruhigen Sterne eher zu groß, kleine Schwankungen bleiben eher unentdeckt.
- **Andere Veränderliche:** Bei 10 von 15 übersteigt die Streuung den Faktor 2, gemeldet wird einer. Das ist so gewollt: Gesucht werden Einbrüche, und Rotation mit Sternflecken schwankt meist symmetrisch.
- **Kontrollfall KIC 8462852:** in beiden Verfahren „schwankt dauernd“. Das Verhältnis sinkt von 9,3 auf 2,4 und liegt damit nur noch knapp über der Schwelle. Er ging nicht in die Wahl des Faktors ein.
- Ein größerer Prüfsatz würde K2 und K3 schärfer machen. Die verbrauchte Prüfhälfte darf dafür nicht wieder benutzt werden.

Sternnummern und Angaben aus dem Gaia-Archiv: ESA/Gaia/DPAC, CC BY-NC 3.0 IGO.
