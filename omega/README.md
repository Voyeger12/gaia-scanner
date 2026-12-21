# Omega

Forschungscode für **Argus Omega**, die nächste Generation von Argus. Grundlage ist der Forschungsplan, Fassung 4. Argus 1.0 (`argus/`) bleibt unverändert und dient als Vergleichsmaßstab.

## Bausteine

| Modul | Aufgabe |
|---|---|
| `datenstand.py` | Fester Datenstand: eine schreibgeschützte Kopie aller benötigten Dateien mit SHA-256-Manifest. Omega liest nie die laufenden Dateien der App. |
| `datentor.py` | Der einzige Weg zu Sterndaten. Sperrt den Research-Holdout, die Schlusssterne von Argus 1.0 und deren Verwandte über DR4- und DR3-Nummer, prüft jede Antwort und ordnet jede Spalte einer Klasse zu (A Messung, B Modellwert, C fremdes Urteil). Jede Anfrage steht mit Prüfsummen im Protokoll. |
| `herkunft.py` | Herkunftsgraph von den Rohmessungen zu den Merkmalen von Argus 1.0. Liefert Masken, Eingriffe mit neu berechneten Folgen samt Messfehlern und Leckmeldungen. Jede Kante zu den Merkmalen ist durch Störung einzelner Spalten geprüft. |
| `belege.py`, `schalter.py` | Belegformat (Wert, Messfehler oder unbekannt, Zustand, Epoche, Güte) und Schalter mit neutraler Stellung; neutral bitgleich mit Argus 1.0. |
| `bewertung.py`, `aufwand.py` | S0 aus dem eingefrorenen Code, S1 (Log-Likelihood) und S2 (Kettenregel) daneben; Aufwandssteckbrief je Lauf. |
| `argus1_lauf.py` | Inferenz der eingefrorenen Netze von Argus 1.0 in `.venv-ki`, nur auf Sätzen, die das Datentor vorbereitet hat. |
| `leckproben.py`, `e0.py`, `e0_auswertung.py`, `restfehler.py`, `sonden.py` | Leckproben, E0 und E1 sowie lineare Sonden auf eingefrorenen Embeddings. |
| `faehigkeiten.py` | Fähigkeitsprüfung F1 bis F9 (Entwurf) mit Messfunktionen für die schon messbaren Fähigkeiten. |
| `gegenprobe.py` | Gegenprobe an echten Sternen über das Datentor: Ohne Eingriff sind die Merkmale bitgleich mit den eingefrorenen Eingaben von Argus 1.0, Entfernung und absolute Helligkeit lassen sich bitgleich aus den Rohmessungen nachrechnen. |

## Datenrollen

| Rolle | Sterne | Benutzung |
|---|---:|---|
| training | 1 627 979 | frei |
| exploration | 181 239 | nur explorative Versuche (rund 10 % des Trainings, ganze Verwandtschaften) |
| entwicklung | 302 173 | kontrollierte Versuche |
| eichung | 300 366 | Meldegrenzen und Ränge |
| vergleich | 602 692 | einmal je Stufe |
| gesperrt | 627 103 | Holdout (Kern und Zusatz), Schluss von Argus 1.0 und Verwandte |

## Benutzung

```
python -m omega.datenstand einfrieren DATEN HOLDOUT   # einmalig: Kopie nach daten/omega/stand_1
python -m omega.datenstand pruefen                    # alle Prüfsummen nachrechnen
python -m omega.gegenprobe training 200000            # Herkunftsgraph gegen Argus 1.0
```

```python
from omega.datentor import Datentor
tor = Datentor()
sterne = tor.lade(tor.nummern("training")[:1000], ["phot_g_mean_mag", "bp_rp"], "eingabe")
```

Die Tests (`tests/test_omega_*.py`) laufen mit künstlichen Sternen und brauchen keine echten Daten.
