param([string]$Model = 'qwen3.5:4b')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$runtimeDir = Join-Path $projectRoot '.cache/ollama'
$ollamaExe = Join-Path $runtimeDir 'ollama.exe'
$env:OLLAMA_HOST = '127.0.0.1:11434'
$env:OLLAMA_NO_CLOUD = '1'
$env:OLLAMA_MODELS = Join-Path $projectRoot '.cache/ollama-models'
if (-not (Test-Path -LiteralPath $ollamaExe)) {
    New-Item -ItemType Directory -Force $runtimeDir | Out-Null
    $archive = Join-Path $runtimeDir 'runtime.zip'
    Write-Host 'Téléchargement du moteur local Ollama...'
    & curl.exe -L -C - --fail --output $archive 'https://ollama.com/download/ollama-windows-amd64.zip'
    if ($LASTEXITCODE -ne 0) { throw 'Téléchargement du moteur impossible.' }
    Expand-Archive -LiteralPath $archive -DestinationPath $runtimeDir -Force
}
try {
    Invoke-RestMethod 'http://127.0.0.1:11434/api/version' -TimeoutSec 3 | Out-Null
} catch {
    Start-Process -FilePath $ollamaExe -ArgumentList 'serve' -WindowStyle Hidden
    $ready = $false
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        Start-Sleep -Seconds 1
        try {
            Invoke-RestMethod 'http://127.0.0.1:11434/api/version' -TimeoutSec 2 | Out-Null
            $ready = $true
            break
        } catch { }
    }
    if (-not $ready) { throw 'Le moteur local ne répond pas.' }
}
& $ollamaExe pull $Model
if ($LASTEXITCODE -ne 0) { throw 'Téléchargement du modèle impossible.' }
Write-Host "Modèle prêt : $Model. Tu peux démarrer le backend."
