#!/usr/bin/env bash
# ============================================================
#  Gaia Scanner - Start unter macOS / Linux:  ./start.sh
#  Beim ersten Start wird alles automatisch eingerichtet.
# ============================================================
set -e
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"

if [ ! -x .venv/bin/python ]; then
  echo "Erster Start: richte die Python-Umgebung ein (dauert 1-3 Minuten) ..."
  "$PY" -m venv .venv
  .venv/bin/python -m pip install --upgrade pip > /dev/null
  .venv/bin/python -m pip install -r requirements.txt
fi

exec .venv/bin/python -m webapp --browser
