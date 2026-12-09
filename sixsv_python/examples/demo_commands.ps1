# Copy-pasteable PowerShell command lines for sixsv-python
# Run from the sixsv_python directory after Install-SixSVPython.ps1

conda activate py6s-env

# Health check
sixsv doctor
sixsv doctor --json

# List atmosphere / aerosol profiles
sixsv list-options

# Demo run (prints detailed report)
sixsv demo

# Save detailed JSON + text report + raw Fortran fulltext
sixsv run `
  --aot 0.3 `
  --solar-z 30 `
  --solar-a 140 `
  --wavelength 0.56 `
  --atmos-profile midlatitude_summer `
  --aero-profile continental `
  --ground-reflectance 0.3 `
  --radiance 100 `
  --json .\examples\demo_out.json `
  --report .\examples\demo_out.txt `
  --fulltext .\examples\demo_out.fulltext.txt

# Sensor band shortcut (Sentinel-2A red-edge / red examples depend on Py6S names)
sixsv run --band LANDSAT_OLI_B4 --aot 0.25 --solar-z 28 --json .\examples\oli_b4.json --quiet

# Pure Python correction using coefficients from a previous run
sixsv correct --radiance 100 --xa 0.0028 --xb 0.06706 --xc 0.13096

# Or use the helper script
.\powershell\Run-SixSV.ps1 -Aot 0.3 -SolarZ 30 -Wavelength 0.56 -OutDir .\examples\ps_out
.\powershell\Correct-Radiance.ps1 -Radiance 100 -Xa 0.0028 -Xb 0.06706 -Xc 0.13096
