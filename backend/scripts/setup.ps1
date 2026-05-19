# EchoMind backend setup (Windows PowerShell)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..

if (-not (Test-Path .venv)) {
    python -m venv .venv
}

.\.venv\Scripts\pip install -r requirements.txt
pip install hindsight-client cascadeflow 2>$null  # optional

$env:PYTHONPATH = (Get-Location).Path
.\.venv\Scripts\python -m seed.seed_data

Write-Host "`nStarting server on http://localhost:8000 ..."
.\.venv\Scripts\uvicorn app.main:app --reload --port 8000
