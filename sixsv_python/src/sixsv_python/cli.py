"""Command-line interface for user-friendly 6SV runs."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .correct import sixs_correct
from .report import write_fulltext, write_json, write_text_report
from .runner import AERO_PROFILES, ATMOS_PROFILES, SixSVConfig, doctor, run_sixsv


def _add_run_args(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--atmos-profile",
        default="midlatitude_summer",
        help=f"One of: {', '.join(ATMOS_PROFILES)}",
    )
    p.add_argument("--water-vapor", type=float, default=None, help="g/cm^2 (with --ozone)")
    p.add_argument("--ozone", type=float, default=None, help="cm-atm (with --water-vapor)")
    p.add_argument(
        "--aero-profile",
        default="continental",
        help=f"One of: {', '.join(AERO_PROFILES)}",
    )
    p.add_argument("--aot", type=float, default=0.3, help="Aerosol optical thickness at 550 nm")
    p.add_argument("--solar-z", type=float, default=30.0, help="Solar zenith angle (deg)")
    p.add_argument("--solar-a", type=float, default=140.0, help="Solar azimuth angle (deg)")
    p.add_argument("--view-z", type=float, default=0.0, help="View zenith angle (deg)")
    p.add_argument("--view-a", type=float, default=0.0, help="View azimuth angle (deg)")
    p.add_argument("--month", type=int, default=6)
    p.add_argument("--day", type=int, default=21)
    p.add_argument(
        "--wavelength",
        type=float,
        default=0.56,
        help="Monochromatic wavelength in micrometers",
    )
    p.add_argument(
        "--band",
        default=None,
        help="Predefined band name, e.g. LANDSAT_OLI_B4 or S2A_MSI_04 (overrides --wavelength)",
    )
    p.add_argument("--ground-reflectance", type=float, default=0.3)
    p.add_argument(
        "--radiance",
        type=float,
        default=100.0,
        help="Measured at-sensor radiance for atmospheric-correction mode",
    )
    p.add_argument(
        "--no-atmos-corr",
        action="store_true",
        help="Do not enable atmospheric-correction mode (xa/xb/xc may be missing)",
    )
    p.add_argument("--target-altitude-km", type=float, default=None)
    p.add_argument("--json", dest="json_path", default=None, help="Write structured JSON here")
    p.add_argument("--report", dest="report_path", default=None, help="Write text report here")
    p.add_argument(
        "--fulltext",
        dest="fulltext_path",
        default=None,
        help="Write raw 6SV Fortran stdout here",
    )
    p.add_argument(
        "--include-fulltext-in-report",
        action="store_true",
        help="Append raw 6SV text to the human report / JSON",
    )
    p.add_argument(
        "--quiet",
        action="store_true",
        help="Do not print the text report to stdout (still writes files)",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sixsv",
        description=(
            "User-friendly Python front-end for the 6SV atmospheric "
            "radiative transfer model (Fortran 6SV via Py6S)."
        ),
    )
    parser.add_argument("--version", action="version", version=f"sixsv-python {__version__}")

    sub = parser.add_subparsers(dest="command", required=True)

    p_doctor = sub.add_parser("doctor", help="Check Py6S / 6SV installation")
    p_doctor.add_argument("--json", action="store_true", help="Print JSON")

    p_run = sub.add_parser("run", help="Run 6SV with detailed outputs")
    _add_run_args(p_run)

    p_demo = sub.add_parser("demo", help="Run a built-in mid-latitude summer green-band demo")
    _add_run_args(p_demo)

    p_corr = sub.add_parser(
        "correct",
        help="Apply xa/xb/xc coefficients to radiance (pure Python, no 6SV binary needed)",
    )
    p_corr.add_argument("--radiance", type=float, required=True, help="At-sensor radiance L")
    p_corr.add_argument("--xa", type=float, required=True)
    p_corr.add_argument("--xb", type=float, required=True)
    p_corr.add_argument("--xc", type=float, required=True)
    p_corr.add_argument("--json", action="store_true")

    p_list = sub.add_parser("list-options", help="List atmosphere / aerosol profile names")
    p_list.add_argument("--json", action="store_true")

    return parser


def _config_from_args(args: argparse.Namespace) -> SixSVConfig:
    predefined = args.band
    wavelength = None if predefined else args.wavelength
    return SixSVConfig(
        atmos_profile=args.atmos_profile,
        water_vapor_g_cm2=args.water_vapor,
        ozone_cm=args.ozone,
        aero_profile=args.aero_profile,
        aot550=args.aot,
        solar_z=args.solar_z,
        solar_a=args.solar_a,
        view_z=args.view_z,
        view_a=args.view_a,
        month=args.month,
        day=args.day,
        wavelength_um=wavelength,
        predefined_band=predefined,
        ground_reflectance=args.ground_reflectance,
        measured_radiance=args.radiance,
        enable_atmos_corr=not args.no_atmos_corr,
        target_sea_level=args.target_altitude_km is None,
        target_altitude_km=args.target_altitude_km or 0.0,
    )


def _emit_run(args: argparse.Namespace, cfg: SixSVConfig) -> int:
    result = run_sixsv(cfg)
    include_ft = bool(args.include_fulltext_in_report)

    if args.json_path:
        write_json(args.json_path, result, include_fulltext=include_ft)
    if args.fulltext_path:
        write_fulltext(args.fulltext_path, result)
    text = write_text_report(args.report_path, result, include_fulltext=include_ft)
    if not args.quiet:
        print(text)
    if args.json_path:
        print(f"[saved] JSON report -> {args.json_path}", file=sys.stderr)
    if args.report_path:
        print(f"[saved] text report -> {args.report_path}", file=sys.stderr)
    if args.fulltext_path:
        print(f"[saved] raw 6SV fulltext -> {args.fulltext_path}", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "doctor":
        info = doctor()
        if args.json:
            print(json.dumps(info, indent=2))
        else:
            print("sixsv-python doctor")
            print(f"  Py6S import OK : {info['py6s_import_ok']}")
            print(f"  Py6S version   : {info['py6s_version']}")
            print(f"  6SV path       : {info['sixs_path']}")
            print(f"  6SV binary OK  : {info['sixs_binary_ok']}")
            if info.get("error"):
                print(f"  error          : {info['error']}")
            if not info["sixs_binary_ok"]:
                print(
                    "\nInstall tip (PowerShell):\n"
                    "  .\\powershell\\Install-SixSVPython.ps1"
                )
                return 1
        return 0 if info["sixs_binary_ok"] else 1

    if args.command == "list-options":
        payload = {
            "atmos_profiles": list(ATMOS_PROFILES),
            "aero_profiles": list(AERO_PROFILES),
        }
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            print("Atmosphere profiles:")
            for name in ATMOS_PROFILES:
                print(f"  - {name}")
            print("Aerosol profiles:")
            for name in AERO_PROFILES:
                print(f"  - {name}")
        return 0

    if args.command == "correct":
        rho = float(sixs_correct(args.radiance, args.xa, args.xb, args.xc))
        payload = {
            "radiance": args.radiance,
            "xa": args.xa,
            "xb": args.xb,
            "xc": args.xc,
            "surface_reflectance": rho,
            "equation": "rho = y/(1+xc*y), y = xa*L - xb",
        }
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            print("6S atmospheric correction (pure Python)")
            print(f"  L  (radiance) = {args.radiance}")
            print(f"  xa, xb, xc    = {args.xa}, {args.xb}, {args.xc}")
            print(f"  surface rho   = {rho:.6f}")
        return 0

    if args.command in {"run", "demo"}:
        if args.command == "demo":
            # Keep CLI flags but force a known-good demo baseline when user left defaults.
            pass
        cfg = _config_from_args(args)
        try:
            return _emit_run(args, cfg)
        except Exception as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
