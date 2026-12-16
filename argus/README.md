# Argus

Ein kleiner Transformer (0,86 Mio. Parameter) lernt aus den Messwerten im Katalog, welche Werte zusammenpassen. Ein Wert wird verdeckt und aus den übrigen vorhergesagt. Liegt die Messung weit daneben, ist der Stern auffällig, und der verdeckte Wert nennt den Grund.

Stand: Versuchsreihen vom 16. und 17.12.2026. In die App ist noch nichts eingebaut.

## Eingaben

- **Bewertet:** absolute Helligkeit, BP−RP, G gegen J, H, Ks und W1 bis W4, RUWE, Rauschen der Astrometrie, Tempo quer zur Blickrichtung, Farbgüte
- **Nur Kontext:** scheinbare Helligkeit, Messschärfe von G und Parallaxe, Abstand des nächsten 2MASS-Nachbarn, Versatz der WISE-Quelle, ausgedehntes Bild, geteilte WISE-Quelle, Doppelbild in Gaia
- **Messfehler** von BP−RP, Ks, W1, W3 und W4: Das Netz lernt die wahre Streuung der Sterne, der Fehler des einzelnen Sterns kommt danach dazu
- **Nicht enthalten:** Himmelsposition, Ergebnisse der Detektoren, Temperatur und Metallgehalt aus Gaia

Fehlende Werte sind als fehlend markiert. WISE-Obergrenzen (Güte U, X) zählen als nicht gemessen. W3 und W4, alle WISE-Bänder und das ganze Infrarot werden zusätzlich gemeinsam verdeckt.

## Messverfahren

- **Vier Fragen** (Staub, Infrarot, Licht, Bewegung) mit je 0,1 % Fehlalarmen. Die Staubfrage nutzt zwei Maße: die Randwahrscheinlichkeit und den Abstand in vorhergesagter Streuung.
- **Aufteilung** nach Sternnummer in Lern-, Eich-, Probe- und Schlusssterne. Sterne mit gemeinsamer Infrarotquelle in verschiedenen Teilen zählen nicht mit (4,0 %). Die Schlusssterne sind noch nicht ausgewertet.
- **Neun künstliche Sonderfälle** mit je 20 000 Sternen: W3 und W4 um 0,5, 1 und 2 mag heller, alle WISE-Bänder um 0,2 und 0,5 mag heller, sichtbares Licht um 0,2, 0,5 und 1 mag dunkler, ein Wert mit einem anderen Stern vertauscht.

## Ergebnisse

Mittlere Trefferquote über die neun Sonderfälle an den Probesternen, 2 507 842 Lernsterne, Radeon RX 9070 XT. Gemessene Fehlalarme insgesamt: 0,36 bis 0,41 %.

| Rezept | Durchgänge | Treffer | Training |
|---|---:|---:|---:|
| Entscheidungsbäume | | 40,1 % | 1 225 s (Prozessor) |
| Hauptrezept (Muon, Lernrate 0,003, Stapel 2048), drei Startwerte | 10 | 54,6 / 54,3 / 55,8 % | 534 s |
| Hauptrezept, drei Netze gemeinsam | 3 × 10 | 57,4 % | 1 600 s |
| **Hauptrezept** | **30** | **63,8 %** | 1 604 s |
| **Attention Pooling (3 Bausteine)**, drei Startwerte | 10 | 55,2 / 61,3 / 56,0 % | 410 s |
| Attention Pooling, drei Netze gemeinsam | 3 × 10 | 60,9 % | 1 230 s |
| AdamW statt Muon | 10 | 36,2 % | 520 s |
| Ohne Messfehler | 10 | 52,0 % | 537 s |
| Verdecken langsam gesteigert | 10 | 56,2 % | 536 s |
| Fremdlicht aus dem Schwerpunkt als Eingabe | 10 | 59,3 % | 624 s |
| Fremdlicht und Attention Pooling | 10 | 52,1 % | 414 s |

Gleiche Rezepte unterscheiden sich um bis zu 6 Punkte, vor allem bei verdunkelten Sternen.

Messprobleme, die keine Meldung auslösen sollen (Anteil der gemeldeten Sterne):

| Störung | Entscheidungsbäume | Hauptrezept, 30 Durchgänge | Ohne Messfehler |
|---|---:|---:|---:|
| 30 % der Werte fehlen | 30,9 % | 0,6 % | 0,5 % |
| doppelter Messfehler | 0,6 % | 1,0 % | 5,3 % |
| Nachbarstern im selben WISE-Bildpunkt | | 0,3 % | 0,2 % |

**Mehrstufiges Team:** Ein Netz bewertet alle Sterne, nur die auffälligsten 2 % kommen vor alle drei. Das ergibt dieselbe Trefferquote wie das volle Team (57,4 %) bei 1,04-fachem statt 3-fachem Aufwand.

**Innere Sternkarte:** Die zehn nächsten Nachbarn in der Zwischenschicht des Netzes unterscheiden sich im Median um 30 K, 0,016 dex (Schwerkraft) und 0,049 dex (Metallgehalt), bei den rohen Messwerten um 40 K, 0,025 und 0,077 dex.

**Verworfen** nach kurzen Läufen mit 5 Durchgängen: unwahrscheinlichste Werte beim Lernen weglassen, Kontext einfach mitteln, Gewichte mitteln, breiteres Netz, Lernen von einem fertigen Netz gleicher Größe.

## Ausführen

```
python -m venv .venv-ki
.venv-ki\Scripts\python -m pip install -r argus/requirements.txt

python -m argus.pruefaufgaben [Lernsterne]    # Prüfdaten nach daten/argus
python -m argus.messlatte                     # Isolation Forest und Entscheidungsbäume
python -m argus.verwandte                        # Sterne mit gemeinsamer Infrarotquelle
.venv-ki\Scripts\python -m argus.training haupt durchgaenge=30 muon lernrate=0.003 stapel=2048
python -m argus.vergleich                     # Tafel mit allen Verfahren
```
