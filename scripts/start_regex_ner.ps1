$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$env:ANONYMIS_CONTEXT_ENABLED = 'false'
$env:ANONYMIS_NER_ENABLED = 'true'
$env:ANONYMIS_DEMO_MODE = 'false'
$env:ANONYMIS_ALLOW_DOWNLOAD = 'false'
$env:HF_HUB_OFFLINE = '1'
Write-Host 'REGEX + NER actifs ; LLM désactivé. Aucun démarrage Ollama nécessaire.'
& (Join-Path $projectRoot '.venv/Scripts/python.exe') -m uvicorn app.context_main:app --app-dir (Join-Path $projectRoot 'backend') --host 127.0.0.1 --port 8000 --no-access-log
exit $LASTEXITCODE
