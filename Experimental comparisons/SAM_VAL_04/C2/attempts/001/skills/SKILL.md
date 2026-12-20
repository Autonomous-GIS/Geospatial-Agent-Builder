# Python GIS distance measurement

## Purpose and scope

Use this skill when an agent must measure straight-line/geometric separation from vector data or coordinates in Python, select a suitable distance model, optimize nearest-feature work, and explain and check the result. It covers point-to-point, point-to-geometry, geometry-to-geometry, nearest-feature queries, distance thresholds, and planar buffers.

It does **not** define road/network travel distance, travel time, terrain or least-cost distance, raster cost distance, or flow distance. Those require network, raster, elevation, or domain-specific methods. Do not label straight-line distance as travel distance. The default assumption is 2D data and conventional GIS packages (GeoPandas, Shapely, pyproj); confirm versions and method semantics in the actual environment.

## Geographic relationship defines the distance calculation

**Distance between geometries is not automatically the meaningful separation between geographic entities.** Decide what relationship matters before using a coordinate metric: the separation of a house and flood zone, access from residents to a hospital entrance, separation across a river, length of a route, distance along a coastline or travel across a region. These require different endpoints, barriers or coordinate models.

Specify which feature locations are actual observations and which are proxies: polygon centroids may lie outside a settlement, river centerlines may not represent reachable crossings, and a hospital point may not be its usable entrance. Full-geometry minimum distance becomes zero for touching/intersecting features; this may be mathematically correct but uninformative for service access or hazard processes. Determine whether the task needs centroid, boundary, nearest point, geodesic surface, network impedance, along-feature or physically modeled distance—do not substitute one because it is easier in Shapely.

Derive the coordinate and precision model from geographic extent, needed accuracy and source uncertainty. A local projected CRS may support planar separation, while broad/polar/antimeridian regions require suitable geodesic or region-specific methods. A high precision float is not proof of a geographically precise result. Thresholds and ties must reflect the actual decision and source positional accuracy.

**Record:** real geographic entities, process of interaction, geometry support and representative endpoints, scale/CRS and metric choice, meaningful barriers, threshold/accuracy rationale and unsupported interpretations. Explicitly separate true geometric separation from travel, exposure and reachable service.

## First decide what “distance” means

Ask or infer narrowly from the task, and state the chosen definition:

- **Point to point:** planar straight segment in a projected coordinate plane, or shortest ellipsoidal geodesic between two surface locations.
- **Geometry to geometry:** Shapely/GEOS `distance` is Cartesian minimum separation between the geometries. Intersecting/touching geometries, and points inside polygons, have distance zero. This is not centroid-to-centroid distance, distance to a polygon boundary, distance along a line, or a route.
- **Centroid distance:** explicitly compute centroids only when the task asks for representative centers. Centroids can lie outside concave polygons; `representative_point()` has a different meaning.
- **Line position / path distance:** for distance along a line, use linear referencing in a suitable projected CRS; for travel along roads, use a network/path solver. Hausdorff and Fréchet distances compare shapes by different definitions and are not substitutes for minimum separation.
- **3D:** GeoPandas/Shapely planar measures ignore Z. Do not imply elevation-aware distance.

When the prompt is ambiguous and the distinction can change the answer materially, ask a focused question; if unable, state a bounded assumption rather than silently selecting centroids or routes.

## Choose the metric and CRS

### Projected planar distance

Use Shapely/GeoPandas geometry operations when the task is planar/geometric and all relevant features fit a projection whose distortion is suitable for the area and required precision. GeoPandas distance values are in the CRS's coordinate units; they are not automatically metres. Planar measurements on longitude/latitude coordinates (commonly degrees) are not ground distances. A projection always distorts something; use projection area of use and intended measurement, not just a familiar EPSG code.

For a compact local study, a locally appropriate projected CRS (often a suitable UTM zone) may be practical. For a large region, multiple zones, polar areas, or global extent, evaluate the distortion over the whole area and the measured directions/distances. A single local CRS or `estimate_utm_crs()` is not a universal global solution. If distortion cannot be bounded to the task's tolerance, use geodesic endpoint distances or a specialized method.

### Ellipsoidal point-to-point distance

Use `pyproj.Geod.inv(lon1, lat1, lon2, lat2)` for point endpoints when the intended value is a surface geodesic. `Geod.inv` accepts degrees by default, supports scalar/array inputs, and returns forward azimuth, back azimuth, and distance in metres. Select an ellipsoid consistent with the coordinate datum (e.g. WGS84 only when appropriate). Confirm longitude/latitude ordering and do not feed projected x/y coordinates. A spherical great-circle approximation is not identical to an ellipsoidal geodesic.

This directly addresses point endpoints. It does **not** by itself calculate exact minimum geodesic separation between arbitrary lines or polygons. That problem needs a suitable geodesic geometry method or carefully defined densification/optimization with error analysis. Never pass longitude/latitude geometries to Shapely and assume its Cartesian distance is geodesic.

### CRS validation is not optional

- Inspect each layer's `.crs`; check coordinate bounds, axis units/order, datum, and area of use. Check that two layers share a CRS before applying corresponding geometry operations.
- If correct coordinates lack metadata, use `set_crs()` only to declare the already-known CRS. To change coordinate values, use `to_crs()` (or a pyproj transformer). **Setting a CRS is not transforming coordinates.** Never assign EPSG:4326 merely because numbers resemble longitude/latitude.
- Keep source CRS and transformation in the analysis record. Inspect transformed bounds and a known feature/location. Check the target CRS axis unit before labelling outputs `m`, `km`, or `ft`; convert explicitly once.
- For tabular coordinates, establish whether columns are longitude/latitude or x/y and which datum they represent. GeoPandas `points_from_xy(x, y)` takes x then y; for geographic coordinates this convention is usually longitude then latitude.

## Implementation patterns

### Projected geometry distances

The target CRS below is deliberately a task-specific placeholder: select it for the data extent and accuracy requirement; do not copy an unrelated EPSG code.

```python
# left and right are GeoDataFrames with known, correctly assigned CRSs.
# target_crs is selected for this region and required distortion.
left_m = left.to_crs(target_crs)
right_m = right.to_crs(target_crs)

# Corresponding-row minimum geometry distances; alignment semantics matter.
d = left_m.geometry.distance(right_m.geometry)
```

For two individual geometries, `geom_a.distance(geom_b)` gives the same Cartesian minimum separation. GeoPandas `GeoSeries.distance` is pairwise/alignment-oriented; verify row/index alignment rather than assuming it computes every cross-pair. To compute all-pairs distances deliberately, loop or vectorize by rows/chunks, or use a spatial index to reduce candidates.

A suitable projected distance result is in CRS units. Convert to metres only when the CRS unit is known. For example, do not label feet as metres. Keep raw units and conversion explicit:

```python
# If verified that CRS units are metres:
d_km = d / 1000.0
```

### Ellipsoidal point-to-point distances

```python
from pyproj import Geod

# Assumption: coordinates are geographic lon/lat on WGS84.
geod = Geod(ellps="WGS84")
lon1, lat1 = -73.9857, 40.7484
lon2, lat2 = -0.1276, 51.5072
az12, az21, distance_m = geod.inv(lon1, lat1, lon2, lat2)
```

Replace WGS84 if source datum/ellipsoid calls for another one. For array inputs, pass corresponding arrays in the same order. If using Shapely points in a known geographic CRS, extract `.x` as longitude and `.y` as latitude only after confirming that is the stored coordinate convention.

### Nearest feature and distance-threshold queries

For many-to-many/nearest work, use GeoPandas `sjoin_nearest` or Shapely STRtree/spatial indexing to limit candidate pairs. Use a suitable projected CRS for planar nearest joins. Preserve stable feature IDs, request/store the distance column, and explicitly decide how to handle equal-distance ties (retain every tie, or apply a documented deterministic tie-break rule). A maximum distance is both a semantic cutoff and often a performance aid; do not introduce one just to make the output smaller. Check installed GeoPandas/Shapely versions because APIs and index behavior can differ.

A nearest index is an optimization, not a correction for the wrong CRS or metric. For global geodesic nearest points, do not assume a planar index returns the geodesic nearest feature; use a candidate strategy with a justified bound, then evaluate with the intended metric.

### Buffers and distance bands

A Shapely buffer is a planar operation in the coordinate space. Buffer only in an appropriate projected CRS for ordinary local metric buffers, and specify units. A planar buffer in geographic degrees is not a constant-radius ground buffer. For large extents or geodesic buffer needs, use a geodesic construction or partition/use a justified projection, and validate edge behavior and approximation error. A buffer polygon is an approximation whose segment resolution may affect shape; do not confuse it with exact threshold tests.

## Data and numerical quality

Before calculation, check for missing/empty geometries, invalid geometry, non-finite or out-of-range coordinates, duplicates, and plausible spatial bounds. Decide and record how bad records are handled. Do not silently coerce missing distance to zero. Shapely can produce NaN for empty or missing operands. A valid zero can instead mean coincident points, intersecting geometries, touching boundaries, or a point contained within a polygon.

Consider antimeridian crossings and polar locations for geographic geometry workflows; naive coordinate bounds, planar segments, and a single projection may mislead. Coordinate precision, survey accuracy, datum realization/epoch, and geometry quality limit the meaningful precision of output. Avoid reporting more decimal places than input quality supports. Distances are 2D unless a genuinely 3D method is intentionally selected.

## Common failure modes

- Measuring Euclidean differences in EPSG:4326 and calling them metres/kilometres.
- Confusing `set_crs()` (metadata assignment) with `to_crs()` (coordinate transformation).
- Combining layers in different CRSs, or trusting a CRS label that does not match the coordinates.
- Using one UTM zone for continental/global data without checking the extent and distortion.
- Treating Shapely minimum separation as centroid, boundary, route, or along-line distance.
- Assuming a point inside a polygon has positive distance to that polygon; minimum geometry distance is zero.
- Using `Geod.inv` with x/y, latitude/longitude reversed, projected coordinates, the wrong ellipsoid, or radians when defaults expect degrees.
- Assuming `GeoSeries.distance` performs all-pairs distance or ignores pandas index alignment.
- Dropping nearest ties, self-matches, nulls, or unmatched records without an explicit policy.
- Treating a spatial index as an exact metric operation or treating a planar buffer as geodesic.

### Geographic distance counterexamples

Inspect, where applicable, a polygon centroid far from inhabited land, a river or mountain barrier between two near points, a route crossing a jurisdiction edge and two geometries touching only at a vertex. Check whether a zero geometric distance correctly reflects the scientific relation or merely the chosen representation. Compare planar and independent geodesic estimates when projection distortion matters; if a plausible change of representative point or metric crosses a decision threshold, report the geographic ambiguity rather than increasing numeric precision.

## Verification and expected outcomes

A defensible output should include the metric definition, source and measurement CRS (or ellipsoid), units, transformation, treatment of invalid/missing features, and any tie/cutoff policy. Return distances tied to stable IDs; include nearest feature IDs and tie multiplicity if relevant.

Check correctness with independent, interpretable tests:

1. **Known baseline:** use a short coordinate pair with a known/independently calculated distance, and verify magnitude and units.
2. **Geometry semantics:** hand-check simple point-point and point-line examples; ensure intersecting or contained geometry pairs produce zero under minimum-separation semantics. Compare centroid and minimum distance in an example where they differ.
3. **Invariants:** valid distances are finite and nonnegative; point distance is symmetric; self-distance is zero. Check these only where the method and inputs imply them.
4. **CRS sanity:** verify source/target CRS, bounds, transformed location, axis order and linear units; compare representative planar and ellipsoidal point distances to assess projection error.
5. **Nearest correctness:** brute-force all distances on a small subset and compare IDs/distances with indexed results. Include exact ties, duplicate geometries, self matches, cutoff misses and empty inputs.
6. **Output diagnostics:** count null/empty inputs and missing outputs; inspect minimum, maximum, quantiles and unexpectedly large/small values; check key preservation and one-to-many join behavior.

If checks disagree, investigate CRS, units, geometry meaning, alignment, input data and ties before increasing precision or suppressing exceptions. Explain remaining uncertainty rather than asserting unsupported accuracy.

## Evidence and implementation status

The core semantics here were checked against official GeoPandas projections and nearest-join documentation, Shapely's Cartesian `distance` API, and pyproj `Geod` documentation. The GeoPandas URLs resolve to current documentation that may reflect a newer/development build than a user's installed version; verify signatures and behavior against the runtime version. The API examples were exercised with Python 3.11.17, GeoPandas 1.2.0, Shapely 2.2.0, and pyproj 3.7.2 on synthetic data: projected and geodesic point distances, reverse-direction symmetry, point/line/polygon Cartesian distances, and empty-geometry NaN behavior. This is a small self-check, not an independently supplied suite, a reusable helper test, a benchmark, or validation against a project dataset. No task-specific area, accuracy tolerance, or data was supplied. No claim of survey-grade accuracy or universal semantic correctness is made.

## Decision rules and supporting evidence

### choose_distance_model

When: The task asks for straight-line distance and the input CRS, area of use, scale, and acceptable distortion are known or can be bounded.

Action: Use Shapely/GeoPandas Cartesian geometry distance only after transforming all geometries to an appropriate projected CRS whose linear units and distortion are suitable for the area and purpose. For point-to-point ellipsoidal surface distance, or broad/global work where a single suitable planar CRS is not justified, use pyproj.Geod.inv with the correct ellipsoid and longitude/latitude inputs; do not measure directly in degrees. State that these are surface/geometric distances, not routes, travel times, terrain distance, or 3D distance.

Limits: No projection is distortion-free; a local UTM estimate is only appropriate within its area of use and is not a universal global solution. Geod.inv is for point endpoints, not minimum geodesic separation between arbitrary geometries without additional methodology. Neither method implies survey-grade accuracy beyond input data/datum.

Check: Inspect CRS type, axis units and area of use. Confirm the requested metric matches the method. Compare representative results with a second defensible approach (e.g., Geod.inv for point pairs or a locally appropriate projection) and quantify discrepancies against task tolerance.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [Geod - pyproj 3.7.2 documentation](https://pyproj4.github.io/pyproj/stable/api/geod.html), [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### define_geometry_measure

When: Inputs include non-point geometries, or task wording could mean more than one geometric relation.

Action: First determine whether the geographic question concerns actual site-to-site separation, boundary clearance, people to reachable entrances, along-line process or network-constrained movement. Identify observation support, physically meaningful endpoints, barriers and positional error; only then define the geometry distance. Shapely minimum Cartesian geometry separation is appropriate solely when full-geometry geometric closeness is the intended relationship; touching features legitimately return zero but may not imply access. Choose centroid, representative-point, boundary, Hausdorff/Fréchet, along-line, or network measures only when explicitly intended, and document that definition. For points on an ellipsoid, use endpoint geodesics rather than planar geometry distance in longitude/latitude.

Limits: Minimum separation is not a route, distance between centroids, or distance along a feature. Distances to polygon interiors are zero when the point lies inside; this is not distance to the polygon boundary. Geodesic nearest points on arbitrary lines/polygons require a more specialized method than simply passing lon/lat geometries to Shapely.

Check: Construct a small example where centroid distance and minimum geometry distance differ and confirm the output matches the requested meaning. Include an intersecting pair and an interior-point/polygon case; minimum distance should be zero.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.distance.html)

### validate_crs_and_units

When: Coordinates are loaded, combined from sources, transformed, or used in a measurement; particularly when CRS is missing or output units matter.

Action: Check CRS exists and matches coordinate values; inspect axis order, bounds, units, and datum. If CRS is truly missing but known, set metadata with set_crs; if coordinates need conversion, use to_crs/pyproj transformation, never relabel coordinates as a substitute. For Geod.inv use longitude, latitude in degrees by default, and verify the ellipsoid; projected distances are in the CRS linear units, convert explicitly for reporting.

Limits: Do not infer CRS only from plausible-looking numbers. Do not assume EPSG:4326 coordinate tuple order is universal across APIs; verify the actual geometry convention. A CRS transform changes representation, not data accuracy. Unit conversions must not be applied twice.

Check: Log source and target CRS, transformation, and result units. Verify the transformed bounds and one known location; use a short known baseline or independent calculator to test unit scale. Reject/flag unknown CRS rather than silently assigning one.

Sources: [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Geod - pyproj 3.7.2 documentation](https://pyproj4.github.io/pyproj/stable/api/geod.html)

### scale_nearest_queries

When: A task needs nearest neighbors, distance joins, or many-to-many distances at scale.

Action: Use GeoPandas sjoin_nearest or Shapely STRtree/spatial indexes to generate candidates, then compute and retain exact metric distances using the same suitable CRS and intended geometry definition. Use a documented max_distance only when the task has a meaningful cutoff. Preserve IDs and explicitly resolve or retain equidistant ties; brute-force compare a subset.

Limits: GeoPandas nearest joins are planar and require an appropriate projected CRS for distance work; multiple equidistant matches may be returned. Indexing is a candidate-selection optimization, not a different distance metric. Version-specific API/index predicates and return layouts should be checked in the installed environment.

Check: For a small subset, calculate all pairwise distances and compare nearest IDs/distances against indexed results. Include exact ties, no candidate inside cutoff, self matches, and duplicate geometries.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### validate_distance_outputs

When: A distance computation has completed or results will be delivered/used for a decision.

Action: Check missing/empty geometries and coordinate validity before calculation; report or explicitly exclude failures rather than silently turning them into zero. Assert distances are finite and nonnegative for valid inputs, document NaN/null handling, and check expected magnitude and units. Test symmetry and self-distance zero where the metric implies those invariants; check nearest candidates/ties separately.

Limits: A zero distance can be correct for intersecting geometries or a point inside a polygon. Null and empty inputs may yield NaN; this is not a valid zero. Coordinate precision, geometry validity and datum accuracy bound reliability. GeoPandas/Shapely planar work ignores Z.

Check: Run tests for empty/null geometries, coincident points, intersecting/contained geometries, swapped argument order, duplicate records, and known-distance values. Check count of valid/missing outputs and max/min/quantiles for plausible scale.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.distance.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Conceptual guidance only; no standalone helper function or current executable run_checks suite is included.
- A small set of synthetic API examples was manually exercised with Python 3.11.17, GeoPandas 1.2.0, Shapely 2.2.0, and pyproj 3.7.2; this is not an independent reference suite or benchmark.
- No user dataset, accuracy tolerance, region of interest, datum realization/epoch, or production task was supplied, so projection choice and achievable accuracy remain task-specific.
- Arbitrary-geometry ellipsoidal minimum distances, network/raster/terrain distances, and geodesic buffers require specialized methods beyond the core guidance.
