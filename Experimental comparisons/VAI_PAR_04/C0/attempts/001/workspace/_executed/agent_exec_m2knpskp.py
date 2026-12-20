import os, textwrap, subprocess, sys
ws=os.environ['AGENT_WORKSPACE']
script='''#!/usr/bin/env python3
"""Compare developed-cell shares for Coconino County, Arizona.

Inputs are read-only in AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
County boundaries are rasterized with pixel-center inclusion (all_touched=False).
"""
import csv
import json
import os
from pathlib import Path

import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.warp import transform_geom

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
COUNTY_ID = "04005"
DEVELOPED_CODES = (21, 22, 23, 24)
WATER_CODE = 11


def main():
    counties = json.loads((DATA / "counties.geojson").read_text())
    feature = next(f for f in counties["features"]
                   if f["properties"].get("GEOID") == COUNTY_ID)
    # GeoJSON may supply CRS84 explicitly; absent that, GeoJSON coordinates
    # conventionally use longitude/latitude (EPSG:4326).
    src_crs = counties.get("crs", {}).get("properties", {}).get("name", "EPSG:4326")
    with rasterio.open(DATA / "landcover_az.tif") as src:
        county_geom = transform_geom(src_crs, src.crs, feature["geometry"])
        clipped, _ = mask(src, [county_geom], crop=True,
                          filled=True, nodata=src.nodata, all_touched=False)
        cells = clipped[0]
        valid = cells != src.nodata
        developed = np.isin(cells, DEVELOPED_CODES)
        water = cells == WATER_CODE

    valid_n = int(valid.sum())
    developed_n = int((valid & developed).sum())
    water_n = int((valid & water).sum())
    nonwater_n = valid_n - water_n
    if not (valid_n > 0 and nonwater_n > 0 and developed_n <= nonwater_n):
        raise ValueError("Unexpected cell counts; check raster classes/nodata")
    all_pct = 100.0 * developed_n / valid_n
    nonwater_pct = 100.0 * developed_n / nonwater_n
    diff_pp = nonwater_pct - all_pct

    rows = [
        {"measure": "all_valid_mapped_cells", "valid_denominator_cells": valid_n,
         "developed_cells": developed_n, "water_cells_excluded": 0,
         "developed_percent": f"{all_pct:.9f}", "difference_vs_all_valid_percentage_points": "0.000000000"},
        {"measure": "nonwater_valid_cells", "valid_denominator_cells": nonwater_n,
         "developed_cells": developed_n, "water_cells_excluded": water_n,
         "developed_percent": f"{nonwater_pct:.9f}", "difference_vs_all_valid_percentage_points": f"{diff_pp:.9f}"},
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "denominator_check.csv").open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    note = f"""# Coconino County developed-land denominator check

- **All valid mapped cells:** {developed_n:,} developed / {valid_n:,} valid = **{all_pct:.6f}%**.
- **Nonwater valid cells:** {developed_n:,} developed / {nonwater_n:,} nonwater valid = **{nonwater_pct:.6f}%**.
- **Difference (nonwater minus all-valid):** **{diff_pp:.6f} percentage points** (about {diff_pp*100:.4f} basis points).

**Recommendation:** Use the nonwater-valid denominator when the intended statistic is the developed share of nonwater land. The all-valid denominator includes mapped water and therefore answers the different question of developed cover as a share of all mapped valid surface. Here removing {water_n:,} water cells raises the estimate slightly; developed-cell counts do not change.

**Method:** County GEOID 04005 was projected from the GeoJSON-declared CRS into the raster CRS (EPSG:5070); cells were assigned to the county by pixel-center inclusion (`all_touched=False`). Raster value 0 is nodata and excluded. Developed is the sum of codes 21–24; water is code 11. Counts are cells (30 m raster; equal-area grid), and percentages are developed cells divided by the specified valid-cell denominator. The inputs provide no class legend, so these code meanings follow the standard NLCD convention. Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to regenerate the CSV and this note.
"""
    (OUT / "decision_note.md").write_text(note)


if __name__ == "__main__":
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
res=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],capture_output=True,text=True,env=os.environ.copy())
print(res.returncode,res.stdout,res.stderr)
print(os.listdir(ws))