Param(
    [ValidateSet("process","embed","extract","verify","help")]
    [string]$Command = "help",

    [string]$Image,
    [string]$Message,
    [string]$Embedded,
    [string]$Verify,
    [string]$Id = "user1"
)

$ErrorActionPreference = "Stop"

function Show-Help {
    Write-Host "Biometric Blockchain - Helper Script" -ForegroundColor Cyan
    Write-Host "Usage examples:" -ForegroundColor Yellow
    Write-Host "  .\run.ps1 -Command process -Image .\test_data\fingerprint.jpg -Id user1"
    Write-Host "  .\run.ps1 -Command embed   -Image .\test_data\fingerprint.jpg -Message 'Top secret' -Id user1"
    Write-Host "  .\run.ps1 -Command extract -Embedded .\src\output\embedded_data.png -Verify .\test_data\fingerprint.jpg -Id user1"
    Write-Host "  .\run.ps1 -Command verify  -Image .\test_data\fingerprint.jpg -Id user1"
}

# Move to repo root
Set-Location -Path (Split-Path -Parent $MyInvocation.MyCommand.Path)

# Ensure Python is available
try {
    $pyVersion = python --version 2>$null
} catch {
    Write-Error "Python not found in PATH. Please install Python 3 and retry."
    exit 1
}

# Setup venv if needed
if (!(Test-Path .\.venv)) {
    Write-Host "Creating virtual environment..." -ForegroundColor Green
    python -m venv .venv
}

# Activate venv
$activate = Join-Path . ".venv\Scripts\Activate.ps1"
. $activate

# Install requirements if needed
if (!(Get-Command pip -ErrorAction SilentlyContinue)) {
    Write-Error "pip not available in venv."
    exit 1
}

# Install/upgrade tools
pip install -U pip setuptools wheel | Out-Null

# Install project dependencies if not already satisfied
Write-Host "Installing dependencies from requirements.txt..." -ForegroundColor Green
pip install -r requirements.txt | Out-Null

# Helper to require a file
function Require-File($path, $label) {
    if (-not (Test-Path $path)) {
        throw "$label not found: $path"
    }
}

switch ($Command) {
    "help" { Show-Help; break }

    "process" {
        if (-not $Image) { Show-Help; throw "--Image is required" }
        Require-File $Image "Image"
        python src\main.py process --image $Image --id $Id
        break
    }

    "embed" {
        if (-not $Image) { Show-Help; throw "--Image is required" }
        if (-not $Message) { Show-Help; throw "--Message is required" }
        Require-File $Image "Enrollment image"
        python src\main.py embed --image $Image --message $Message --id $Id
        break
    }

    "extract" {
        if (-not $Embedded) { Show-Help; throw "--Embedded is required" }
        if (-not $Verify) { Show-Help; throw "--Verify is required" }
        Require-File $Embedded "Embedded image"
        Require-File $Verify "Verification image"
        python src\main.py extract --embedded $Embedded --verify $Verify --id $Id
        break
    }

    "verify" {
        if (-not $Image) { Show-Help; throw "--Image is required" }
        Require-File $Image "Image"
        python src\main.py verify --image $Image --id $Id
        break
    }
}


