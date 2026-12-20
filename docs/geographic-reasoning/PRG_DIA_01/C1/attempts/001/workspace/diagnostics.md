# Tiled road inventory diagnostics — Maricopa County, Arizona

## Run configuration
- Input road file: `/tmp/gis_run_0mz9li94/input/roads_az.gpkg` (layer `roads`); county file: `/tmp/gis_run_0mz9li94/input/counties.geojson`.
- County filter: state `AZ`, county GEOID `04013` (Maricopa County).
- Working CRS: `EPSG:26912` (metres); measurement: planar 2D line length.
- Tile grid: 20000 m square, fixed origin (0, 0) in the working CRS.
- County boundary: exact intersection before tiling. Tile fragments are exact intersections with tile boxes.
- Ownership: tile boxes are closed for intersection; positive-length components coincident with an east or north tile edge are omitted from that tile and retained by the adjacent tile. This gives lower/left-inclusive ownership for boundary-aligned fragments and prevents duplicate line length.
- Validation sample: seeded random sample of 1,000 of 124,908 selected source features (seed 20260617); CSV records one comparison per sampled source row.
- Agreement criterion: absolute error <= max(0.0001 m, direct length × 1e-10).

## Data and execution diagnostics
- County-filtered input features: 124,908.
- Road geometries: null 0, empty 0, invalid 0; invalid/null/empty inputs cause a hard failure.
- Features with positive county-clipped line length: 124,816; features with zero line length after clipping: 92.
- Grid dimensions covering county bounds: 11 columns × 10 rows; nonempty tiles processed: 82.
- Candidate feature/tile pairs: 127,804; line fragments considered: 127,978; owned fragments measured: 127,978.
- Non-owned zero/tolerance-length fragments observed: 0.

## Direct-versus-tiled validation
- Sample comparisons passed: 1000/1000.
- Sample failures: 0.
- Maximum absolute difference across all selected features: 1.7462298274e-10 m; mean: 3.35148340018e-14 m.
- Direct total county-clipped road length: 51660121.976 m (51660.121976042 km).
- Tiled total: 51660121.976 m (51660.121976042 km).
- Absolute total difference: 0 m.
- All-feature agreement under the same tolerance: 124908/124908; failures: 0.
- Comparison CSV: `/tmp/gis_run_0mz9li94/workspace/tiling_comparison.csv`.

## Interpretation and limitations
The direct reference applies the same county-boundary clipping and projected length calculation to each original feature without partitioning. Tiled values sum lineal tile fragments back by an internal source-row identifier. Exact grid-edge line fragments are assigned once using the documented east/north-edge rule; ordinary crossing fragments are not discarded based on a representative-point test. The CSV is a deterministic random reference subset; all-feature totals and tolerances are also checked in memory and summarized here. Input `LINEARID` is retained as descriptive output but is not assumed unique. Lengths are 2D projected lengths, not geodesic lengths or travel distance; source road class filtering is not applied. County-code preselection depends on the source attributes being correctly populated. Only requested deliverables are written; no full feature inventory is exported.

## Software
- Python 3.11.17; GeoPandas 1.2.0; Shapely 2.2.0; PyProj 3.7.2; pandas 2.3.3; NumPy 2.4.6.
