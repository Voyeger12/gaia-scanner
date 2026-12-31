#!/usr/bin/env bash
# ============================================================
#  Gaia Scanner - Start unter macOS / Linux:  ./start.sh
#  Beim ersten Start wird alles automatisch eingerichtet.
# ============================================================
set -e
cd "$(dirname "$0")"
# Am liebsten 3.12: Damit sind alle Paketversionen geprüft (requirements.lock)
PY="${PYTHON:-$(command -v python3.12 || echo python3)}"

if [ ! -x .venv/bin/python ]; then
  echo "Erster Start: richte die Python-Umgebung ein (dauert 1-3 Minuten) ..."
  # Bricht die Einrichtung ab, die halbe Umgebung entfernen; sonst hielte der nächste Start sie für fertig
  trap 'rm -rf .venv' EXIT
  "$PY" -m venv .venv
  .venv/bin/python -m pip install --upgrade pip > /dev/null
  # Python 3.12: genau die geprüften Paketversionen. Andere Versionen: die neuesten, die passen
  if .venv/bin/python -c 'import sys; sys.exit(sys.version_info[:2] != (3, 12))'; then
    .venv/bin/python -m pip install -r requirements.txt -c requirements.lock
  else
    .venv/bin/python -m pip install -r requirements.txt
  fi
  trap - EXIT
fi

exec .venv/bin/python -m webapp --browser
