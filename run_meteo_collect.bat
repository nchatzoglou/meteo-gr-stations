@echo off
setlocal EnableExtensions
set "ROOT=%~dp0"
set "ROOT=%ROOT:~0,-1%"

if defined OneDrive (
  set "OUT=%OneDrive%\MeteoData"
) else (
  set "OUT=%USERPROFILE%\OneDrive\MeteoData"
)

if not exist "%OUT%" mkdir "%OUT%" 2>nul
cd /d "%ROOT%" || exit /b 1

set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%PY_EXE%" set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if not exist "%PY_EXE%" (
  echo [%date% %time%] ERROR: Python not found at %%LOCALAPPDATA%%\Programs\Python\Python312. Install Python 3.12+ >> "%ROOT%\collect_errors.log"
  exit /b 1
)

"%PY_EXE%" -m pip install -q -r "%ROOT%\requirements.txt"
"%PY_EXE%" "%ROOT%\collect.py" --excel --out "%OUT%"
set "ERR=%ERRORLEVEL%"
endlocal & exit /b %ERR%
