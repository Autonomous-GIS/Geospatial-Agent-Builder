# Audit: low-elevation developed land in Travis County, Texas

## Result
Estimated developed land below the county's lower elevation quartile is **about 218.01 km²** (mean of two independent raster-grid calculations), with method estimates of **218.15 km²** and **217.87 km²**. This is roughly **53,872 acres** or **84.2 square miles**. The corresponding lower-quartile elevation cutoffs are 171.11 m and 171.10 m.

## Inputs and interpretation
- `elevation_tx.tif`: single-band float DEM (EPSG:4269; nodata -9999; approximately 1-arc-second cells). Values interpreted as metres; the raster has no explicit units tag.
- `landcover_tx.tif`: single-band categorical land cover (EPSG:5070; 30 m cells; nodata 0). Interpreted as NLCD-style classes. Developed means codes **21–24** (developed open space through high intensity); class 21 is included, so results cover managed/developed open space as well as impervious/intensive development.
- `counties.geojson`: Travis County selected by GEOID `48453`; geometry rasterized with pixel-center inclusion (`all_touched=False`).

## Independent calculations
1. **Native-elevation-grid method.** Rasterize the county on the DEM's geographic grid; compute the 25th percentile from valid in-county DEM cells; classify cells at or below that threshold. Reproject/sample categorical land cover onto this grid with nearest neighbor, and sum developed-cell areas using WGS84 geodesic quadrilateral areas for each row. Result: 218.150 km² below 171.110 m. The valid sample has 3,244,684 cells.
2. **Equal-area 30 m method.** Rasterize the county on a locally bounded 30 m EPSG:5070 grid; reproject the DEM with bilinear interpolation and land cover with nearest-neighbor sampling; compute Q1 from valid county grid cells; count developed cells below Q1 and multiply by 900 m². Result: 217.874 km² below 171.097 m. The valid sample has 2,965,033 cells.

Both use their own county elevation distribution and respective Q1 cutoff (not a common threshold). Equality at the cutoff is included. The elevation quantile is cell-based, not a separately area-weighted quantile; variation in geographic cell area over this county is small, while the second method is equal-area.

## Discrepancy and diagnostics
The equal-area estimate minus the native-grid estimate is **-0.276 km² (0.13% of their mean)**, a small difference relative to the roughly 218 km² estimate. The cutoffs differ by only 0.013 m. Differences are expected because the grids have different alignment and pixel footprints, the DEM is bilinearly resampled in the projected method but retained on its source grid in the first, and land-cover categorical pixels are nearest-neighbor sampled at different cell centers. County-edge inclusion and geodesic versus fixed 900 m² cell areas also differ. The source products' categorical/vertical uncertainty and 30 m-scale mixed pixels are likely more consequential than this small method spread. The outputs are therefore an estimate, not a parcel-scale inventory.

## Planning significance and limits
The result indicates that on the order of **218 km² of developed/open-space land—about 20.3% of mapped developed land—lies in the county's lowest-elevation quarter**. It can guide screening for flood exposure, drainage, emergency access, and infrastructure resilience, but **low relative elevation is not a floodplain or flood-risk determination**. Elevation quartiles say nothing by themselves about proximity to streams, rainfall, hydraulic connectivity, flood depth/frequency, levees, or drainage capacity. Prioritize follow-up overlay with authoritative flood hazard maps, hydrology, imperviousness, asset/population exposure, and parcel-level elevation before regulation, investment, or site decisions. Results also depend on including NLCD class 21 and the chosen county rasterization/resampling conventions.

## Reproducibility and files
`low_elevation_development.csv` reports method-by-developed-class area below that method's Q1, plus method totals and county developed totals. `diagnostic_comparison.csv` provides the two method results, difference, and basic checks in km²/acres/square miles, cutoffs, cell counts, and shares. Areas are rounded only for presentation here; CSV values retain floating precision. Source inputs were read only.
