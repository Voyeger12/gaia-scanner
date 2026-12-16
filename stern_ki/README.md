# Stern-KI

Ein kleiner Transformer (0,86 Mio. Parameter) lernt aus den Messwerten im Katalog, welche Werte zusammenpassen. Ein Wert wird verdeckt und aus den übrigen vorhergesagt. Liegt die Messung weit daneben, ist der Stern auffällig, und der verdeckte Wert nennt den Grund.

Stand: Machbarkeitsstudie vom 16.12.2026. In die App ist noch nichts eingebaut.

## Eingaben

- **Bewertet:** absolute Helligkeit, BP−RP, G gegen J, H, Ks und W1 bis W4, RUWE, Rauschen der Astrometrie, Tempo quer zur Blickrichtung, Farbgüte
- **Nur Kontext:** scheinbare Helligkeit, Messschärfe von G und Parallaxe
- **Nicht enthalten:** Himmelsposition, Ergebnisse der Detektoren, Temperatur und Metallgehalt aus Gaia

Fehlende Werte sind als fehlend markiert. WISE-Obergrenzen (Güte U, X) zählen als nicht gemessen. W3 und W4, alle WISE-Bänder und das ganze Infrarot werden zusätzlich gemeinsam verdeckt.

## Ergebnis

Gemessen auf einer Radeon RX 9070 XT (Windows 11, PyTorch 2.15, ROCm 10.2), 30 Durchgänge:

| | 500 000 Lernsterne | 2 594 758 Lernsterne |
|---|---:|---:|
| Training des Netzes | 219 s | 1 134 s |
| Rechenzeit der Entscheidungsbäume (Prozessor, mit Bewertung) | 167 s | 1 039 s |

Entdeckte künstliche Sonderfälle mit allen Lernsternen. Die Meldegrenze ist an getrennten Eichsternen auf 0,1 % festgelegt, je Aufgabe 20 000 Sterne:

| Aufgabe | Isolation Forest | Entscheidungsbäume | Netz, Wahrscheinlichkeit | Netz, Abstand |
|---|---:|---:|---:|---:|
| gewöhnliche Sterne (Fehlalarme) | 0,11 % | 0,10 % | 0,10 % | 0,09 % |
| sichtbares Licht 0,2 mag dunkler | 0,07 % | 0,06 % | **0,91 %** | 0,04 % |
| sichtbares Licht 0,5 mag dunkler | 0,09 % | 0,38 % | **6,73 %** | 0,45 % |
| sichtbares Licht 1,0 mag dunkler | 0,21 % | 24,32 % | **34,99 %** | 24,57 % |
| ein Wert mit einem anderen Stern vertauscht | 0,05 % | 31,70 % | **40,34 %** | 28,95 % |
| W3 und W4 1,0 mag heller | 0,14 % | **0,50 %** | 0,08 % | 0,36 % |
| W3 und W4 2,0 mag heller | 0,18 % | **21,35 %** | 1,59 % | 13,85 % |

W3 und W4 um 0,5 mag heller sowie alle WISE-Bänder um 0,2 oder 0,5 mag heller findet kein Verfahren öfter als in 0,2 % der Fälle.

Bei 21 von 26 geprüften Werten sagt das Netz mit allen Lernsternen genauer voraus als die Entscheidungsbäume (Median des Fehlers), mit 500 000 Lernsternen bei keinem. Der große Lauf hatte bei gleicher Zahl von Durchgängen auch fünfmal so viele Lernschritte.

## Ausführen

```
python -m venv .venv-ki
.venv-ki\Scripts\python -m pip install -r stern_ki/requirements.txt

python -m stern_ki.pruefaufgaben [Lernsterne]    # Prüfdaten nach daten/stern_ki
python -m stern_ki.messlatte                     # Isolation Forest und Entscheidungsbäume
.venv-ki\Scripts\python -m stern_ki.training 30  # Netz trainieren und Prüfsterne bewerten
python -m stern_ki.vergleich                     # Tafel mit allen Verfahren
```
