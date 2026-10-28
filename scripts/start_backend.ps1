param([switch]$WithoutContext)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$env:ANONYMIS_CONTEXT_ENABLED = (-not $WithoutContext).ToString().ToLowerInvariant()
$env:ANONYMIS_NER_ENABLED = 'true'
$env:ANONYMIS_DEMO_MODE = 'false'
$env:ANONYMIS_ALLOW_DOWNLOAD = 'false'
$env:HF_HUB_OFFLINE = '1'
Write-Host "REGEX + NER actifs ; filtre LLM : $env:ANONYMIS_CONTEXT_ENABLED."
Write-Host 'Avec le filtre actif, Ollama et les poids locaux doivent déjà être disponibles.'
if (-not $WithoutContext) {
    $contextModel = if ($env:ANONYMIS_CONTEXT_MODEL) { $env:ANONYMIS_CONTEXT_MODEL } else { 'qwen3.5:4b' }
    Write-Host "Préchargement local de $contextModel (sans texte utilisateur)..."
    try {
        $warmup = @{ model = $contextModel; keep_alive = '30m' } | ConvertTo-Json
        Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/generate' -Method Post -ContentType 'application/json' -Body $warmup -TimeoutSec 60 | Out-Null
        Write-Host 'Préchargement terminé. La première analyse ne devrait plus payer le chargement initial.'
    } catch {
        Write-Warning 'Préchargement impossible. Le backend démarre ; le repli protecteur reste actif si le LLM échoue.'
    }
}
& (Join-Path $projectRoot '.venv/Scripts/python.exe') -m uvicorn app.context_main:app --app-dir (Join-Path $projectRoot 'backend') --host 127.0.0.1 --port 8000 --no-access-log
exit $LASTEXITCODE
