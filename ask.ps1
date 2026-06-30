param(
    [string]$File,
    [string]$Pdf,
    [string]$Question
)

$ErrorActionPreference = "Stop"

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "Virtual environment not found. Run .\setup.ps1 first."
}

$targetFile = $File
if (-not $targetFile) {
    $targetFile = $Pdf
}

if (-not $targetFile) {
    throw "Please provide -File or -Pdf."
}

if ($Question) {
    & $python (Join-Path $PSScriptRoot "main.py") --file $targetFile --question $Question
} else {
    & $python (Join-Path $PSScriptRoot "main.py") --file $targetFile
}
