# Centre County elevation map — decision note

## Method and coverage
Used county GEOID **42027** from `counties.geojson` as the authoritative map boundary. The elevation source is `elevation_pa.tif` (NAD83; native cell spacing 0.00027778° × 0.00027778°; nodata -9999). Reprojected with bilinear resampling to a 30 m grid in NAD83 / UTM zone 18N (EPSG:26918), then retained pixel centers inside the county polygon. County boundary area is **2891.9 km²**; **3,213,191** valid raster cells cover **100.000%** of the county rasterized area. The map displays only county coverage; it is not a statewide mosaic.

## Terrain summary
Elevation values span **176.9–800.9**, with mean **451.9**, median **440.5**, and 10th–90th percentile **310.9–613.2**. Relief (max–min) is **624.0**. These values are interpreted as metres because the input raster has no explicit band-unit tag; that interpretation should be checked against the DEM's upstream metadata before high-stakes use. They are raster-derived estimates, not surveyed elevations.

`map_data.csv` summarizes valid 30 m cell centers by intersecting 1 km UTM grid square (mean/min/max/standard deviation and sample count); county area per row is the exact polygon–square intersection. `map.png` shows elevation tint with hillshade; the color scale spans the full raster elevation range.

## Validation
The build checked county selection uniqueness, nonempty/in-range elevation values, >=99% rasterized coverage, CSV sample-count reconciliation, and positive cell-intersection areas. Passed: 100.000% valid coverage; CSV count = 3,213,191 cells across 3,071 1 km squares. Re-run `analysis.py` to regenerate all deliverables from the supplied inputs.
