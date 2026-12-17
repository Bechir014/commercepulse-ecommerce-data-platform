$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $ProjectRoot
docker compose up -d postgres
if ($LASTEXITCODE -ne 0) { throw "Docker Compose failed with exit code $LASTEXITCODE" }
docker compose ps
if ($LASTEXITCODE -ne 0) { throw "Docker Compose status failed with exit code $LASTEXITCODE" }
Write-Host "PostgreSQL is starting. Run scripts\run_pipeline.ps1 when it is healthy."

