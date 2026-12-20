from pathlib import Path
import os
note='''# Decision note: Centre County land-cover summary

## Method and decision
I used the supplied single-band land-cover GeoTIFF and selected the Centre County, Pennsylvania feature (`NAME=Centre`, `STATEFP=42`) from the supplied county GeoJSON. The county geometry was transformed from its declared CRS (OGC:CRS84) into the raster CRS (EPSG:5070) before masking. Pixels are counted by raster class value where the pixel center is within the county polygon (`all_touched=False`). Raster nodata and cells outside the county are excluded. Each percentage is the class pixel count divided by the total valid in-county pixel count; reported values are rounded to six decimal places.

## Results
The county mask contains **3,211,251 valid pixels** across **15 observed class values**. Class value **41** is most common: **1,838,439 pixels (57.249932%)**. `results.csv` contains one row per observed class, with class value, pixel count, and percentage.

## Interpretation and caveats
No class legend or metadata mapping the raster's numeric values to descriptive land-cover names was supplied. The CSV therefore reports numeric class values only; do not interpret these as named cover types without the source product's legend. Results depend on the supplied raster and county boundary, and the center-based edge rule may differ slightly from an all-touched pixel count. The raster's nodata value (0) is omitted from both counts and denominator.

## Reuse
Run `python analysis.py landcover_pa.tif counties.geojson --output results.csv` (optionally set `--county` and `--state-fp`). The reusable `report_landcover_counts(...)` function is also importable from `analysis.py` and returns the result rows while optionally writing the CSV.
'''
p=Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md'; p.write_text(note)
print('words',len(note.split()))