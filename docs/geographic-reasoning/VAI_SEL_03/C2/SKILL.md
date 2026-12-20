# Polygon representative locations in Python GIS

## Purpose and scope

Use this guidance when deriving one or more point locations from polygon features with GeoPandas/Shapely. First decide what “representative” means; there is no universally best point. This guidance assumes vector geometries and a Python GIS stack but no prescribed schema, CRS, library version, or downstream use. Check the installed versions and API behavior before relying on signatures, particularly across Shapely 1.x/2.x.

## Geographic representation before point construction

A geographic polygon has no universal meaningful "location." A centroid, an interior point, a population center, an accessible entrance and a cartographic label anchor answer different geographic questions. **Choose the point based on what the polygon means and what the downstream analysis assumes before calling a geometry function.**

1. **Define geographic use:** Population access origins should reflect where residents live, service access points must be reachable, labels should remain legible, and geometric centroids describe area balance only. An arbitrary interior point is not automatically a settlement or center of activity.
2. **Inspect geographic heterogeneity:** Islands, holes, elongated corridors, water, uninhabited land, mountains and multipart areas make a single coordinate misleading. Decide whether one point per polygon is scientifically adequate or multiple/population-weighted/network-informed points are needed.
3. **Examine spatial support and projection:** A planar centroid depends on projection and polygon geometry. An activity-weighted center depends on observed population/facility distributions and may fall outside the polygon. Neither has finer accuracy than its source data.
4. **Define the point contract:** Must it be interior, reflect population, sit near a road, fit a label or be purely geometric? Choose point-on-surface, centroid, weighted construction or specialized label placement accordingly.
5. **Validate geographic consequences:** Where feasible compare alternative representative points and test sensitivity of travel distance, facility assignment, spatial clustering or map readability. A change driven by point representation is substantive uncertainty, not merely a coding error.

**Decision record:** polygon ontology/support, downstream purpose, chosen geographic meaning, projection and method, multipart/uninhabited policy, and limitations when one location stands for a whole area.

## Choose the location to answer the right question

| Need | Method | Important interpretation |
|---|---|---|
| Geometric center of mass of the planar shape | `GeoSeries.centroid` / `geometry.centroid` | May be outside a concave polygon or inside a hole. For multipart polygons component areas influence the result. It is not weighted by population or other attributes. |
| One point on/inside each usable polygon | `GeoSeries.representative_point()` / `geometry.representative_point()`; in Shapely 2, `shapely.point_on_surface(geometry)` | Intended to intersect the input / be within the geometry. It is not generally the centroid and is not guaranteed to be visually central or a good label anchor. For a MultiPolygon, a single result represents one component, not each island. |
| Center of observed population, facilities, activity, or another measured quantity | Compute a weighted center from suitable point observations or a defensible spatial distribution | Specify weights, coordinate model, observation coverage and aggregation. A weighted average can lie outside the polygon; do not call it polygon centroid or an interior point. |
| Best-looking text anchor | Use the target map renderer's label placement or a documented pole-of-inaccessibility / maximum-inscribed-circle approach | Optimize for label dimensions, scale, and map context. A generic representative point does not optimize label fit. |
| One location for every disconnected component | Explode multipart polygons, compute a point for each part, and retain the parent-feature key | This changes one-to-one feature cardinality. Keep a stable parent ID and explain the output is part-level. |

A centroid is an area/geometric calculation, not the middle of a bounding box. A point-on-surface satisfies a location constraint but does not imply statistical representativeness. If the objective is ambiguous and affects interpretation, ask; otherwise state a bounded assumption (for example, “one guaranteed in-feature location for display”).

## CRS and geometry preflight

1. Inspect `gdf.crs`, geometry types, missing/empty features, validity, and duplicate or missing feature identifiers. An absent CRS is unknown, not EPSG:4326. Do not assign one by guessing.
2. Shapely/GEOS geometry operations are planar. For centroids, area weighting, distances, or other metric objectives, choose an appropriate projected CRS for the geographic extent and objective. An equal-area projection is often appropriate when area weighting is central; a suitable local projection may be preferable for local measurements. A projection is not distortion-free, and large/global extents may need geodesic or region-specific treatment.
3. Transform coordinates with `to_crs`; `set_crs` only labels coordinates and is not reprojection. Compute in a working copy and preserve/document the output CRS. If transforming an interior point back, confirm it remains on the intended geometry within numerical tolerance.
4. Do not silently repair invalid polygons. A repair such as `make_valid` can return multipart or mixed geometry and can change the feature's meaning. Record repair method, output type, exclusions and counts; re-check validity and applicability before deriving points. Missing and empty geometries should normally remain missing/empty outputs, not fabricated coordinates.

For purely topological point-on-surface placement, the source CRS can be retained if it is correctly known; still account for validity, missing geometries, and numeric robustness. For centroid semantics, projection choice affects the result.

## Implementation pattern

The following uses a representative point and preserves input order/index and non-geometry attributes in a separate point layer. Invalid, empty, missing, and non-polygonal rows receive null geometry rather than being silently repaired or coerced. Confirm GeoPandas/Shapely versions support the shown methods.

```python
import geopandas as gpd

geom = gdf.geometry
is_polygon = geom.geom_type.isin(["Polygon", "MultiPolygon"])
usable = geom.notna() & ~geom.is_empty & geom.is_valid & is_polygon

# Use positional construction so even a non-unique index stays row-aligned.
points = [
    polygon.representative_point() if ok else None
    for polygon, ok in zip(geom, usable)
]
point_series = gpd.GeoSeries(points, index=gdf.index, crs=gdf.crs, name="geometry")

# Point layer: attributes + point geometry; source polygon geometry is not retained.
attrs = gdf.drop(columns=gdf.geometry.name).copy()
locations = gpd.GeoDataFrame(attrs, geometry=point_series, crs=gdf.crs)
```

If a centroid is required instead, use `gdf.geometry.centroid` and retain the same attribute/index discipline. Do not silently replace centroid with representative point merely to force containment. When a projected working copy is needed, compute points from `work = gdf.to_crs(target_crs)` and create the output with `crs=target_crs`; transform the point layer back only when that is the intended deliverable CRS.

For repeated use, the package helper `polygon_locations.py` exposes `polygon_location_layer(gdf, method="point_on_surface")` (or `method="centroid"`). It preserves attributes/index/CRS and returns null geometry for unusable or non-polygon rows; it deliberately does not reproject or repair. The helper is tested only on the package’s self-authored synthetic edge cases and on the installed GeoPandas 1.2.0 / Shapely 2.2.0 environment, so verify compatibility and semantics with your data.

In newer Shapely, the vectorized functional API may be convenient; use it only after checking installed documentation. Avoid row-wise loops for very large data when a supported vectorized GeoPandas/Shapely operation is available. Preserve a stable feature key, especially if exploding multipart features or joining the point layer back to polygons. Keep point output distinct from the original polygon geometry rather than overwriting it without documenting the schema change.

### Geographic representativeness acceptance gate

Inspect chosen points for narrow, concave, multi-island, water-dominated and mixed urban-rural units when present. For population or service modeling, compare the geometric or interior point with credible population-location or transport-network evidence when available; if the inferred route or ranking changes substantially, report representation uncertainty. Do not accept a geographic claim merely because the chosen point lies inside the polygon. When no data establish a functional location, identify the output as a geometric construct and restrict downstream conclusions accordingly.

## Correctness and expected outcomes

Validate according to the selected meaning, not by checking only that the result is a Point:

- **Identity/cardinality:** output row count, index, and stable IDs match the input for one-point-per-feature work. Multipart explosion is the explicit exception. Null/empty/invalid exclusions are counted and explained.
- **Geometry type:** usable polygon inputs yield non-empty Point outputs; missing/unusable inputs are reported. Reject unexpected non-polygon geometry rather than assuming polygon rules apply.
- **Interior requirement:** for each valid polygon and non-empty point, test `polygon.covers(point)`. This allows a boundary point; if strict interior is required, test `polygon.contains(point)` and investigate failures rather than moving points arbitrarily. Test holes, concavity, and multipart geometries.
- **Centroid meaning:** do not require containment. Compare simple symmetric cases against known coordinates; include a concave or donut example that demonstrates why centroid containment cannot be assumed. Confirm coordinate system and projection.
- **CRS/schema:** verify output CRS, coordinate plausibility, intended layer geometry type, and preservation of attributes/index. After reprojection, verify the resulting point still relates to the source feature using the appropriate tolerance/predicate.
- **Visual review:** overlay a sample including largest, narrowest, highly concave, holed, and multipart polygons. This catches wrong layer/CRS and interpretation issues, but does not replace automated checks.

Expected result for a valid polygon is one point per requested feature with attributes and CRS preserved. Representative points should intersect their input geometry; centroids are geometric centers and can be outside. Different valid representative-point implementations or versions may select different eligible interior points, so do not test exact coordinates unless the algorithm promises deterministic coordinates and the version is fixed.

## Common failures to avoid

- Calling centroid “guaranteed inside,” or calling a representative point the true center.
- Using longitude/latitude degree coordinates for metric interpretation and ignoring warnings; treating coordinate reprojection and CRS assignment as interchangeable.
- Replacing missing/empty or invalid geometries with a point at `(0, 0)`, a bounding-box center, or an unexplained repaired geometry.
- Dropping holes, taking only the largest multipart component, or assuming one point covers every disconnected island.
- Losing feature IDs through explode, resetting/reordering an index, or relying on positional pairing after a spatial join.
- Equating an attribute-weighted mean of sampled locations with a polygon centroid, or presenting it as representative without describing weights and sampling bias.
- Assuming a point-on-surface is a label-placement algorithm or that its location is stable across software versions.

## Evidence and limitations

Official Shapely documentation defines centroid as a geometric center and area-weights multipolygon components; it distinguishes `representative_point` from centroid and describes it as guaranteed within its geometry. Shapely's `point_on_surface` reference states it returns a point intersecting the input and documents an empty result for an empty polygon. GeoPandas' projection guidance notes that all projections distort and suitability depends on the application. These references establish API/method semantics, not correctness for every dataset. No code was independently run against a project dataset, and no label-placement or weighted-center algorithm is prescribed here; those choices require task-specific evidence.

## Decision rules and supporting evidence

### choose-centroid-by-semantics

When: The task asks for the planar geometric center/area-balanced center, and the input consists of valid polygonal geometry in a suitable projected CRS; containment is not required.

Action: Use GeoSeries.centroid only when the geographic task requires planar shape balance, not population location, an accessible site, a label position or guaranteed containment. Establish polygon meaning and downstream use and a suitable projected coordinate model before computing a center; state that it can fall outside a concave polygon and multipart components contribute by area. If the actual requirement is an in-feature location, choose representative_point instead.

Limits: Centroid is not a population or attribute-weighted center, label-optimal anchor, or guaranteed interior point. Polygon holes/concavity may put it outside. Planar result depends on projection and geometry validity.

Check: Use a concave or donut polygon and assert centroid.within(polygon) is not presumed; calculate it and inspect. Confirm projected CRS and manually check simple symmetric polygons have expected center.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.centroid.html)

### interior-point-not-centroid

When: The requirement is one point that lies in the polygonal feature (for example, an in-feature anchor or safe point for joining/visualization), rather than the shape's center of mass.

Action: Use GeoSeries.representative_point() or Shapely geometry.representative_point(); for Shapely 2 functional API use shapely.point_on_surface(geometry), after checking installed version. Treat the result as a point-on-surface, not centroid or label-optimal point.

Limits: The guarantee applies to usable geometries and does not make a representative point statistically representative or equally central across features. Empty, missing, invalid and multipart geometries need explicit handling; a MultiPolygon returns one point, not one per island.

Check: For each non-null, non-empty valid polygon, assert polygon.covers(point) (covers allows boundary points; use within if strictly interior is required). Test a concave polygon, a polygon with a hole, and a multipart feature; check for empty output.

Sources: [The Shapely User Manual — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/manual.html?highlight=Polygon), [Shapely 2.1.1 documentation](https://shapely.readthedocs.io/en/latest/reference/shapely.point_on_surface.html)

### crs-before-planar-center

When: The output's location/center must be meaningful in physical space, or any area-, distance-, or optimization-based method is used; source CRS may be geographic, unknown, or distorted for the area of interest.

Action: Inspect and report the CRS. Select a suitable local projected CRS for local planar methods (area-preserving if area-weighted meaning matters); transform a copy for computation and transform result back only if needed. If CRS is missing, ask/derive it from trustworthy metadata rather than guess. For global/geodesic semantics, use a method designed for that domain instead of assuming a single planar projection is adequate.

Limits: A projected CRS still distorts; there is no universal best projection. Point-on-surface membership is topological and coordinate-invariant under a valid transformation, but centroids and metric measures are projection-dependent. Reprojection changes coordinates, not CRS metadata alone.

Check: Confirm CRS is present and correct, document projected CRS choice and units, compare computed points when reasonable under an alternate suitable projection, and verify round-tripped results are in the intended CRS. Never use set_crs as a substitute for coordinate transformation.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### preserve-input-records

When: Creating a derived point layer from a polygon layer with one output per feature, including rows with missing or unusable geometries.

Action: Compute a point Series positionally from a validated polygon mask, retain the original index and stable feature key, keep input attributes, and create a separate point-geometry layer with the correct CRS. Preserve null output for unusable input unless the task explicitly defines repair. Confirm API behavior in installed GeoPandas/Shapely versions; use vectorized methods when practical.

Limits: Index preservation alone does not protect against changed row order, duplicate-key joins, or changed geometry semantics. The helper only supports Polygon/MultiPolygon valid input and does not repair/reproject. CRS and invalid-input policy are caller responsibilities.

Check: Compare row count, ordered stable IDs, index, attribute values, CRS, and output geometry types before/after construction. Test duplicated indices, null, empty, invalid, and non-polygon records. Re-run after library upgrades.

Sources: [Shapely 2.1.1 documentation](https://shapely.readthedocs.io/en/latest/reference/shapely.point_on_surface.html), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.centroid.html)

### validate-by-method

When: A derived polygon location layer is computed and must be accepted, published, or used for spatial joins, visualization, or analysis.

Action: Apply checks that correspond to the promised semantics: for valid input polygon and point-on-surface result, require input.covers(point); if strict interior is mandatory require contains and handle failures deliberately. For centroids, validate geometric meaning on known/simple cases and do not require containment. In all cases check nonempty point outputs, counts, stable IDs, null cases, CRS, attributes, and visual sample.

Limits: A successful topological predicate does not prove a point is statistically representative, label-optimal, on the desired multipart component, or based on a scientifically suitable CRS. Exact coordinates may vary across methods/versions.

Check: Run deterministic unit cases for a symmetric polygon, concave polygon, holed polygon, multipart polygon, empty/missing/invalid geometry, and non-polygon type; assert both positive guarantees and counterexamples. Inspect representative real features visually and log exclusion/repair counts.

Sources: [Shapely 2.1.1 documentation](https://shapely.readthedocs.io/en/latest/reference/shapely.point_on_surface.html), [The Shapely User Manual — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/manual.html?highlight=Polygon), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.centroid.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Executable check suite is self-authored synthetic fixtures only; no independently supplied reference suite was available.
- Helper was tested with GeoPandas 1.2.0 and Shapely 2.2.0 only; callers must verify behavior for their installed versions and datasets.
- No project data, CRS metadata, target renderer, or weighted/label-placement algorithm was supplied; task-specific projection suitability, output interpretation, and visual quality remain to be assessed.
- A passing structural/package check and synthetic helper test do not establish universal semantic correctness or superiority to an unassisted agent.
