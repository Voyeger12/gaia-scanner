# Technische Dokumentation

[Zur README](../README.md) · [English](technical.md)

## Kenndaten

| Größe | Wert |
|---|---|
| Umfang der Sonnenumgebung | 250 pc, Parallaxe/Fehler > 10, 192 HEALPix-Kacheln |
| Bezugszeitpunkt | J2017.5 |
| Parallaxen-Nullpunkt | je Stern aus Gaia DR4, sonst −0,056 mas |
| Parallaxenfehler | Archivwert × 1,09 (16 388 weite Doppelsterne: 1,089 ± 0,010) |
| Auflösung WISE | 6,5″ (W3), 12″ (W4) |
| Reichweite der Staubkarte | 260 pc |
| DR4-Sterne ohne DR3-Nummer | rund 5 %; ohne SIMBAD-Namen, Planeten und APOGEE/GALAH-Werte |
| Milchstraßen-Potential | McMillan (2017), achsensymmetrisch; für „Bahn berechnen“ und die kosmische Zeitachse dasselbe |
| Genauigkeit der kosmischen Zeitachse | größte Abweichung von galpy bei neun Testbahnen: 0,04 pc nach 57 Mio., 0,21 pc nach 333 Mio., 1,1 pc nach 1 Mrd. Jahren |
| Sternmassen im Bindungstest | Gaia DR4 (Doppelsterne), Mann et al. 2019 aus M_Ks (rote Zwerge, 2,1–2,5 %), sonst Median der Gaia-Massen je M_G (Streuung 7–15 %) |
| Abdeckung der Lichtkurven | 45–130 Messungen, 2014–2020 |
| Hintergrundrechnung in der Milchstraßenebene | Punktquellen aus 468 Feldern, ohne flächigen Staub |

## Rechenverfahren der Detektoren (Stand 16.12.2026)

| Verfahren | Umsetzung |
|---|---|
| Wackeln je Einzelmessung | gemessen: `astrometric_excess_noise` aus Gaia DR4 (mas) |
| Dunkler Begleiter | Bahnmaß A = (a₀/ϖ) · M₁^(−1/3) · P^(−2/3) nach Shahaf et al. (2019, 2023) gegen das größte A, das ein leuchtender Stern oder ein enges Sternpaar erreicht; Licht des Hauptsterns gemessen, Licht des Begleiters aus der lichtschwächsten PARSEC-Hauptreihe seiner Masse; Fehler aus Bahngröße, Parallaxe und M₁; höchstens 1 % falsche unter den gemeldeten (Benjamini-Hochberg) |
| Staub im Infrarot | A_Ks = 0,078, A_W1 = 0,039, A_W3 = 0,040 · A_V (Wang & Chen 2019), A_W4 = 0,364 · A_Ks (Xue et al. 2016) |
| Spektroskopische Bahnen | SB1 ab Signifikanz 10 und Periode 1–200 Tage; APOGEE bestätigt 132 von 136. SB2 ausgeschlossen |
| Lokale Fehlalarmrate | gespiegelte Verteilung, isotone Regression; Infrarot ohne verschmolzene WISE-Quellen |
| Zufallszahl der HR-Sonderlinge | exakter bedingter Test: Wahrscheinlichkeit für so wenige nahe Nachbarn bei gegebener Zahl und Lage der Sterne in der weiteren Umgebung (Dichteprofil ohne Annahme über ihre Höhe); gegen simulierte Stichproben geprüft |
| p-Wert der Schnellläufer | Integral der Scheiben-Geschwindigkeiten (Bensby et al. 2014) außerhalb des gemessenen Tempos; ohne Radialgeschwindigkeit in der Blickrichtung des Sterns |
| Falsche Radialgeschwindigkeiten | Satz von Bayes je Stern: gleichverteilte Fehlmessung (Rate am Katalog gemessen, je nach angegebenem Fehler) gegen die Geschwindigkeitsverteilung der Sternpopulationen bei der gemessenen Querbewegung; ab 50 % gilt der Wert als unbekannt |
| Himmelsposition zu anderer Epoche | gleichförmige Bewegung im Raum (Butkevich & Lindegren 2014); stimmt über 20,5 Jahre auf 0,1 mas mit astropy überein |
| Zuordnung AllWISE und 2MASS | Aufnahmetag je Quelle, Suchradius 3″ + Eigenbewegung × 0,7 bzw. 2,2 Jahre |
| Nullpunkt APOGEE und GALAH | Median je Helligkeitsgruppe, dazwischen linear; APOGEE +0,22 km/s bei G = 8–9, −0,04 km/s bei G = 10–11 |
| Entfernungen aus Bailer-Jones | zweiseitige Normalverteilung mit den veröffentlichten 16-%- und 84-%-Grenzen |

## Technischer Deep Dive

<details open>
<summary><b>1 · Systemarchitektur &amp; Daten-Pipeline</b> — TAP/UWS, Crossmatch, HEALPix, Parquet/DuckDB, Binärtransport</summary>

<br>

- **Strikte Trennung der Zuständigkeiten.** `scanner/` enthält die reine Domänenlogik, `webapp/server.py` übersetzt nur zwischen HTTP und Dienst-Schicht, das Frontend spricht ausschließlich über `api.ts` mit dem Server. Große Bereiche sind Pakete mit je einer Aufgabe pro Datei, ohne Ringbezüge: `scanner/physik/`, `scanner/detektoren/`, `scanner/archiv/`, `webapp/galaxis_*.py`, `frontend/src/karte/`.
- **Geprüfte Datenübergaben** (`scanner/vertraege.py`). Jede Tabelle wird beim Übergeben kontrolliert: Spalten, Typ, erlaubter Bereich, Eindeutigkeit. Verletzt sie ihren Vertrag, hält der Vorgang dort an.

  | Übergabe | Vertrag | Beispiele für Bedingungen |
  |---|---|---|
  | Archiv → Aufbereitung | `KACHEL_ROH` | Gaia-Nummer als ganze Zahl, Himmelsort im gültigen Bereich |
  | Aufbereitung → Katalog | `KACHEL` | jeder Stern einmal, (x, y, z) passt zur Entfernung, untere ≤ beste ≤ obere Entfernung |
  | Vorbereitung → Detektoren | `DETEKTOR_EINGANG` | staubfreie Farbe und Helligkeit vorhanden |
  | Detektor → Auswertung | `DETEKTOR_ERGEBNIS` | p-Werte zwischen 0 und 1, nur Sterne aus dem Eingang |
  | Auswertung → Katalog | `FLAGS` | nur bekannte Bits |
  | Katalog → Oberfläche | `STERNE_BINAER` | 16 Spalten mit festem Typ, auf beiden Seiten geprüft |
- **Datenquelle** ist Gaia DR4 (`konfiguration/config.toml`); für alte DR3-Kacheln nennt `konfiguration/config_dr3.toml` nur die Abweichungen.
- **Asynchrone TAP/ADQL-Aufträge mit echtem Abbruch.** Kacheln laufen als UWS-Hintergrundaufträge (`launch_job_async(background=True)`), die alle 5 s abgefragt werden; „Anhalten“ schickt `PHASE=ABORT` an das Archiv – Wirkung in Sekunden statt nach bis zu 30 Minuten. HTTP 429 (Warteschlange voll) → **Pause statt Wiederholung**, um die gemeinsame Warteschlange nicht zu verstopfen; nach 45 Minuten geht es von selbst weiter. Kurze Serverfehler (500/503) werden zweimal nach einer Pause wiederholt, fehlgeschlagene Kacheln in weiteren Durchgängen nachgeholt – „vollständig“ steht erst da, wenn wirklich alle da sind. HTTP 401 „Credentials expiration“ → Sitzungs-Cookie verwerfen, **genau ein** neuer Versuch.
- **Eine Kachel in kleinen Schritten** (`scanner/kachel_dr4.py`). Eine einzige große Abfrage über sieben Tabellen brauchte rund 20 Minuten je Kachel. Einzeln gefragt sind es rund 3 Minuten:

  | Schritt | Quelle | Ergebnis |
  |---|---|---|
  | **Gaia-Werte** | `gaiadr4.gaia_source` | Ort, Parallaxe, Bewegung, Helligkeiten, Sternwerte |
  | **Vergessene Doppelsterne** | `gaiadr4.nss_two_body_orbit`, `nss_acceleration_astro` | Sterne, deren Parallaxe in der Haupttabelle fehlt (bekannter DR4-Fehler) |
  | **Infrarot** | AllWISE und 2MASS direkt beim Archiv IRSA (Caltech) | W1–W4, J, H, Ks mit Qualität und Abstand zum nächsten Nachbarn |
  | **Bahnen und Massen** | `nss_two_body_orbit`, `nss_acceleration_astro`, `nss_masses` | Umlaufzeit, Exzentrizität, Masse beider Sterne |
  | **Alte Nummer** | `gaiadr4.dr3_neighbourhood` | nur zum Nachschlagen in Katalogen, die DR4 noch nicht kennen; fällt der Schritt aus, bleibt die Kachel gültig |

- **WISE und 2MASS selbst zugeordnet** (`scanner/infrarot_abgleich.py`). Für DR4 gibt es keine fertige Zuordnung. Jeder Stern wird mit seiner Eigenbewegung an den Ort zurückgerechnet, an dem der Katalog ihn gesehen hat (WISE 2010, 2MASS 1997–2001, je Quelle mit dem Aufnahmetag); dort zählt die nächste Quelle bis 1,5″. Gegenprobe an einer Kachel mit der offiziellen ESA-Zuordnung für DR3: WISE **14 391 von 14 392** gleich, 2MASS **15 151 von 15 151** – und 1 333 bzw. 712 Sterne bekamen zusätzlich Werte.
  Die DR4-Qualitätsbedingung wurde empirisch bestimmt: ohne sie **137 397** „Sterne“ innerhalb 10 pc (in DR3 315), weil viele Quellen in dichten Feldern die Astrometrie eines Nachbarn übernehmen. Verlangt wird `winning_source_id_astro = source_id` und `unreliable_astrometry = 'False'` **oder** eine Doppelstern-Lösung (`astrometry_origin LIKE 'nss_%'`) – bei diesen Sternen ist das Flag leer, und eine einfache Abfrage verliert sie alle.
- **Berichtigungen der ESA** (`scanner/esa_korrekturen.py`, [Known Issues](https://www.cosmos.esa.int/web/gaia/dr4-known-issues)). Bei 686 Bedeckungs-Doppelsternen sind Haupt- und Nebenstern vertauscht, 560 Lösungen hat die ESA zurückgezogen. Die ESA nennt nur die Bahntabelle; im Katalog (bis 250 pc) steckt der Tausch auch in den Massen: In den 15 gelisteten SB2-Lösungen ist der Begleiter immer schwerer als der Hauptstern, in den 58 übrigen nie. SB2-Massen werden zurückgetauscht. Bei SB1 ist nur ein Stern gemessen, die Begleitermasse gilt dort als unbekannt. Betroffen sind 36 von 315 155 Sternen mit Doppelstern-Angaben. Dazu haben 79 Sterne ohne Farbe einen falschen G-Wert, im Extremfall um 5,8 mag; er wird durch `raw_g_mean_mag` ersetzt, wie es die ESA nennt. G − Ks streut danach um 0,78 statt 1,54 mag. Berichtigt wird beim Lesen und nur für DR4, die Kacheln behalten Gaias Werte. **Grenze:** Die 79 Sterne sind für die Sonnenumgebung und die geladenen hellen Sterne bestimmt; für neu geladene Kacheln anderer Schichten muss die Abfrage wiederholt werden.
- **DR4 als einzige Datenquelle.** DR4 misst Parallaxen 1,5-mal und Eigenbewegungen 3-mal genauer als DR3 (gemessen an 2 370 gemeinsamen Sternen näher als 125 pc). Grenzwerte aus DR3 gelten nicht ungeprüft weiter: Die Farbgüte C\* kommt aus der offiziellen DR4-Eichung, der Parallaxen-Nullpunkt je Stern von Gaia selbst (`tentative_parallax_bias`), und die Bild-Unrundheit `ipd_gof_harmonic_amplitude` wird je Helligkeit und Beobachtungszahl verglichen. Eine feste Grenze taugt in DR4 nicht: Über 0,3 lagen bei G = 11,5–12 **34 %** völlig ruhiger Sterne, bei G > 19 nur 1 % (283 734 Sterne). Auch Gaias Metallgehalt aus den Farbspektren wurde geprüft: Verglichen mit APOGEE an 29 381 Sternen meldet er metallarme Sterne oft als normal. Er darf die Metall-Grenze des Verdunkelungs-Tests darum nur senken, nie anheben.
- **HEALPix-Partitionierung über die `source_id`.** Gaia kodiert die Himmelsposition in der ID: `source_id // 2^35` ist der HEALPix-Index auf Stufe 12. Eine Kachel auf Stufe 2 (192 = 12·4²) ist deshalb ein reiner Ganzzahlbereich
  `source_id BETWEEN k·4¹⁰·2³⁵ AND (k+1)·4¹⁰·2³⁵ − 1` – keine sphärischen Polygon-Abfragen, keine Überlappung, beliebig unterbrech- und fortsetzbar (Abdeckung lückenlos getestet).
- **Verteilte Lade-Reihenfolge.** Die Kacheln werden quer über den Himmel geladen (Grundfelder im Wechsel Nord/Äquator/Süd, Teilfelder über umgedrehte Basis-4-Ziffern): Schon nach 12 von 192 Kacheln ist jedes HEALPix-Grundfeld vertreten, und die Detektor-Statistik stützt sich früh auf den ganzen Himmel.
- **Lokaler Katalog: Parquet + DuckDB.** Eine Parquet-Datei pro Kachel; DuckDB fragt sie direkt per `read_parquet(…, union_by_name = true)` ab. Sterne aus mehreren Schichten werden per `QUALIFY row_number() OVER (PARTITION BY source_id ORDER BY <Priorität>) = 1` dedupliziert. **Schema-Evolution:** Spalten, die alte Kacheln noch nicht haben (z. B. 2MASS), ergänzt die View als typisierte `NULL`. Schreiben atomar (temporäre Datei + `replace`), Statistik-Cache über einen Datei-Fingerabdruck.
- **Deterministische Stichprobe & Level of Detail.** Jeder Stern bekommt beim Einlesen einen festen Pseudo-Zufallswert aus seiner ID (**SplitMix64**, vektorisiert in NumPy). Übersicht = `ORDER BY zufall LIMIT N` (gleichmäßig, reproduzierbar); beim Hineinzoomen werden in einer Box um das Blickziel genau die Sterne mit `zufall > Grenze` nachgeladen – ohne Duplikate oder Lücken. **Ohne Sternlimit:** Die Übersicht zeigt alle geladenen Sterne (Lasttest mit 4,87 Mio. auf dem Entwicklungsrechner: 5 s Ladezeit, ~150 Bilder/s, Browser-Speicher unter 2,7 GB von 4,4 GB). Auf schwächeren Rechnern lässt sich `max_punkte_global` setzen – dann greift Stichprobe + Nachladen.
- **Binärer Transport.** `[u32 Kopflänge][JSON-Kopf][Spalten, 8-Byte-ausgerichtet]` mit `f4/i8/u1/i4`; der Browser legt `Float32Array`/`BigInt64Array`/`Uint8Array` direkt auf den Puffer. 4,87 Mio. Sterne sind 248 MB und in 2,1 s vom Server geliefert – bewusst ohne GZip, das lokal länger rechnen würde als das Senden dauert. 19-stellige IDs bleiben **verlustfrei** (JavaScript-Zahlen sind ab 2⁵³ ungenau).
- **Inkrementelle Auswertung.** Die Detektoren laufen nach jeder neuen Kachel (einstellbar) und beim Anhalten (388 750 Sterne in ~1,5 s); die Oberfläche kennzeichnet das als „Zwischenstand“, weil sich die Vergleichsstatistik mit mehr Daten noch verschiebt.

</details>

<details>
<summary><b>2 · Astrometrische &amp; kinematische Engine</b> — Koordinaten, Bahnen auf der Grafikkarte, Epochen-Korrektur</summary>

<br>

- **Vektorisierte Koordinatentransformation** (`scanner/physik/grundlagen.py`, NumPy): ICRS-Position (α, δ), Parallaxe ϖ, Eigenbewegung (μα\*, μδ) und Radialgeschwindigkeit → heliozentrisch kartesisch (X, Y, Z) und Raumgeschwindigkeit (U, V, W) über die ICRS→galaktisch-Rotationsmatrix; v_tan = 4,74047 · μ · d. Galaktozentrischer Rahmen: R₀ = 8 275 pc (GRAVITY Collaboration 2021, A&A 647, A59), z⊙ = 20,8 pc (Bennett & Bovy 2019), Sgr A\* bei l = 359,944°, b = −0,046°.
- **Parallaxen-Nullpunkt je Stern.** Gaia misst Parallaxen einen Hauch zu klein; wie viel, hängt von Helligkeit, Farbe und Himmelsort ab. DR4 liefert den Wert je Stern mit (`tentative_parallax_bias`, Lindegren et al. 2026); fehlt er, gilt der Median von −0,056 mas (gemessen an 2 987 nahen Sternen). Korrigiert wird vor jeder Entfernungsrechnung: ϖ_korr = ϖ − ϖ₀. Der Rohwert bleibt gespeichert, der angewandte Nullpunkt steht je Stern im Katalog. Für alte DR3-Kacheln gilt weiter die Formel von Lindegren et al. (2021) aus dem Paket `gaiadr3-zeropoint`.
- **Staub aus einer 3D-Karte (Edenhofer et al. 2024).** `python -m scanner.staubkarte` lädt einmalig nur den nötigen Teil der Karte (HTTP-Range-Abfragen in die große FITS-Datei, bis 260 pc, verkleinert auf HEALPix nside 128, ~165 MB) und rechnet sie in die aufsummierte Staubmenge je Richtung und Entfernung um. A_G und E(BP−RP) werden für die Farbe und Staubmenge jedes Sterns aus der Extinktionskurve von Zhang, Green & Rix (2023) und BT-Settl-Sternspektren berechnet (`scanner/extinktion.py`); geprüft an der Verrötung von 932 936 Gaia-Sternen. Warum nicht mehr GSP-Phot? Für nahe Sterne schätzt Gaias eigene Analyse den Staub systematisch zu hoch (Andrae et al. 2023): in unserer Umgebung im Median A_G ≈ 0,4–0,5 mag, die Karte zeigt in der staubarmen „Lokalen Blase“ 0,02–0,07 mag. Ohne erzeugte Karte wird automatisch GSP-Phot genommen.
- **Kosmische Zeitachse: Bahnen aller Sterne auf der Grafikkarte** (`bahnfeld.ts`, `bahngpu.ts`, `zeitachse.ts`). Für jeden Stern wird die Bewegungsgleichung im Potential von McMillan (2017) numerisch gelöst, Halo-Sterne eingeschlossen. `scanner/kraftfeld.py` berechnet dafür einmalig mit galpy die Beschleunigung (a_R, a_z) auf 512 × 256 Punkten, deren Abstand zum Zentrum und zur Scheibe hin feiner wird; dazwischen gelten Kurven dritten Grades. Ort und Geschwindigkeit jedes Sterns liegen in Float-Texturen; ein Fragment-Shader rechnet sie mit einem symplektischen Verfahren 4. Ordnung (PEFRL, Omelyan et al. 2002) in Schritten von 0,5 Mio. Jahren weiter. Gespeichert wird immer der Zustand auf diesem Zeitgitter, der Ort hängt deshalb nur von der Zeit ab und nicht davon, wie der Regler bewegt wurde. 500 000 Sterne um 1 Mrd. Jahre: 73 ms (Radeon RX 9070 XT).
- **Geprüft gegen galpy:** `tests/bahnreferenz.py` rechnet neun Bahnen (dünne und dicke Scheibe, Halo bis 0,8 kpc ans Zentrum, 12 kpc über die Scheibe, Sonne) mit galpys eigenem Verfahren; TypeScript muss sie treffen. Weitere Tests: Drehimpuls bleibt auf 9 Stellen erhalten, Rechnung ist umkehrbar, Kreisbahnen bleiben Kreise, die Sonne braucht 200–240 Mio. Jahre je Umlauf und 70–100 Mio. Jahre je Schwingung durch die Scheibe.
- **Numerische Bahnintegration für einzelne Sterne** (`physik.integriere_bahn`, „Bahn berechnen“): Hier integriert [galpy](https://www.galpy.org) (Bovy 2015) die Bahn eines Sterns samt Bahnfächer aus den Messfehlern im selben Massenmodell – Scheiben, Bulge, Gas, dunkler Halo. Ergebnis in Kartenkoordinaten (Ruhesystem der Milchstraße, sonnenzentriert), geprüft gegen eine unabhängige astropy-Transformation (Abweichung bei t = 0: 10⁻¹² pc). Läuft im Hintergrund mit Zwischenspeicher, mit galpys C-Integrator (`dop853_c`); gegen den Python-Integrator `odeint` geprüft: über ±500 Mio. Jahre höchstens 0,02 pc Unterschied, Bahnkennzahlen gleich auf 5 Stellen.
- **Kinematische Population** (Bensby et al. 2014): Wahrscheinlichkeit für dünne Scheibe, dicke Scheibe, Halo und Hercules-Strom aus der 3D-Geschwindigkeit gegen den lokalen Ruhestandard.
- **Gravitativ gebunden?** (`physik.gebunden_pruefung`, nach El-Badry et al. 2021): gleiche Parallaxe (3σ), Tempo-Unterschied quer zur Blickrichtung bei *gemeinsamer* Entfernung kleiner als die Fluchtgeschwindigkeit √(2GM/s), Abstand innerhalb des Gezeitenradius (Jiang & Tremaine 2010). Die **Perspektive** wird herausgerechnet: Zwei Sterne mit identischer 3D-Bewegung zeigen 1° auseinander verschiedene Eigenbewegungen – naiv wären das 0,6 km/s, fast fünfmal die Fluchtgeschwindigkeit (Test). Massen: siehe Kenndaten.
- **Crossmatch mit Epochen-Korrektur (TESS).** Die TOI-Tabelle hat keine Gaia-ID. Die Gaia-Position (Epoche 2017,5) wird mit der Eigenbewegung auf J2000 zurückgerechnet (μα\* korrekt durch cos δ geteilt) und per Haversine-Abstand (numerisch stabil, mit Deklinations-Vorfilter) innerhalb 2″ zugeordnet. Ohne Korrektur läge ein Stern mit 1″/Jahr nach 17,5 Jahren 17,5″ daneben – als Test festgehalten.

</details>

<details>
<summary><b>3 · Anomalie-Detektion &amp; Verifikation</b> — robuste Statistik, vier Detektoren, automatische Falsch-Positiv-Prüfung</summary>

<br>

**Vier unabhängige Detektoren** (`scanner/detektoren/`) – Ergebnis als Bitmaske je Stern, Mehrfachtreffer separat. Vergleichswerte als robuste z-Werte: **z = (x − Median) / (1,4826 · MAD)** je BP−RP-Farbklasse (0,25 mag, mindestens 20 Sterne) – Ausreißer verschieben die Referenz nicht, obwohl genau sie gesucht werden.

| Detektor | Kriterium | Wahrscheinlichste natürliche Erklärung |
|---|---|---|
| **Infrarot-Überschuss** | **Ks−W3 / Ks−W4** (2MASS, unabhängig vom oft verfälschten W1) > 5σ über Sternen gleicher staubfreier Farbe; Sterne ohne gutes Ks über W1−W3/W1−W4, jede Gruppe mit eigener Statistik. Erwartung **gleitend** über die Farbe (laufender Median über 401 Sterne), bewertet gegen die echte Streuung *plus* den eigenen WISE/2MASS-Messfehler des Sterns. Nur `ph_qual` A/B, `cc_flags` = 0, ungesättigt; **Herkunft offen** statt belegt, wenn die WISE-Quelle mehrere Gaia-Partner hat, > 1,5″ entfernt liegt, ausgedehnt ist oder der nächste 2MASS-Nachbar näher als 6″ steht (ab Ks = 10: 8″). Bewertet wird nur, wen WISE auch ohne Überschuss zu mindestens 99 % sähe (W3 heller als 11,25 bis 12,0 je nach ekliptischer Breite); schwächere Sterne nur, wenn höchstens 5 % solcher Fälle Zufall sein können. Fremdes Licht wird örtlich gemessen: an den 300 nächsten Sternen, die dort unsichtbar sein müssten (angelehnt an *Project Hephaistos*, Suazo et al. 2024) | Staub-/Trümmerscheibe, junger Stern, Hintergrundgalaxie im unscharfen WISE-Bild |
| **Unsichtbarer Begleiter** | RUWE über max(1,4; Median + 5σ) **je Helligkeitsklasse** (helle Sterne streuen auch als Einzelsterne stärker); nur Sterne, die nicht über der Hauptreihe stehen (sonst leuchtet der Begleiter sichtbar mit); aufgelöste Doppelbilder ausgeschlossen (`ipd_frac_multi_peak` > 10 %, `ipd_gof_harmonic_amplitude` über der 99-%-Grenze vergleichbarer ruhiger Sterne). Hat Gaia selbst eine Doppelstern-Bahn bestimmt, gibt es keinen RUWE mehr – diese Sterne werden direkt gemeldet. Dazu das gemessene **Wackeln** (`astrometric_excess_noise`) in mas und AE und die **Art des Begleiters**: Planet, Brauner Zwerg, Stern, enges Sternpaar oder „schwer, aber dunkel“. Dunkel heißt: Weder ein Stern noch ein Sternpaar kann die gemessene Bahn erklären (Triage nach Shahaf et al. 2019), nur für gut passende Bahnen (`nss_gof` ≤ 5) | Doppelstern, Brauner Zwerg, großer Planet |
| **Schnellläufer** | Tempo **gegen den lokalen Ruhestandard** > 200 km/s (> 500: extrem); mit Radialgeschwindigkeit voll 3D, sonst nur quer (Untergrenze) | Halo-Stern, aus Doppelsystem geschleudert |
| **HR-Sonderling** | **Seltenheit im Farben-Helligkeits-Diagramm** (staubfrei): weniger als 3 von einer Million Sternen in einer Ellipse von ±0,08 mag Farbe / ±0,3 mag Helligkeit (k-d-Baum, `scipy`) – Riesenast, Doppelstern-Band und Weiße Zwerge sind dicht besetzt und zählen nicht. Sterne mit verfälschter BP−RP-Farbe (Farbgüte C\* nach Riello et al. 2021, > 3σ) zählen weder als Kandidat noch als Vergleich. Zu jedem zu dunklen Stern prüft G−Ks, ob ein Weißer Zwerg mit rotem Zwerg dahintersteckt | Weißer Zwerg mit rotem Zwerg, Unterzwerg, fehlerhafte Parallaxe |

**Qualitätsfilter für Fehlmessungen.** In DR4 sortiert schon die Abfrage unzuverlässige Astrometrie aus (siehe Abschnitt 1). Für DR3 gab es dafür den Vertrauenswert `fidelity_v2` (Rybizki et al. 2022, `external.gaiaedr3_spurious`): Unter 0,5 wurde ein Stern grau gekennzeichnet und zählte nicht mit. Wie nötig so ein Filter ist, zeigte eine DR3-Kachel Richtung Milchstraßenzentrum:

| | vor dem Filter | glaubwürdiger Rest | übrige Kacheln |
|---|---:|---:|---:|
| Sterne in der Kachel | 83 133 | **20 810** | ~18 200 |
| RUWE (Median) | 1,58 | 1,02 | 1,03 |
| „HR-Sonderlinge“ | 30 % | **2,6 %** | 2 % |

62 323 Sterne (75 %) waren Scheinnachbarn – nach dem Filter verhält sich die Kachel wie alle anderen.

**Bessere Detektoren – Vorher/Nachher auf denselben 925 734 echten Sternen** (Gaia DR3, gemessen vor der Umstellung auf DR4):

| Detektor | vorher | nachher | Änderung |
|---|---:|---:|---|
| HR-Sonderling | 12 642 (1,37 %) | **494** (0,05 %) | Dichte statt σ-Abstand: bekannte Gruppen (Doppelstern-Band, Riesen, Unterzwerge) zählen nicht mehr |
| Unsichtbarer Begleiter | 105 340 (11,4 %) | **89 403** (9,7 %) | Schwelle je Helligkeit |
| Infrarot-Überschuss | 6 490 | 7 697 | 4 609 jetzt über Ks verglichen (unabhängig von W1) |
| Schnellläufer | 2 413 | 2 540 | gegen den LSR; 1 072 mit voller 3D-Geschwindigkeit |

**Stern-Werkzeuge zum Entdecken**

- **Gruppen finden (Sternhaufen & Bewegungsgruppen, `scanner/haufen.py`):** Sucht im Umkreis eines Sterns ohne Vorwissen nach Sternen, die nah beieinander stehen *und* sich gleich bewegen. Stufe 1: [HDBSCAN](https://scikit-learn.org/stable/modules/clustering.html#hdbscan) (Campello et al. 2013) in Ort + Querbewegung – dasselbe Verfahren wie die Haufen-Durchmusterung von Hunt & Reffert (2023). Stufe 2: Für jeden Kandidaten die gemeinsame 3D-Bewegung per **Konvergenzpunkt-Methode** (aus den Querbewegungen allein, weil die Blickrichtungen verschieden sind) und damit perspektivisch richtige Mitglieder. Zwei Kontrollen: **Kontrast** (so viel mehr Sterne mit dieser Bewegung, als bei der Dichte dort zu erwarten) und eine **Kontrollprobe mit vertauschten Bewegungen**. Funde werden mit Hunt & Reffert (2023) abgeglichen – „nicht im Katalog“ heißt ausdrücklich *nicht* „neu entdeckt“.

  | Haufen (gemessen an DR3) | Mitglieder | Raumbewegung U, V, W (km/s) | Literatur (gerundet) | Kontrollprobe |
  |---|---:|---|---|---:|
  | Hyaden | 199 | −42,0 · −19,0 · −1,2 | ≈ −42 · −19 · −1 | 0 |
  | Plejaden | 1 166 | −6,8 · −28,2 · −14,2 | ≈ −7 · −28 · −14 | 0 |
  | Coma Berenices (Umgebung) | 43 | −1,5 · −5,3 · −0,8 | ≈ −2 · −5 · −1 | 0 |
- **Messfehler (Monte-Carlo):** Statt so zu rechnen, als wären die Messwerte exakt, werden je Stern viele mögliche wahre Werte gezogen – mit Gaias Fehlern *und* den Korrelationen zwischen Parallaxe und Eigenbewegung. Mitbeweger bekommen eine Wahrscheinlichkeit („94 % bewegt sich mit“, 1024 Stützpunkte), gebundene Paare ebenso; die Bahn wird zum **Bahnfächer** aus 200 Bahnen (~8 s) mit Spannweiten (16.–84. Perzentil); die Karte zeigt 50 davon. Die Fehlerspalten werden für ältere Kacheln automatisch nachgeladen.
- **Radialgeschwindigkeiten aus Spektroskopie (`scanner/spektren.py`):** APOGEE DR17 und GALAH DR3 füllen Lücken, wo Gaia keinen (oder einen ungenaueren) Wert hat – Zuordnung exakt über die Gaia-Nummer, Nullpunkt-Versatz gegen Gaia gemessen und abgezogen (+0,30 bzw. −0,17 km/s aus 32 561 bzw. 9 870 Vergleichssternen). Die 3D-Bewegung wird dafür nicht neu gerechnet: Der fehlende Anteil zeigt genau in Blickrichtung, `v_neu = v_alt + RV · r̂` direkt in der DuckDB-Sicht. Bilanz: +2 850 Sterne (die nahen, lichtschwachen Zwerge hat keine große Durchmusterung gemessen; die *Survey of Surveys* mit LAMOST brächte nur ~1 % mehr bei 660 MB Download).
- **Genaue Bahn (galpy):** Knopf „Bahn berechnen“ integriert die Bahn des Sterns über ±500 Mio. Jahre numerisch mit [galpy](https://www.galpy.org) (Bovy 2015) im Massenmodell der Milchstraße von McMillan (2017) – Perizentrum, Apozentrum, maximale Höhe, Exzentrizität, Umlaufzeit, Bahn als Linie in der Karte und Position zur gewählten Zeit. Dazu die Zugehörigkeit zu dünner Scheibe, dicker Scheibe, Halo oder Hercules-Strom nach Bensby et al. (2014). Hyaden-Stern HD 25825: 7,3–8,9 kpc, e = 0,10, 98,8 % dünne Scheibe. Rechnung im Hintergrund mit Zwischenspeicher (< 0,1 s je Bahn).
- **Gravitativ gebunden?** Jeder Mitbeweger wird wie bei El-Badry et al. (2021) geprüft: gleiche Parallaxe (3σ), Tempo-Unterschied quer zur Blickrichtung (bei gemeinsamer Entfernung, mit Perspektiven-Korrektur) kleiner als die Fluchtgeschwindigkeit √(2GM/s) mit Massen aus der Helligkeit (Pecaut & Mamajek 2013), Abstand innerhalb des Gezeitenradius. Gegenprobe GJ 338 A/B: 103 AE, 2,85 km/s < 4,5 km/s → gebunden.
- **Mitbeweger:** Sterne im Umkreis mit (fast) gleicher Geschwindigkeit – mit Perspektiv-Korrektur, wenn die Radialgeschwindigkeit fehlt („Kandidat“ statt „bestätigt“), und einer **Kontrollprobe**, wie viele Treffer durch Zufall zu erwarten wären. Gemessen an DR3: zum Hyaden-Stern HD 25825 **132 Mitbeweger bei ~1,3 zufällig erwarteten** – die Hyaden, per Klick wiedergefunden.
- **Lasso:** Gruppe in der 3D-Karte umkreisen (331 000 Sterne in ~0,5 s), Hervorhebung im HR-Diagramm, Kennzahlen, CSV-Export, Übernahme in die Prüfliste.
- **Freies Einfärben:** Farbe und Größe nach Entfernung, Tempo, Leuchtkraft, Farbindex, Infrarot (W1−W3), Höhe, RUWE oder Vertrauen; Skala über das 2.–98. Perzentil.
- **Fokus-Lupe** (zuschaltbar, Taste F): Sterne rund um den Zeiger werden direkt im Vertex-Shader hervorgehoben; in dichten Feldern nur eine feste Auswahl. Standard bleibt der Einzelklick.

**Wie gut sind die Detektoren? – Injection-Recovery** (`python -m scanner.validierung --karte`)

In echte Sterne wird eine künstliche Auffälligkeit bekannter Stärke eingebaut, dann laufen die Detektoren ganz normal. Der wiedergefundene Anteil zeigt die Empfindlichkeit, die Trefferquote ohne Einschleusung die Grundrate. Gemessen am 16.12.2026 an 400 000 Sternen aus 89 von 192 **Gaia-DR4**-Kacheln, 1 000 Testfälle je Stärke (Zählfehler je Quote höchstens ±1,6 Prozentpunkte):

| Detektor | Grundrate | 50 % gefunden ab | was die Messung gezeigt hat |
|---|---:|---|---|
| Schnellläufer | 0,278 ± 0,008 % | +195 ± 2 km/s Querbewegung | verhält sich wie konstruiert (Schwelle 200 km/s gegen den LSR); bei +250 km/s ab 50 pc 95–100 % in jeder Entfernung und Farbe |
| Unsichtbare Begleiter | 4,30 ± 0,03 % | RUWE zwischen 1,4 und 1,6 | ab RUWE 1,6 werden 91 % gefunden. Mehr geht nicht: Beim Rest deutet die Bildanalyse auf zwei aufgelöste Sterne, die bewusst nicht gemeldet werden |
| Infrarot-Überschuss | 0,048 ± 0,003 % | nie: höchstens 49 %, weil jeder zweite Stern für WISE zu schwach ist oder störende Nachbarn hat | empfindlich für heiße und sonnenähnliche Sterne (0,5 mag ab 50 pc: 52–89 %), kaum für ferne späte M-Zwerge (1–6 % ab 100 pc) – deren W3-Messung ist zu verrauscht |
| HR-Sonderlinge | 0,045 ± 0,003 % | 2,60 mag zu dunkel (3 mag: **66 %**) | sonnenähnliche Sterne 2 mag zu dunkel: 76–84 % ab 50 pc; späte M-Zwerge jenseits von 200 pc nur 2 % |

**Vom blinden Fleck zum Verdunkelungs-Test:** Der Dichte-Vergleich allein fand eingeschleuste „zu dunkle“ Sterne kaum (3 mag: 5 %): 2–3 mag unter der Hauptreihe stehen im Median 78–152 andere Sterne, er meldet aber nur fast einsame Stellen. Das zweite Kriterium fragt deshalb physikalisch: Steht der Stern tiefer als *jede* Hauptreihe, die Metallgehalt und Alter erlauben (PARSEC-Isochronen, Metall-Untergrenze je nach Bewegung des Sterns)? Zusammen mit einer sauberen Stichprobe nach Gaia Collaboration, Babusiaux et al. (2018) stieg die Quote bei 3 mag von 5 % auf **78 %** (an DR3; an DR4 gemessen: 80 %, mit eingerechnetem Modellfehler 66 %) – bei weniger Treffern insgesamt (312 statt 633). **Verbliebene Grenze:** Für späte M-Zwerge jenseits von 150 pc bleibt der Detektor schwach (2 mag an DR4: 2–5 %).

**Empfindlichkeitskarte** (`--karte`): dieselbe Messung nach Entfernung × Sternfarbe, als Tabelle in `daten/validierung.json` und in der App unter *Ebenen → Wie gut sind die Detektoren?*.

**Wie viele Treffer wären reiner Zufall?** Jede Auswertung schätzt, wie viele Treffer ohne echte Auffälligkeit zu erwarten wären, und zeigt das neben der Trefferzahl. Infrarot und RUWE: die Verteilung wird am Median gespiegelt – was auf der „falschen“ Seite über der Schwelle liegt, ist Rauschen. Schnellläufer: Monte-Carlo mit Gaias Messfehlern. HR: exakte Wahrscheinlichkeit für so wenige Nachbarn, bedingt auf die Sterne der weiteren Umgebung (`scanner/diagramm.py`). Trefferzahlen: [README](../README.md#ergebnisse-und-benchmarks).

**Wie viele Infrarot-Treffer sind nur Galaxien dahinter?** (`scanner/hintergrund.py`) WISE sieht unscharf. Liegt eine ferne, staubige Galaxie im selben Bildpunkt, zählt ihr Licht zum Stern. Für jeden Treffer wird ausgerechnet, wie hell sie sein müsste und wie oft so eine zufällig nah genug steht. Für einen einzelnen Stern ist das selten (bei drei von vier Treffern unter 0,2 %), bei 777 828 bewerteten Sternen (alle 192 Kacheln) kommt es trotzdem rund 300-mal vor. Darum zeigt die Infotafel beides.

- **Gezählt, nicht angenommen.** Fast alle in Frage kommenden Galaxien haben W3 = 11,5 bis 13. Normale WISE-Aufnahmen sind dort zu verrauscht und täuschen fast doppelt so viele Quellen vor. Gezählt wurde deshalb am nördlichen Ekliptikpol, wo WISE rund 75 statt 12 Aufnahmen hat (45 Felder), die Höhe kommt aus 56 Feldern über den ganzen Himmel: **416 ± 18** Galaxien heller als W3 = 12 je Quadratgrad, **1 603 ± 76** heller als 13. In der Milchstraßenebene gilt ein Gitter aus 468 Feldern.
- **Geprüft.** In einer Simulation mit einzeln gewürfelten Galaxien meldet der Detektor so viele Fälle, wie die Rechnung vorhersagt (innerhalb des Zählzufalls). Ab welchem Abstand AllWISE zwei Quellen trennt, ist an 103 112 Sternen gemessen.
- **Zweites Indiz:** Liegt die WISE-Quelle auffällig neben dem Stern? Das trifft auf 10 % der Treffer zu statt auf 5 %, die zufällig zu erwarten wären.
- **Grenze:** In der Milchstraßenebene (\|b\| < 5°) ist die Trefferquote mit 4,1 ± 0,2 % achtmal so hoch wie abseits davon (0,50 ± 0,03 %). Einzelne Quellen erklären das nicht (dort sind nur rund 18 Fälle zu erwarten). Flächig leuchtender Staub ist die naheliegende Ursache; er ist in der Rechnung nicht enthalten.

Zusätzlich bekommt **jeder Treffer eine Wahrscheinlichkeit**, dass er bei erneuter Messung wieder über der Schwelle läge (Infrarot: Φ(z − Schwelle); Schnellläufer: 1024 Stützpunkte innerhalb der Messfehler; HR: Ziehungen der Parallaxe gegen den k-d-Baum). Die Infotafel zeigt sie als „Sicherheit“.

**So werden die Wahrscheinlichkeiten gerechnet.** Für Schnellläufer, Mitbeweger und gebundene Paare gilt jeder Stern nacheinander an 1024 gleichmäßig verteilten Punkten innerhalb seiner Messfehler als „wahr“ (Quasi-Monte-Carlo, [Sobol-Folge aus SciPy](https://docs.scipy.org/doc/scipy/tutorial/stats/quasi_monte_carlo.html)). Gezählt wird, wie oft er die Bedingung erfüllt. Alle Sterne bekommen dieselben Punkte, darum hängt ein Ergebnis nur vom Stern selbst ab.

| Gemessen am 01.01.2027 | mittlerer Fehler | größter Fehler | andere Reihenfolge der Sterne |
|---|---:|---:|---|
| Schnellläufer, vorher 1000 Zufallszahlen | 0,011 | 0,068 | bis 0,08 anders |
| Schnellläufer, jetzt | 0,001 | 0,006 | gleich |
| Mitbeweger, vorher 200 Zufallszahlen | 0,019 | 0,095 | anders |
| Mitbeweger, jetzt | 0,003 | 0,012 | gleich |

Verglichen ist mit 2 × 16 384 anders verteilten Punkten an 1149 unsicheren Schnellläufern (knapp über der Schwelle bis weit darüber, Unsicherheit unter 1 bis über 30 km/s) und für 40 Grenzfälle mit einer getrennt geschriebenen Rechnung mit 400 000 Zufallszahlen (größter Unterschied 0,003).

**Widersprüchliche Korrelationen.** Gaia gibt je Stern drei Korrelationen zwischen Parallaxe und Eigenbewegung an. Passen sie nicht zusammen, gibt es keine Verteilung dazu. Ursache können Rundung, beschädigte Daten oder Werte aus verschiedenen Quellen sein. Früher schaltete ein solcher Stern die Korrelationen für bis zu 2000 Sterne ab. Jetzt bekommt nur er selbst die nächstliegende zulässige Matrix. Im Katalog vom 01.01.2027 war kein Schnellläufer betroffen.

**Grenze: die Vorauswahl.** Die Wahrscheinlichkeit berücksichtigt nur Messfehler. Geprüft werden aber Sterne, die schon über 200 km/s gemessen sind, und langsame Sterne sind viel häufiger als schnelle. Darum rutschen mehr Sterne über die Schwelle hinauf als hinunter (Eddington 1913). In einer Probe mit bekannter Wahrheit waren 161 Sterne zu Unrecht gemeldet, die Rechnung erwartete 144. Angezeigte 50 bis 60 % waren in Wahrheit 51 %, über 90 % ist der Unterschied klein. Diese Zahlen sind explorativ. Lösen lässt es sich, indem die tatsächliche Häufigkeit der Geschwindigkeiten als Vorwissen eingeht, geschätzt aus dem Katalog nach Abzug der Messfehler. Eine einfache Näherung überschoss (180 statt 161) und wird nicht verwendet. Nötig ist ein vorab festgelegter Plan mit getrennten Eich- und Prüfsternen, wie bei den [Lichtkurven](eichung_lichtkurven.md).

**Gegen Bekanntes geprüft** (`--goldstandard`, `konfiguration/goldstandard.toml`; gemessen am 16.12.2026 an 89 von 192 DR4-Kacheln): Sechs der Literatur-Objekte, bei denen ein Detektor anschlagen soll, liegen im Katalog, **vier** werden gemeldet – die Scheiben um TW Hydrae und V4046 Sgr als Infrarot-Überschuss, Kapteyns Stern und HD 84937 als Schnellläufer. Verpasst werden die Trümmerscheiben AU Mic und HD 107146. Die Gegenproben Barnards Stern und Tau Ceti bleiben still. **Hipparcos–Gaia-Anomalie** (Kervella et al. 2022, 25 Jahre Abstand, unabhängig von Gaias Bahnlösungen): Von 911 Sternen mit deutlicher Anomalie und ohne sichtbar hellen Begleiter meldet der Detektor 535 = **59 ± 2 %**. Mehr ist nicht zu erwarten, denn die Anomalie zeigt auch Begleiter mit Umlaufzeiten von Jahrzehnten. **Gaias eigene Bahnen** übernimmt der Detektor direkt: 31 597 von 32 061 (98,6 %), Sterne über der Hauptreihe nicht mitgezählt. Weitere 13 953 Bahnen stehen nur in der Nebentabelle, weil Gaia sie selbst nicht übernommen hat – sie werden nicht gemeldet.

**Gegen veröffentlichte Infrarot-Listen** (`--literatur`; gemessen am 16.12.2026 an 89 von 192 DR4-Kacheln): Alle sieben Dyson-Kandidaten aus *Project Hephaistos* (Suazo et al. 2024) zeigen einen klaren Überschuss (14 bis 55σ), und bei allen sieben bleibt die **Herkunft offen**: Ohne das zusätzliche Licht wäre der Stern für WISE unsichtbar. Bei D und E (25σ und 19σ) hat das James-Webb-Teleskop **Hintergrundgalaxien** etwa 1″ neben dem Stern gefunden (z = 0,92 und 0,41; Zackrisson et al. 2026), neben A, B und G liegt eine Radioquelle (Ren et al. 2024). Von den Trümmerscheiben-Sternen bei Cotten & Song (2016) liegen 598 im Katalog, 525 davon lassen sich bewerten. Bei **298** findet der Detektor einen Überschuss, 157 belegt und 141 mit offener Herkunft; bei den übrigen 227 liegt er unter der 5σ-Schwelle. Über 3σ liegen 64 % der sicheren und 78 % der übrigen Einträge.

**Lichtkurven aus Gaia DR4** (`scanner/lichtkurve.py`, Knopf „Lichtkurve laden“): DR4 enthält erstmals für praktisch alle Sterne die Einzelmessungen von 2014–2020. Gesucht werden Einbrüche über 5σ. Die erste Fassung meldete bei 30 laut Gaia *unveränderlichen* Sternen 14 Einbrüche, aber nur eine Aufhellung – ein einseitiger Messeffekt: Dem G-Kanal fehlt gelegentlich Licht. Echte Verdunkelungen müssen auch in BP und RP auftauchen, die mit eigenen Fenstern messen. Mit dieser Bedingung bleibt kein Fehlalarm, auch nicht bei 30 vorher ungesehenen Sternen. Enge Doppelsterne schwanken dauernd; dafür gilt ein zweites Kriterium (Streuung über dem 2-Fachen des Messfehlers und Asymmetrie M > 0,25 nach Cody et al. 2014). Die Messfehler enthalten den [Zusatzfehler der ESA](https://www.cosmos.esa.int/web/gaia/dr4-coefficients-for-photometric-error-renormalization): Ohne ihn streuten ruhige Sterne im Median 1,77-mal so stark wie angegeben, mit ihm 1,08-mal. Der Faktor 2 ist nach vorab festgelegtem Plan geeicht; an unbeteiligten Sternen werden 10 von 10 Bedeckungsveränderlichen erkannt, 1 von 19 ruhigen Sternen fällt auf ([Eichung](eichung_lichtkurven.md)). **Grenze:** 45–90 Messungen in 5,5 Jahren – die bekannten, tagelangen Einbrüche von KIC 8462852 („Tabbys Stern“) hat Gaia nicht erwischt.

**Gruppensuche gegen Hunt & Reffert (2023)** (`--gruppen`): Die Schwelle „Kontrast“ ist **gemessen statt geschätzt**. In 12 Feldern um bekannte Haufen (DR3) wurde dieselbe Suche zusätzlich mit vertauschten Bewegungen ausgeführt: Zufallsgruppen erreichen dort höchstens einen Kontrast von 3,7 (99 %: 3,5). Ab 4 bleibt keine einzige Zufallsgruppe übrig, bei 2 wären es schon 20. Deshalb gilt jetzt `min_kontrast = 4` (vorher 5, gleiche Trefferzahl). Die Suche findet viele der bekannten Gruppen als Kandidaten, aber die meisten Einträge bis 250 pc sind große, lockere Bewegungsgruppen (HSC, CWNU mit r50 = 10–35 pc), deren Kontrast im Bereich des Zufalls liegt (1–3). Von ihnen lassen sich mit dieser Methode nur die deutlichen sicher vom Zufall trennen – etwa Chamaeleon I (Kontrast 25), HSC 759, HSC 749, HSC 590, Platais 3. **Trefferquote an DR4:** Von den 12 Haufen, deren Himmelsgegend schon geladen ist, werden 7 gefunden – alle 6 mit mehr als 20 Mitgliedern, aber nur 1 von 6 kleineren. (An DR3 waren es 17 von 39.) Bei nur 12 Haufen ist das noch eine grobe Zahl. Eingeschleuste künstliche Haufen mit 40 und mehr Sternen findet die Suche zu 86–100 %; in 31 Feldern ohne Haufen meldet sie 4 Gruppen, ob echt oder Zufall, ist offen.

**Automatische Falsch-Positiv-Prüfung** (`scanner/pruefung.py`), getrennt von der menschlichen Entscheidung gespeichert (SQLite):

- **Lokal:** Lage zur Milchstraßen-Ebene (|b| < 10°), Entwicklungsstand, Doppelstern (RUWE), WISE-Qualität und die **2MASS-Gegenprobe** – zeigt sich der Überschuss auch in Ks − W3 (≥ 0,5 mag) oder nur gegenüber W1?
- **Archiv – zwei gebündelte ADQL-Abfragen für alle Kandidaten:** (1) Gaia-Klassifikation (DSC-Wahrscheinlichkeit Galaxie/Quasar, `in_galaxy_candidates`), Veränderlichkeit, AllWISE-Zuordnung (Abstand, Nachbarn, Mehrfachpartner), ausgedehnte Quelle (`ext_flag`), Signal/Rauschen W3/W4; (2) helle Gaia-Nachbarn innerhalb der WISE-Auflösung per `CONTAINS(POINT, CIRCLE(…, 15″))`.
- **SIMBAD** über Sesame: bekannte natürliche Infrarotquellen (junge Sterne, AGB-Sterne, Be-Sterne …).
- **Urteil in fester Rangfolge:** Artefakt > natürlich erklärbar > unvollständig > ungeklärt. Fehlen Daten, steht dort „unvollständig“.

- **Argus in der App** (`argus/anwenden.py`, `webapp/galaxis_argus.py`): Die Urteile aller 3 641 552 Sterne sind vorberechnet, jeweils vom Netzpaar, das weder den Stern noch seine Infrarot-Verwandten gelernt hat. Nur die Begründung rechnet der Server beim Anklicken, mit dem Netz in reinem NumPy; es stimmt mit PyTorch (64 Bit, Prozessor) auf 1,5 · 10⁻¹³ überein. 3 335 807 Sterne sind beurteilbar, 16 261 bei mindestens einer Frage gemeldet. Die Ähnlichkeitssuche vergleicht exakt mit allen Sternen (32 Richtungen, 8 Bit), Sterne mit gemeinsamer Infrarotquelle zählen nicht. Gemessen: Urteil mit Begründung 0,5 s, ähnliche Sterne 0,6 s.

</details>

<details>
<summary><b>4 · Echtzeit-3D-Rendering</b> — GLSL, Belichtung, Tone Mapping, GPU-Picking, Kamera-Anker</summary>

<br>

- **Eigene Shader-Pipeline** (Three.js, WebGL2): Position (geradlinig über ±300 000 Jahre oder aus der Bahnrechnung), Punktgröße (aus M_G und Entfernung) und Farbe (BP−RP → Temperatur → Schwarzkörperfarbe) entstehen im Vertex-Shader; additive Mischung in Float-Rendertargets, UnrealBloom und **Khronos-PBR-Neutral-Tone-Mapping** (dichte Gebiete werden komprimiert statt weiß abgeschnitten, die Farbe bleibt erhalten).
- **Verdichtung heller Stellen:** Ein eigener Nachbearbeitungs-Durchgang staucht den hellsten Farbkanal sanft (unter 0,4 unverändert, nie über 0,92). Dichte Haufen werden so nicht weiß, während jeder Einzelstern sichtbar bleibt.
- **Belichtungsautomatik** (`belichtung.ts`): Alle 250 ms werden höchstens 8 000 Sterne auf den Bildschirm projiziert und je Zelle eines Rasters ihre Leuchtfläche summiert; das 97-%-Quantil der belegten Zellen bestimmt die Helligkeit pro Stern (weich nachgeführt, τ = 0,35 s) – mit einer Untergrenze, damit einzelne Sterne nie verschwinden. Ab extremer Dichte (1,4 Mio. Sterne aus der Ferne) darf die Untergrenze sinken (bis 0,06) und der Leucht-Effekt wird schwächer – sonst verschwimmt alles zu einem strukturlosen Nebel.
- **Marker-Durchgang auf geteilten Puffern:** Eine zweite `Points`-Geometrie teilt sich alle GPU-Puffer mit den Sternen und zeichnet über einen Index-Puffer nur die markierten – kein doppelter Speicher. Normale Transparenz statt additiv; Größe (9–15 px) und Deckkraft (≥ 55 %) passen sich der Markerdichte an, ein dunkler Saum hebt die Ringe auch vor dichtem Sternfeld ab.
- **GPU-Color-Picking** (`picking.ts`): Nur ein 21 × 21-Pixel-Ausschnitt um den Zeiger wird (per `camera.setViewOffset`) in ein Offscreen-`WebGLRenderTarget` gezeichnet – jeder Stern mit `gl_VertexID + 1` als 24-Bit-RGB-Farbe, ohne Mischung, mit Tiefentest. Ein `readRenderTargetPixels` liefert den Stern nächst der Mitte.

  | Sterne im Bild | CPU-Projektion (vorher) | GPU-Picking | Faktor |
  |---:|---:|---:|---:|
  | 40 491 | 0,50 ms | 0,31 ms | 1,6× |
  | 226 065 | 2,89 ms | 0,34 ms | **8,5×** |

  Der Aufwand auf dem Hauptthread bleibt nahezu konstant. Weil derselbe Vertex-Shader benutzt wird, trifft das Picking auch auf der kosmischen Zeitachse exakt (30/30 Stichproben bei +250 Mio. Jahren).
- **Kamera-Anker** (`kamera.ts`): *mitfliegen*, *mitdrehen* (zusätzlich mit dem Umlauf um das Zentrum – der Anker steht im Bild still, die Galaxis dreht sich vorbei) oder *fest*. Angewendet wird nur die Änderung je Bild, eigene Kamerabewegungen bleiben als Versatz erhalten; einem Stern wird über seine Gaia-Nummer auch über das Nachladen hinweg gefolgt. Gemessen: Bildposition des Ankers über 30 Mio. Jahre konstant auf drei Nachkommastellen.
- **Helligkeitsregler:** Belichtungskorrektur in Blendenstufen zusätzlich zur Automatik – in der Galaxis-Totale bestimmt sonst der dichte Klumpen um die Sonne die Belichtung und die Scheibe bleibt dunkel.
- **Online-Demo ohne Server** (`webapp/statisch.py`, `statisch.ts`): `npm run build:demo` baut dieselbe Oberfläche als statische Seite; `python -m webapp.statisch` exportiert eine repräsentative Auswahl (alle seltenen Treffer + Planetensterne + gleichmäßige Stichprobe) mit allen Werten der Infotafel in **eine** spaltenweise Binärdatei. Der Browser baut die Stern-Details selbst; Funktionen mit Server-Rechnung zeigen „nur lokal“. → **[Demo öffnen](https://voyeger12.github.io/gaia-scanner/demo/)**
- **Gekoppelte 2D/3D-Ansicht:** Ein Rechteck im HR-Diagramm (M_G gegen BP−RP) blendet in der 3D-Karte alle anderen Sterne ab.

</details>

<details>
<summary><b>5 · Qualität, Sicherheit &amp; Betrieb</b> — Tests, CI, Validierung, Ein-Klick-Start</summary>

<br>

- **Python-Tests mit pytest** (`python -m tests.parallel_lauf` verteilt sie auf alle Kerne)**:** Fehlalarm-Schätzung (gespiegelt, exakt bedingt) und Wahrscheinlichkeit je Treffer, Nullpunkt je Stern, 3D-Staubkarte (FITS-Teil-Download, Aufsummieren, Verkleinern), IPD- und WISE-Ausschlüsse, Goldstandard-Bewertung, Herkunftsangaben, Injection-Recovery (Einschleusen verändert nur die Ziele, Empfindlichkeit steigt mit der Stärke), Infrarot-Vergleich mit Messfehlern (Fehlalarmquote bei verrauschten Sterne wie erwartet, steiler Farbverlauf), Farbgüte nach Riello, RUWE nur für unsichtbare Begleiter, Teil-Abfragen bei zu großen Kacheln, Gruppensuche (künstlicher Haufen, Hyaden-Perspektive, reiner Zufall ergibt keine Gruppe, Kontrollprobe), Monte-Carlo (gezogene Fehler und Korrelationen, 50-%-Grenzfall, Bahnfächer = Einzelbahn), Spektroskopie-Zuordnung samt 3D-Bewegung, Export der Online-Demo, Sprache je Anfrage und vollständige zweisprachige Tabellen, Bahnen (galpy gegen astropy, Sonnenbahn, Kraftfeld-Tabelle gegen galpy), Datenübergaben, Schutz vor fremden Webseiten, Gebunden-Prüfung samt Perspektive, Detektor-Methoden, Physik-Invarianten, Koordinaten, Kachelgrenzen, verlustfreie IDs, Binärformat, Detektoren, Prüfregeln, DR4-Brücke, Schema-Evolution, simuliertes Archiv (429-Pause und Fortsetzen, Abbruch mitten in einer Kachel, abgelaufene Sitzung), API-Tests mit `TestClient`, Gleichverhalten von Demo und echten Daten (TESS, 2MASS).
- **Tests der Oberfläche mit Vitest:** Online-Demo (Stern-Details im Browser wie auf dem Server), Sternbahnen gegen galpy, Belichtung und Fokus gegen die Projektion von three.js, Kamera beim Mitfliegen und Mitdrehen, Ringe und Filter, teilbare Links, Binärformat, Sprachpaket (gleiche Schlüssel, Platzhalter und HTML-Tags in beiden Sprachen), Picking-Kodierung, Werkzeuge.
- **Tests der Tests** (`python -m tests.mutationspruefung`)**:** In Kopien des Projekts werden gezielt einzelne Fehler eingebaut (vertauschte Vergleiche und Rechenzeichen, um 10 % veränderte Zahlen). Schlägt kein Test an, fehlt einer.
- **CI** (GitHub Actions): Windows/macOS/Ubuntu mit Python 3.14, dazu 3.13 auf Windows und Ubuntu; Einrichtung der Anwender auf allen dreien; Typprüfung mit **mypy**, und ein Frontend-Job mit Typprüfung, Tests und Produktions-Build. `alle-pruefungen` fasst alles zusammen und ist nur grün, wenn jeder Job erfolgreich war.
- **Laufzeit und Pakete:** ausgeliefert wird für Python 3.14, 3.13 läuft auch. `uv.lock` legt alle Versionen fest, daraus entstehen `requirements.txt` (68 Pakete) und `requirements-dev.txt` mit SHA-256-Prüfsummen für alle Systeme. `einrichten.py` baut die Umgebung daneben auf, prüft sie und tauscht erst dann. `scanner/laufzeit.py` warnt, wenn Python oder OpenSSL keine Sicherheitsupdates mehr bekommen. Gründe: [E14 und E15](entscheidungen.md#e14).
- **Modernisierung geprüft (01.01.2027, alt gegen neu):** Python 3.12 mit Intel MKL gegen Python 3.14 mit OpenBLAS und neuen Paketständen, derselbe Katalog mit 3 641 552 Sternen. Keine Markierung ändert sich. 1 120 gespeicherte Wahrscheinlichkeiten und Erwartungswerte weichen in den letzten Rechenstellen ab, relativ höchstens 7,5 · 10⁻¹⁵. Die Auswertung dauert gleich lang: 136 und 140 s vorher, 131 und 138 s jetzt (je zwei Läufe im Wechsel, Windows). Die Python-Umgebung schrumpft von rund 1,4 GB auf 0,7 GB.
- **Herkunft jedes Ergebnisses** (`scanner/herkunft.py`): Auswertungen, Validierungsberichte und Exporte nennen den Code-Stand (git-Commit, „geändert“ bei lokalen Änderungen), einen Fingerabdruck der Einstellungen (SHA-256 über config.toml) die Paketversionen und Prüfsummen (SHA-256) der Daten – ein Ergebnis lässt sich so später genau zuordnen.
- **Sicherheit:** Zugangsdaten nur lokal (Anmeldedialog in der App, Datei per `.gitignore` ausgeschlossen; nie im Klartext gespeichert: unter Windows mit DPAPI verschlüsselt, unter Linux und macOS im Schlüsselbund des Systems, `scanner/archiv/tresor.py`), Passwort weder geloggt noch zurückgegeben (getestet). Filterwerte als SQL-Parameter, Spaltennamen nur aus einer Positivliste, Eingaben mit Pydantic validiert. Der lokale Server nimmt nur Anfragen an diesen Rechner und aus der eigenen Oberfläche an (`webapp/schutz.py`: Prüfung von `Host`, `Origin` und `Sec-Fetch-Site` gegen CSRF und DNS-Rebinding); eine Content-Security-Policy verbietet fremde Skripte und das Einbetten der Seite. Alle Internetabrufe gehen durch `scanner/archiv/tor.py`, und `scanner/netzwache.py` sperrt im ganzen Prozess jeden anderen Server. Aufbau und Grenzen: [Sicherheitsarchitektur](sicherheitsarchitektur.md).
- **Zweisprachigkeit (i18n):** Die Oberfläche holt jeden Text über `t("schlüssel")` aus `texte/de.ts` bzw. `texte/en.ts`; das englische Wörterbuch ist als `Record<Schluessel, string>` getypt, TypeScript meldet also jeden fehlenden Text. Umschalten per Knopf **DE/EN** (gemerkt im Browser) oder `?lang=en`. Der Server setzt die Sprache je Anfrage in eine `ContextVar` – gleichzeitige Anfragen in verschiedenen Sprachen stören sich nicht, Hintergrund-Threads erben sie. Prüfergebnisse werden zweisprachig gespeichert und erst beim Anzeigen lokalisiert.
- **Betrieb:** `start.bat`/`start.sh` legen die virtuelle Umgebung an, prüfen die Python-Version und öffnen den Browser. Eine Demo-Galaxis (Anomalien, Demo-TESS-Kandidaten, 2MASS-Werte) verhält sich in allen Funktionen wie echte Daten.

</details>

---

## Engineering-Log

Probleme, die im Betrieb mit echten Daten aufgetreten sind – mit Ursache und Lösung:

| Symptom | Ursache | Lösung |
|---|---|---|
| Sterne „verwechselt“ | 19-stellige IDs liefen kurz über `float64` und wurden gerundet | Ganzzahl-Pfad durch die ganze Kette bis `BigInt64Array`, Regressionstest |
| Download blieb stundenlang stehen, „Anhalten“ ohne Wirkung | `astroquery` öffnet Verbindungen ohne Zeitlimit; antwortet das Archiv nicht, wartet der Aufruf endlos | Archiv-Arbeit in einem Hilfs-Thread mit Wächter: Anhalten wirkt sofort, nach 20 min wird die Kachel aufgegeben |
| „Anhalten“ wirkte erst nach Minuten | `job.abort()` greift nur vor dem Start eines Auftrags | Aufträge im Hintergrund starten, regelmäßig abfragen, per UWS `PHASE=ABORT` abbrechen |
| Archiv am Release-Tag überlastet | gemeinsame anonyme Warteschlange (50 Aufträge) | Pause statt Wiederholungsschleife, eigene Warteschlange per Login, Fortsetzen ohne Doppel-Downloads |
| HTTP 401 trotz gültigem Konto | abgebrochene Anmeldung hinterließ ein abgelaufenes Sitzungs-Cookie | Cookie verwerfen, genau ein neuer Versuch (getestet: keine Schleife) |
| DR4 lieferte 137 397 Sterne in 10 pc | Quellen übernehmen in dichten Feldern die Astrometrie eines Nachbarn | Bedingung auf `winning_source_id_astro` / `unreliable_astrometry` → 266 |
| Markierungen erst nach 576 Kacheln | Detektoren liefen nur am Ende des Downloads | Zwischen-Auswertung alle *N* Kacheln und beim Anhalten |
| Geladene Sterne praktisch unsichtbar | die Belichtungsautomatik dunkelte wegen des dichten Zentrums *alle* Sterne ab; sichtbar blieben nur die Markierungs-Ringe | Untergrenze für die Sternhelligkeit + Stauch-Durchgang für dichte Stellen |
| Eine Himmelskachel mit 4,6-mal so vielen „nahen“ Sternen | Fehlmessungen der Parallaxe im überfüllten Feld Richtung Milchstraßenzentrum | Vertrauenswert `fidelity_v2` laden und nachtragen, 62 323 Sterne ausgeklammert – danach unauffällig |
| Dichte Gebiete weiß | additive Überlagerung vieler Punkte, ACES zieht Lichter ins Weiße | Belichtungsautomatik (Raster + 97-%-Quantil) + Neutral-Tone-Mapping |
| Schwarze Vielecke am Himmel | near/far bis 1 : 25 Mio. → Himmelsdreiecke an der Fernebene abgeschnitten; dazu `pow(x, 2.0)` mit x < 0 (in GLSL undefiniert) | Tiefe der Himmelskugel fest setzen, Quadrate als Multiplikation |
| Kamera „verlor“ den Stern auf der Zeitachse | Nachladen beim Zoomen setzte das Folgen zurück | Folgen über die Gaia-Nummer, Kamera-Anker mit Delta-Nachführung |
| Browser-Speicher knapp bei Millionen Sternen | eine zweite Nachschlagetabelle über alle 19-stelligen IDs | Suche statt Tabelle (nur bei Klicks nötig), HR-Diagramm zeichnet eine Stichprobe – Spitze von 3,2 auf 2,7 GB, Start von bis zu 3,2 auf 0,9 GB |
| Hover kostete mit der Sternzahl wachsend Zeit | CPU projizierte alle Sterne pro Mausbewegung | GPU-Color-Picking (8,5× schneller bei 226 000 Sternen) |
| 12 642 „HR-Sonderlinge“ (1,4 %) bei einer 5σ-Schwelle | die Verteilung hat schwere Ränder: Doppelstern-Band, Riesen, Unterzwerge sind *normal*, liegen aber weit vom Median | Seltenheit im Diagramm (k-d-Baum) statt σ-Abstand → 494 |
| Neue Dichte-Methode meldete bei kleinen Stichproben fast alles | feste Nachbarzahl hängt von der Zahl geladener Sterne ab | Grenze relativ zur Stichprobe (3 pro Million), Untergrenze für seltene Paare; σ-Methode unter 20 000 Sternen |
| Bekannter Doppelstern GJ 338 A/B fehlte unter den Mitbewegern | seine Bahnbewegung (3,2 km/s) lag über der Tempo-Grenze für Sternhaufen | gebundene Partner erscheinen unabhängig von der Grenze |
| Sonne pendelte auf der Zeitachse zu weit | Kreisgeschwindigkeit (230) und Sonnentempo (245 km/s) stammten aus verschiedenen Quellen | alle Grundwerte aus einem Modell: McMillan (2017) mit der Sonnenbewegung von Schönrich et al. (2010) |
| Ein Testlauf rechnete Kacheln des **echten** Katalogs um | ein Test startete die App mit der echten Konfiguration, die Kataloge beim Start pflegt | Tests laufen nur noch in Wegwerf-Ordnern |
| Verschlüsselung ohne Sicherheitsupdates, obwohl alle Pakete aktuell waren | Python für Windows bringt sein eigenes OpenSSL mit. Version 3.0 in Python 3.12 wird seit September 2026 nicht mehr gepflegt, die Prüfung auf bekannte Lücken sah nur Pakete | Python 3.14 mit OpenSSL 3.5; GitHub prüft Python und OpenSSL mit, die App warnt beim Start |
| galpys C-Teil lädt unter Windows nicht (Bahnen ~30-mal langsamer) | Importtabellen selbst ausgelesen: die im galpy-Paket mitgelieferte GSL leitet ihre 108 `cblas_*`-Funktionen an Intels `mkl_rt.3.dll` weiter, die das Paket nicht mitbringt → Windows-Fehler 126 | Zuerst lieferte Intels Paket `mkl` die Datei (rund 600 MB, nicht quelloffen). Seit 01.01.2027 leitet `scanner/blas_weiterleitung.py` die Namen an das quelloffene OpenBLAS weiter, das SciPy mitbringt: 14 KB, ohne ausführbaren Code, vor jedem Laden geprüft. Eine Testbahn über ±500 Mio. Jahre ergibt dieselben Zahlen. Ein Test bemerkt, falls der C-Teil wieder fehlt |
| Kosmische Zeitachse: Halo-Sterne liefen auf falschen Bahnen oder fehlten | das frühere Modell (Schwingung um eine Kreisbahn) gilt nur für Scheibensterne; nach 1 Mrd. Jahren lag es 3 300–40 000 pc neben galpy | Bewegungsgleichung für jeden Stern auf der Grafikkarte gelöst |
| Epochenanzeige blieb zwischen 1 Mio. und 1 Mrd. Jahren stehen | ein Textschlüssel fehlte, ein erzwungener Typ verdeckte das vor der Prüfung | Schlüssel ergänzt, Typumgehung entfernt, Test für alle Größenordnungen |
| Tests für Belichtung und Kameradrehung bestanden auch mit eingebauten Fehlern | sie prüften nur die Grenzfälle | neue Tests gegen die Projektion von three.js und geometrische Eigenschaften |
| Ein falsches Vorzeichen in der Perspektive bei Doppelsternen wäre unbemerkt geblieben | der Test benutzte dieselben Richtungsvektoren wie der geprüfte Code | Vergleichswerte kommen jetzt aus astropy (`tests/test_unabhaengig.py`) |
| Abstand sehr enger Paare bis 0,8 % falsch | arccos verliert bei Winkeln unter 0,1″ Stellen | Winkel über Kreuz- und Skalarprodukt |
| Fünf DR3-Sterne standen doppelt im Katalog | zwei 2MASS-Quellen passten gleich gut, das Archiv lieferte beide Zeilen | zu einer Zeile zusammengefasst, widersprüchliche Werte gelten als unbekannt |
| 4 300 von 10 300 Schnellläufern waren keine; auf der Zeitachse schossen sie aus der Milchstraße | bei schwachen Sternen trifft Gaia manchmal eine falsche Linie, die Radialgeschwindigkeit liegt dann irgendwo bis ±1000 km/s. Verraten hat es die Richtung: 64 % der Schnellläufer flogen fast genau längs der Blickrichtung | Wahrscheinlichkeit je Stern für eine Fehlmessung (`scanner/rv_pruefung.py`); danach sind alle Richtungen gleich häufig (20/20/20/19/21 %) |
| 40 % der „dunklen“ Begleiter waren nicht belegt | Faustformel Leuchtkraft ∝ Masse⁴ und ein Vergleich mit der Hauptreihe statt mit der Bahn | Triage nach Shahaf et al. (2019): Was die Bahn eines leuchtenden Begleiters höchstens zeigen kann, wird je Stern ausgerechnet. Die so gefundenen dunklen Begleiter haben im Median 0,59 Sonnenmassen, wie Weiße Zwerge |
| Wackeln im Median 1,38-mal zu groß | aus RUWE und Tabellenmittelwerten gerechnet | Gaias eigener Messwert je Stern |
| 11 210 Infrarot-Treffer, davon 13–35 % aller sehr schwachen Sterne | WISE sieht diese Sterne nur, wenn etwas Fremdes mitleuchtet; die Zufallsrechnung zählte nur die sichtbaren mit | Sichtbarkeitsgrenze je Himmelsgegend, örtliche Messung fremden Lichts; Einstufung in belegt und „Herkunft offen“ statt Verwerfen. Von 298 bekannten Staubscheiben mit Überschuss in WISE sind alle erfasst (vorher 195) |
| Heiße Sterne galten als „unter jeder Hauptreihe“ | Sternmodelle begannen bei 300 Mio. Jahren | Modelle ab 30 Mio. Jahren, Modellfehler 0,085 mag eingerechnet |
| Karte brauchte 8,6 s bis zu den Sternen | Anfragen nacheinander, Antwort jedes Mal neu gebaut, 2,6 Mio. Nummern in Text verwandelt | gleichzeitig, Antwort im Speicher, Umwandlung erst bei Bedarf: 1,8 s |
| Auswertung dauerte bei 2,2 Mio. Sternen 9 Minuten | derselbe Ort wurde 1 752-mal ausgerechnet, Suche auf einem Kern | einmal je Stern, alle Kerne: 85 s bei gleichem Ergebnis |
| Infrarot-Treffer häuften sich bei schwachen, roten Sternen (bis 11 %) | ein Stern an der W3-Nachweisgrenze (Signal/Rauschen 3) zählte wie ein sauber gemessener | WISE/2MASS-Fehler laden; Erwartung gleitend, Bewertung gegen echte Streuung + eigenen Messfehler |
| HR-Detektor fand eingeschleuste Sterne 3 mag unter der Hauptreihe nur zu 4 % | dort lagen im Median 100 Nachbarn: lichtschwache rote Sterne mit durch Nachbarlicht verfälschter BP-Helligkeit | Farbgüte C* nach Riello et al. (2021), verfälschte Farben zählen nicht mit |
| „Unsichtbare Begleiter“ bei 9,7 % aller Sterne | über der Hauptreihe sind 32 % der Sterne „Wackler“ – gewöhnliche Doppelsterne mit hellem Partner | nur melden, wer nicht über der Hauptreihe steht → 4,5 % |
| Download pausierte mit „Archiv überlastet“, obwohl es ein Speicherfehler war | die 429-Erkennung fand „429“ mitten in einer Gaia-Nummer der Abfrage | nur die alleinstehende Zahl zählt; zu große Kacheln werden in Teilen abgefragt |
| Pflege brach beim Start für alle Kacheln ab | eine sehr alte Kachel hatte die Spalten für den Nullpunkt je Stern noch gar nicht | erst prüfen, ob beide Spalten da sind, sonst Kachel überspringen (Test mit „alten Kacheln“) |
| `dustmaps`/`healpy` ließen sich unter Windows nicht installieren | keine Windows-Pakete (WinError 193) | eigener FITS-Leser mit HTTP-Range-Abfragen + `astropy-healpix`; nur der Teil bis 260 pc wird geladen |
| Staub laut GSP-Phot ~0,45 mag, laut Karte ~0,05 mag | die Sonne sitzt in der staubarmen Lokalen Blase; GSP-Phot überschätzt nahen Staub (Andrae et al. 2023) | 3D-Karte als Standard, GSP-Phot nur als Rückfall |
| Infrarot: nur „gleitend“ statt Farbklassen änderte fast nichts | die Ursache war nicht die Einteilung, sondern fehlende Messfehler | WISE/2MASS-Fehler laden; echte Streuung je Farbe per Bisektion von der Messstreuung trennen |
| Bahnfächer zu grob (12 Ziehungen in 59 s) | ohne C-Teil ~20 s je Bahn | mit C-Teil 200 Ziehungen in ~8 s – so viele wie bei den Mitbewegern |
| Die Kommandozeile lud nach geänderten Einstellungen still die alten Daten | eine feste Cache-Datei für jede Abfrage | Cache je Abfrage (Name aus dem ADQL-Text) mit Metadaten; der Bericht nennt Abfrage, Code-Stand und Einstellungen |
| RUWE-Treffer ohne Fehlalarm-Wahrscheinlichkeit (99 %) | zwei Detektoren lieferten eine gleichnamige Spalte, beim Zusammenführen gewann die erste | eigene Spaltennamen je Detektor; ein Test und eine Sperre verhindern gleichnamige Spalten |
| Infrarot-Detektor fiel für Kacheln ganz ohne WISE-Werte still aus | pandas liefert bei einer leeren Textspalte Text statt Wahrheitswerten | Prüfung als Wahrheitswerte gerechnet; ein abgebrochener Detektor wird jetzt gekennzeichnet und in der Oberfläche gemeldet |
| Haufen-Check zählte richtig gefundene Haufen als verfehlt | bei überlappenden Katalogeinträgen bekam der Nachbareintrag die Gruppe | direkt gegen den Ziel-Haufen abgleichen (Test mit zwei überlappenden Einträgen) |
| Ein NaN in einem Ergebnis hätte die Antwort mit Fehler 500 scheitern lassen | JSON kennt kein NaN | zentrale Absicherung aller Antworten und des Demo-Exports |
| HDBSCAN fand im reinen Zufall „Gruppen“ | trennt auch große, lockere Bereiche ab (Streuung 4–20 km/s) | Kontrast gegen die Dichte + Kontrollprobe mit vertauschten Bewegungen; in Tests mit reinem Zufall: 0 Gruppen |
| DR4-Download brach ab: „Unknown column“ | zwei DR3-Spalten gibt es in DR4 nicht mehr | Spalten je Release in der Konfiguration. Beim Abgleich fielen zwei *stille* Folgefehler auf: Die DR3-Farbgüte läge für fast alle DR4-Sterne 3–15σ daneben, und `ipd_gof_harmonic_amplitude` bedeutet in DR4 etwas anderes |
| In DR4 fehlten gerade die Sterne mit Begleiter | bei Doppelstern-Lösungen ist `unreliable_astrometry` leer; `= 'False'` verwirft leere Werte | Bedingung erweitert: +541 Sterne in der ersten Kachel, gemeldete Begleiter dort 37 → 285 |
| Ruhige Sterne zeigten „Helligkeits-Einbrüche“ | dem G-Kanal fehlt gelegentlich Licht; ein zweiter Durchgang nach 106 min macht denselben Fehler | nur zählen, was BP und RP bestätigen; an neuen Sternen nachgeprüft |
| Einem Drittel des Katalogs fehlten die 2MASS-Helligkeiten | die ersten 23 Kacheln waren älter als die 2MASS-Anbindung, der Nachtrag kannte nur deren Messfehler | Nachtrag ergänzt; ein Test prüft, dass jede heute geladene Spalte auch nachgetragen wird |
| Die Praesepe wurde nie gefunden | eine Gruppe durfte höchstens 25 % aller Sterne im Umkreis stellen; dieser reiche Haufen stellt 34 % | zweiter Versuch mit lockerer Grenze, der Signifikanz *und* Kontrast bestehen muss: 952 Mitglieder; Plejaden 569 → 1 113 |
| Rechnung erwartete mehr Zufallstreffer, als es Treffer gab | die Zählung roter Quellen war als „gezählt minus Galaxien“ gespeichert; wo das um null schwankte, explodierte die Verlängerung zu hellen Quellen | Gesamtzahlen speichern, dünn besetzte Felder zum Mittel ihrer Breite ziehen; ein Test prüft die Obergrenze aus den Zählungen |
| Eine Kachel galt als fertig, aber 20 013 Sterne hatten keine Verbindung zu SIMBAD und Planeten | ein einzelner Serverfehler beim Schritt „alte Nummer“ wurde nur ins Protokoll geschrieben | Abfrage wiederholen, leere Spalten erkennen und nachtragen |
| DR4-Sterne ohne DR3-Partner (5 %) bekamen fremde Nummern | der Ersatzwert „eigene Nummer“ stimmt nur für DR3-Kacheln | in DR4 gilt „keine“; als 0 gespeichert, damit 19-stellige Nummern nicht zu Kommazahlen werden |
| Tests warteten minutenlang | einige fragten unbemerkt echte Archive ab | Verbindungen nach außen sind in allen Tests gesperrt |
| „15 von 234 Haufen gefunden“ | Haufen in noch nicht geladenen Himmelsgegenden zählten als verfehlt | nur Haufen mit ≥ 90 % geladener Umgebung zählen |
| Entfernungen im Mittel 2,2 % zu klein (S/N 10–15) | Kehrwert der Parallaxe ist bei Messfehlern verzerrt | A-posteriori-Verteilung wie bei Bailer-Jones; Abweichung jetzt 0,5 % |
| Hyaden wurden nicht als Haufen erkannt | sie stehen so nah, dass dieselbe Bewegung je nach Blickrichtung bis zu 7 km/s anders aussieht | zweite Stufe mit Konvergenzpunkt-Methode: 199 Mitglieder, Raumbewegung wie in der Literatur |
| Spektroskopie-Werte drohten falschen Sternen zugeordnet zu werden | Gaia-Nummern aus VizieR wurden über `pd.to_numeric` (Kommazahl) gelesen | exakte Ganzzahl-Umwandlung, vom Test gefunden, bevor echte Daten betroffen waren |
| Zwei Sicherheitsmeldungen erschienen erst nach dem Zusammenführen auf `main` | ein strengerer Regelsatz kam mit demselben Pull Request; dort zeigt GitHub nur Funde im geänderten Code, der ganze Bestand wird erst auf `main` geprüft | Fund als Anlass genommen: Das Protokoll machte Zeilenumbrüche entgegen seiner Beschreibung nicht unschädlich, jetzt mit Test. Nach neuen Prüfregeln immer auch `main` ansehen |
| Fehlte eine beschädigte Kachel, waren Anzahlen und Treffer unbemerkt zu klein | beschädigte Dateien wurden ausgelassen, damit die Karte nicht leer blieb; am Ergebnis stand das nicht. Die Tests prüften nur, dass die App weiterläuft | Datenlage an jedem Ergebnis und im Export ([Datenintegrität](datenintegritaet.md)); Tests bauen Schäden ein und prüfen das Ergebnis selbst |
| „Planeten“ mit 5 Jupitermassen auf Bahnen unter 14 Stunden | Gaia DR4 vertauscht bei manchen Bedeckungs-Doppelsternen Haupt- und Nebenstern; die Begleitermasse folgte aus dem falschen Stern | Listen der ESA angewandt, Begleitermasse dort unbekannt |
| Bahnfächer hätte 4–5 Minuten gedauert | galpy ohne C-Teil braucht je Bahn ~20 s; Mehrfach-Bahnen noch langsamer | Hauptbahn sofort, Fächer im Hintergrund nachgeliefert; ohne C-Teil 6 statt 20 Ziehungen |
| Sterne und Ringe bei 1,4 Mio. Sternen kaum erkennbar | Helligkeits-Untergrenze ließ Hunderte Sterne je Bildpunkt zu Nebel verschmelzen, Ringe verblassten auf 25 % | dichteabhängige Untergrenze, schwächerer Leucht-Effekt, Ringe ≥ 55 % mit dunklem Saum |
| „Die Sterne laufen bei 0 zusammen und danach in die andere Richtung“ | kein Fehler: geladen sind die *heutigen* Nachbarn; durch differentielle Rotation waren sie früher ein Bogen und werden es wieder (gemessen: 7,3 kpc → 186 pc → 7,3 kpc, Geschwindigkeit bei t = 0 stetig) | Erklärung direkt unter der Zeitachse |
| Wert außerhalb der eigenen Fehlerspanne (Kapteyns Stern: 0,81 bei 0,84–0,85 kpc) | die 200 Bahnen des Bahnfächers waren nur an 201 Punkten abgetastet, die Hauptbahn an 1001; der zentrumsnächste Punkt lag meist dazwischen | alle Bahnen gleich fein gerechnet, Wendepunkte per Parabel durch die Nachbarpunkte: 0,805 kpc bei 0,803–0,807, gleiche Rechenzeit |
