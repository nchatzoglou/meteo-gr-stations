@echo off
setlocal EnableExtensions
cd /d "%~dp0" || exit /b 1

set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%PY_EXE%" set "PY_EXE=python"

"%PY_EXE%" -m pip install -q -r requirements.txt
"%PY_EXE%" "%~dp0meteo_frontend.py"

endlocal
exit /b 0
