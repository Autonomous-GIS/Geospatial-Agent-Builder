#!/usr/bin/env python3
"""Compare developed-cell percentages for Coconino County, Arizona.

Inputs (read-only): counties.geojson and landcover_az.tif in AGENT_DATA_DIR.
Outputs: denominator_check.csv and decision_note.md in AGENT_WORKSPACE.

Operational class assumption: NLCD-style codes 21-24 = developed classes;
code 11 = open water. The input raster has no embedded legend/date, so this
assumption must be confirmed against the provider's product metadata before
using these numbers as an authoritative land-cover estimate.
"""
import csv
import os
from pathlib import Path

import fiona
import numpy as np
import rasterio
from pyproj import CRS
from rasterio.mask import mask
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
RASTER = DATA / "landcover_az.tif"
COUNTIES = DATA / "counties.geojson"
COUNTY_GEOID = "04005"
DEVELOPED_CODES = (21, 22, 23, 24)
WATER_CODES = (11,)

# Select exactly the county feature and transform its coordinates, not merely
# relabel its CRS. Raster mask default (all_touched=False) uses center-based
# inclusion for boundary cells.
with fiona.open(COUNTIES) as src:
    matches = [f for f in src if str(f["properties"].get("GEOID")) == COUNTY_GEOID]
    if len(matches) != 1:
        raise ValueError(f"Expected one county GEOID {COUNTY_GEOID}; got {len(matches)}")
    county = matches[0]
    county_geom = transform_geom(src.crs, "EPSG:5070", county["geometry"])

with rasterio.open(RASTER) as ds:
    if ds.crs is None or not ds.crs.is_projected:
        raise ValueError("Raster must have a projected CRS for this area calculation")
    if ds.crs.to_epsg() != 5070:
        county_geom = transform_geom("EPSG:5070", ds.crs, county["geometry"])
    # Pixel area is justified only for this projected, metre-based grid.
    axes = CRS.from_user_input(ds.crs).axis_info
    if not axes or any(abs(ax.unit_conversion_factor - 1.0) > 1e-9 for ax in axes[:2]):
        raise ValueError(f"Expected metre coordinate units, got {axes}")
    arr, out_transform = mask(ds, [county_geom], crop=True, all_touched=False, filled=False)
    band = arr[0]
    valid = ~np.ma.getmaskarray(band)
    values = band.data[valid]
    valid_n = int(values.size)
    center_selected = geometry_mask([county_geom], band.shape, out_transform,
                                     invert=True, all_touched=False)
    selected_n = int(center_selected.sum())
    nodata_inside_n = int((center_selected & ~valid).sum())
    if selected_n != valid_n + nodata_inside_n:
        raise ValueError("Center-selected pixel accounting does not reconcile")
    developed_n = int(np.isin(values, DEVELOPED_CODES).sum())
    water_n = int(np.isin(values, WATER_CODES).sum())
    nonwater_n = valid_n - water_n
    if not valid_n or not nonwater_n:
        raise ValueError("No valid cells (or no nonwater valid cells) in county")
    if developed_n > nonwater_n:
        raise ValueError("Developed count exceeds nonwater denominator; check class logic")
    pixel_m2 = abs(ds.transform.a * ds.transform.e - ds.transform.b * ds.transform.d)
    if not np.isclose(pixel_m2, 900.0):
        raise ValueError(f"Expected 30 m square cells (900 m2); found {pixel_m2}")
    raster_crs = ds.crs.to_string()
    # Boundary-rule sensitivity only; both calculations still exclude nodata.
    touch_arr, _ = mask(ds, [county_geom], crop=True, all_touched=True, filled=False)
    touch_band = touch_arr[0]
    touch_valid = ~np.ma.getmaskarray(touch_band)
    touch_values = touch_band.data[touch_valid]
    touch_valid_n = int(touch_valid.sum())
    touch_dev_n = int(np.isin(touch_values, DEVELOPED_CODES).sum())
    touch_water_n = int(np.isin(touch_values, WATER_CODES).sum())
    touch_all_pct = 100 * touch_dev_n / touch_valid_n
    touch_nonwater_pct = 100 * touch_dev_n / (touch_valid_n - touch_water_n)

rows = [
    ("all_valid_including_water", valid_n),
    ("nonwater_valid", nonwater_n),
]
with (OUT / "denominator_check.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["denominator", "developed_definition", "developed_cells", "denominator_cells",
                "developed_percent", "water_cells_excluded_from_denominator",
                "center_selected_cells_in_county", "nodata_cells_inside_county_excluded",
                "valid_cell_coverage_percent", "pixel_area_m2", "developed_area_km2",
                "denominator_area_km2", "raster_crs"])
    for label, denom in rows:
        w.writerow([label, "codes 21,22,23,24 (assumed NLCD-style)", developed_n, denom,
                    f"{100*developed_n/denom:.9f}",
                    0 if label == "all_valid_including_water" else water_n,
                    selected_n, nodata_inside_n, f"{100*valid_n/selected_n:.9f}",
                    f"{pixel_m2:.3f}", f"{developed_n*pixel_m2/1e6:.6f}",
                    f"{denom*pixel_m2/1e6:.6f}", raster_crs])

p_all = 100 * developed_n / valid_n
p_nonwater = 100 * developed_n / nonwater_n
delta = p_nonwater - p_all
note = f"""# Coconino County developed-land denominator check

**Result.** Using the same developed-cell numerator ({developed_n:,} cells; assumed codes 21–24), the percentage is **{p_all:.5f}%** of all valid mapped cells and **{p_nonwater:.5f}%** of nonwater valid cells. Excluding {water_n:,} water cells increases the result by **{delta:.5f} percentage points**. The 30 m grid implies {developed_n*pixel_m2/1e6:.2f} km² of mapped developed-class cells; this is a class-area estimate, not impervious surface area.

**Recommendation.** For a percentage explicitly describing developed cover of *nonwater land*, use the nonwater-valid denominator. Keep the all-valid figure when the intended denominator is the full mapped county area including water. Label the denominator in any comparison; neither statistic is a universal definition of “developed.”

**Method and limits.** Selected county GEOID 04005 from `counties.geojson`, transformed its geometry to the raster CRS, and counted raster cells selected by center-based masking (`all_touched=False`). Valid cells are unmasked raster cells (input nodata is 0); water is code 11; developed classes are codes 21–24. The raster is EPSG:5070 with 30 m cells (900 m²); areas use that projected grid. Of {selected_n:,} center-selected cells, {nodata_inside_n:,} are nodata and excluded; mapped-cell coverage is {100*valid_n/selected_n:.5f}%. As a boundary-rule sensitivity check, `all_touched=True` gives {touch_all_pct:.5f}% (all valid) and {touch_nonwater_pct:.5f}% (nonwater). No categorical resampling or geometry repair was performed. CSV reports both denominators, their shared numerator, and nodata coverage.

**Important source limitation.** The raster contains no embedded legend, product name, or observation date. Codes 11 and 21–24 follow a familiar NLCD-style scheme, but that legend assignment is an assumption, not confirmed product metadata or independent classification validation. Confirm the exact source legend/vintage before treating the percentages as authoritative. Boundary-cell inclusion and classification accuracy were not independently assessed; figures describe mapped cells, not error-adjusted ground truth.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote outputs. cells developed={developed_n}, all={valid_n}, nonwater={nonwater_n}, water={water_n}; pct={p_all:.9f}/{p_nonwater:.9f}, delta_pp={delta:.9f}")
