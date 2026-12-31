# Zu Gaia Scanner beitragen · Contributing

Beiträge auf Deutsch und Englisch sind willkommen. Please submit issues and pull requests in German or English. Follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report [security issues privately](SECURITY.md).

## Fehler eingrenzen

Gib für Fehler die Version, das Betriebssystem und die Schritte zum Nachstellen an. Bei Darstellungsfehlern helfen Browser und GPU. Bei abweichenden Messwerten helfen Katalogversion, öffentliche Quellnummer, Einheit, Messunsicherheit und die Quelle des erwarteten Werts. Entferne private Daten aus Beispielen.

## Änderungen prüfen

Erstelle einen eigenen Branch von `main`. Beschränke den Pull Request auf eine nachvollziehbare Änderung. Gib an, wie du den Fehler reproduziert und die Lösung geprüft hast. Für KI-gestützte Beiträge beschreibe kurz, welche Teile du mit Werkzeugen erstellt und wie du sie überprüft hast.

Die [README](README.md) beschreibt die Einrichtung. Für den reproduzierbaren Python-Lauf mit Python 3.12 in einer frischen virtuellen Umgebung:

```sh
python -m pip install -r requirements.txt -r requirements-dev.txt -c requirements.lock
python -m tests.parallel_lauf              # alle Tests; mit --abdeckung: welche Zeilen kein Test ausführt
python -m mypy
python -m ruff check                       # Regeln in ruff.toml
python -m pre_commit install --allow-missing-config   # einmalig: Codeprüfung vor jedem Commit
```

Für die Oberfläche mit Node.js 22 in `webapp/frontend`:

```sh
npm ci
npm run check                              # TypeScript und Biome
npm test
npm run build
npx playwright install chromium            # einmalig; oder BROWSER_KANAL=chrome für das installierte Chrome
npm run test:browser
```

Automatische Korrekturen von ruff immer mit dem vollständigen Regelwerk starten (`python -m ruff check --fix`), nie mit `--select` für eine einzelne Regel zusammen mit RUF100: Sonst hält ruff alle übrigen `noqa`-Begründungen für überflüssig und löscht sie.

Fehler suchen: `python -m webapp --stufe debug` schreibt ausführlich nach `daten/protokoll/gaia-scanner.log`, auch Fehler aus dem Browser. `python -m tests.probe_app` startet die App mit einem Wegwerf-Datenordner ohne Internet. Startprofile für VS Code liegen in `.vscode/`. Nennenswerte Änderungen gehören in [CHANGELOG.md](CHANGELOG.md).

Prüfe geänderte Ansichten auch im Browser auf Deutsch und Englisch. Ergänze bei Fehlerkorrekturen einen Regressionstest. Begründe numerische Toleranzen durch Messunsicherheit oder eine Referenzrechnung. Dokumentiere ausgelassene Prüfungen.

## Wissenschaftliche Beiträge

- Halte Datenstand, Auswahl, Einheiten, Zufallsstartwerte, Umgebung und Vergleichsverfahren fest. Trenne künstliche Eingriffe und reale Beobachtungen.
- Entwickle ausschließlich auf dafür vorgesehenen Daten. Halte zusammengehörige Quellen in derselben Gruppe. Verwende versiegelte Daten und verbrauchte Schlusssterne weder zur Modellauswahl noch zur nachträglichen Anpassung von Grenzen.
- Lasse eingefrorene Referenzen und Manifeste unverändert. Dokumentiere Nachprüfungen separat. Erläutere bei Modelländerungen auch Rechenaufwand, Unsicherheiten und Verschlechterungen.
- Prüfe bei Änderungen an numerischen Abhängigkeiten die betroffenen Referenzwerte. Dokumentiere Änderungen an Lockfiles im selben Pull Request.

Weitere Hinweise stehen im [Argus-Prüfplan](argus/PRUEFPLAN.md) und in der [Versuchsdokumentation](argus/README.md).
