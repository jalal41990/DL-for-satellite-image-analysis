<#
.SYNOPSIS
  Run the 6SV model through the user-friendly sixsv Python CLI and save detailed outputs.

.EXAMPLE
  .\powershell\Run-SixSV.ps1

.EXAMPLE
  .\powershell\Run-SixSV.ps1 -Aot 0.4 -SolarZ 35 -Wavelength 0.66 -OutDir .\outputs

.EXAMPLE
  .\powershell\Run-SixSV.ps1 -Band LANDSAT_OLI_B4 -AeroProfile continental -AtmosProfile midlatitude_summer
#>

[CmdletBinding()]
param(
    [double]$Aot = 0.3,
    [double]$SolarZ = 30.0,
    [double]$SolarA = 140.0,
    [double]$ViewZ = 0.0,
    [double]$ViewA = 0.0,
    [int]$Month = 6,
    [int]$Day = 21,
    [double]$Wavelength = 0.56,
    [string]$Band = "",
    [string]$AtmosProfile = "midlatitude_summer",
    [string]$AeroProfile = "continental",
    [double]$GroundReflectance = 0.3,
    [double]$Radiance = 100.0,
    [string]$OutDir = ".\sixsv_outputs",
    [string]$EnvName = "py6s-env"
)

$ErrorActionPreference = "Stop"

function Resolve-SixsvCommand {
    if (Get-Command sixsv -ErrorAction SilentlyContinue) {
        return @{ Exe = "sixsv"; Prefix = @() }
    }
    if (Get-Command conda -ErrorAction SilentlyContinue) {
        return @{ Exe = "conda"; Prefix = @("run", "-n", $EnvName, "sixsv") }
    }
    if (Get-Command micromamba -ErrorAction SilentlyContinue) {
        return @{ Exe = "micromamba"; Prefix = @("run", "-n", $EnvName, "sixsv") }
    }
    throw "sixsv not found. Run .\powershell\Install-SixSVPython.ps1 first, then: conda activate $EnvName"
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$jsonPath = Join-Path $OutDir "sixsv_$stamp.json"
$reportPath = Join-Path $OutDir "sixsv_$stamp.txt"
$fulltextPath = Join-Path $OutDir "sixsv_$stamp.fulltext.txt"

$cmd = Resolve-SixsvCommand
$args = @(
    $cmd.Prefix + @(
        "run",
        "--aot", "$Aot",
        "--solar-z", "$SolarZ",
        "--solar-a", "$SolarA",
        "--view-z", "$ViewZ",
        "--view-a", "$ViewA",
        "--month", "$Month",
        "--day", "$Day",
        "--atmos-profile", $AtmosProfile,
        "--aero-profile", $AeroProfile,
        "--ground-reflectance", "$GroundReflectance",
        "--radiance", "$Radiance",
        "--json", $jsonPath,
        "--report", $reportPath,
        "--fulltext", $fulltextPath
    )
)

if ($Band -and $Band.Trim().Length -gt 0) {
    $args += @("--band", $Band)
} else {
    $args += @("--wavelength", "$Wavelength")
}

Write-Host "=== Running 6SV via sixsv-python ===" -ForegroundColor Cyan
Write-Host ("Command: {0} {1}" -f $cmd.Exe, ($args -join " "))

& $cmd.Exe @args
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host ""
Write-Host "Detailed outputs saved:" -ForegroundColor Green
Write-Host "  JSON     : $jsonPath"
Write-Host "  Report   : $reportPath"
Write-Host "  Fulltext : $fulltextPath"
