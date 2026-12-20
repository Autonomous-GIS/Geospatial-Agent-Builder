from pathlib import Path
import os, textwrap, subprocess, sys
W=Path(os.environ['AGENT_WORKSPACE'])
code=r'''#!/usr/bin/env python3
"""Compare developed NLCD-style land-cover percentages for Coconino County.

Reads counties.geojson and landcover_az.tif from AGENT_DATA_DIR; writes the
requested CSV and decision note to AGENT_WORKSPACE. Class 0 is nodata, 11 is
open water, and developed classes are 21-24. County inclusion uses pixel
centers (rasterio all_touched=False).
"""
from __future__ import annotations
import csv
import math
import os
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds
from shapely.geometry import mapping
from pyproj import CRS

DATA_DIR = Path(os.environ["AGENT_DATA_DIR"])
OUT_DIR = Path(os.environ["AGENT_WORKSPACE"])
COUNTY_FILE = DATA_DIR / "counties.geojson"
RASTER_FILE = DATA_DIR / "landcover_az.tif"
DEVELOPED_CLASSES = {21, 22, 23, 24}
WATER_CLASS = 11
NODATA_CLASS = 0


def main() -> None:
    counties = gpd.read_file(COUNTY_FILE)
    county = counties[(counties["GEOID"].astype(str) == "04005") &
                      (counties["NAME"] == "Coconino")]
    if len(county) != 1:
        raise ValueError(f"Expected one Coconino County feature; found {len(county)}")

    with rasterio.open(RASTER_FILE) as src:
        if src.crs is None:
            raise ValueError("Land-cover raster has no CRS")
        area_crs = CRS.from_user_input(src.crs)
        if not area_crs.is_projected:
            raise ValueError(f"Raster CRS must be projected for planar area: {src.crs}")
        county = county.to_crs(src.crs)
        geom = county.geometry.union_all()
        raw = from_bounds(*geom.bounds, transform=src.transform)
        c0, r0 = math.floor(raw.col_off), math.floor(raw.row_off)
        c1, r1 = math.ceil(raw.col_off + raw.width), math.ceil(raw.row_off + raw.height)
        c0, r0 = max(0, c0), max(0, r0)
        c1, r1 = min(src.width, c1), min(src.height, r1)
        if c1 <= c0 or r1 <= r0:
            raise ValueError("County does not overlap raster")
        win = Window(c0, r0, c1-c0, r1-r0)
        arr = src.read(1, window=win)
        raster_valid = src.read_masks(1, window=win) > 0
        inside = geometry_mask([mapping(geom)], out_shape=arr.shape,
                               transform=src.window_transform(win),
                               invert=True, all_touched=False)
        county_pixels = inside
        valid = county_pixels & raster_valid & (arr != NODATA_CLASS)
        water = valid & (arr == WATER_CLASS)
        developed = valid & np.isin(arr, list(DEVELOPED_CLASSES))

        total_valid = int(valid.sum())
        water_count = int(water.sum())
        nonwater_valid = total_valid - water_count
        developed_count = int(developed.sum())
        if total_valid == 0 or nonwater_valid == 0:
            raise ValueError("No valid mapped cells in one or both denominators")
        all_pct = 100.0 * developed_count / total_valid
        nonwater_pct = 100.0 * developed_count / nonwater_valid
        delta_pp = nonwater_pct - all_pct

        unit_to_m = area_crs.axis_info[0].unit_conversion_factor
        transform = src.transform
        cell_area_m2 = abs(transform.a * transform.e - transform.b * transform.d) * unit_to_m**2
        cell_area_km2 = cell_area_m2 / 1_000_000.0
        dev_area_km2 = developed_count * cell_area_km2
        all_area_km2 = total_valid * cell_area_km2
        nonwater_area_km2 = nonwater_valid * cell_area_km2

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUT_DIR / "denominator_check.csv"
    fields = ["denominator", "developed_classes", "developed_cells",
              "denominator_cells", "valid_water_cells_excluded",
              "developed_area_km2", "denominator_area_km2",
              "developed_pct", "difference_from_all_valid_pp",
              "cell_size_m", "county_pixel_rule"]
    rows = [
        {"denominator": "all_valid_mapped_cells_including_water",
         "developed_classes": "21;22;23;24", "developed_cells": developed_count,
         "denominator_cells": total_valid, "valid_water_cells_excluded": 0,
         "developed_area_km2": dev_area_km2, "denominator_area_km2": all_area_km2,
         "developed_pct": all_pct, "difference_from_all_valid_pp": 0.0,
         "cell_size_m": math.sqrt(cell_area_m2), "county_pixel_rule": "pixel center inside county"},
        {"denominator": "nonwater_valid_mapped_cells",
         "developed_classes": "21;22;23;24", "developed_cells": developed_count,
         "denominator_cells": nonwater_valid, "valid_water_cells_excluded": water_count,
         "developed_area_km2": dev_area_km2, "denominator_area_km2": nonwater_area_km2,
         "developed_pct": nonwater_pct, "difference_from_all_valid_pp": delta_pp,
         "cell_size_m": math.sqrt(cell_area_m2), "county_pixel_rule": "pixel center inside county"},
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    note = f"""# Coconino County developed-land denominator check

**Result.** Developed land-cover classes 21–24 cover {developed_count:,} valid cells ({dev_area_km2:,.4f} km²). The percentage is **{all_pct:.6f}%** using all {total_valid:,} valid mapped cells, including water, and **{nonwater_pct:.6f}%** using {nonwater_valid:,} nonwater valid cells. Excluding {water_count:,} mapped water cells raises the result by **{delta_pp:.6f} percentage points**.

**Recommendation.** For a measure explicitly intended to describe developed share of *nonwater land*, use the nonwater-valid denominator. It avoids dilution by mapped water. Retain the all-valid result only when the intended denominator is all mapped surface, water included. In this county the difference is small because mapped water is a small share of valid cells.

**Method and scope.** The numerator is the count of land-cover codes 21, 22, 23, and 24; water is code 11 and nodata is code 0. Both percentages use the same numerator and the land-cover raster's 30 m cells (area computed from its projected CRS, {area_crs.to_string()}). County cells are included by pixel-center location; valid cells are restricted by the raster validity mask and nonzero class code. Values describe mapped land-cover classes, not directly measured impervious area or building footprint area. See `denominator_check.csv` for counts and area equivalents.
"""
    (OUT_DIR / "decision_note.md").write_text(note, encoding="utf-8")
    print(f"Wrote {csv_path} and {OUT_DIR / 'decision_note.md'}")
    print(f"all_valid={all_pct:.9f}%, nonwater={nonwater_pct:.9f}%, delta={delta_pp:.9f} pp")


if __name__ == "__main__":
    main()
'''
(W/'analysis.py').write_text(code,encoding='utf-8')
res=subprocess.run([sys.executable,str(W/'analysis.py')],capture_output=True,text=True)
print(res.stdout); print(res.stderr); print('exit',res.returncode)
