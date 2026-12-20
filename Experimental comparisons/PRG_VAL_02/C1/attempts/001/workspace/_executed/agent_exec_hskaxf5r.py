import os,textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare center-in-polygon and exact fractional-cell developed-land areas.

Inputs are a land-cover categorical raster and a county GeoJSON. The script
assumes the raster uses NLCD-style developed codes 21-24, has a projected
linear-unit CRS, and that its pixel footprint area is in square metres.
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
from rasterio.features import geometry_mask, geometry_window
from shapely.geometry import Polygon, box, mapping, shape
from shapely.ops import transform as transform_geometry
from pyproj import CRS, Transformer

DEVELOPED_CODES = frozenset((21, 22, 23, 24))
SQM_PER_ACRE = 4046.8564224


def _cell_polygon(transform, row, col):
    """Polygon footprint of one raster cell; works for rotated affine grids."""
    pts = [transform * (col, row), transform * (col + 1, row),
           transform * (col + 1, row + 1), transform * (col, row + 1)]
    return Polygon(pts)


def developed_area_calculations(data, county_geom, transform, valid_mask=None,
                                developed_codes=DEVELOPED_CODES):
    """Return two independent area estimates for an already cropped raster.

    Estimate 1 counts developed cell centers lying in the county and assigns
    each the full cell area. Estimate 2 sums the exact geometric intersection
    area of developed pixel footprints with the county. A safely eroded county
    identifies definitely-full interior cells; only boundary/touched cells are
    intersected individually.

    ``valid_mask`` is True for usable raster cells (e.g. rasterio dataset mask).
    Areas are returned in square metres. The grid must be in a projected CRS
    whose coordinate units are metres for the area units to be square metres.
    """
    a = np.asarray(data)
    if a.ndim != 2:
        raise ValueError("Expected a single-band, two-dimensional raster window")
    if valid_mask is None:
        valid = np.ones(a.shape, dtype=bool)
    else:
        valid = np.asarray(valid_mask, dtype=bool)
        if valid.shape != a.shape:
            raise ValueError("valid_mask shape must match data")
    dev = valid & np.isin(a, tuple(developed_codes))
    cell_area = abs(transform.a * transform.e - transform.b * transform.d)
    if not math.isfinite(cell_area) or cell_area <= 0:
        raise ValueError("Raster affine transform has invalid cell area")

    center_inside = geometry_mask([mapping(county_geom)], out_shape=a.shape,
                                  transform=transform, invert=True,
                                  all_touched=False)
    center_area = float(np.count_nonzero(dev & center_inside) * cell_area)

    # The half diagonal is the maximum center-to-corner distance for square
    # cells; a slight epsilon avoids treating numerically borderline cells as
    # wholly interior. For non-square/rotated grids use the longest corner.
    corners = [transform * (0, 0), transform * (1, 0),
               transform * (1, 1), transform * (0, 1)]
    max_radius = max(math.hypot(x-transform.c, y-transform.f) for x, y in corners)
    eroded = county_geom.buffer(-(max_radius + 1e-8))
    if eroded.is_empty:
        interior = np.zeros(a.shape, dtype=bool)
    else:
        interior = geometry_mask([mapping(eroded)], out_shape=a.shape,
                                 transform=transform, invert=True,
                                 all_touched=False)
    full = dev & interior
    exact_area = float(np.count_nonzero(full) * cell_area)

    touched = geometry_mask([mapping(county_geom)], out_shape=a.shape,
                            transform=transform, invert=True,
                            all_touched=True)
    boundary_candidates = dev & touched & ~interior
    # Partial intersections are confined to cells in touched minus the safely
    # interior region. Accumulate actual clipped footprint areas (not a raster
    # approximation or the full pixel area).
    for row, col in np.argwhere(boundary_candidates):
        cell = _cell_polygon(transform, int(row), int(col))
        exact_area += float(cell.intersection(county_geom).area)

    return {
        "center_area_m2": center_area,
        "fractional_area_m2": exact_area,
        "center_developed_cells": int(np.count_nonzero(dev & center_inside)),
        "interior_developed_cells": int(np.count_nonzero(full)),
        "boundary_developed_cells_processed": int(np.count_nonzero(boundary_candidates)),
        "valid_cells_center_in_county": int(np.count_nonzero(valid & center_inside)),
    }


def _load_county(path, geoid, raster_crs):
    with open(path, encoding="utf-8") as f:
        fc = json.load(f)
    features = [ft for ft in fc.get("features", [])
                if str(ft.get("properties", {}).get("GEOID", "")) == geoid]
    if len(features) != 1:
        raise ValueError(f"Expected exactly one county GEOID {geoid}; found {len(features)}")
    geom = shape(features[0]["geometry"])
    if geom.is_empty or not geom.is_valid:
        raise ValueError("County geometry is empty or invalid")
    # Input counties.geojson is explicitly CRS84 (longitude, latitude).
    src_crs = CRS.from_user_input("OGC:CRS84")
    transformer = Transformer.from_crs(src_crs, raster_crs, always_xy=True)
    projected = transform_geometry(transformer.transform, geom)
    if projected.is_empty or not projected.is_valid:
        raise ValueError("County geometry became invalid during reprojection")
    return features[0]["properties"], projected


def run(raster_path, county_path, output_csv, geoid="12086"):
    with rasterio.open(raster_path) as ds:
        if ds.count < 1 or ds.crs is None:
            raise ValueError("Raster must have at least one band and a defined CRS")
        if not ds.crs.is_projected:
            raise ValueError("Raster CRS must be projected for area calculation")
        # This implementation reports m²; reject non-metre projected units
        # rather than silently mislabeling values.
        units = [axis.unit_name.lower() for axis in ds.crs.axis_info[:2]]
        if len(units) < 2 or any("metre" not in u and "meter" not in u for u in units):
            raise ValueError(f"Expected metre-based raster coordinates; got {units}")
        props, county = _load_county(county_path, geoid, ds.crs)
        win = geometry_window(ds, [mapping(county)], boundless=False)
        arr = ds.read(1, window=win, masked=True)
        transform = ds.window_transform(win)
        values = np.asarray(arr.data)
        valid = ~np.ma.getmaskarray(arr)
        result = developed_area_calculations(values, county, transform, valid)
        grid = {
            "raster_crs": ds.crs.to_string(), "width": ds.width,
            "height": ds.height, "window_width": int(win.width),
            "window_height": int(win.height), "cell_area_m2": abs(transform.a*transform.e-transform.b*transform.d),
            "nodata": ds.nodata, "dtype": ds.dtypes[0],
            "county_name": props.get("NAME", ""),
        }

    c = result["center_area_m2"]
    f = result["fractional_area_m2"]
    delta = c - f
    pct = abs(delta) / f * 100 if f else float("nan")
    checks = [
        ("center_in_polygon", c, "m2", "Developed cell centers within county; full cell area assigned"),
        ("exact_fractional_pixel_intersection", f, "m2", "Full interior cells plus exact county intersection for boundary cells"),
        ("center_in_polygon", c / 10000, "hectares", "Conversion from square metres"),
        ("exact_fractional_pixel_intersection", f / 10000, "hectares", "Conversion from square metres"),
        ("center_in_polygon", c / SQM_PER_ACRE, "acres", "Conversion from square metres"),
        ("exact_fractional_pixel_intersection", f / SQM_PER_ACRE, "acres", "Conversion from square metres"),
        ("absolute_difference", abs(delta), "m2", "Absolute difference between estimates"),
        ("absolute_difference_percent_of_fractional", pct, "percent", "Absolute difference / fractional estimate * 100"),
        ("signed_difference_center_minus_fractional", delta, "m2", "Positive means center-in-polygon is larger"),
        ("developed_codes", ";".join(map(str, sorted(DEVELOPED_CODES))), "NLCD-style class codes", "Assumed developed classes: 21-24"),
        ("center_developed_cells", result["center_developed_cells"], "cells", "Valid developed cells whose centers fall inside county"),
        ("interior_developed_cells", result["interior_developed_cells"], "cells", "Developed cells guaranteed fully covered by county"),
        ("boundary_developed_cells_processed", result["boundary_developed_cells_processed"], "cells", "Developed touched cells assessed using exact geometry intersection"),
        ("valid_cells_center_in_county", result["valid_cells_center_in_county"], "cells", "Non-nodata cells with centers inside county"),
        ("raster_crs", grid["raster_crs"], "CRS", "Raster projected CRS; area assumes metre axes"),
        ("county_geoid", geoid, "GEOID", str(props.get("NAME", ""))),
        ("raster_grid_window", f'{grid["window_width"]}x{grid["window_height"]}', "pixels", f'Window from full raster {grid["width"]}x{grid["height"]}; dtype={grid["dtype"]}, nodata={grid["nodata"]}'),
        ("cell_area", grid["cell_area_m2"], "m2/cell", "Absolute determinant of the cropped raster affine transform"),
        ("agreement_assessment", "agree" if pct <= 1 else "differ", "status", "Operational threshold: absolute area difference <= 1% of fractional-area estimate"),
    ]
    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(output_csv, "w", newline="", encoding="utf-8") as fcsv:
        writer = csv.writer(fcsv)
        writer.writerow(["check", "value", "units", "details"])
        writer.writerows(checks)
    return result, pct


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    default_data = Path(os.environ.get("AGENT_DATA_DIR", "input"))
    parser.add_argument("--raster", default=str(default_data / "landcover_fl.tif"))
    parser.add_argument("--counties", default=str(default_data / "counties.geojson"))
    parser.add_argument("--output", default=str(Path(os.environ.get("AGENT_WORKSPACE", ".")) / "miami_developed_area_checks.csv"))
    parser.add_argument("--geoid", default="12086", help="County GEOID (Miami-Dade=12086)")
    args = parser.parse_args()
    result, pct = run(args.raster, args.counties, args.output, args.geoid)
    print(f'Center-in-polygon area: {result["center_area_m2"]:,.2f} m2')
    print(f'Exact fractional-pixel area: {result["fractional_area_m2"]:,.2f} m2')
    print(f'Absolute difference: {abs(result["center_area_m2"]-result["fractional_area_m2"]):,.2f} m2 ({pct:.6f}%)')
    print(f'Checks written: {args.output}')

if __name__ == "__main__":
    main()
'''
open(w+'/compare_developed_area.py','w').write(script)
tests=r'''"""Focused regression tests for developed-area calculation methods."""
import unittest
import numpy as np
from affine import Affine
from shapely.geometry import box
from compare_developed_area import developed_area_calculations

class DevelopedAreaTests(unittest.TestCase):
    def test_exact_integer_aligned_polygon(self):
        # Four 30 m cells wholly inside the county.
        a = np.full((2, 2), 21, dtype=np.uint8)
        tr = Affine(30, 0, 0, 0, -30, 60)
        r = developed_area_calculations(a, box(0, 0, 60, 60), tr)
        self.assertAlmostEqual(r["center_area_m2"], 3600)
        self.assertAlmostEqual(r["fractional_area_m2"], 3600)

    def test_fractional_boundary_area(self):
        # County covers 45 of each 60 m width: exact developed area is 2700 m².
        a = np.full((2, 2), 22, dtype=np.uint8)
        tr = Affine(30, 0, 0, 0, -30, 60)
        r = developed_area_calculations(a, box(0, 0, 45, 60), tr)
        self.assertAlmostEqual(r["fractional_area_m2"], 2700)
        self.assertNotEqual(r["center_area_m2"], r["fractional_area_m2"])

    def test_classes_and_nodata_mask(self):
        a = np.array([[21, 24], [20, 23]], dtype=np.uint8)
        mask = np.array([[True, False], [True, True]])
        tr = Affine(30, 0, 0, 0, -30, 60)
        r = developed_area_calculations(a, box(0, 0, 60, 60), tr, mask)
        self.assertEqual(r["center_developed_cells"], 2)
        self.assertAlmostEqual(r["fractional_area_m2"], 1800)

    def test_invalid_mask_shape(self):
        with self.assertRaises(ValueError):
            developed_area_calculations(np.ones((2, 2)), box(0, 0, 60, 60),
                                        Affine(30, 0, 0, 0, -30, 60), np.ones((1, 2)))

if __name__ == "__main__":
    unittest.main()
'''
open(w+'/test_developed_area.py','w').write(tests)
print('written',len(script),len(tests))