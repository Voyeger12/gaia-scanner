# Entscheidungen

Richtungsentscheidungen für Gaia Scanner mit Begründung, verworfenen Alternativen und Folgen. Einzelne Fehler stehen im [Engineering-Log](technik.md#engineering-log), Rechenverfahren in der [Technischen Dokumentation](technik.md), Regeln für die Arbeit in [CONTRIBUTING.md](../CONTRIBUTING.md).

**So wird die Liste geführt:** Einträge bleiben stehen. Gilt eine Entscheidung nicht mehr, wird nur ihr Stand auf „ersetzt durch E…“ gesetzt und eine neue ergänzt. Verbindlich sind ausschließlich Einträge mit dem Stand „gilt“. Eine geltende Entscheidung wird angewendet, ohne sie jedes Mal neu zu begründen; sprechen neue Befunde dagegen, wird sie neu besprochen. Die Einträge E1 bis E11 wurden am 31.12.2026 aus Doku, Code und Verlauf zusammengetragen; ihr Datum ist das der Umsetzung. Wo die damalige Begründung nicht schriftlich vorliegt, steht „rekonstruiert“.

| Nr. | Datum | Entscheidung | Stand |
|---|---|---|---|
| [E1](#e1) | 02.12.2026 | Lokale App mit Parquet-Kacheln und DuckDB | gilt |
| [E2](#e2) | 03.12.2026 | Online-Demo als statische Seite ohne Server | gilt |
| [E3](#e3) | 15.12.2026 | Gaia DR4 als einzige Sternquelle | gilt |
| [E4](#e4) | 15.12.2026 | WISE und 2MASS selbst zuordnen | gilt |
| [E5](#e5) | 16.12.2026 | Bahnen numerisch rechnen statt nähern | gilt |
| [E6](#e6) | 16.12.2026 | Tabellen an jeder Übergabe prüfen | gilt |
| [E7](#e7) | 16.12.2026 | Unglaubwürdige Radialgeschwindigkeiten gelten als unbekannt | gilt |
| [E8](#e8) | 17.12.2026 | Argus ergänzt die klassischen Detektoren | gilt |
| [E9](#e9) | 17.12.2026 | Argus 1.0 ist eingefroren | gilt |
| [E10](#e10) | 17.12.2026 | Argus rechnet in der App ohne PyTorch | gilt |
| [E11](#e11) | 31.12.2026 | Archiv-Passwort nie im Klartext | gilt |
| [E12](#e12) | 31.12.2026 | Jedes Ergebnis nennt seine Datenlage | gilt |
| [E13](#e13) | 31.12.2026 | Gemeinsame Entwicklungsregeln an einer Stelle | gilt |
| [E14](#e14) | 01.01.2027 | Python 3.14 und 3.13, Pakete mit Prüfsummen über uv | gilt |
| [E15](#e15) | 01.01.2027 | OpenBLAS statt Intel MKL | gilt |

<a id="e1"></a>
## E1: Lokale App mit Parquet-Kacheln und DuckDB

- **Warum:** Eine Datei je Himmelskachel macht den Download jederzeit unterbrechbar und fortsetzbar. Rekonstruiert: Der Katalog lässt sich auf dem eigenen Rechner ohne Datenbankserver abfragen.
- **Folgen:** Dateien können einzeln fehlen oder beschädigt sein. Damit muss jede Auswertung umgehen.

<a id="e2"></a>
## E2: Online-Demo als statische Seite ohne Server

- **Warum:** Jeder kann die Karte ohne Installation ausprobieren. Rekonstruiert: Es gibt keinen Server zu betreiben oder abzusichern.
- **Folgen:** Die Demo ist ein Export mit begrenzten Funktionen. App und Demo werden aus demselben Quelltext gebaut und müssen beide geprüft werden.

<a id="e3"></a>
## E3: Gaia DR4 als einzige Sternquelle

- **Warum:** DR4 misst Parallaxen 1,5-mal und Eigenbewegungen 3-mal genauer als DR3 (2 370 gemeinsame Sterne näher als 125 pc).
- **Verworfen:** DR3 und DR4 in der Oberfläche nebeneinander.
- **Folgen:** Grenzwerte aus DR3 gelten nie ungeprüft weiter. DR3 bleibt für Vergleiche über `konfiguration/config_dr3.toml` lesbar.

<a id="e4"></a>
## E4: WISE und 2MASS selbst zuordnen

- **Warum:** Für DR4 gibt es keine fertige Zuordnung. Das eigene Verfahren stimmte an einer Kachel mit der offiziellen DR3-Zuordnung bei 14 391 von 14 392 (WISE) und 15 151 von 15 151 Sternen (2MASS) überein.
- **Folgen:** Die Zuordnung ist eigener Code. Wird sie geändert, gehört diese Gegenprobe dazu.

<a id="e5"></a>
## E5: Bahnen numerisch rechnen statt nähern

- **Warum:** Die frühere Näherung (Schwingung um eine Kreisbahn) gilt nur für Scheibensterne und lag nach 1 Milliarde Jahren 3 300 bis 40 000 pc neben galpy.
- **Verworfen:** die bisherige Näherung.
- **Folgen:** Zeitachse und „Bahn berechnen“ benutzen dasselbe Massenmodell (McMillan 2017) mit dessen eigenen Grundwerten. Der Zentrumsabstand von 8 275 pc in der Karte wird dort bewusst nicht eingesetzt, weil Modell und Grundwerte zusammen angepasst wurden.

<a id="e6"></a>
## E6: Tabellen an jeder Übergabe prüfen

- **Warum:** Ein falscher Typ oder Wertebereich soll dort auffallen, wo er entsteht, und nicht als falsches Ergebnis am Ende.
- **Folgen:** Verletzt eine Tabelle ihren Vertrag (`scanner/vertraege.py`), hält der Vorgang an. Neue Spalten brauchen einen Eintrag im Vertrag.

<a id="e7"></a>
## E7: Unglaubwürdige Radialgeschwindigkeiten gelten als unbekannt

- **Warum:** 4 300 von 10 300 Schnellläufern beruhten auf falsch erkannten Spektrallinien.
- **Folgen:** `scanner/rv_pruefung.py` entscheidet für Detektor, Karte und Zeitachse gemeinsam.

<a id="e8"></a>
## E8: Argus ergänzt die klassischen Detektoren

- **Warum:** Argus findet ungewöhnliche Kombinationen von Messwerten. Die vier Detektoren prüfen je eine physikalische Frage und lassen sich einzeln nachrechnen.
- **Verworfen:** die Detektoren durch Argus ersetzen; ein allgemeines Sprachmodell statt eines eigenen Netzes.
- **Folgen:** Argus hat eine eigene Ebene in der App, Treffer beider Wege werden nicht vermischt.

<a id="e9"></a>
## E9: Argus 1.0 ist eingefroren

- **Warum:** Die veröffentlichten Ergebnisse müssen nachrechenbar bleiben. Die Schlussprüfung war einmalig, ihre Sterne sind verbraucht.
- **Folgen:** Modelle, Prüfplan und Kriterien ändern sich nicht. Programme für App und Paketbau kamen danach hinzu; auch mit ihnen müssen die Urteile bitgenau dieselben bleiben. Änderungen am Modell gehören in eine neue Version mit neuen Prüfsternen ([Prüfplan](../argus/PRUEFPLAN.md)).

<a id="e10"></a>
## E10: Argus rechnet in der App ohne PyTorch

- **Warum:** Rekonstruiert: Die App soll ohne Grafikkarte und ohne großes Zusatzpaket laufen.
- **Folgen:** Die Rechnung gibt es zweimal. Ein Test vergleicht beide (Abweichung höchstens 1,5 · 10⁻¹³).

<a id="e11"></a>
## E11: Archiv-Passwort nie im Klartext

- **Warum:** Eine lesbare Passwortdatei lässt sich kopieren.
- **Verworfen:** Klartextdatei, die nur durch `.gitignore` geschützt ist.
- **Folgen:** Windows verschlüsselt mit DPAPI, Linux und macOS nutzen den Schlüsselbund. Fehlt ein sicherer Speicher, gilt die Anmeldung nur bis zum Beenden der App. Programme unter demselben Benutzerkonto können das Passwort weiterhin abfragen.

<a id="e12"></a>
## E12: Jedes Ergebnis nennt seine Datenlage

- **Grundsatz und Umsetzung sind getrennt:** „Kein Ergebnis täuscht Vollständigkeit vor“ ist ein [Qualitätsprinzip](../CONTRIBUTING.md#zweck-und-anforderungen). Dieser Eintrag beschreibt die technische Umsetzung, Einzelheiten stehen unter [Datenintegrität](datenintegritaet.md).
- **Warum:** Werden beschädigte oder fehlende Kacheln nur ausgelassen, ändern sich Anzahlen und Treffer, ohne dass es jemand sieht.
- **Verworfen:** eine allgemeine Warnung in der App, die im Export verloren geht; ein Abbruch bei jeder Lücke.
- **Folgen:** Drei Zustände: vollständig, unvollständig, nicht auswertbar. Der Zustand wird mit dem Ergebnis gespeichert und exportiert. Fehlt eine wesentliche Voraussetzung, gibt es kein Ergebnis.

<a id="e13"></a>
## E13: Gemeinsame Entwicklungsregeln an einer Stelle

- **Warum:** Regeln lagen verstreut in Dokumenten, Notizen und Gesprächen. Neue Mitwirkende und KI-Agenten sollen ohne Vorgeschichte arbeiten können.
- **Verworfen:** ein eigenes Dokument je Thema (Qualität, Architektur, Roadmap), weil Vorhandenes dadurch doppelt gepflegt würde; Regeln nur für einen bestimmten KI-Anbieter.
- **Folgen:** [CONTRIBUTING.md](../CONTRIBUTING.md) gilt für Plattform, Argus und weitere Modelle. Dateien für einzelne Werkzeuge verweisen darauf.

<a id="e14"></a>
## E14: Python 3.14 und 3.13, Pakete mit Prüfsummen über uv

- **Warum:** Ältere Python-Installationen bringen OpenSSL 3.0 mit, das seit September 2026 keine Sicherheitsupdates mehr bekommt. Die frühere Paketliste galt ohne Prüfsummen und nicht für jedes System gleich.
- **Verworfen:** Python 3.10 bis 3.12 weiter unterstützen; Pakete beim Installieren selbst bauen lassen, weil dabei fremder Code läuft.
- **Folgen:** `uv.lock` ist die Quelle, `requirements.txt` und `requirements-dev.txt` entstehen daraus. Anwender brauchen nur Python. Neue Versionen werden erst sieben Tage nach ihrem Erscheinen übernommen, Sicherheitsupdates sofort.

<a id="e15"></a>
## E15: OpenBLAS statt Intel MKL

- **Warum:** galpys schneller C-Teil verlangt unter Windows eine Datei aus Intels MKL (rund 600 MB, nicht quelloffen). SciPy bringt mit OpenBLAS bereits eine quelloffene Bibliothek mit denselben Funktionen mit.
- **Verworfen:** MKL behalten; Bahnen ohne C-Teil rechnen (rund 30-mal langsamer).
- **Folgen:** Eine 14 KB große Datei ohne ausführbaren Code leitet die Aufrufe um und wird vor jedem Laden geprüft. Der Vergleich alt gegen neu steht in der [Technischen Dokumentation](technik.md).
