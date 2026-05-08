@echo off
setlocal EnableExtensions
set "ROOT=%~dp0"
set "ROOT=%ROOT:~0,-1%"

if defined OneDrive (
  set "OUT_ONE=%OneDrive%\MeteoData"
) else (
  set "OUT_ONE=%USERPROFILE%\OneDrive\MeteoData"
)
set "OUT_REPO=%ROOT%\data"

if not exist "%OUT_ONE%" mkdir "%OUT_ONE%" 2>nul
if not exist "%OUT_REPO%" mkdir "%OUT_REPO%" 2>nul
cd /d "%ROOT%" || exit /b 1

set "PY_EXE=C:\Users\chatzoglou\AppData\Local\Python\pythoncore-3.14-64\python.exe"
if not exist "%PY_EXE%" (
  echo [%date% %time%] ERROR: Python not found at %PY_EXE%. Install Python 3.12+ >> "%ROOT%\collect_errors.log"
  exit /b 1
)

"%PY_EXE%" -m pip install -q -r "%ROOT%\requirements.txt"
set "ERR=0"
echo [%date% %time%] Running collect to OneDrive: "%OUT_ONE%"
"%PY_EXE%" "%ROOT%\collect.py" --excel --out "%OUT_ONE%"
if %ERRORLEVEL% neq 0 (
  set "ERR=%ERRORLEVEL%"
  echo [%date% %time%] ERROR: OneDrive export failed with exit %ERRORLEVEL%
) else (
  echo [%date% %time%] OK: OneDrive export completed
)
echo [%date% %time%] Running collect to repo data: "%OUT_REPO%"
"%PY_EXE%" "%ROOT%\collect.py" --excel --out "%OUT_REPO%"
if %ERRORLEVEL% neq 0 (
  set "ERR=%ERRORLEVEL%"
  echo [%date% %time%] ERROR: Repo data export failed with exit %ERRORLEVEL%
) else (
  echo [%date% %time%] OK: Repo data export completed
)
endlocal & exit /b %ERR%
