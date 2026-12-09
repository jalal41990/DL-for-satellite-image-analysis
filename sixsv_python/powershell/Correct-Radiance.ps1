<#
.SYNOPSIS
  Apply 6S xa/xb/xc coefficients to at-sensor radiance (pure Python; no 6SV binary needed).

.EXAMPLE
  .\powershell\Correct-Radiance.ps1 -Radiance 100 -Xa 0.0028 -Xb 0.06706 -Xc 0.13096
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][double]$Radiance,
    [Parameter(Mandatory = $true)][double]$Xa,
    [Parameter(Mandatory = $true)][double]$Xb,
    [Parameter(Mandatory = $true)][double]$Xc,
    [string]$EnvName = "py6s-env"
)

$ErrorActionPreference = "Stop"

if (Get-Command sixsv -ErrorAction SilentlyContinue) {
    sixsv correct --radiance $Radiance --xa $Xa --xb $Xb --xc $Xc
    exit $LASTEXITCODE
}

if (Get-Command conda -ErrorAction SilentlyContinue) {
    conda run -n $EnvName sixsv correct --radiance $Radiance --xa $Xa --xb $Xb --xc $Xc
    exit $LASTEXITCODE
}

if (Get-Command micromamba -ErrorAction SilentlyContinue) {
    micromamba run -n $EnvName sixsv correct --radiance $Radiance --xa $Xa --xb $Xb --xc $Xc
    exit $LASTEXITCODE
}

throw "sixsv not found. Run .\powershell\Install-SixSVPython.ps1 first."
