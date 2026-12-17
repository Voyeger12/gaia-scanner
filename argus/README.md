# Argus

Ein kleiner Transformer (0,92 Mio. Parameter) lernt aus den Messwerten im Katalog, welche Werte zusammenpassen. Ein Wert wird verdeckt und aus den übrigen vorhergesagt. Liegt die Messung weit daneben, ist der Stern auffällig, und der verdeckte Wert nennt den Grund.

Stand: Argus 1.0, geprüft am 17.12.2026. In der App steht Argus im gleichnamigen Reiter und in der Infotafel jedes Sterns.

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

## Zielarchitektur

Attention Pooling mit drei Kontextbausteinen, Muon, Lernrate 0,003 (5 % Aufwärmen, danach Cosinus), Stapel 2048, Messfehler, vier Schichten, Breite 128, 0,92 Mio. Parameter (3,7 MB).

| Lauf | Treffer | Fehlalarme | Training | Verlust Lern-/Probesterne |
|---|---:|---:|---:|---:|
| 30 Durchgänge, Startwert 1 | 64,1 % | 0,37 % | 1 247 s | −1,3115 / −1,3070 |
| 30 Durchgänge, Startwert 2 | 65,4 % | 0,40 % | 1 213 s | −1,2884 / −1,2841 |
| 60 Durchgänge, Startwert 1 | 67,0 % | 0,39 % | 2 414 s | −1,3242 / −1,3184 |
| beide 30er gemeinsam | 66,1 % | 0,40 % | 2 460 s | |
| alle drei gemeinsam | 66,8 % | 0,39 % | 4 874 s | |

- **Lernkurve des 60er-Laufs** (10, 20, 30, 40, 50, 55, 60 Durchgänge): 53,0 / 61,9 / 62,8 / 65,6 / 66,6 / 67,1 / 67,0 %.
- **Mehrstufig:** Ein Netz bewertet alle Sterne, die auffälligsten 2 % zusätzlich das zweite: 66,1 % bei 1,02-fachem Aufwand.
- **Tempo:** 8 400 Sterne/s reine Netzrechnung mit allen 16 Prüfgruppen, 1,6 GB Grafikspeicher.

## Echte Sterne

`python -m argus.echte_sterne bereite`, dann `pruefe NETZ` und `rangfolge NETZ`. Bewertet werden 863 269 Sterne, die kein Netz gesehen hat; die Schlusssterne bleiben außen vor. Kontrollgruppe: Sterne ähnlicher Helligkeit und Farbe ohne Detektortreffer.

**Rangfolge** (Fläche unter der ROC-Kurve, 0,5 = Zufall, 1 = perfekt; Startwert 1 / Startwert 2 / 60 Durchgänge):

| Gruppe | Sterne | ROC-Fläche |
|---|---:|---:|
| Staubscheiben (Cotten & Song 2016) mit WISE-Überschuss | 119 | 0,975 / 0,973 / 0,973 |
| Staubscheiben, alle | 236 | 0,856 / 0,872 / 0,866 |
| Detektor: Infrarot belegt | 375 | 0,946 / 0,943 / 0,935 |
| Detektor: Infrarot, Herkunft offen | 7 285 | 0,818 / 0,818 / 0,812 |
| Detektor: Schnellläufer | 2 380 | 0,696 / 0,703 / 0,692 |
| Detektor: Begleiter | 36 295 | 0,631 / 0,630 / 0,635 |
| Detektor: HR-Sonderling | 196 | 0,574 / 0,590 / 0,579 |

- **Meldebudget der Staubfrage** (Netz mit Startwert 2): Bei 0,1 % werden 12 % der belegten Infrarot-Überschüsse gemeldet, bei 1 % sind es 61 %, bei 2 % 76 %. Einen gemessenen Überschuss haben 0,9 % der Sterne.
- **Gültigkeitsbereich:** bis 250 pc, Begleitwerte im gelernten Bereich, BP−RP und mindestens drei Infrarotfarben gemessen. Das erfüllen 92,2 % der Sterne. Sterne jenseits von 250 pc meldet die Lichtfrage allein wegen der Entfernung.
- **Dyson-Kandidaten (Suazo et al. 2024):** C und D liegen im gültigen Bereich und sind beim Staub auffälliger als 99,6 bis 99,9 % ähnlicher Sterne, E, F und G liegen außerhalb, A und B gehören zu den Lernsternen. D ist nach JWST-Aufnahmen eine Hintergrundgalaxie.
- **Weiße Zwerge mit Staubscheibe (Farihi 2016, Rocchetto et al. 2015):** 7 geeignet. Die 6 mit WISE-Messung stehen bei der Infrarotfrage unter den auffälligsten 3 % aller Weißen Zwerge. 13 von 36 Namen hat SIMBAD nicht beantwortet.

**Innere Sternkarte** (60 000 echte Sterne, zehn nächste Nachbarn):

| | Temperatur | Metallgehalt | Doppelsterne unter den Nachbarn von Doppelsternen | HR-Sonderlinge liegen einsam (ROC-Fläche) |
|---|---:|---:|---:|---:|
| rohe Messwerte mit Begleitdaten | 48,5 K | 0,094 dex | 28 % | 0,864 |
| Argus, 30 Durchgänge | 30,6 K | 0,046 dex | 71 % | 0,944 |
| Argus, 60 Durchgänge | 33,0 K | 0,044 dex | 70 % | 0,952 |

## Der fünfte Blick: seltene Sterntypen

Die vier Fragen prüfen, ob die Messwerte eines Sterns zueinander passen. Der fünfte Blick misst, wie einsam er auf der inneren Sternkarte liegt: Abstand zum 20. Nachbarn (32 Richtungen), verglichen mit Sternen gleicher Messlage (fehlende Werte, Helligkeit, enger Nachbar). Ausgewählt an 863 269 Sternen, die keines der Netze kannte. ROC-Fläche gegen alle übrigen Sterne:

| Verfahren | Kataklysmische Veränderliche (29) | Heiße Unterzwerge (9) | Metallarme Sterne aus Spektren (16) | HR-Detektor (223) | Messlücken unter den seltensten 1 % |
|---|---:|---:|---:|---:|---:|
| 20. Nachbar, alle Sterne | 0,975 | 0,999 | 0,893 | 0,964 | 74 % |
| **20. Nachbar, gleiche Messlage, beide Netze** | **0,953** | **1,000** | **0,909** | **0,970** | **18 %** |
| Local Outlier Factor, gleiche Messlage | 0,910 | 0,987 | 0,923 | 0,792 | 18 % |
| Rohe Messwerte, gleiche Messlage | 0,896 | 0,995 | 0,827 | 0,912 | 18 % |

Messlücken haben 19 % aller Sterne. Für 2,0 % gibt es weniger als 1 000 Sterne gleicher Messlage, sie bekommen keinen Rang. Der Anteil seltener Sterne unter den 20 nächsten Nachbarn unterscheidet Einzelgänger von kleinen Familien: Heiße Unterzwerge haben im Median 65 %, alle seltensten Sterne 30 %.

## Fünf Fragen gemeinsam

- **Meldequote** bei 0,1 % je Frage: vier Fragen 0,395 %, alle fünf 0,484 %.
- **Mehrstufig:** Gehen 5 % der Sterne zum zweiten Netz, sind die obersten 1 000 Plätze jeder Frage dieselben wie beim vollen Paar, von den obersten 5 000 mindestens 96 %. Ein einzelnes Netz trifft auf den obersten 1 000 Plätzen 75 bis 91 %.

## Ähnliche Sterne

| Suche (10 nächste) | Temperatur | Metallgehalt | Doppelsterne bei Doppelsternen |
|---|---:|---:|---:|
| rohe Messwerte mit Begleitdaten | 39,2 K | 0,081 dex | 38 % |
| eine Karte, 128 Richtungen | 25,5 K | 0,037 dex | 80 % |
| eine Karte, 32 Richtungen, 8 Bit | 26,0 K | 0,039 dex | 80 % |
| eine Karte, 16 Richtungen, 8 Bit | 28,7 K | 0,047 dex | 76 % |
| zwei Karten, Ranglisten vereint (Reciprocal Rank Fusion) | 24,9 K | 0,035 dex | 80 % |

**Einordnung der Doppelstern-Spalte** (auch in „Echte Sterne“): Bei 77 % der Sterne mit Gaia-Bahnlösung fehlt der RUWE in DR4, bei den übrigen nur bei 0,1 % (gemessen an 255 546 Sternen). Ein Teil dieser Werte kommt also daher, dass Argus und die rohen Messwerte die Lücke sehen. Als Beleg für erkannte Doppelsterne taugt die Spalte deshalb nicht.

Eine exakte Suche in 3,64 Mio. Sternen dauert auf dem Prozessor 81 ms. Speicher mit 32 Richtungen und 8 Bit: 117 MB.

## Argus 1.0

Zehn Netze, zwei je Sterngruppe. Aufteilung, Kriterien und Ablauf stehen in [PRUEFPLAN.md](PRUEFPLAN.md).

**Schlussprüfung vom 17.12.2026** an 255 546 Sternen, die kein Netz gelernt hat:

| Kriterium | Argus 1.0 | Grenze |
|---|---:|---:|
| Treffer, Mittel der neun Aufgaben | 64,9 % (64,6 bis 65,2 %) | mindestens 60 % |
| Meldungen, vier Fragen | 0,385 % | höchstens 0,5 % |
| Meldungen bei 30 % fehlenden Werten | 0,33 % | höchstens 1,5 % |
| Meldungen bei doppeltem Messfehler | 0,82 % | höchstens 1,5 % |
| ROC-Fläche, 47 Staubscheiben mit WISE-Überschuss | 0,975 (0,958 bis 0,988) | mindestens 0,95 |
| ROC-Fläche, 90 kataklysmische Veränderliche (fünfter Blick) | 0,909 (0,855 bis 0,955) | mindestens 0,90 |

| Aufgabe | Argus 1.0 | Entscheidungsbäume |
|---|---:|---:|
| W3 und W4 um 0,5 / 1 / 2 mag heller | 39,9 / 67,8 / 93,9 % | 27,3 / 50,1 / 84,1 % |
| Alle WISE-Bänder um 0,2 / 0,5 mag heller | 28,8 / 71,5 % | 2,8 / 48,0 % |
| Sichtbares Licht um 0,2 / 0,5 / 1 mag dunkler | 51,7 / 81,0 / 89,3 % | 2,0 / 40,1 / 73,8 % |
| Ein Wert vertauscht | 60,4 % | 43,8 % |
| **Mittel** | **64,9 %** | **41,3 %** |

Bei den drei Verdunkelungs-Aufgaben zählt eine Meldung aus irgendeiner der vier Fragen; nur mit der Frage „Licht“ beträgt das Mittel aller neun Aufgaben 59,4 %. Ohne diese drei Aufgaben beträgt das Mittel 60,4 %.

**Nachprüfung der Verdunkelung** (`python -m argus.nachpruefung`, 20 000 andere Sterne je Aufgabe): Die künstlich verdunkelten Sterne behielten ihre ursprüngliche Messschärfe. Mit der Messschärfe, die so schwache Sterne im Katalog haben, sinken die Treffer bei 0,2 / 0,5 / 1 mag von 52,8 / 82,9 / 91,7 auf 49,0 / 76,6 / 79,9 %. Argus schließt aus Helligkeit und Parallaxenschärfe auf die Entfernung und damit auf die absolute Helligkeit, die er prüfen soll. Die Frage „Licht“ erkennt deshalb ungewöhnliche Farben, aber nur unzuverlässig, ob ein Stern für seine Farbe zu schwach ist.

## In der App

`anwenden.py` liest das Datenpaket `daten/argus_app` und braucht nur NumPy, pandas und PyArrow.

| Datei | Inhalt |
|---|---|
| `urteile.parquet` | Urteil je Stern und Frage für 3 641 552 Sterne, immer vom Netzpaar, das weder den Stern noch seine Verwandten gelernt hat |
| `modelle.npz` | Gewichte und Maßstab der zehn Netze, für die Begründung beim Anklicken |
| `karte.npy`, `karte.json` | innere Sternkarte eines Netzes, 32 Richtungen, 8 Bit |
| `meta.json` | Herkunft, Prüfsummen, Ergebnisse der Schlussprüfung |

- **Beurteilbar** sind 3 335 807 Sterne, bei der Staubfrage 1 950 170 (nur mit gemessenem W3 oder W4). Gemeldet sind 16 261.
- **Staub:** 675 der 3 436 Meldungen sind bei W3 oder W4 *schwächer* als erwartet. Die Rangliste zeigt sie nur, wenn „Nur, was heller ist als erwartet“ abgeschaltet ist.
- **Ähnliche Sterne:** Die zehn ähnlichsten unterscheiden sich im Median um 40 K, 0,059 dex im Metallgehalt und 0,12 mag.
- **Genauigkeit:** Das Netz in NumPy stimmt mit PyTorch (64 Bit, Prozessor) auf 1,5 · 10⁻¹³ überein. Die Urteile stammen von der Grafikkarte, deren schneller Rechenweg die GELU-Funktion annähert; das ändert höchstens 5 von 150 000 Meldungen.

```
.venv\Scripts\python -m argus.paket rest       # Zuteilung der übrigen Verwandten
.venv-ki\Scripts\python -m argus.paket netze   # Gewichte, Sternkarte
.venv\Scripts\python -m argus.paket urteile    # Urteile, Ranglisten, Prüfsummen
```

Voraussetzung sind die fertigen Läufe in `daten/argus1` ([PRUEFPLAN.md](PRUEFPLAN.md)).

Einsatz, Gültigkeitsbereich, Lizenz und Datenherkunft stehen in der [Modellkarte](MODELLKARTE.md) ([English](MODELLKARTE.en.md)). `python -m argus.release` packt und prüft die Dateien für eine Veröffentlichung.

## Argus Research

- Gemeinsame Karte aus mehreren Netzen (Orthogonal Procrustes)
- Meldebudget je Frage, passend zur Häufigkeit der Erscheinung
- Geringe Trennung bei Begleitern und Schnellläufern
- Funde, die nur Argus meldet: 44 % der Staubfunde ohne Detektortreffer sind ausgedehnte Bilder (alle Sterne: 6 %)
- Kompaktes Netz für den Browser durch Lernen von mehreren großen Netzen
- BP/RP-Spektren als weitere Eingabe
- Entfernungen über 250 pc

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
