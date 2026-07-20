[CmdletBinding()]
param(
    [ValidateSet("light", "quality")]
    [string]$Profile = "light"
)

$ErrorActionPreference = "Stop"

function Assert-Command {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name,
        [Parameter(Mandatory = $true)]
        [string]$InstallHint
    )

    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "'$Name' is not installed or not on PATH. $InstallHint"
    }
}

Assert-Command -Name "uv" -InstallHint "Run: winget install --id astral-sh.uv -e"
Assert-Command -Name "ollama" -InstallHint "Install from https://ollama.com/download/windows"

try {
    Invoke-RestMethod -Uri "http://localhost:11434/api/version" -TimeoutSec 5 | Out-Null
}
catch {
    throw "Ollama is installed but its local service is not responding. Start Ollama from the Windows Start menu, then run this script again."
}

$Model = if ($Profile -eq "quality") { "qwen3:8b" } else { "qwen3:4b" }

Write-Host "Installing Python 3.13 and project dependencies..."
uv python install 3.13
if ($LASTEXITCODE -ne 0) { throw "Python installation failed." }

uv sync --python 3.13 --all-groups
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }

Write-Host "Downloading the embedding model..."
ollama pull nomic-embed-text
if ($LASTEXITCODE -ne 0) { throw "Embedding model download failed." }

Write-Host "Downloading $Model..."
ollama pull $Model
if ($LASTEXITCODE -ne 0) { throw "Language model download failed." }

$env:RAG_DEFAULT_MODEL = $Model
uv run python scripts/verify_setup.py --expected-model $Model
if ($LASTEXITCODE -ne 0) { throw "Setup verification failed." }

Write-Host ""
Write-Host "Setup complete. Start the application with:"
Write-Host ".\scripts\run_windows.ps1 -Model $Model"
