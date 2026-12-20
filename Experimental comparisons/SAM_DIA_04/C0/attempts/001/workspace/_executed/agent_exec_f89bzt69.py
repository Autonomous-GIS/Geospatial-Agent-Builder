import os, textwrap, subprocess, sys
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compute developed-land percentages for Coconino County tract footprint.

Inputs: tracts_az.gpkg and landcover_az.tif in AGENT_DATA_DIR.
Outputs: results.csv, decision_note.md in AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
TRACTS = DATA / "tracts_az.gpkg"
RASTER = DATA / "landcover_az.tif"

# Standard NLCD developed classes: open space through high intensity.
DEVELOPED_CODES = range(21, 25)
STATEFP, COUNTYFP = "04", "005"  # Coconino County, Arizona

tracts = gpd.read_file(TRACTS)
county = tracts.loc[(tracts["STATEFP"] == STATEFP) &
                    (tracts["COUNTYFP"] == COUNTYFP)].copy()
if county.empty:
    raise ValueError("No Coconino County tracts found (STATEFP=04, COUNTYFP=005).")
if county["GEOID"].duplicated().any():
    raise ValueError("Duplicate tract GEOIDs found.")

with rasterio.open(RASTER) as src:
    if src.crs is None:
        raise ValueError("Land-cover raster has no CRS.")
    county = county.to_crs(src.crs).sort_values("GEOID")
    window = from_bounds(*county.total_bounds, transform=src.transform)
    window = window.round_offsets().round_lengths()
    arr = src.read(1, window=window)
    transform = src.window_transform(window)
    valid_data = (arr != src.nodata) if src.nodata is not None else np.ones(arr.shape, dtype=bool)
    developed_codes = np.isin(arr, list(DEVELOPED_CODES))

    detail = []
    tract_geometries = []
    for row in county.itertuples():
        geom = row.geometry
        tract_geometries.append(geom)
        inside = geometry_mask([geom], out_shape=arr.shape, transform=transform,
                               invert=True, all_touched=False)
        valid = inside & valid_data
        developed = valid & developed_codes
        n_valid = int(valid.sum())
        n_dev = int(developed.sum())
        if n_valid == 0:
            raise ValueError(f"Tract {row.GEOID} contains no valid raster cells.")
        detail.append({
            "record_type": "tract_detail",
            "method": "tract-level",
            "tract_geoid": row.GEOID,
            "tract_name": row.NAMELSAD,
            "n_tracts": 1,
            "valid_cells": n_valid,
            "developed_cells": n_dev,
            "developed_land_pct": 100.0 * n_dev / n_valid,
        })

    county_geom = county.geometry.union_all()
    inside_county = geometry_mask([county_geom], out_shape=arr.shape,
                                  transform=transform, invert=True, all_touched=False)
    county_valid = inside_county & valid_data
    county_developed = county_valid & developed_codes
    direct_valid = int(county_valid.sum())
    direct_dev = int(county_developed.sum())

tract_valid_sum = sum(r["valid_cells"] for r in detail)
tract_dev_sum = sum(r["developed_cells"] for r in detail)
tract_mean = float(np.mean([r["developed_land_pct"] for r in detail]))
weighted_pct = 100.0 * tract_dev_sum / tract_valid_sum
footprint_pct = 100.0 * direct_dev / direct_valid
# For disjoint tract footprints sampled by pixel center, these counts should reconcile.
if (tract_valid_sum, tract_dev_sum) != (direct_valid, direct_dev):
    raise AssertionError("Tract-summed and direct footprint cell counts do not reconcile.")

summary = [
    {"record_type": "summary", "method": "unweighted_tract_mean",
     "tract_geoid": "", "tract_name": "Mean of tract percentages (each tract equal weight)",
     "n_tracts": len(detail), "valid_cells": "", "developed_cells": "",
     "developed_land_pct": tract_mean},
    {"record_type": "summary", "method": "valid_cell_weighted_tract_mean",
     "tract_geoid": "", "tract_name": "Tract percentages weighted by valid-cell counts",
     "n_tracts": len(detail), "valid_cells": tract_valid_sum,
     "developed_cells": tract_dev_sum, "developed_land_pct": weighted_pct},
    {"record_type": "summary", "method": "direct_county_footprint",
     "tract_geoid": "", "tract_name": "Developed cells / valid cells in county tract union",
     "n_tracts": len(detail), "valid_cells": direct_valid,
     "developed_cells": direct_dev, "developed_land_pct": footprint_pct},
]
import csv
fields = ["record_type", "method", "tract_geoid", "tract_name", "n_tracts",
          "valid_cells", "developed_cells", "developed_land_pct"]
with (OUT / "results.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(summary + detail)

note = f"""# Decision note: Coconino County developed-land percentage

The difference is an aggregation effect, not a disagreement in the underlying tract footprint. The unweighted mean of the {len(detail)} tract percentages is **{tract_mean:.6f}%**. It gives each tract equal influence, including very small urban tracts. Weighting each tract percentage by its count of valid land-cover cells gives **{weighted_pct:.6f}%** ({tract_dev_sum:,} developed of {tract_valid_sum:,} valid cells). The direct county-footprint calculation is **{footprint_pct:.6f}%** ({direct_dev:,} / {direct_valid:,} cells), identical to the valid-cell-weighted result.

For a county-wide land-cover share, use the **direct footprint percentage ({footprint_pct:.6f}%)**; it answers what fraction of mapped, valid cells within the county tract union is developed. The unweighted tract mean ({tract_mean:.6f}%) is appropriate only when the intended statistic is the average tract's percentage, with each tract treated equally. It is not a county area share.

Method: selected Arizona tracts with STATEFP=04 and COUNTYFP=005 (39 GEOIDs), reprojected to the raster CRS (EPSG:5070), and measured within their union. Raster cells were assigned by pixel-center inclusion (`all_touched=False`); value 0 (raster nodata) was excluded. Developed land was defined as codes 21–24 (standard NLCD developed classes). The tract cell counts sum exactly to the union counts, so the weighted and direct calculations reconcile without a boundary-cell discrepancy. `results.csv` includes the three summary metrics and all tract-level numerators, denominators, and percentages.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote {OUT/'results.csv'} and {OUT/'decision_note.md'}")
print(f"tracts={len(detail)}, unweighted={tract_mean:.9f}, weighted={weighted_pct:.9f}, direct={footprint_pct:.9f}")
'''
open(W+'/analysis.py','w').write(script)
print('created',W+'/analysis.py')