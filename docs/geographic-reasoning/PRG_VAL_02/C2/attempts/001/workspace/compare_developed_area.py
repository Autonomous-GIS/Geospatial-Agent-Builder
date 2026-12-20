#!/usr/bin/env python3
"""Compare center-cell and fractional-cell developed-area estimates.

Uses supplied Miami-Dade boundaries and landcover_fl.tif; no data are downloaded.
Developed means raster codes 21, 22, 23, or 24. Results are raster-derived
estimates, not a statement of current ground conditions or thematic accuracy.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
import os
from pathlib import Path

import numpy as np
import rasterio
from affine import Affine
from pyproj import CRS, Transformer
from rasterio.features import rasterize
from shapely import transform as transform_geometry
from shapely.geometry import Polygon, shape

DEVELOPED_CODES = (21, 22, 23, 24)
COUNTY_GEOID = "12086"
COUNTY_NAME = "Miami-Dade"


def center_cell_area(developed: np.ndarray, inside: np.ndarray, pixel_area_m2: float) -> float:
    """Area estimate from developed pixels whose centers fall inside polygon."""
    if developed.shape != inside.shape:
        raise ValueError("developed and inside masks must have matching shapes")
    if pixel_area_m2 <= 0 or not math.isfinite(pixel_area_m2):
        raise ValueError("pixel area must be positive and finite")
    return float(np.count_nonzero(developed & inside) * pixel_area_m2)


def fractional_cell_area(
    developed: np.ndarray, inside: np.ndarray, boundary_touched: np.ndarray,
    geometry, transform: Affine,
) -> tuple[float, int, int]:
    """Compute exact developed-pixel/polygon overlap area in map units squared.

    Pixels whose centers are inside and which are not touched by the polygon
    boundary are counted as full cells. Developed cells touched by the boundary
    are intersected individually with the polygon. `boundary_touched` must be a
    conservative all-touched rasterization of geometry.boundary.
    """
    if not (developed.shape == inside.shape == boundary_touched.shape):
        raise ValueError("all masks must have matching shapes")
    det = transform.a * transform.e - transform.b * transform.d
    pixel_area = abs(det)
    if pixel_area <= 0 or not math.isfinite(pixel_area):
        raise ValueError("transform must define a positive finite pixel area")
    if developed.ndim != 2:
        raise ValueError("masks must be two dimensional")
    h, w = developed.shape
    total = float(np.count_nonzero(developed & inside & ~boundary_touched) * pixel_area)
    full_count = int(np.count_nonzero(developed & inside & ~boundary_touched))
    boundary_pixels = np.argwhere(developed & boundary_touched)
    for row, col in boundary_pixels:
        # Pixel polygon from all four affine-transformed pixel corners, also
        # supporting rotated grids even though current supplied grid is north-up.
        pts = [transform @ (col, row), transform @ (col + 1, row),
               transform @ (col + 1, row + 1), transform @ (col, row + 1)]
        pixel = Polygon(pts)
        overlap = geometry.intersection(pixel).area
        # Clamp tiny floating-point overshoots only; intersection is the actual area.
        total += min(pixel_area, max(0.0, overlap))
    return total, full_count, int(len(boundary_pixels))


def _write_csv(path: Path, records: list[dict]) -> None:
    columns = ["check", "status", "value", "units", "details"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(records)


def calculate(data_dir: Path, csv_path: Path) -> list[dict]:
    geojson_path = data_dir / "counties.geojson"
    raster_path = data_dir / "landcover_fl.tif"
    with geojson_path.open(encoding="utf-8") as f:
        fc = json.load(f)
    feature = next((ft for ft in fc["features"]
                    if str(ft.get("properties", {}).get("GEOID", "")) == COUNTY_GEOID), None)
    if feature is None:
        raise ValueError(f"County GEOID {COUNTY_GEOID} not found in {geojson_path}")
    source_crs = CRS.from_user_input(fc.get("crs", {}).get("properties", {}).get("name", "EPSG:4326"))
    geometry = shape(feature["geometry"])
    if geometry.is_empty or not geometry.is_valid:
        raise ValueError("selected county geometry is empty or invalid; repair is not implicit")

    with rasterio.open(raster_path) as ds:
        if ds.count < 1 or ds.crs is None:
            raise ValueError("raster must have a band and a declared CRS")
        # Use declared vector CRS and transform actual coordinates; do not assign
        # the raster CRS to the input geometry.
        transformer = Transformer.from_crs(source_crs, ds.crs, always_xy=True)
        projected = transform_geometry(geometry, transformer.transform, interleaved=False)
        if projected.is_empty or not projected.is_valid:
            raise ValueError("transformed county geometry is empty or invalid")
        tr = ds.transform
        if abs(tr.b) > 1e-12 or abs(tr.d) > 1e-12 or tr.a == 0 or tr.e == 0:
            raise ValueError("window selection currently requires a north-up, non-rotated affine grid")
        inv = ~tr
        pix = [inv * (x, y) for x, y in [
            (projected.bounds[0], projected.bounds[1]),
            (projected.bounds[0], projected.bounds[3]),
            (projected.bounds[2], projected.bounds[1]),
            (projected.bounds[2], projected.bounds[3])]]
        col0 = max(0, math.floor(min(p[0] for p in pix)))
        col1 = min(ds.width, math.ceil(max(p[0] for p in pix)))
        row0 = max(0, math.floor(min(p[1] for p in pix)))
        row1 = min(ds.height, math.ceil(max(p[1] for p in pix)))
        if col1 <= col0 or row1 <= row0:
            raise ValueError("county does not overlap raster extent")
        window = rasterio.windows.Window(col0, row0, col1-col0, row1-row0)
        local_transform = ds.window_transform(window)
        values = ds.read(1, window=window)
        valid = ds.read_masks(1, window=window) != 0
        developed = valid & np.isin(values, DEVELOPED_CODES)
        inside = rasterize([(projected, 1)], out_shape=values.shape,
                           transform=local_transform, fill=0, all_touched=False,
                           dtype="uint8").astype(bool)
        boundary_touched = rasterize([(projected.boundary, 1)], out_shape=values.shape,
                           transform=local_transform, fill=0, all_touched=True,
                           dtype="uint8").astype(bool)
        pixel_area = abs(tr.a * tr.e - tr.b * tr.d)
        area_center = center_cell_area(developed, inside, pixel_area)
        area_fractional, fractional_full_cells, boundary_dev_cells = fractional_cell_area(
            developed, inside, boundary_touched, projected, local_transform)
        center_dev_cells = int(np.count_nonzero(developed & inside))
        valid_inside = int(np.count_nonzero(valid & inside))
        invalid_inside = int(np.count_nonzero(~valid & inside))
        inside_cells = int(np.count_nonzero(inside))
        valid_window = int(np.count_nonzero(valid))
        raster_contains_county = (ds.bounds.left <= projected.bounds[0] and
                                  ds.bounds.bottom <= projected.bounds[1] and
                                  ds.bounds.right >= projected.bounds[2] and
                                  ds.bounds.top >= projected.bounds[3])
        metadata = {
            "source_raster": raster_path.name, "vector_source": geojson_path.name,
            "geoid": COUNTY_GEOID, "county": feature["properties"].get("NAME", COUNTY_NAME),
            "vector_crs": source_crs.to_string(), "raster_crs": ds.crs.to_string(),
            "grid": f"{ds.width}x{ds.height}; {tr.a:g} x {abs(tr.e):g} map units; north-up",
            "raster_dtype": ds.dtypes[0], "nodata": str(ds.nodata),
            "developed_codes": ";".join(map(str, DEVELOPED_CODES)),
            "cell_area_m2": pixel_area, "window": f"rows {row0}:{row1}, cols {col0}:{col1}",
            "center_dev_pixels": center_dev_cells, "fractional_full_interior_dev_pixels": fractional_full_cells,
            "fractional_boundary_dev_pixels_examined": boundary_dev_cells,
            "county_projected_bounds": ";".join(f"{v:.3f}" for v in projected.bounds),
            "raster_extent_contains_county_bbox": raster_contains_county,
            "center_mask_cells": inside_cells, "invalid_pixels_inside_center_mask": invalid_inside,
            "valid_pixels_inside_center_mask": valid_inside,
            "valid_pixels_read_in_window": valid_window,
        }

    diff = area_fractional - area_center
    rel_pct = (diff / area_fractional * 100.0) if area_fractional else float("nan")
    base_details = json.dumps(metadata, sort_keys=True)
    rows = [
      {"check":"developed_area_center_in_polygon", "status":"CALCULATED", "value":area_center/10000,
       "units":"hectares", "details":base_details + "; center-selected developed cells x full cell area"},
      {"check":"developed_area_fractional_cell_intersection", "status":"CALCULATED", "value":area_fractional/10000,
       "units":"hectares", "details":base_details + "; interior full cells plus exact polygon intersection for boundary candidates"},
      {"check":"agreement_absolute_difference", "status":"CALCULATED",
       "value":abs(diff)/10000, "units":"hectares", "details":"Absolute difference between methods; not a tolerance-based accuracy claim."},
      {"check":"agreement_signed_difference_fractional_minus_center", "status":"CALCULATED", "value":diff/10000,
       "units":"hectares", "details":"Positive means fractional method estimates more area."},
      {"check":"agreement_difference_relative_to_fractional", "status":"CALCULATED", "value":rel_pct,
       "units":"percent", "details":"Signed difference divided by fractional estimate; NaN if denominator is zero."},
      {"check":"raster_extent_contains_county", "status":"PASS" if metadata["raster_extent_contains_county_bbox"] else "FAIL",
       "value":str(metadata["raster_extent_contains_county_bbox"]), "units":"boolean",
       "details":"Projected county bounding box tested against raster bounds; see metadata row."},
      {"check":"invalid_raster_cells_under_center_mask", "status":"PASS" if invalid_inside == 0 else "WARN", "value":invalid_inside,
       "units":"cells", "details":f"{inside_cells} center-mask county cells; invalid according to raster band mask."},
      {"check":"valid_raster_cells_under_center_mask", "status":"INFO", "value":valid_inside,
       "units":"cells", "details":"Valid according to Rasterio band mask; nodata excluded, valid zero not presumed absent."},
      {"check":"input_and_method_metadata", "status":"INFO", "value":"", "units":"", "details":base_details},
      {"check":"thematic_definition_limitation", "status":"UNVERIFIED", "value":"",
       "units":"", "details":"Codes 21-24 assumed developed (NLCD-style); no supplied legend, source vintage/provenance, or independent thematic reference."},
    ]
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    _write_csv(csv_path, rows)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")))
    parser.add_argument("--output", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")) / "miami_developed_area_checks.csv")
    args = parser.parse_args()
    rows = calculate(args.data_dir, args.output)
    for row in rows[:5]:
        print(f"{row['check']}: {row['value']} {row['units']} [{row['status']}]")
    print(f"Wrote {args.output}")

if __name__ == "__main__":
    main()
