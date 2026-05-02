@echo off
title GitHub setup for Meteo collector
cd /d "%~dp0"

echo.
echo === 1) Link this PC to your GitHub account ===
echo     Follow the prompts; use your browser when asked (device code or OAuth).
echo.

gh auth login --hostname github.com --git-protocol https --web
if errorlevel 1 (
  echo gh auth login failed.
  pause
  exit /b 1
)

echo.
echo === 2) Create repo, push code, set Actions permissions ===
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Push-ToGitHub.ps1"
if errorlevel 1 (
  echo Push-ToGitHub.ps1 failed.
  pause
  exit /b 1
)

echo.
echo === Done. Open your repo on GitHub - Actions - Run workflow to test. ===
pause
