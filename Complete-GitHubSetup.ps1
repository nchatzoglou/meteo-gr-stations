# Run this once after creating your GitHub account.
# Step A: links this PC to GitHub (browser). Step B: creates repo, pushes code, sets Actions permissions.
#
#   cd "d:\CURSOR AI\METEOROLOGICAL DATA"
#   .\Complete-GitHubSetup.ps1
#
# If you already ran `gh auth login`, this skips straight to push.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

gh auth status 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "=== Step A: sign in to GitHub from this PC ===" -ForegroundColor Cyan
    gh auth login --hostname github.com --git-protocol https --web
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Login was not completed." -ForegroundColor Red
        exit 1
    }
}

Write-Host "=== Step B: create repo (if needed), push, set workflow permissions ===" -ForegroundColor Cyan
& "$PSScriptRoot\Push-ToGitHub.ps1" @args
