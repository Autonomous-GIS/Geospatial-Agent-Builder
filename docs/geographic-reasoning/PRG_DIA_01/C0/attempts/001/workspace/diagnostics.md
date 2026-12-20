# Maricopa County tiled road inventory diagnostics

## Method and inputs
- County: Maricopa County, Arizona (GEOID `04013`), boundary from `counties.geojson`.
- Roads: `roads_az.gpkg`, filtered to `state_code=AZ` and `county_geoid=04013` (124,908 source features read-only).
- Measurement CRS: `EPSG:26912` (metres); lengths are planar UTM lengths converted to kilometres.
- Tile workflow: county-bounds grid with 10,000 m cells; each tile is intersected with the county polygon, spatially queries candidate roads, clips them to that tile mask, and sums positive line length. Collinear segments on internal east/north tile edges are assigned once (to the east/north tile).
- Reference: direct source-road intersection with the full county polygon, not tile-summed. A deterministic SHA-256 ranked subset of 500 positive-length features is compared at each requested tile size.

## Results
- Source features read: **124,908**; positive-length county clips: **124,816**; no positive-length county clip: **92**.
- Direct all-feature length: **51,660.121976 km**.
- Tiled all-feature length (10,000 m): **51,660.121976 km** across 260 occupied of 396 grid cells.
- All-feature difference (tiled − direct): **-0.000000067 m** (1.29800749e-13%).
- Reconciliation tolerance: 0.01 m or 1e-9 of direct total, whichever is larger. **PASS**.
- Full subset-by-tile-size statistics are in `tiling_comparison.csv`.

## Interpretation and limitations
The reference comparison checks that the tiled partition preserves the sum of direct county-clipped line lengths; it does not establish positional accuracy of the source road centerlines or that county attribution is complete. The inventory includes only features carrying the county's source `county_geoid`; the workflow clips those geometries to the supplied county polygon to remove any overhang. UTM lengths are suitable for this local county-scale inventory but are planar approximations, not geodesic lengths. Lengths are centerline kilometres, not road-lane kilometres. The input files were not modified.
