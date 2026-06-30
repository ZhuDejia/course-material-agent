$ErrorActionPreference = "Stop"

function Find-Python3 {
    $candidates = @(
        @{ exe = "py"; args = @("-3") },
        @{ exe = "python"; args = @() },
        @{ exe = "python3"; args = @() },
        @{ exe = "C:\Users\11409\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"; args = @() }
    )

    foreach ($candidate in $candidates) {
        try {
            $version = & $candidate.exe @($candidate.args + @("-c", "import sys; print(sys.version_info.major)"))
            if ($LASTEXITCODE -eq 0 -and $version.Trim() -eq "3") {
                return [PSCustomObject]@{
                    Exe = $candidate.exe
                    Args = $candidate.args
                }
            }
        } catch {
        }
    }

    throw "Python 3 not found. Install Python 3.10+ first, or run this workspace inside Codex with the bundled runtime available."
}

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$python3 = Find-Python3

if (-not (Test-Path $venvPython)) {
    Write-Host "Creating virtual environment..."
    & $python3.Exe @($python3.Args + @("-m", "venv", (Join-Path $PSScriptRoot ".venv")))
}

Write-Host "Installing dependencies..."
& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r (Join-Path $PSScriptRoot "requirements.txt")

Write-Host "Setup complete."
