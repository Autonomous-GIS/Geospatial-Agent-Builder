# King County road-length inventory — validation and interpretation

## Recommended measure

Report **24,194.639 km** (15,033.852 mi) as the countywide **represented road-line inventory**: all supplied road-line records that intersect the supplied King County boundary, clipped to that boundary, measured in EPSG:32610 (WGS 84 / UTM zone 10N; metres). No road-class filter or source-record deduplication was applied. This is not unique roadway centerline length, lane-kilometres, network distance, accessibility, or routing distance.

For tract reporting, use the `road_length_km` values in `tract_road_accounts.csv`, with the documented exclusive boundary allocation. Their sum is **24,120.421 km**, not a county-total substitute: the supplied tract polygons cover less area than the supplied county boundary. Keep the **74.218 km** county-minus-tract-support difference unallocated rather than forcing it into a tract without a spatial basis.

## Data and population

- Inputs: `roads_wa.gpkg` (layer `roads`), `counties.geojson`, and `tracts_wa.gpkg` (layer `tracts`), read from the supplied input directory. The supplied source files do not establish an authoritative vintage/date in the inspected attributes; no date is inferred.
- King County selected by GEOID `53033`; the boundary source contains one King feature. Census tracts selected by `STATEFP=53` and `COUNTYFP=033`: **495 unique GEOIDs**.
- All line records were retained regardless of `RTTYP`/`MTFCC`, including overlapping/parallel features and different feature classes. This measures the supplied linework population; it does not assert every record is a motor-vehicle road or that the network is complete.
- Source roads were read from a geographic bounding box that fully encloses the King boundary, then selected by actual geometric intersection. County-spatial population: **66,452** positive-length clipped records from 112,998 candidate lines. The 66,653 records filtered by `county_geoid=53033` are a separate alternative, not the spatial population.

## Method and reconciliation

1. Confirmed source layers declare EPSG:4326. Reprojected roads, county boundary, and tracts to EPSG:32610 before clipping/intersection and measured planar 2D lengths in metres; converted to kilometres. King County is within UTM zone 10N. No CRS was assigned or guessed.
2. County estimate: clip every spatially intersecting road record to the King boundary and sum all lineal portions. Multipart/collection line components were retained; point-only contacts contribute zero.
3. Tract estimate: first clip each tract polygon to the county boundary. Independently intersect each road with the tract union and derive the direct union length (**24,120.421 km**). Tract-specific overlays without boundary handling sum to **26,163.987 km**, overstating the tract-union inventory by **2,043.567 km** because coincident road portions on shared tract borders appear in more than one tract. The account CSV assigns such repeated portions once, to the smallest intersected GEOID. Exclusive tract sum is **24,120.421 km**, matching the independently measured tract-union result within **2.44e-10 km** floating-point tolerance.
4. The tract-exclusive result is **74.218 km (0.307%)** below the county total. Tract-union area is **5,624.941 km²**, versus county area **5,719.010 km²**: a **94.070 km²** spatial-support gap in the supplied polygons. The tract union shows no material area overlap (sum and union area agree to numerical precision). This is a boundary/source support mismatch, not a reason to inflate tract totals.
5. County-geoid alternative: **24,109.574 km**, -85.065 km (-0.352%) below the spatial estimate. The spatially clipped features include **85.065 km** on **314** records tagged to other county GEOIDs (53037, 53061, 53053, 53007) that cross into the King boundary. Spatial clipping is preferred for an in-boundary inventory; filtering by county tag alone drops those in-boundary portions.
6. Ellipsoidal check of the same clipped geometry: **24,202.613 km**, **+7.974 km (+0.033%)** versus projected UTM. The small difference is consistent with differing measurement models; the planar UTM result is the primary local/regional measure. Deterministic min/median/max feature spot checks also had projected-vs-geodesic differences of centimetres on the median and about 24.7 m on the longest sampled 81.2 km feature.
7. Exact-repeat sensitivity: **36** county-clipped extra rows share a `LINEARID` and identical clipped geometry with another record; they represent **11.175 km**. They remain included in the requested source-feature inventory. If the intended target is unique physical centerline, confirm `LINEARID` uniqueness semantics and deduplicate exact repeats (sensitivity total **24,183.464 km**) before publication; do not use geometry-only deduplication to merge separate carriageways or roads.

## Quality checks

- County boundary: 1 MultiPolygon; **0** null, empty, or invalid geometries.
- Tracts: **495** MultiPolygons; **0** null, empty, or invalid geometries; 495 distinct GEOIDs.
- County spatial road candidates: 112,998 LineStrings; **0** null, empty, or invalid geometries. County-clipped positive line records: 66,452; no nonline road geometry was present in source.
- Source CRS was verified as EPSG:4326 for all three datasets; output measurement CRS EPSG:32610 uses metres. No degree-valued length was measured.
- Per-tract values are finite and nonnegative; all 495 tract IDs are present. One tract has zero allocated road length. Sum of CSV `road_length_km` is **24,120.420616449 km** (the direct tract-union calculation before per-row CSV rounding is **24,120.420616454 km**; the difference is 4.8e-09 km). It matches direct road length in the tract union to numerical tolerance.
- County spatial clipped features include 36 repeated `LINEARID`/identical-geometry extra rows; duplicates and overlapping road records were not silently removed. Duplicate and class inclusion choices materially define what the result represents.

## Deliverables and limits

- `tract_road_accounts.csv`: one row per King County tract, exclusive assigned length plus raw overlay and boundary-overlap diagnostics.
- `length_reconciliation.csv`: independently derived county and tract totals, alternatives, differences, and method notes.
- This validation note. `analysis_summary.json` is a supplementary machine-readable calculation summary.

All lengths describe the supplied geometries as stored. They do not establish source completeness, road eligibility for a particular travel mode, network connectivity, or unique physical road length. Tract boundary assignment is deterministic but arbitrary for shared-boundary lines; use that rule consistently when comparing tracts. Projection/ellipsoid results are based on stored vertices and do not reconstruct unsampled road curvature.
