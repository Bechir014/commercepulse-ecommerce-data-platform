$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $ProjectRoot
docker compose stop
if ($LASTEXITCODE -ne 0) { throw "Docker Compose stop failed with exit code $LASTEXITCODE" }
Write-Host "Services stopped. The PostgreSQL volume was preserved."

