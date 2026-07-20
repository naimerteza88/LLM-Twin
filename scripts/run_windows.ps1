[CmdletBinding()]
param(
    [string]$Model = "qwen3:4b",
    [string]$DocumentsFolder = "Research",
    [ValidateRange(1, 10)]
    [int]$MaxToolCalls = 4
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    throw "uv is not installed or not on PATH. Run scripts/setup_windows.ps1 first."
}

$env:RAG_DEFAULT_MODEL = $Model
$env:RAG_DEFAULT_FOLDER = $DocumentsFolder
$env:RAG_MAX_TOOL_CALLS = $MaxToolCalls.ToString()

uv run streamlit run interfaces/streamlit_app.py
