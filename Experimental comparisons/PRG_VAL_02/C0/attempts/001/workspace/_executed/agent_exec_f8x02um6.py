from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Compare two pixel-inclusion estimates of developed land in Miami-Dade County.

Input land-cover codes are interpreted using the standard NLCD developed classes:
21 (developed, open space), 22 (low), 23 (medium), and 24 (high intensity).
The raster itself has no descriptive class/version tags, so that assumption is
reported in the output rather than inferred as a specific NLCD year.

The two estimates differ only in county-boundary handling:
* center: include pixels whose centers lie within the county polygon;
* all_touched: include every pixel touched by the county polygon.
Both count complete pixels in an equal-area projected raster. Their difference
is therefore a useful boundary-sensitivity check, not a confidence interval.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from pyproj import CRS
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds
from rasterio.warp import transform_geom

DEVELOPED_CODES = (21, 22, 23, 24)
COUNTY_GEOID = "12086"
ACRES_PER_M2 = 1.0 / 4046.8564224
CSV_NAME = "miami_developed_area_checks.csv"


def developed_pixels(data: np.ndarray, valid: np.ndarray | None = None,
                     codes: tuple[int, ...] = DEVELOPED_CODES) -> np.ndarray:
    """Boolean mask of developed pixels, excluding invalid/nodata pixels."""
    mask = np.isin(data, codes)
    if valid is not None:
        if valid.shape != data.shape:
            raise ValueError("valid mask and raster data must have the same shape")
        mask &= valid
    return mask


def count_developed(data: np.ndarray, county_mask: np.ndarray,
                    valid_mask: np.ndarray, pixel_area_m2: float) -> dict[str, float | int]:
    """Count developed pixels selected by one county inclusion rule."""
    if data.shape != county_mask.shape or data.shape != valid_mask.shape:
        raise ValueError("data, county mask, and valid mask shapes must match")
    if not math.isfinite(pixel_area_m2) or pixel_area_m2 <= 0:
        raise ValueError("pixel area must be a positive finite value")
    count = int(np.count_nonzero(developed_pixels(data, valid_mask) & county_mask))
    area = count * pixel_area_m2
    return {"developed_pixels": count, "area_m2": area,
            "area_km2": area / 1_000_000.0, "area_acres": area * ACRES_PER_M2}


def _load_county(data_dir: Path) -> tuple[dict[str, Any], str]:
    path = data_dir / "counties.geojson"
    with path.open(encoding="utf-8") as stream:
        collection = json.load(stream)
    matches = [feature for feature in collection.get("features", [])
               if str(feature.get("properties", {}).get("GEOID", "")) == COUNTY_GEOID]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one county GEOID {COUNTY_GEOID}; found {len(matches)}")
    crs_obj = collection.get("crs") or {}
    source_crs = "EPSG:4326"
    if crs_obj.get("properties", {}).get("name"):
        source_crs = crs_obj["properties"]["name"]
    return matches[0]["geometry"], source_crs


def calculate(data_dir: Path, tolerance_percent: float = 1.0) -> list[dict[str, str]]:
    """Run both zonal calculations and return CSV check rows."""
    geometry, source_crs = _load_county(data_dir)
    raster_path = data_dir / "landcover_fl.tif"
    with rasterio.open(raster_path) as ds:
        if ds.count != 1:
            raise ValueError(f"Expected a single-band land-cover raster, got {ds.count} bands")
        raster_crs = CRS.from_user_input(ds.crs)
        if not raster_crs.is_projected:
            raise ValueError("Area calculation requires a projected raster CRS")
        axes = raster_crs.axis_info
        if len(axes) < 2 or any(not math.isclose(axis.unit_conversion_factor, 1.0, rel_tol=0, abs_tol=1e-12)
                                for axis in axes[:2]):
            raise ValueError("Raster projected units must be metres")
        # The given raster is north-up. Require this to make its pixel area explicit.
        if not math.isclose(ds.transform.b, 0.0, abs_tol=1e-12) or not math.isclose(ds.transform.d, 0.0, abs_tol=1e-12):
            raise ValueError("Expected a north-up raster with no rotation")
        pixel_area = abs(ds.transform.a * ds.transform.e)
        if pixel_area <= 0:
            raise ValueError("Invalid raster pixel dimensions")

        projected_geom = transform_geom(source_crs, raster_crs, geometry, precision=12)
        bounds = rasterio.features.bounds(projected_geom)
        raw_window = from_bounds(*bounds, transform=ds.transform)
        col0 = max(0, math.floor(raw_window.col_off))
        row0 = max(0, math.floor(raw_window.row_off))
        col1 = min(ds.width, math.ceil(raw_window.col_off + raw_window.width))
        row1 = min(ds.height, math.ceil(raw_window.row_off + raw_window.height))
        if col1 <= col0 or row1 <= row0:
            raise ValueError("Miami-Dade county does not overlap the raster")
        window = Window(col0, row0, col1 - col0, row1 - row0)
        data = ds.read(1, window=window)
        affine = ds.window_transform(window)
        mask_center = geometry_mask([projected_geom], out_shape=data.shape, transform=affine,
                                    invert=True, all_touched=False)
        mask_touched = geometry_mask([projected_geom], out_shape=data.shape, transform=affine,
                                     invert=True, all_touched=True)
        valid = np.ones(data.shape, dtype=bool)
        if ds.nodata is not None:
            valid &= data != ds.nodata
        valid_county_center = mask_center & valid
        valid_county_touched = mask_touched & valid
        center = count_developed(data, mask_center, valid, pixel_area)
        touched = count_developed(data, mask_touched, valid, pixel_area)
        if np.any(mask_center & ~mask_touched):
            raise RuntimeError("Center-included pixels should also be all-touched pixels")
        if touched["developed_pixels"] < center["developed_pixels"]:
            raise RuntimeError("All-touched estimate unexpectedly below center estimate")
        valid_pixel_n = int(valid.sum())
        center_n = int(valid_county_center.sum())
        touched_n = int(valid_county_touched.sum())
        crs_name = raster_crs.to_string()

    diff_m2 = float(touched["area_m2"] - center["area_m2"])
    pct = diff_m2 / float(center["area_m2"]) * 100.0 if center["area_m2"] else 0.0
    agrees = abs(pct) <= tolerance_percent
    common = {
        "check": "", "status": "", "method": "", "developed_pixels": "",
        "area_m2": "", "area_km2": "", "area_acres": "",
        "difference_from_center_m2": "", "difference_percent_of_center": "",
        "units": "", "details": "",
    }
    rows: list[dict[str, str]] = []
    for method, stats, description in (
        ("center", center, "Rasterized county interior; pixel center must be inside."),
        ("all_touched", touched, "Rasterized county; any pixel touched by boundary/interior is included."),
    ):
        row = common.copy()
        row.update(check="developed_area_estimate", status="PASS", method=method,
                   developed_pixels=str(stats["developed_pixels"]),
                   area_m2=f"{stats['area_m2']:.3f}", area_km2=f"{stats['area_km2']:.6f}",
                   area_acres=f"{stats['area_acres']:.3f}", units="m² / km² / acres",
                   details=description + " Full pixel area is counted; NLCD-style developed codes 21–24.")
        rows.append(row)
    row = common.copy()
    row.update(check="boundary_method_agreement", status="PASS" if agrees else "FAIL",
               method="all_touched_minus_center",
               developed_pixels=str(touched["developed_pixels"] - center["developed_pixels"]),
               difference_from_center_m2=f"{diff_m2:.3f}",
               difference_percent_of_center=f"{pct:.6f}", units="m²; percent",
               details=f"Tolerance ±{tolerance_percent:g}% of center estimate; difference reflects boundary pixel rule, not a confidence interval.")
    rows.append(row)

    check_details = [
        ("county_feature_unique", True, 1, "feature", f"GEOID {COUNTY_GEOID}; Miami-Dade County, Florida."),
        ("raster_projected_metre_crs", True, crs_name, "CRS", "Area calculated from projected raster cell dimensions."),
        ("raster_pixel_area", True, f"{pixel_area:.6f}", "m²/pixel", "Pixel area from affine transform."),
        ("county_valid_pixels_center", True, center_n, "pixels", "Valid raster cells selected by pixel-center rule."),
        ("county_valid_pixels_all_touched", True, touched_n, "pixels", "Valid raster cells selected by all-touched rule."),
        ("valid_pixels_in_read_window", True, valid_pixel_n, "pixels", "Nodata excluded from both calculations."),
        ("agreement_within_tolerance", agrees, f"{pct:.6f}", "%", f"Absolute percent difference compared with configured ±{tolerance_percent:g}% threshold."),
    ]
    for name, passed, value, units, detail in check_details:
        row = common.copy()
        row.update(check=name, status="PASS" if passed else "FAIL", method="", units=units,
                   details=detail)
        if name == "raster_pixel_area":
            row["area_m2"] = str(value)
        elif name == "agreement_within_tolerance":
            row["difference_percent_of_center"] = str(value)
        else:
            row["developed_pixels"] = str(value) if "pixels" in units else ""
            if name == "raster_projected_metre_crs":
                row["details"] = f"CRS {value}; projected axes in metres."
        rows.append(row)
    return rows


def write_csv(rows: list[dict[str, str]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["check", "status", "method", "developed_pixels", "area_m2", "area_km2",
                  "area_acres", "difference_from_center_m2", "difference_percent_of_center",
                  "units", "details"]
    with output_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path,
                        default=Path(os.environ.get("AGENT_DATA_DIR", "input")),
                        help="Directory containing counties.geojson and landcover_fl.tif")
    parser.add_argument("--output-dir", type=Path,
                        default=Path(os.environ.get("AGENT_WORKSPACE", ".")),
                        help="Directory in which to write the checks CSV")
    parser.add_argument("--agreement-tolerance-percent", type=float, default=1.0,
                        help="Maximum absolute percent difference accepted (default: 1%%)")
    args = parser.parse_args()
    if args.agreement_tolerance_percent < 0 or not math.isfinite(args.agreement_tolerance_percent):
        parser.error("agreement tolerance must be finite and nonnegative")
    rows = calculate(args.data_dir, args.agreement_tolerance_percent)
    path = args.output_dir / CSV_NAME
    write_csv(rows, path)
    status = next(row["status"] for row in rows if row["check"] == "agreement_within_tolerance")
    print(f"Wrote {path}; boundary-rule agreement: {status}")
    return 0 if status == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
'''
(ws/'compare_developed_area.py').write_text(script)
(ws/'compare_developed_area.py').chmod(0o755)
print(ws/'compare_developed_area.py')