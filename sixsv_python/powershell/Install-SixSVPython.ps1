<#
.SYNOPSIS
  Install the user-friendly sixsv-python CLI plus the real 6SV binary (via conda-forge).

.DESCRIPTION
  6SV itself is Fortran. The easiest supported install path is conda-forge `py6s`,
  which ships the 6SV 1.1 executable. This script then installs the local
  sixsv-python package into that environment.

.EXAMPLE
  # From the sixsv_python folder in PowerShell:
  .\powershell\Install-SixSVPython.ps1

.EXAMPLE
  .\powershell\Install-SixSVPython.ps1 -EnvName py6s-env
#>

[CmdletBinding()]
param(
    [string]$EnvName = "py6s-env",
    [string]$PythonPackagePath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
)

$ErrorActionPreference = "Stop"

function Test-Command($Name) {
    return [bool](Get-Command $Name -ErrorAction SilentlyContinue)
}

Write-Host "=== sixsv-python installer (PowerShell) ===" -ForegroundColor Cyan

# Prefer conda/mamba/micromamba for the Fortran 6SV binary
$condaCmd = $null
foreach ($c in @("mamba", "micromamba", "conda")) {
    if (Test-Command $c) { $condaCmd = $c; break }
}

if (-not $condaCmd) {
    Write-Host "No conda/mamba/micromamba found on PATH." -ForegroundColor Yellow
    Write-Host "Install Miniconda first, then re-run this script:" -ForegroundColor Yellow
    Write-Host "  https://docs.conda.io/en/latest/miniconda.html"
    Write-Host ""
    Write-Host "Or in PowerShell after Miniconda is installed:"
    Write-Host "  conda create -y -n $EnvName -c conda-forge py6s"
    Write-Host "  conda activate $EnvName"
    Write-Host "  pip install -e `"$PythonPackagePath`""
    exit 1
}

Write-Host "Using package manager: $condaCmd"

if ($condaCmd -eq "micromamba") {
    & micromamba create -y -n $EnvName -c conda-forge py6s
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & micromamba run -n $EnvName python -m pip install -e $PythonPackagePath
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Host ""
    Write-Host "Done. Next PowerShell commands:" -ForegroundColor Green
    Write-Host "  micromamba activate $EnvName"
    Write-Host "  sixsv doctor"
    Write-Host "  sixsv demo"
} else {
    & $condaCmd create -y -n $EnvName -c conda-forge py6s
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    # conda activate is a shell function; call via conda run for install
    & $condaCmd run -n $EnvName python -m pip install -e $PythonPackagePath
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Host ""
    Write-Host "Done. Next PowerShell commands:" -ForegroundColor Green
    Write-Host "  conda activate $EnvName"
    Write-Host "  sixsv doctor"
    Write-Host "  sixsv demo"
    Write-Host "  .\powershell\Run-SixSV.ps1 -Aot 0.3 -SolarZ 30 -Wavelength 0.56"
}
