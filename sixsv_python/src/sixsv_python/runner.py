"""Configure and run the real 6SV executable through Py6S."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from .correct import sixs_correct


ATMOS_PROFILES = {
    "no_gaseous_absorption": "NoGaseousAbsorption",
    "tropical": "Tropical",
    "midlatitude_summer": "MidlatitudeSummer",
    "midlatitude_winter": "MidlatitudeWinter",
    "subarctic_summer": "SubarcticSummer",
    "subarctic_winter": "SubarcticWinter",
    "us_standard_1962": "USStandard1962",
}

AERO_PROFILES = {
    "no_aerosols": "NoAerosols",
    "continental": "Continental",
    "maritime": "Maritime",
    "urban": "Urban",
    "desert": "Desert",
    "biomass_burning": "BiomassBurning",
    "stratospheric": "Stratospheric",
}


@dataclass
class SixSVConfig:
    """User-friendly configuration for a 6SV run."""

    # Atmosphere
    atmos_profile: str = "midlatitude_summer"
    water_vapor_g_cm2: Optional[float] = None  # with ozone_cm -> user profile
    ozone_cm: Optional[float] = None
    aero_profile: str = "continental"
    aot550: float = 0.3

    # Geometry (User geometry)
    solar_z: float = 30.0
    solar_a: float = 140.0
    view_z: float = 0.0
    view_a: float = 0.0
    month: int = 6
    day: int = 21

    # Altitudes
    sensor_satellite: bool = True
    sensor_altitude_km: Optional[float] = None
    target_sea_level: bool = True
    target_altitude_km: float = 0.0

    # Spectrum: either monochromatic um OR a PredefinedWavelengths name
    wavelength_um: Optional[float] = 0.56
    predefined_band: Optional[str] = None  # e.g. LANDSAT_OLI_B4, S2A_MSI_01

    # Atmospheric correction mode (needed for xa/xb/xc)
    enable_atmos_corr: bool = True
    measured_radiance: float = 100.0

    # Ground reflectance (homogeneous Lambertian)
    ground_reflectance: float = 0.3

    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def _require_py6s():
    try:
        import Py6S  # noqa: F401
        from Py6S import SixS
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "Py6S is not installed. Use the PowerShell installer or: "
            "conda create -n py6s-env -c conda-forge py6s"
        ) from exc
    return SixS


def doctor() -> dict[str, Any]:
    """Check whether Py6S and the 6SV binary are available."""
    info: dict[str, Any] = {
        "py6s_import_ok": False,
        "py6s_version": None,
        "sixs_path": None,
        "sixs_binary_ok": False,
        "error": None,
    }
    try:
        import Py6S
        from Py6S import SixS

        info["py6s_import_ok"] = True
        info["py6s_version"] = getattr(Py6S, "__version__", "unknown")
        s = SixS()
        info["sixs_path"] = s.sixs_path
        info["sixs_binary_ok"] = bool(s.sixs_path)
    except Exception as exc:  # pragma: no cover
        info["error"] = str(exc)
    return info


def _build_sixs(cfg: SixSVConfig):
    from Py6S import (
        AeroProfile,
        AtmosCorr,
        AtmosProfile,
        Geometry,
        GroundReflectance,
        PredefinedWavelengths,
        SixS,
        Wavelength,
    )

    s = SixS()

    # Atmospheric profile
    if cfg.water_vapor_g_cm2 is not None and cfg.ozone_cm is not None:
        s.atmos_profile = AtmosProfile.UserWaterAndOzone(
            cfg.water_vapor_g_cm2, cfg.ozone_cm
        )
    else:
        key = cfg.atmos_profile.lower().replace("-", "_").replace(" ", "_")
        if key not in ATMOS_PROFILES:
            raise ValueError(
                f"Unknown atmos_profile '{cfg.atmos_profile}'. "
                f"Choose from: {', '.join(ATMOS_PROFILES)}"
            )
        s.atmos_profile = getattr(AtmosProfile, ATMOS_PROFILES[key])

    # Aerosol profile
    akey = cfg.aero_profile.lower().replace("-", "_").replace(" ", "_")
    if akey not in AERO_PROFILES:
        raise ValueError(
            f"Unknown aero_profile '{cfg.aero_profile}'. "
            f"Choose from: {', '.join(AERO_PROFILES)}"
        )
    s.aero_profile = getattr(AeroProfile, AERO_PROFILES[akey])
    s.aot550 = float(cfg.aot550)

    # Geometry
    s.geometry = Geometry.User()
    s.geometry.solar_z = float(cfg.solar_z)
    s.geometry.solar_a = float(cfg.solar_a)
    s.geometry.view_z = float(cfg.view_z)
    s.geometry.view_a = float(cfg.view_a)
    s.geometry.month = int(cfg.month)
    s.geometry.day = int(cfg.day)

    # Altitudes
    if cfg.sensor_satellite:
        s.altitudes.set_sensor_satellite_level()
    elif cfg.sensor_altitude_km is not None:
        s.altitudes.set_sensor_custom_altitude(float(cfg.sensor_altitude_km))
    if cfg.target_sea_level:
        s.altitudes.set_target_sea_level()
    else:
        s.altitudes.set_target_custom_altitude(float(cfg.target_altitude_km))

    # Wavelength
    if cfg.predefined_band:
        band = cfg.predefined_band.upper()
        if not hasattr(PredefinedWavelengths, band):
            raise ValueError(
                f"Unknown predefined_band '{cfg.predefined_band}'. "
                "Example names: LANDSAT_OLI_B4, S2A_MSI_04"
            )
        s.wavelength = Wavelength(getattr(PredefinedWavelengths, band))
    elif cfg.wavelength_um is not None:
        s.wavelength = Wavelength(float(cfg.wavelength_um))
    else:
        raise ValueError("Provide wavelength_um or predefined_band")

    # Ground reflectance
    s.ground_reflectance = GroundReflectance.HomogeneousLambertian(
        float(cfg.ground_reflectance)
    )

    # Atmospheric correction coefficients require this mode
    if cfg.enable_atmos_corr:
        s.atmos_corr = AtmosCorr.AtmosCorrLambertianFromRadiance(
            float(cfg.measured_radiance)
        )

    return s


def run_sixsv(cfg: SixSVConfig) -> dict[str, Any]:
    """Run 6SV and return a structured result dictionary."""
    status = doctor()
    if not status["sixs_binary_ok"]:
        raise RuntimeError(
            "6SV executable not found. Install with conda-forge py6s "
            "(see powershell/Install-SixSVPython.ps1)."
        )

    s = _build_sixs(cfg)
    s.run()

    values = dict(s.outputs.values)
    # Ensure correction coefficients are present when mode enabled
    xa = values.get("coef_xa")
    xb = values.get("coef_xb")
    xc = values.get("coef_xc")

    derived = {}
    if xa is not None and xb is not None and xc is not None:
        derived["surface_reflectance_from_measured_radiance"] = float(
            sixs_correct(cfg.measured_radiance, xa, xb, xc)
        )
        derived["correction_equation"] = "rho = y / (1 + xc * y),  y = xa * L - xb"

    return {
        "engine": "6SV via Py6S",
        "sixs_path": status["sixs_path"],
        "config": cfg.to_dict(),
        "outputs": values,
        "derived": derived,
        "fulltext": s.outputs.fulltext,
    }
