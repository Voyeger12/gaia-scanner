@echo off
REM ============================================================
REM  Gaia Scanner - Start unter Windows (einfach doppelklicken)
REM  Beim ersten Start wird alles automatisch eingerichtet.
REM ============================================================
cd /d "%~dp0"
setlocal
set "NEU="

REM Python suchen: zuerst der Windows-Starter "py", sonst "python"
where py >nul 2>nul
if %errorlevel%==0 (set "PY=py -3") else (set "PY=python")
REM Am liebsten 3.12: Damit sind alle Paketversionen geprueft (requirements.lock)
py -3.12 -c "" >nul 2>nul && set "PY=py -3.12"

if not exist ".venv\Scripts\python.exe" (
  echo Erster Start: richte die Python-Umgebung ein ^(dauert 1-3 Minuten^) ...
  set "NEU=1"
  %PY% -m venv .venv || goto fehler
  ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
  REM Python 3.12: genau die geprueften Paketversionen. Andere Versionen: die neuesten, die passen
  ".venv\Scripts\python.exe" -c "import sys; sys.exit(sys.version_info[:2] != (3, 12))"
  if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fehler
  ) else (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt -c requirements.lock || goto fehler
  )
)

".venv\Scripts\python.exe" -m webapp --browser
goto :eof

:fehler
REM Die halbe Umgebung entfernen, die dieser Start angelegt hat; sonst hielte der naechste Start sie fuer fertig
if defined NEU if exist ".venv" rmdir /s /q ".venv"
echo.
echo Einrichtung fehlgeschlagen. Ist Python 3.10 oder neuer installiert?
echo Download: https://www.python.org/downloads/  (bei der Installation "Add to PATH" anhaken)
pause
