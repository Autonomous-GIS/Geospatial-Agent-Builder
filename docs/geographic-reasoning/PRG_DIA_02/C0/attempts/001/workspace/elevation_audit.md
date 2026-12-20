# King County elevation estimate — geographic audit

## Result

Estimated county-wide mean elevation: **553.4 raster units** (approximately **1816 ft** if units are metres).
Median: 394.8; valid-cell range: -1.7–2404.0.
Valid in-county pixel centers: 8,850,879 of 8,850,879 (100.0000%); weighted mean uses cosine latitude weighting.

## Geographic validity assessment

**Overall checks: PASS** (all listed conditions must pass).
Selected feature: King County, state FIPS 53, GEOID 53033; CRS OGC:CRS84; valid True MultiPolygon.
Bounds (lon/lat): -122.538429, 47.086765, -121.068409, 47.779933; centroid: -121.804483, 47.490775.
County polygon intersects raster over 100.000000% of its area. Raster CRS: EPSG:4269; native pixel size: [0.0002777777777777778, -0.0002777777777777778].
Geodesic polygon area: 2209.4 sq mi versus source Census land area 2115.6 sq mi (ratio 1.044); polygon area can exceed land area because it may include water.

### Tests

- PASS — identity is King Washington GEOID 53033
- PASS — valid nonempty polygon
- PASS — within broad King County region
- PASS — centroid near Seattle eastside region
- PASS — raster covers county geometry
- PASS — county area comparable to census land area
- PASS — elevation range plausible for Western Washington m

These tests independently check identity attributes, polygon validity and broad location, area plausibility, raster overlap, and plausible elevation range. They are not a boundary-to-boundary comparison: only one county boundary file was supplied, so this does **not** independently certify the legal boundary. The geo-envelope and elevation-range tests are deliberately broad sanity checks.

## Limitations

The raster has no declared vertical units or vertical datum in its metadata. The metre interpretation (and feet conversion) is an explicit, unverified assumption. The estimate is raster-cell based and reflects resolution, nodata handling, and the supplied polygon; it is not a geodetic or surveyed result. Census area is land area and should not be expected to equal total polygon area.

Reproduce with `python king_elevation.py` (or pass `--data-dir`, `--counties`, `--raster`, and `--out-dir`). Summary data are in `king_elevation_summary.json`. 
