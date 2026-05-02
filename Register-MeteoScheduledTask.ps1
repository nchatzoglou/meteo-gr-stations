# Creates a daily Windows Scheduled Task to run the meteo collector.
# Does NOT use or store your Microsoft / OneDrive password. OneDrive sync uses your existing Windows sign-in.
#
# Run once in PowerShell (adjust -DailyAt if you like):
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
#   cd "d:\CURSOR AI\METEOROLOGICAL DATA"
#   .\Register-MeteoScheduledTask.ps1

param(
    [string]$DailyAt = "07:30",
    [string]$TaskName = "MeteoGrCollector"
)

$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$batPath = Join-Path $scriptDir "run_meteo_collect.bat"

if (-not (Test-Path $batPath)) {
    throw "Missing run_meteo_collect.bat in $scriptDir"
}

$oneDrive = $env:OneDrive
if (-not $oneDrive) {
    $guess = Join-Path $env:USERPROFILE "OneDrive"
    if (Test-Path $guess) { $oneDrive = $guess }
}
if ($oneDrive) {
    $outDir = Join-Path $oneDrive "MeteoData"
    if (-not (Test-Path $outDir)) {
        New-Item -ItemType Directory -Path $outDir | Out-Null
        Write-Host "Created $outDir"
    }
    Write-Host "Data folder (synced by OneDrive if client is running): $outDir"
} else {
    Write-Warning "OneDrive folder not detected. Set OneDrive client or env OneDrive; batch file still uses USERPROFILE\OneDrive fallback."
}

$existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existing) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "Removed existing task '$TaskName'."
}

$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$batPath`""
$trigger = New-ScheduledTaskTrigger -Daily -At $DailyAt
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Description "Daily meteo.gr scrape to OneDrive\MeteoData" | Out-Null

Write-Host "Scheduled task '$TaskName' registered. Daily at $DailyAt (local PC time)."
Write-Host "Check: Task Scheduler -> Task Scheduler Library -> $TaskName"
Write-Host "Test now: schtasks /Run /TN `"$TaskName`""
