# Tiled Maricopa County road inventory — diagnostics

## Scope and interpretation
- Population: `roads` GeoPackage rows with `county_geoid=04013`, further restricted geometrically by the supplied county polygon.
- Source records: **124,908**; each GeoPackage FID is a distinct segment record. Repeated `LINEARID` values are not dissolved or deduplicated.
- Measure: county-clipped line length in metres, using **EPSG:26912** (UTM 12N). Counts include positive-length source-record clips. This is planar projected length, not geodesic length or unique physical road mileage.
- Classification: `MTFCC` × `RTTYP`; missing values encoded as `MISSING`. The full tiled inventory is written to `road_inventory_by_tile.csv` with one tile/category row, positive-length source segment count and summed county-clipped length.
- Tiles: **25,000 m** square grid, origin (275000, 3575000) in EPSG:26912; 55 cells intersect the county.
- Ownership: each complete county-clipped segment is assigned once to the half-open grid cell containing its `point_on_surface` (edge right/up; outer maximum clamped). Lines are **not** cut at tile edges. Tile totals are anchor-tile record summaries, not length spatially apportioned among every cell crossed by long roads.

## Processing and validation
- Tiled phase queried GeoPackage features by tile bounding boxes transformed to source EPSG:4326; bounding boxes only reduce candidates. Each candidate geometry was transformed, intersected with the county polygon, and assigned by the exact anchor rule. Candidate row reads including repeats: **130,218**; unique candidate FIDs: **124,908**; emitted source features: **124,816**.
- Independent direct phase read all **124,908** county-geoid records without tile bbox and clipped them to county. Numeric comparison is reported for five nonempty reference tiles: `r000_c001, r002_c004, r004_c005, r006_c003, r007_c007`. As an additional completeness gate, source-FID sets and all tile/category grouped counts and lengths were compared over the entire direct population.
- Comparison has **47** tile/category rows. Count mismatch groups: **0**. Length mismatch groups above 1e-06 m: **0**. Maximum absolute group difference: **0 m**. CSV: `tiling_comparison.csv`.
- Adversarial ownership tests passed: exact grid edge, grid corner, a line spanning multiple tiles, and a line lying on a grid edge. Owners in (row,column): `[(1, 1), (2, 1), (0, 0), (0, 1)]`; each test-line length counted once. Tests validate ownership/conservation, not geometry-by-tile clipping.
- Direct input audit: null/empty **0**, invalid nonempty geometries **0**, positive-length county clips **124,816**. No geometry repairs applied. County polygon valid.
- Full-population check: tiled/direct source-FID sets match (**124,816** each); full-tile count mismatch groups **0**, length mismatch groups >1e-6 m **0**. Outputs checked for unique tiled source FIDs and grouped counts/lengths to tolerance. Elapsed **10.2 s**. Software: Python 3.11.17, GeoPandas 1.2.0, Shapely 2.2.0, Pyogrio 0.12.1.

## Limitations
- Source content date not specified; results describe only the supplied files.
- `county_geoid` defines membership; county clipping is independently applied. Roads assigned to another county are not added even if crossing the boundary.
- This is a per-source-feature inventory; it does not dissolve overlaps, infer network connectivity, or reconcile divided carriageways. Coincident records can contribute multiple times.
- EPSG:26912 is appropriate local projected metric support, but planar length has projection distortion and is not survey-grade/geodesic.
- `tiling_comparison.csv` contains only the selected reference tiles, while the script additionally performs and enforces a full-population grouped comparison and FID-set equality against the untiled direct pass.
