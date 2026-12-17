param(
    [ValidateSet("synthetic", "real")][string]$Mode = "synthetic",
    [switch]$FullRefresh
)
$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $ProjectRoot
$env:PREFECT_HOME = Join-Path $ProjectRoot ".prefect"
$Refresh = if ($FullRefresh) { "True" } else { "False" }
& .\.venv\Scripts\python.exe -c "from commercepulse.orchestration.flow import commercepulse_pipeline; commercepulse_pipeline(mode='$Mode', full_refresh=$Refresh)"
if ($LASTEXITCODE -ne 0) { throw "Pipeline failed with exit code $LASTEXITCODE" }

