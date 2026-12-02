@echo off
REM ============================================================
REM  Gaia Scanner - Start unter Windows (einfach doppelklicken)
REM  Beim ersten Start wird alles automatisch eingerichtet.
REM ============================================================
cd /d "%~dp0"
setlocal

REM Python suchen: zuerst der Windows-Starter "py", sonst "python"
where py >nul 2>nul
if %errorlevel%==0 (set "PY=py -3") else (set "PY=python")

if not exist ".venv\Scripts\python.exe" (
  echo Erster Start: richte die Python-Umgebung ein ^(dauert 1-3 Minuten^) ...
  %PY% -m venv .venv || goto fehler
  ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fehler
)

".venv\Scripts\python.exe" -m webapp --browser
goto :eof

:fehler
echo.
echo Einrichtung fehlgeschlagen. Ist Python 3.10 oder neuer installiert?
echo Download: https://www.python.org/downloads/  (bei der Installation "Add to PATH" anhaken)
pause
