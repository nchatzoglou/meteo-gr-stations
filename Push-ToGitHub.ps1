# One-time: publish this folder to GitHub, allow Actions to push data/, and sync code.
#
# Prerequisite (must be done once on this PC — requires your browser):
#   gh auth login
#   → GitHub.com → HTTPS → Login with a web browser (or device code).
#
# Then:
#   cd "d:\CURSOR AI\METEOROLOGICAL DATA"
#   .\Push-ToGitHub.ps1
#
# Optional: .\Push-ToGitHub.ps1 -Visibility public -RepoName "my-repo-name"
#
# After success: Actions → "Daily meteo collect" → "Run workflow" to test.

param(
    [string]$RepoName = "meteo-gr-stations",
    [ValidateSet("public", "private")]
    [string]$Visibility = "private"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

gh auth status 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "This computer is not logged in to GitHub yet. Run:" -ForegroundColor Yellow
    Write-Host "  gh auth login" -ForegroundColor White
    Write-Host "Then run this script again." -ForegroundColor Yellow
    exit 1
}

if (-not (git config user.email)) {
    Write-Host "Tip: set your commit identity for this repo:" -ForegroundColor DarkYellow
    Write-Host '  git config user.name "Your Name"' -ForegroundColor Gray
    Write-Host '  git config user.email "you@example.com"' -ForegroundColor Gray
}

if (-not (Test-Path ".git")) {
    git init -b main
}

git add -A
$st = git status --porcelain
if ($st) {
    git rev-parse --verify HEAD 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        git commit -m "Update meteorological collector project"
    } else {
        git commit -m "Initial commit: meteo.gr collector and GitHub Actions"
    }
} else {
    Write-Host "No new changes to commit."
}

$hasOrigin = @(
    git remote
) -contains "origin"
if (-not $hasOrigin) {
    if ($Visibility -eq "public") {
        gh repo create $RepoName --public --source . --remote origin --push
    } else {
        gh repo create $RepoName --private --source . --remote origin --push
    }
} else {
    git push -u origin main
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "git push failed. Fix errors above." -ForegroundColor Red
    exit 1
}

$full = gh repo view --json nameWithOwner -q .nameWithOwner 2>$null
if ($full) {
    Write-Host "Setting Actions workflow token to read/write on $full ..."
    gh api -X PUT "repos/$full/actions/permissions/workflow" `
        -f default_workflow_permissions=write `
        -F can_approve_pull_request_reviews=false 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "OK: Workflows can commit to the repo (data/ updates)." -ForegroundColor Green
    } else {
        Write-Host "Could not set workflow permissions via API. In the browser open:" -ForegroundColor Yellow
        Write-Host "  https://github.com/$full/settings/actions" -ForegroundColor Cyan
        Write-Host "Workflow permissions -> Read and write -> Save" -ForegroundColor Yellow
    }
}

Write-Host ""
if ($full) {
    Write-Host "Open Actions and run workflow: https://github.com/$full/actions" -ForegroundColor Cyan
}
