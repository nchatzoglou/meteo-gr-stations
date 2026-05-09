@echo off
setlocal EnableExtensions
title Meteorological Data Collector - Setup
cd /d "%~dp0"

echo ==================================================
echo   Meteorological Data Collector Setup
echo ==================================================
echo.

:: 1. Check for Python
echo [1/3] Checking for Python...
set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%PY_EXE%" set "PY_EXE=python"

"%PY_EXE%" --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python 3.12 or newer from python.org
    pause
    exit /b 1
)
echo OK: Found Python.

:: 2. Install dependencies
echo [2/3] Installing required Python packages...
"%PY_EXE%" -m pip install -q -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies. Check your internet connection.
    pause
    exit /b 1
)
echo OK: Dependencies installed.

:: 3. Setup Folders
echo [3/3] Preparing data folders...
if not exist "data" mkdir "data"
if not exist "exports" mkdir "exports"
echo OK: Folders ready.

echo.
echo ==================================================
echo   Setup Complete!
echo ==================================================
echo.
echo You can now:
echo  1. Run 'start_frontend.bat' to open the UI.
echo  2. Run 'GITHUB_SETUP.cmd' if you want to sync to GitHub.
echo.
pause
