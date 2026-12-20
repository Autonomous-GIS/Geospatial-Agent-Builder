# Python GIS: representative locations for polygons

## Purpose and scope

Use this guide when a GIS task needs one or more point locations derived from polygon features. “Representative” is ambiguous: a geometric center, a point safely on the polygon, a useful label anchor, and a real-world/semantic location are different products. Decide what the point is meant to represent before choosing an algorithm. If the objective is unclear, state a bounded assumption (often “one point lying in each polygon”) and expose the alternative rather than silently calling an interior point a centroid.

This is planar geometry guidance for Shapely/GeoPandas. It does not select a population/accessibility center or guarantee a good-looking map label in context.

## GIScience-first validation: representative of what?

**A polygon's geometric center is not necessarily a geographically representative place.** Before selecting or validating a point, identify the entity, meaning of its boundary, internal distribution, and downstream decision. The validation standard must follow that geographic meaning rather than the convenience of a geometry function.

Use this reasoning path:

1. **Identify the geographic object.** Is the polygon an administrative zone, irregular natural habitat, lake, parcel, service area, or multipart region? Are its boundaries legally fixed, approximate, dynamic, or an artifact of sampling/aggregation? Do people or phenomena occupy its full area?
2. **Define the intended representative meaning.** Distinguish geometric mass center, guaranteed on-feature location, visually legible label anchor, inhabited/population center, network-accessible meeting location, or position of a real facility. These are different scientific constructs.
3. **Choose method and support.** Use centroid for a geometrical area-weighted coordinate, point-on-surface for feature-presence constraints, MIC for geometric clearance, or an explicit population/network/authoritative-location model for a human or functional representative. Do not use one algorithm's output to claim another construct.
4. **Examine geographic counterexamples.** Test narrow or concave features, holes, disconnected islands, uninhabited parts, waterways, and administrative zones dominated by a small inhabited area. A mathematically correct centroid can land in a lake or across a gap, while an interior point can be socially meaningless.
5. **Consider spatial scale and uncertainty.** Check projection and unit suitability for area/distance operations; recognize that polygon boundaries and aggregation support may affect results (MAUP). If the location will represent population or access, validate against supporting human-geographic data rather than polygon shape alone.
6. **Interpret and disclose.** State exactly which geometric or geographical property was optimized, whether point containment was required, how multipart features were handled, and what the point cannot represent.

**Decision record:** polygon semantics, point's proposed geographic role, chosen algorithm or data source, CRS and scale, geographic counterexamples inspected, and known representativeness limits. Never call a point 'representative of residents' unless such representation was actually modeled.

## Choose the method by objective

| Need | Method | What it means / tradeoff |
|---|---|---|
| Geometric center of mass | Centroid: `geom.centroid`, `shapely.centroid(geom)`, or `gdf.geometry.centroid` | Area-weighted for polygonal geometry; useful for geometric summaries and some analyses. It can lie outside a concave polygon or inside a hole. In a MultiPolygon, the overall centroid is weighted across components and may lie between disconnected parts. |
| A point on/in the polygon, cheaply | Shapely `point_on_surface(geom)` or GeoPandas `gdf.geometry.representative_point()` | Returns a point intersecting the geometry. Choose when containment/presence matters more than centrality. It is not necessarily near the visual center, maximally far from borders, or semantically representative; for multipart input it can choose one component. |
| Compact label anchor / point far from boundary | Pole of inaccessibility, via maximum inscribed circle (MIC) | The MIC center maximizes distance from the polygon boundary, approximately, and is often a better label anchor than centroid. Its metric is polygon shape, not population or access. It is not automatically collision-free or optimal at a particular map scale. |
| Population, access, facility, administrative, or known site | Use task-specific data and an explicit model | None of the geometric methods above can infer a semantic location. Use weighted points/raster data, network distance, authoritative site data, or a stated domain rule as appropriate. |

Shapely `maximum_inscribed_circle` is documented from Shapely 2.1.0. It returns a **two-point LineString**: first coordinate is the circle center, second is a point on its boundary. Do not treat the returned geometry itself as a Point. The algorithm's tolerance controls its search accuracy and is in the geometry coordinate units. Older installations may offer `shapely.ops.polylabel` for a polygon, but check that installed API/version and its supported geometry types rather than assuming the MIC API is available.

## Preconditions and assumptions

1. **Understand the CRS.** Shapely operates on planar x/y coordinates and has no CRS metadata. GeoPandas carries CRS metadata; inspect `.crs`. A longitude/latitude centroid is a planar coordinate result in degrees, not a geodesic/ground center; MIC distance and tolerance are likewise in coordinate units. For meaningful distance or label-clearance calculations, project to an appropriate local projected CRS with suitable units, calculate there, and transform the resulting point back only if the output needs the original CRS. Pick the projection for the area of interest and purpose; do not use a generic projection blindly.
2. **Watch projection edge cases.** GeoPandas `to_crs` transforms vertices and treats segments as straight in the source projection, not geodesics. Dateline/projection-boundary-crossing geometries can behave undesirably. Handle antimeridian/global data deliberately; inspect transformed geometry and do not assume projection repairs topology.
3. **Inspect geometry before computing.** Check missing, empty, geometry type, and validity. Do not silently repair invalid polygons. `make_valid` may return multipart or non-polygonal results, and its result depends on the interpretation of rings; inspect type, component count, and area against the intended feature. Preserve original geometry and record any repair.
4. **Decide how multipart features are treated.** One point per input MultiPolygon means one location for all components (and a centroid can lie in the gap); if the task instead wants one point per island/component, explode deliberately and preserve parent IDs. Point-on-surface may land on just one component. Holes are excluded area and must be treated as such in containment tests.
5. **Respect precision and output semantics.** Coordinates may round when exported. Validate after serialization if precision changes could move a point across a narrow boundary. Keep source feature ID/index and original CRS alongside result; define how empty or invalid rows are represented rather than dropping them invisibly.

## Implementation pattern

A small explicit Shapely helper is supplied beside this guide as [`representative_locations.py`](representative_locations.py). It accepts only Polygon/MultiPolygon; returns `None` for missing/empty geometries; rejects invalid and non-polygonal inputs rather than silently changing them; and supports `centroid`, `interior`, and `pole`. The pole option requires Shapely 2.1+ and returns the MIC center as a Point. The helper intentionally does not infer CRS or repair geometry: the caller must make those decisions.

Example for a single geometry:

```python
from representative_locations import representative_location

point = representative_location(poly, method="interior")  # guaranteed to intersect valid input
center = representative_location(poly, method="centroid")
label_anchor = representative_location(poly, method="pole", tolerance=2.0)  # 2 CRS units
```

For GeoPandas batches, preserve row association and CRS:

```python
import geopandas as gpd

# `polygons` must have a known CRS; choose/transform to a suitable projected CRS
# first when distance-based label placement or ground-scale interpretation matters.
source = polygons.copy()
source["rep_point"] = source.geometry.representative_point()  # interior point
points = gpd.GeoDataFrame(
    source.drop(columns=source.geometry.name),
    geometry=source["rep_point"],
    crs=source.crs,
)
```

For centroid instead use `source.geometry.centroid`. For MIC, iterate/vectorize according to the installed Shapely API and extract the first coordinate of each returned line; retain the second coordinate or full line only if the radius is useful for diagnostics. Check version and tolerance explicitly. For null/empty rows, batch operations may return empty/missing geometries; define an explicit policy and preserve row counts/IDs.

### Geographic meaning checks in addition to geometry checks

For a geometric centroid, verify the calculation but do not incorrectly fail it for lying outside a concave polygon. For a label anchor, inspect its location relative to holes, narrow sections, component choice, nearby labels and actual display scale. For an administrative area's 'community center', test whether it is supported by population, settlement or travel-network evidence; an interior point is insufficient. For ecological and hydrological polygons, check whether the selected point is in the relevant physical subarea rather than merely inside the polygon boundary.

Inspect cases spanning polygon size, shape, multipart structure and geographic context. If a point falls on a river, uninhabited mountain, excluded hole, or disconnected component, diagnose whether the requested goal is geometric or semantic before changing methods. Only move it based on a defensible alternate model or input evidence; do not snap it to a convenient road and silently label it a centroid.

**Recovery:** revise the *point definition* or the underlying geography, recompute, verify the correct geometric predicate and any human/physical support requirement, then document the changed interpretation. Passing `covers` alone validates membership, not representativeness.

## Verification: test the claim, not just successful execution

- Check output geometry type is Point for every nonempty polygon row; expected cardinality is one location per feature unless the task explicitly requests one per part. Confirm IDs/index alignment and CRS.
- For an interior-location requirement, test `polygon.covers(point)` (or `intersects` if boundary contact is acceptable). `covers` includes boundary points; `contains` generally excludes them. Test against the exact polygon used to compute the result, including holes. If a point must be strictly in the interior, additionally test `polygon.contains(point)` and decide what to do if it fails.
- Do **not** require centroid to be covered: an outside centroid can be a correct center of mass. Instead demonstrate the intended calculation and use concave and holed counterexamples to ensure the workflow does not confuse centroid with interior point.
- For MIC, test center coverage, inspect distance to boundary / returned radius, report tolerance and CRS units, and check that accuracy is suitable for the feature scale. It optimizes boundary clearance, not label collisions, readability, or semantic importance.
- Test missing and empty geometry, invalid bow-tie polygon, Polygon, MultiPolygon, concavity, a polygon with a hole, and any projection-boundary or narrow-feature cases relevant to the dataset. Check behavior after export/reload if precision or CRS transformations are involved.
- Visualize a sample with polygon outlines, holes, component boundaries, and output points. A plot is a diagnostic, not a substitute for CRS and topological checks.

### Common mistakes and expected corrections

- **Mistake:** “centroid is always inside.” **Correction:** test `covers`; use point-on-surface when occupancy is the requirement.
- **Mistake:** “representative point means center.” **Correction:** it promises intersection/presence, not centrality; choose MIC for boundary clearance.
- **Mistake:** using MIC in degrees and interpreting tolerance as metres. **Correction:** project appropriately and document units.
- **Mistake:** taking MIC result as Point. **Correction:** it is a two-point line; take its first point as center.
- **Mistake:** silently buffering/repairing self-crossings or splitting multipart areas. **Correction:** decide repair/component semantics, inspect changes, and preserve traceability.
- **Mistake:** checking `contains` when boundary contact is acceptable (or only checking `intersects` when strict interior is required). **Correction:** choose the predicate to match task semantics.
- **Mistake:** assuming an interior geometric point is a population, town center, access point, or best map label. **Correction:** explain limitations and use domain data/model when that meaning matters.

## Geographic representativeness acceptance criteria

A centroid, point-on-surface and pole of inaccessibility answer different geometric questions, and none alone establishes a place that represents residents, service access or a physical process. Validate the chosen point against the *intended geographic role*: geometry and boundaries for an interior marker, map clearance and feature shape for a label anchor, or population/network/authoritative site information for a functional center. Inspect multipart polygons, holes, narrow features, nonresidential regions and population concentrated away from the geometric center. Test coordinate reference and distance units at the intended scale. If no external evidence supports a semantic location, label the result as a geometric construction and state its limitations rather than presenting it as an inhabited or accessible center.

## What has been checked

The helper was executed locally with Shapely 2.2.0 against self-authored cases: concave L polygon and polygon with a hole (centroid falls outside while interior/MIC center are covered), multipart polygon, empty/missing input, invalid bow-tie rejection, and wrong geometry-type rejection. These checks support the implementation behavior in that environment; they are not an independently supplied benchmark, a cross-version test, or a proof of semantic correctness. GeoPandas batch construction, CRS selection, and export round-trips are examples/guidance and were not executed here. Consult the installed-version documentation before adapting APIs.

## Decision rules and supporting evidence

### choose_geometric_method

When: When a polygon location is requested but the task does not specify a semantic target, or specifies geometric center, interior point, or label anchor.

Action: Do not call all outputs a centroid. Choose centroid for geometric center of mass; point_on_surface/representative_point for a point that intersects/occupies the polygon; maximum inscribed circle center (pole of inaccessibility) for a compact label anchor. For multipart geometries, centroid is area-weighted across parts; interior point can lie in any component; the pole maximizes distance from boundary, not population or accessibility.

Limits: Centroid is not guaranteed to lie inside a concave polygon or outside holes. A representative point is not necessarily central or stable between versions. MIC is approximate to tolerance and is a planar shape criterion. None of these provides a semantic/economic/accessibility center.

Check: Confirm method semantics match the task, then test the point against source geometry (covers for interior/contact), compare centroid containment on concave/holed counterexamples, and for MIC inspect its radius/clearance and tolerance in projected units.

Sources: [https://shapely.readthedocs.io/en/stable/reference/shapely.centroid.html](https://shapely.readthedocs.io/en/stable/reference/shapely.centroid.html), [https://shapely.readthedocs.io/en/stable/reference/shapely.point_on_surface.html](https://shapely.readthedocs.io/en/stable/reference/shapely.point_on_surface.html), [https://shapely.readthedocs.io/en/stable/reference/shapely.maximum_inscribed_circle.html](https://shapely.readthedocs.io/en/stable/reference/shapely.maximum_inscribed_circle.html)

### preflight_polygon_geometry

When: Before representative-location computations, particularly for untrusted, geographic, invalid, empty, multipart, or repaired inputs.

Action: Check CRS metadata, geometry type, emptiness, and validity. Keep original geometries. For invalid polygons, decide repair semantics explicitly (for example shapely.make_valid), then inspect repaired geometry type, component count, area, and whether meaning changed; do not silently buffer(0) or assume a repair preserves intended boundaries. Use a suitable local projected CRS for distance/tolerance-based label-point calculations; transform results back only after computation if output CRS requires it.

Limits: Shapely operates on planar coordinates and cannot infer a GeoDataFrame CRS. Coordinates in degrees make Euclidean area/distance and MIC tolerance unsuitable as ground distances. Reprojection transforms vertices and treats segments as straight lines in source projection; dateline/projection-boundary cases need special handling. Repair may return non-polygonal or multipart results.

Check: Confirm a known/declared CRS, validate before and after any repair, inspect output geometry type and area/component changes, and test output in original source CRS using covers/intersects. For geographic or dateline-spanning data, check the chosen projection and transformed shape visually or against authoritative geodesic expectations.

Sources: [https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html), [https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html), [https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.to_crs.html](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.to_crs.html)

### implementation_validation

When: When implementing a batch or single representative point using Shapely/GeoPandas, or when reporting output correctness.

Action: For GeoPandas, use `gdf.geometry.centroid` for centroid and `.representative_point()` for a cheap intersecting point; keep the feature index/ID and construct a new GeoDataFrame with the same CRS. For Shapely 2.1+, `shapely.maximum_inscribed_circle(poly, tolerance=...)` returns a two-point LineString, so take its first coordinate/point as MIC center (not the LineString as a point). Explicitly handle null/empty and invalid geometries and enforce output one point per source feature if that is the intended cardinality.

Limits: API availability differs by Shapely/GEOS versions: maximum_inscribed_circle is documented as added in Shapely 2.1.0; avoid assuming it exists in older installs. Geometry operations are planar. Do not silently skip rows, repair invalid data, or convert multipart input into independent output rows unless requested.

Check: Check output type, row count and feature IDs; verify expected point geometry and `polygon.covers(point)` (or `intersects` for boundary allowed) against the exact geometry used. For MIC verify it is the first point of the returned line, report tolerance/CRS units, and test `covers` and distance to boundary.

Sources: [https://shapely.readthedocs.io/en/stable/reference/shapely.maximum_inscribed_circle.html](https://shapely.readthedocs.io/en/stable/reference/shapely.maximum_inscribed_circle.html), [https://shapely.readthedocs.io/en/stable/reference/shapely.maximum_inscribed_circle.html](https://shapely.readthedocs.io/en/stable/reference/shapely.maximum_inscribed_circle.html), [https://shapely.readthedocs.io/en/stable/reference/shapely.centroid.html](https://shapely.readthedocs.io/en/stable/reference/shapely.centroid.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Only self-authored executable checks were available; no independently supplied reference suite or unseen-task comparison was performed.
- Helper was executed under Shapely 2.2.0 only; compatibility across older Shapely/GEOS and GeoPandas versions is not established.
- GeoPandas batch example, CRS selection, projection edge cases, and export/reload behavior were not executed against real data.
- Geometric methods do not establish semantic representativeness, population centers, accessibility, or cartographic label quality.
