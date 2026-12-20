# Centre County land-cover summary — decision note

## Decision and method

`results.csv` reports frequencies of observed raster class codes for Centre County, Pennsylvania. The county was selected from the supplied county layer by `NAME=Centre` and `STATEFP=42` (GEOID 42027), then reprojected from EPSG:4326 to the raster CRS (EPSG:5070). The raster is one-band `uint8`, 30 m grid cells, with NoData=0. The county summary includes cells by pixel-center membership (`all_touched=False`) and excludes cells masked by the raster’s NoData validity mask. The denominator is **3,211,251 valid included cells**. Percent is count divided by that total, multiplied by 100. Each valid cell is counted once.

The CSV has one row per observed code and includes `class_code`, `count`, `percent`, and `valid_cell_total`. Counts reconcile exactly to the denominator and percentages sum to 100% (floating-point rounding aside). Only codes observed in this county are listed; no absent categories are added.

## Interpretation and limits

The supplied raster has no class names/table or product date in its metadata. Therefore codes are reported without semantic labels, and no claim is made about the land-cover legend or vintage. Percentages describe the composition of valid included grid cells, not fractional area clipped to the county boundary. Center-based inclusion can differ from all-touched or fractional-boundary methods, especially at edges. No physical area estimate is reported. The method uses the raster’s validity mask and does not treat numeric zero as a class independently of that mask.

## Reuse

`analysis.py` exposes `summarize_landcover(raster_path, zones_path, output_csv, county_name="Centre", state_fips="42", band=1)` and a command-line interface. It checks the county selection and CRS/geometry, writes the CSV, and asserts count/percentage reconciliation.
