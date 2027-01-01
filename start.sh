#!/usr/bin/env bash
# ============================================================
#  Gaia Scanner - Start unter macOS / Linux:  bash start.sh
#  Einrichtung und Abgleich der Pakete: einrichten.py
# ============================================================
set -e
cd "$(dirname "$0")"
# Python suchen: 3.14 (damit wird entwickelt), dann 3.13, sonst das vorhandene. einrichten.py prüft die Version
PY="${PYTHON:-$(command -v python3.14 || command -v python3.13 || echo python3)}"

"$PY" einrichten.py
exec .venv/bin/python -m webapp --browser
