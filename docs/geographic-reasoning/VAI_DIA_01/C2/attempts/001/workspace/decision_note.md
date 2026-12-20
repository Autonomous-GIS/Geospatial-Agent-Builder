# King County land-cover coverage audit

## Result

On a 30 m grid using pixel centers within King County (GEOID 53033), the rasterized county support is **6,358,059 cells** (5,722.253 km² estimated). **6,358,059 cells (100.000%)** have valid mapped classes; **0 (0.000%)** are missing coverage. Among valid cells, developed land (codes 21–24) covers **1,594,792 cells (25.083% of all valid coverage)**. Excluding open water (code 11), the nonwater-valid denominator is **6,137,713 cells**, and developed land is **25.983%**. Water accounts for **220,346 cells (3.466% of county grid support; 3.466% of valid coverage)**. Remaining valid codes are grouped as other land cover.

## Method and interpretation

County membership uses raster cell centers (not fractional boundary-cell intersections); each 30 m EPSG:5070 cell is treated as 900 m². Valid cells are separated from declared nodata (0). This is descriptive mapped coverage, not thematic accuracy.

The raster has no embedded class legend/version/date. Codes are interpreted using a familiar NLCD crosswalk: developed 21–24 and open water 11. Code 12 (perennial ice/snow) is grouped under other, not water. Confirm the source product legend before relying on these semantics. The all-valid percentage includes water in its denominator; nonwater-valid excludes only code 11 and excludes missing cells. It is observed valid land, not all county land area.

## Recommended use

No task-specific acceptance threshold was supplied, so no pass/fail fitness judgment is made. Verify product vintage, authoritative legend, and any required boundary-area method for the intended application. See `coverage_audit.csv` for class counts, estimated areas, and denominators; `coverage_map.png` maps the four requested groups.
