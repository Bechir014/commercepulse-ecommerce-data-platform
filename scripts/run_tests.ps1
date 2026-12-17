$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $ProjectRoot
& .\.venv\Scripts\ruff.exe check .
if ($LASTEXITCODE -ne 0) { throw "Ruff failed with exit code $LASTEXITCODE" }
& .\.venv\Scripts\pytest.exe -m "not integration" --cov=commercepulse --cov=apps
if ($LASTEXITCODE -ne 0) { throw "Pytest failed with exit code $LASTEXITCODE" }

