@echo off
REM ============================================================
REM  Gaia Scanner - Start unter Windows (einfach doppelklicken)
REM  Einrichtung und Abgleich der Pakete: einrichten.py
REM ============================================================
cd /d "%~dp0"
setlocal

REM Python suchen: 3.14 (damit wird entwickelt), dann 3.13, sonst das vorhandene. einrichten.py prueft die Version
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
py -3.13 -c "" >nul 2>nul && set "PY=py -3.13"
py -3.14 -c "" >nul 2>nul && set "PY=py -3.14"

%PY% einrichten.py || goto fehler
".venv\Scripts\python.exe" -m webapp --browser
goto :eof

:fehler
echo.
echo Gaia Scanner konnte nicht gestartet werden.
echo Python fehlt? https://www.python.org/downloads/  (bei der Installation "Add to PATH" anhaken)
pause
