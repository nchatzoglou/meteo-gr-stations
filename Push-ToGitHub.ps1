# One-time: publish this folder to GitHub and enable Actions.
#
# 1) Log in (opens browser once):
#      gh auth login
#    Choose: GitHub.com → HTTPS → Login with browser.
#
# 2) Run this script from this folder:
#      cd "d:\CURSOR AI\METEOROLOGICAL DATA"
#      .\Push-ToGitHub.ps1
#
# 3) On GitHub: Repo → Settings → Actions → General → Workflow permissions
#    → "Read and write permissions" → Save. (Required so the workflow can git push data/.)
#
# 4) Actions → "Daily meteo collect" → "Run workflow" to test.

param(
    [string]$RepoName = "meteo-gr-stations",
    [ValidateSet("public", "private")]
    [string]$Visibility = "private"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$null = gh auth status 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Run first: gh auth login" -ForegroundColor Yellow
    exit 1
}

if (-not (Test-Path ".git")) {
    git init -b main
}

git add -A
$st = git status --porcelain
if ($st) {
    git commit -m "Initial commit: meteo.gr collector and GitHub Actions"
} else {
    Write-Host "Nothing to commit."
}

$hasRemote = git remote get-url origin 2>$null
if (-not $hasRemote) {
    if ($Visibility -eq "public") {
        gh repo create $RepoName --public --source . --remote origin --push
    } else {
        gh repo create $RepoName --private --source . --remote origin --push
    }
} else {
    git push -u origin main
}

Write-Host ""
Write-Host "Next: GitHub repo Settings → Actions → General → Workflow permissions → Read and write → Save" -ForegroundColor Cyan
