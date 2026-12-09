# sixsv-python — user-friendly Python front-end for 6SV

**6SV** (*Second Simulation of a Satellite Signal in the Solar Spectrum – Vector*) is a **Fortran** atmospheric radiative transfer model. This package does **not** rewrite the Fortran physics line-by-line. Instead it gives you a **friendly Python + PowerShell interface** that:

1. Runs the real **6SV 1.1** binary (via [Py6S](https://py6s.readthedocs.io/) / conda-forge)
2. Prints **detailed structured outputs** (geometry, atmosphere, irradiance, radiance/reflectance, `xa/xb/xc`, polarization)
3. Saves **JSON**, a human **text report**, and the **raw 6SV full text**
4. Applies atmospheric correction coefficients in pure Python

```
at-sensor radiance L  --(6SV xa,xb,xc)-->  surface reflectance ρ
ρ = y / (1 + xc * y),   y = xa * L - xb
```

## PowerShell quick start (Windows terminal)

Open **PowerShell** in this folder (`sixsv_python`):

```powershell
# 1) Install Miniconda once if needed, then:
.\powershell\Install-SixSVPython.ps1

# 2) Activate the environment
conda activate py6s-env

# 3) Health check
sixsv doctor

# 4) Built-in demo (green band, mid-latitude summer)
sixsv demo

# 5) Full run with files written under .\sixsv_outputs\
.\powershell\Run-SixSV.ps1 -Aot 0.3 -SolarZ 30 -Wavelength 0.56

# 6) Landsat OLI red band example
.\powershell\Run-SixSV.ps1 -Band LANDSAT_OLI_B4 -Aot 0.25 -SolarZ 28

# 7) Apply coefficients to a radiance value
.\powershell\Correct-Radiance.ps1 -Radiance 100 -Xa 0.0028 -Xb 0.06706 -Xc 0.13096
```

If PowerShell blocks scripts:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\powershell\Install-SixSVPython.ps1
```

## Python / terminal commands

After `conda activate py6s-env`:

```powershell
sixsv doctor
sixsv list-options
sixsv demo --json demo.json --report demo.txt --fulltext demo.fulltext.txt
sixsv run --aot 0.4 --solar-z 35 --wavelength 0.66 --atmos-profile tropical --aero-profile maritime
sixsv run --band S2A_MSI_04 --aot 0.2 --month 7 --day 15 --json out.json
sixsv correct --radiance 100 --xa 0.0028 --xb 0.06706 --xc 0.13096 --json
python -m sixsv_python run --aot 0.3 --wavelength 0.56
```

### Useful `sixsv run` flags

| Flag | Meaning |
|---|---|
| `--atmos-profile` | `tropical`, `midlatitude_summer`, `midlatitude_winter`, … |
| `--aero-profile` | `continental`, `maritime`, `urban`, `desert`, … |
| `--aot` | Aerosol optical thickness at 550 nm |
| `--solar-z` / `--view-z` | Zenith angles (degrees) |
| `--wavelength` | Monochromatic wavelength (µm) |
| `--band` | Predefined sensor band (overrides wavelength), e.g. `LANDSAT_OLI_B4` |
| `--water-vapor` + `--ozone` | Custom atmospheric profile |
| `--radiance` | Measured radiance for atmospheric-correction mode |
| `--json` / `--report` / `--fulltext` | Save detailed outputs |

## Detailed outputs you get

Human report sections include:

- Geometry & date (solar/view angles, scattering angle)
- Atmosphere (visibility, AOT, water vapor layers, pressure)
- Solar irradiance components (direct / diffuse / environmental)
- Radiance & reflectance (apparent, path, pixel, atmospherically corrected)
- **Correction coefficients** `coef_xa`, `coef_xb`, `coef_xc`
- Polarization products
- Derived surface reflectance from your measured radiance

Raw Fortran stdout is available via `--fulltext`.

## Project layout

```
sixsv_python/
  src/sixsv_python/     # Python package (CLI + runner + reports)
  powershell/           # Install / Run / Correct scripts for Windows terminals
  README.md
  pyproject.toml
```

## Note on “full model conversion”

The scientific core of 6SV remains the official **Fortran 6SV 1.1** executable (same engine used by NASA / Py6S). This repository converts the *workflow and outputs* into user-friendly Python and PowerShell so you do not need to edit Fortran or craft 6S input cards by hand. A line-by-line pure-Python reimplementation of every 6SV subroutine is out of scope and would diverge from the validated reference code.
