from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
methods=r'''# Methods: King County terrain–land-cover comparison

## Inputs and interpretation

- `counties.geojson`: county boundaries and attributes; King County selected by `GEOID = 53033`. Coordinates are treated as geographic WGS 84 for reprojection.
- `landcover_wa.tif`: categorical 30 m raster in EPSG:5070, with integer class values consistent with NLCD-style land-cover codes and 0 as nodata.
- `elevation_wa.tif`: elevation raster in EPSG:4269 at 1 arc-second spacing, float elevation values with -9999 nodata. Raster metadata do not include a source citation or land-cover year; the 2024 designation is taken from the task/input context, not independently verified from embedded tags.

Forest is defined narrowly as land-cover classes **41, 42, 43** (deciduous, evergreen, and mixed forest). Every other valid class is grouped as “Other,” including class 90 (woody wetlands). Valid land-cover values used: 11, 12, 21, 22, 23, 24, 31, 41, 42, 43, 52, 71, 81, 82, 90, 95. Value 0 and any other values are excluded.

## Processing

1. Reproject the King County boundary from geographic coordinates to the land-cover raster CRS (EPSG:5070). Select land-cover pixels whose centers fall inside the county polygon (`all_touched=False`). The analysis uses the land-cover raster’s native 30 m equal-area grid.
2. Reproject elevation onto the aligned 30 m land-cover grid for the county bounding window, using bilinear resampling and retaining a one-cell buffer around the analytical window. Elevation and horizontal coordinates are in metres.
3. Calculate slope in degrees using Horn’s 3×3 finite-difference estimator. For cell size `d = 30 m`, the east–west and north–south derivatives are the weighted opposing-neighbor differences divided by `8d`; slope is `atan(sqrt((dz/dx)^2 + (dz/dy)^2))`, converted to degrees. Cells without a complete 3×3 valid elevation neighborhood are excluded.
4. Retain only in-county pixels with a valid land-cover code and valid derived slope. Summarize slope separately for forest classes, all other valid classes, and the full valid sample. Pixel areas are counted as 900 m² each; area statistics are descriptive raster-cell areas.

## CSV fields

`king_terrain_cover.csv` contains pixel count, estimated area, share of valid analyzed area, mean/median/90th/95th percentile slope, and within-group percentage in four slope bins (<5°, 5–<15°, 15–<30°, ≥30°). Percentages are based on pixel counts. Rounded values are provided to four decimal places.

## Limitations

Slope estimates depend on resampling the 1-arc-second elevation data to 30 m before applying the neighborhood operator; they are not a terrain model at the original DEM resolution. Forest/nonforest contrasts are observational and spatially confounded by the east–west elevation/urbanization gradient. No weighting by land-cover confidence or subpixel cover was possible. Input raster metadata lack authoritative product/year provenance, so the “2024” label follows the supplied task context. Boundary-edge handling follows pixel-center inclusion, and mapped water is included in “Other.”
'''
(ws/'methods.md').write_text(methods)
print('files:')
for p in [ws/'king_terrain_cover.csv',ws/'geographic_summary.md',ws/'methods.md']:
 print(p.name,p.stat().st_size)
print((ws/'king_terrain_cover.csv').read_text())
print('methods present', (ws/'methods.md').exists())