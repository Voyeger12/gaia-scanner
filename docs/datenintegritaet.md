# Datenintegrität

Wie Gaia Scanner verhindert, dass fehlende, beschädigte oder ungeprüfte Daten ein Ergebnis unbemerkt verändern. Grundsatz und Entscheidung: [CONTRIBUTING.md](../CONTRIBUTING.md#zweck-und-anforderungen), [E12](entscheidungen.md#e12).

## Drei Zustände

Festgestellt werden sie an einer Stelle (`scanner/datenlage.py`, `Katalog.datenlage`) und mit dem Ergebnis gespeichert. Oberfläche, Bericht und Export zeigen genau diesen Eintrag, auf Deutsch und Englisch.

| Zustand | Bedeutung | Verhalten |
|---|---|---|
| vollständig | Alles, was die Auswertung braucht, ist da. | Ergebnis ohne Hinweis |
| unvollständig | Sinnvoll auswertbar, aber etwas fehlt. | Ergebnis mit Ursache und Auswirkung. Ist die Auswirkung unbekannt, steht das dort. |
| nicht auswertbar | Eine wesentliche Voraussetzung fehlt. | Kein Ergebnis, sondern eine Begründung (HTTP 422) |

Ein gespeichertes Ergebnis behält seinen Zustand. Werden Lücken geschlossen, wird neu gerechnet und das alte Ergebnis nicht umgeschrieben.

## Was betrifft welches Ergebnis?

| Ergebnis | Fehlende oder beschädigte Kacheln | Sterne nicht oder fehlerhaft ausgewertet |
|---|---|---|
| Karte, Katalogübersicht, Export, Lasso | unvollständig | unvollständig |
| Mitbeweger, Gruppensuche | unvollständig, wenn sie im Suchgebiet liegen | nicht auswertbar: Falsche Radialgeschwindigkeiten wären nicht aussortiert |
| Bahn eines Sterns | ohne Einfluss | nicht auswertbar, wenn die Radialgeschwindigkeit von Gaia stammt; sonst unvollständig |
| Infotafel | ohne Einfluss | unvollständig |
| Rangliste von Argus | Zahl der fehlenden Sterne wird genannt | unvollständig; „nur neue“ ist nicht auswertbar |

- Reicht eine Suche über 250 pc hinaus, ist sie unvollständig, weil der Katalog dort nur eine Stichprobe enthält.
- Eine Bahn ohne bekannte Radialgeschwindigkeit wird mit 0 km/s gerechnet und ist unvollständig.
- Fällt ein Detektor aus, steht im Bericht „ausgefallen“ und nie „0 Treffer“.
- Schichten, von denen noch keine Kachel geladen ist, gelten als Wahl des Benutzers und zählen nicht als fehlend.

## Im Export

Das ZIP-Archiv enthält immer `DATENLAGE.txt` und den Eintrag `datenlage` in `metadaten.json`. Ist die Grundlage eingeschränkt, heißt die Tabelle `sterne_UNVOLLSTAENDIG_INCOMPLETE.csv` statt `sterne.csv`. So bleibt der Zustand auch erkennbar, wenn nur die Tabelle weitergegeben wird.

## Schutz der Dateien

- **Schreiben:** erst vollständig in eine Hilfsdatei, dann auf den Datenträger, dann umbenennen (`scanner/dateien.py`). Nach einem Abbruch gilt die alte Datei.
- **Beschädigte Dateien** werden ausgelassen, genannt und nie gelöscht. Kacheln ersetzt das nächste Laden.
- **Zusammengehörige Dateien:** Die Beschreibung der Auswertung (`flags.json`) enthält die Prüfsumme der Tabelle (`flags.parquet`). Passen sie nicht zusammen, gilt die Auswertung als beschädigt.
- **Selbstreparatur:** Eine beschädigte Auswertung wird einmal aus den lokalen Sterndaten neu gerechnet. Die beschädigten Dateien bleiben als Kopie mit der Endung `.beschaedigt`. Scheitert der Versuch, bleibt der Hinweis stehen.
- **Voller Datenträger:** Der Download hält an, fertige Kacheln bleiben unverändert, und der Server meldet die Ursache (HTTP 507). Fertige Rechenergebnisse werden trotzdem angezeigt.

## Grenzen

- Geprüft wird, ob eine Kachel lesbar ist. Eine lesbare Datei mit nachträglich veränderten Werten erkennt erst `python -m scanner.herkunft --pruefe` anhand der Prüfsummen.
- Das Verhalten bei vollem Datenträger ist nur simuliert getestet.
- Die Online-Demo zeigt eine feste Auswahl von Sternen und führt diese Prüfung nicht aus.

Tests: `tests/test_datenlage.py`, `webapp/frontend/src/datenlage.test.ts`.
