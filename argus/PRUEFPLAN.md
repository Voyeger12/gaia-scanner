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

- Jeden Stern beurteilt genau ein Netzpaar, das weder ihn noch seine Verwandten kennt. Schlusssterne werden den fünf Paaren über ihre Nummer zugeteilt.
- Die Vorhersagen beider Netze werden zu einer Verteilung gemischt. Die Staubfrage nutzt beide Auffälligkeitsmaße.
- Geeicht wird je Netzpaar an dessen eigener Sterngruppe, jeder Stern gegen alle übrigen. Budget: 0,1 % je Frage.
- Seltenheit: Abstand zum 20. Nachbarn auf der inneren Karte (32 Richtungen), Rang unter Sternen gleicher Messlage, geometrisches Mittel der Ränge beider Netze.

## Verbindliche Kriterien

| Kriterium | Grenze | Berechnung |
|---|---:|---|
| Treffer bei den neun künstlichen Aufgaben | mindestens 60 % | ungewichtetes Mittel; je Aufgabe die ersten 20 000 geeigneten Schlusssterne, Staub-, Infrarot- oder alle vier Fragen wie bisher |
| Meldungen insgesamt, vier Fragen | höchstens 0,5 % | alle Schlusssterne |
| Meldungen bei 30 % fehlenden Werten | höchstens 1,5 % | vier Fragen, 20 000 Sterne |
| Meldungen bei doppeltem Messfehler | höchstens 1,5 % | vier Fragen, 20 000 Sterne |
| ROC-Fläche bei Staubscheiben mit WISE-Überschuss | mindestens 0,95 | Cotten & Song (2016), Rang der Staubfrage gegen je 200 ähnliche gewöhnliche Schlusssterne |

Entscheidend ist der gemessene Wert. Der 95-%-Bereich wird mit angegeben; gezogen werden dafür ganze Verwandtschaften. Weniger als 30 echte Objekte gelten als nicht ausreichend beurteilbar. In der Schlussprüfung liegen 46 geeignete Staubscheiben.

Schlusssterne sind nicht vollständig klassifiziert. Der Anteil gemeldeter Schlusssterne ist darum eine Meldequote und enthält auch echte Auffälligkeiten.

## Ergänzende Ziele

| Ziel | Grenze |
|---|---:|
| Mehrstufige Bewertung, 5 % Weiterleitung | höchstens 1 Prozentpunkt weniger Treffer als das volle Paar |
| Alle fünf Fragen gemeinsam | höchstens 0,5 % Meldungen |
| Seltenheit: kataklysmische Veränderliche | ROC-Fläche mindestens 0,90 |
| Verwandte in Training und Prüfung | keine |

Für die Seltenheit liegen nur 17 geeignete Schlusssterne vor. Bestätigt wird sie darum getrennt, mit 132 kataklysmischen Veränderlichen und 18 heißen Unterzwergen aus den Sterngruppen (`argus/seltene_sterne.json`), die bei der Wahl des Verfahrens nicht benutzt wurden. Verfehlt sie das Ziel, wird sie in der App als experimentell gekennzeichnet.

## Ablauf

1. `.venv-ki: python -m argus.endgueltig trainieren`, dann `bewerten`
2. Generalprobe mit Ersatzsternen aus den Sterngruppen: `schluss vorbereiten ersatz`, `endgueltig schluss ersatz`, `schluss auswerten ersatz`
3. `python -m argus.schluss seltenheit`
4. Einmalige Schlussprüfung: dieselben drei Schritte mit `schluss`

Die Bewertung der Schlusssterne läuft nur einmal; das Programm verweigert einen zweiten Versuch. Wird ein Kriterium verfehlt, steht das im Ergebnis. Änderungen an Argus gehören danach in eine neue Version mit neuen Prüfsternen.

Nicht Teil der Schlussprüfung sind die Literaturfälle, die schon in der Entwicklung benutzt wurden: Dyson-Kandidaten, Weiße Zwerge mit Staubscheibe und Detektor-Treffer.
