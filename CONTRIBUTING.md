# Zu Gaia Scanner beitragen · Contributing

Beiträge auf Deutsch und Englisch sind willkommen. Please submit issues and pull requests in German or English. Follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report [security issues privately](SECURITY.md).

## Fehler eingrenzen

Gib für Fehler die Version, das Betriebssystem und die Schritte zum Nachstellen an. Bei Darstellungsfehlern helfen Browser und GPU. Bei abweichenden Messwerten helfen Katalogversion, öffentliche Quellnummer, Einheit, Messunsicherheit und die Quelle des erwarteten Werts. Entferne private Daten aus Beispielen.

## Änderungen prüfen

Erstelle einen eigenen Branch von `main`. Beschränke den Pull Request auf eine nachvollziehbare Änderung. Gib an, wie du den Fehler reproduziert und die Lösung geprüft hast. Für KI-gestützte Beiträge beschreibe kurz, welche Teile du mit Werkzeugen erstellt und wie du sie überprüft hast.

Die [README](README.md) beschreibt die Einrichtung. Für den reproduzierbaren Python-Lauf mit Python 3.12 in einer frischen virtuellen Umgebung:

```sh
python -m pip install -r requirements.txt -c requirements.lock
python -m pytest -q
python -m mypy
python -m ruff check scanner webapp main.py tests --select F,B006,B008,E9,PLE
```

Für die Oberfläche mit Node.js 22 in `webapp/frontend`:

```sh
npm ci
npm run check
npm test
npm run build
```

Prüfe geänderte Ansichten auch im Browser auf Deutsch und Englisch. Ergänze bei Fehlerkorrekturen einen Regressionstest. Begründe numerische Toleranzen durch Messunsicherheit oder eine Referenzrechnung. Dokumentiere ausgelassene Prüfungen.

## Wissenschaftliche Beiträge

- Halte Datenstand, Auswahl, Einheiten, Zufallsstartwerte, Umgebung und Vergleichsverfahren fest. Trenne künstliche Eingriffe und reale Beobachtungen.
- Entwickle ausschließlich auf dafür vorgesehenen Daten. Halte zusammengehörige Quellen in derselben Gruppe. Verwende versiegelte Daten und verbrauchte Schlusssterne weder zur Modellauswahl noch zur nachträglichen Anpassung von Grenzen.
- Lasse eingefrorene Referenzen und Manifeste unverändert. Dokumentiere Nachprüfungen separat. Erläutere bei Modelländerungen auch Rechenaufwand, Unsicherheiten und Verschlechterungen.
- Prüfe bei Änderungen an numerischen Abhängigkeiten die betroffenen Referenzwerte. Dokumentiere Änderungen an Lockfiles im selben Pull Request.

Weitere Hinweise stehen im [Argus-Prüfplan](argus/PRUEFPLAN.md) und in der [Versuchsdokumentation](argus/README.md).
