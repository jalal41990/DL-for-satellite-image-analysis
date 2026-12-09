"""Pretty and JSON reports for 6SV runs."""

from __future__ import annotations

import json
from typing import Any, Optional


SECTIONS = [
    (
        "Geometry & date",
        [
            "month",
            "day",
            "solar_z",
            "solar_a",
            "view_z",
            "view_a",
            "scattering_angle",
            "azimuthal_angle_difference",
        ],
    ),
    (
        "Atmosphere",
        [
            "visibility",
            "aot550",
            "total_gaseous_transmittance",
            "wv_above_aerosol",
            "wv_mixed_with_aerosol",
            "wv_under_aerosol",
            "ground_altitude",
            "ground_pressure",
        ],
    ),
    (
        "Solar irradiance components",
        [
            "solar_spectrum",
            "direct_solar_irradiance",
            "diffuse_solar_irradiance",
            "environmental_irradiance",
            "percent_direct_solar_irradiance",
            "percent_diffuse_solar_irradiance",
            "percent_environmental_irradiance",
        ],
    ),
    (
        "Radiance / reflectance",
        [
            "apparent_radiance",
            "apparent_reflectance",
            "atmospheric_intrinsic_radiance",
            "atmospheric_intrinsic_reflectance",
            "background_radiance",
            "background_reflectance",
            "pixel_radiance",
            "pixel_reflectance",
            "measured_radiance",
            "atmos_corrected_reflectance_lambertian",
            "atmos_corrected_reflectance_brdf",
        ],
    ),
    (
        "Atmospheric correction coefficients (xa, xb, xc)",
        ["coef_xa", "coef_xb", "coef_xc"],
    ),
    (
        "Polarization",
        [
            "apparent_polarized_radiance",
            "apparent_polarized_reflectance",
            "direction_of_plane_of_polarization",
            "total_polarization_ratio",
        ],
    ),
]


def format_value(v: Any) -> str:
    if isinstance(v, float):
        return f"{v:.6g}"
    return str(v)


def render_text_report(result: dict[str, Any], include_fulltext: bool = False) -> str:
    lines: list[str] = []
    lines.append("=" * 72)
    lines.append("6SV Atmospheric Radiative Transfer — Detailed Output")
    lines.append("=" * 72)
    lines.append(f"Engine     : {result.get('engine')}")
    lines.append(f"6S binary  : {result.get('sixs_path')}")
    lines.append(f"6S version : {result.get('outputs', {}).get('version')}")
    lines.append("")

    cfg = result.get("config") or {}
    lines.append("INPUT CONFIGURATION")
    lines.append("-" * 72)
    for key in [
        "atmos_profile",
        "water_vapor_g_cm2",
        "ozone_cm",
        "aero_profile",
        "aot550",
        "solar_z",
        "solar_a",
        "view_z",
        "view_a",
        "month",
        "day",
        "wavelength_um",
        "predefined_band",
        "ground_reflectance",
        "measured_radiance",
        "enable_atmos_corr",
    ]:
        if key in cfg:
            lines.append(f"  {key:28s} = {cfg[key]}")
    lines.append("")

    outputs = result.get("outputs") or {}
    for title, keys in SECTIONS:
        lines.append(title.upper())
        lines.append("-" * 72)
        for k in keys:
            if k in outputs:
                lines.append(f"  {k:42s} {format_value(outputs[k])}")
        lines.append("")

    derived = result.get("derived") or {}
    if derived:
        lines.append("DERIVED")
        lines.append("-" * 72)
        for k, v in derived.items():
            lines.append(f"  {k:42s} {format_value(v)}")
        lines.append("")

    # Any leftover keys not listed above
    known = {k for _, keys in SECTIONS for k in keys} | {"version"}
    extras = sorted(set(outputs) - known)
    if extras:
        lines.append("OTHER OUTPUTS")
        lines.append("-" * 72)
        for k in extras:
            lines.append(f"  {k:42s} {format_value(outputs[k])}")
        lines.append("")

    if include_fulltext and result.get("fulltext"):
        lines.append("RAW 6SV FULL TEXT OUTPUT")
        lines.append("-" * 72)
        lines.append(result["fulltext"].rstrip())
        lines.append("")

    lines.append("=" * 72)
    return "\n".join(lines)


def result_for_json(result: dict[str, Any], include_fulltext: bool = False) -> dict:
    out = {
        "engine": result.get("engine"),
        "sixs_path": result.get("sixs_path"),
        "config": result.get("config"),
        "outputs": result.get("outputs"),
        "derived": result.get("derived"),
    }
    if include_fulltext:
        out["fulltext"] = result.get("fulltext")
    return out


def write_json(path: str, result: dict[str, Any], include_fulltext: bool = False) -> None:
    payload = result_for_json(result, include_fulltext=include_fulltext)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, default=str)
        f.write("\n")


def write_fulltext(path: str, result: dict[str, Any]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(result.get("fulltext") or "")
        if not (result.get("fulltext") or "").endswith("\n"):
            f.write("\n")


def write_text_report(
    path: Optional[str],
    result: dict[str, Any],
    include_fulltext: bool = False,
) -> str:
    text = render_text_report(result, include_fulltext=include_fulltext)
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
            if not text.endswith("\n"):
                f.write("\n")
    return text
