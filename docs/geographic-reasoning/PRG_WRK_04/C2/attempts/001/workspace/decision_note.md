# Land-cover summaries: Centre and Allegheny counties

`results.csv` reports one row per observed raster class and county. `pixel_count` is the number of valid raster cells; `share` is that class count divided by the county’s total valid-cell count (fraction, 0–1). County IDs are Census GEOIDs. The summaries contain 15 observed codes each: Allegheny has 2,176,133 valid cells; Centre has 3,211,251.

## Method and reproducibility

Run from this directory: `python analysis.py --data-dir ../input --output-dir .` (requires Rasterio and NumPy). The program reads `landcover_pa.tif` in native 512×512 block windows, transforms requested county polygons from GeoJSON CRS84 into the raster CRS (EPSG:5070), and includes a cell when its center lies within the county polygon (`all_touched=False`). It excludes the raster’s declared nodata value/mask (0). The raster is 30 m, single-band uint8; equal-area cells make pixel-count shares equivalent to shares of mapped valid raster area. The reported denominator is valid cells, not Census land area.

## Interpretation and limits

The provided raster has no date or class legend in its metadata, so CSV codes are left numeric; do not infer a particular year or attach names without the source product legend. These are raster-cell summaries, not exact vector-area measurements: pixel-center boundary inclusion discretizes county edges. Both county bounding boxes fall inside the raster extent, and every in-county cell center encountered was valid (no nodata among the included centers).

Validation: windowed counts matched an independent single-crop, whole-county reference exactly for both counties; counts sum to their denominators and class shares sum to 1. Results are reproducible from the supplied inputs using the included script.
