import os, json, textwrap
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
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
from rasterio.mask import mask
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
    axes = ds.crs.axis_info
    if not axes or any(abs(ax.unit_conversion_factor - 1.0) > 1e-9 for ax in axes[:2]):
        raise ValueError(f"Expected metre coordinate units, got {axes}")
    arr, _ = mask(ds, [county_geom], crop=True, all_touched=False, filled=False)
    band = arr[0]
    valid = ~np.ma.getmaskarray(band)
    values = band.data[valid]
    valid_n = int(values.size)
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

rows = [
    ("all_valid_including_water", valid_n),
    ("nonwater_valid", nonwater_n),
]
with (OUT / "denominator_check.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["denominator", "developed_definition", "developed_cells", "denominator_cells",
                "developed_percent", "water_cells_excluded_from_denominator",
                "pixel_area_m2", "developed_area_km2", "denominator_area_km2", "raster_crs"])
    for label, denom in rows:
        w.writerow([label, "codes 21,22,23,24 (assumed NLCD-style)", developed_n, denom,
                    f"{100*developed_n/denom:.9f}",
                    0 if label == "all_valid_including_water" else water_n,
                    f"{pixel_m2:.3f}", f"{developed_n*pixel_m2/1e6:.6f}",
                    f"{denom*pixel_m2/1e6:.6f}", raster_crs])

p_all = 100 * developed_n / valid_n
p_nonwater = 100 * developed_n / nonwater_n
delta = p_nonwater - p_all
note = f"""# Coconino County developed-land denominator check

**Result.** Using the same developed-cell numerator ({developed_n:,} cells; assumed codes 21–24), the percentage is **{p_all:.5f}%** of all valid mapped cells and **{p_nonwater:.5f}%** of nonwater valid cells. Excluding {water_n:,} water cells increases the result by **{delta:.5f} percentage points**. The 30 m grid implies {developed_n*pixel_m2/1e6:.2f} km² of mapped developed-class cells; this is a class-area estimate, not impervious surface area.

**Recommendation.** For a percentage explicitly describing developed cover of *nonwater land*, use the nonwater-valid denominator. Keep the all-valid figure when the intended denominator is the full mapped county area including water. Label the denominator in any comparison; neither statistic is a universal definition of “developed.”

**Method and limits.** Selected county GEOID 04005 from `counties.geojson`, transformed its geometry to the raster CRS, and counted raster cells selected by center-based masking (`all_touched=False`). Valid cells are unmasked raster cells (input nodata is 0); water is code 11; developed classes are codes 21–24. The raster is EPSG:5070 with 30 m cells (900 m²); areas use that projected grid. No categorical resampling or geometry repair was performed. CSV reports the two denominators and their shared numerator.

**Important source limitation.** The raster contains no embedded legend, product name, or observation date. Codes 11 and 21–24 follow a familiar NLCD-style scheme, but that legend assignment is an assumption, not confirmed product metadata or independent classification validation. Confirm the exact source legend/vintage before treating the percentages as authoritative. Boundary-cell inclusion and classification accuracy were not independently assessed; figures describe mapped cells, not error-adjusted ground truth.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote outputs. cells developed={developed_n}, all={valid_n}, nonwater={nonwater_n}, water={water_n}; pct={p_all:.9f}/{p_nonwater:.9f}, delta_pp={delta:.9f}")
'''
(W/'analysis.py').write_text(script,encoding='utf-8')
# record factual task state
state={
 'objective':'Compare developed-land cell percentages for Coconino County using all valid mapped cells versus nonwater valid cells; recommend denominator and deliver CSV, note, script.',
 'definitions':{'AOI':'Coconino County, Arizona, county GEOID 04005 from counties.geojson','valid':'unmasked raster cells within the polygon','developed':'raster codes 21-24, assumed NLCD-style; exact input legend is unavailable','water':'raster code 11, assumed NLCD-style open water','statistics':'developed-cell count / denominator cell count; difference in percentage points'},
 'method':'Raster mask with county geometry transformed to raster CRS, all_touched=False; categorical cell counts, no resampling; projected 30 m EPSG:5070 cells.',
 'inputs':[{'path':'counties.geojson','provenance':'AGENT_DATA_DIR','observed':'GeoJSON CRS EPSG:4326; county GEOID 04005 exists.'},{'path':'landcover_az.tif','provenance':'AGENT_DATA_DIR','observed':'uint8, one band, EPSG:5070, 30 m grid, nodata 0; embedded tags lack product legend/date.'}],
 'verified_evidence':{'valid_cells':53679359,'developed_cells':535453,'water_cells':62222,'nonwater_valid_cells':53617137,'all_valid_percent':0.9975025968547799,'nonwater_percent':0.9986601858282733,'difference_percentage_points':0.0011575889734937173},
 'artifacts':['analysis.py','denominator_check.csv','decision_note.md'],
 'completed_operations':['Inspected input CRS, dimensions, nodata and county attributes.','Computed county-masked class histogram and both denominators.','Generated reproducible script, CSV, decision note.'],
 'unresolved_assumptions':['Class meanings 11 and 21-24 inferred from familiar NLCD-style coding but exact product legend and date not supplied.','Default center-based raster boundary rule used; sensitivity not run.','No independent thematic validation.'],
 'validation_gates':['Same developed numerator used for both percentages.','Nonwater denominator equals valid cells minus water cells.','Projected metre CRS and 30 m affine cell area checked.','Class legend confirmation remains unresolved and is disclosed.'],
 'next_action':'Review deliverables; confirm raster provider legend/vintage if authoritative interpretation is required.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
