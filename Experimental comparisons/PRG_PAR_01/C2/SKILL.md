# Python GIS proximity programming

## Purpose and scope

Use this skill to solve proximity tasks in Python without silently changing what “near” means. It covers vector distances/nearest joins, buffers and radius membership, ellipsoidal point-to-point distance, and raster proximity. It does **not** turn straight-line distance into travel distance: network routing, travel time, least-cost paths, 3D distance, and domain-specific accuracy require additional models and evidence. No dataset schema or accuracy tolerance is assumed.

Common stack: GeoPandas + Shapely/GEOS for vector geometry; pyproj for CRS and geodesic operations; GDAL/Rasterio for rasters; NumPy/SciPy where suitable. Confirm installed versions and API behavior before relying on options; snippets below illustrate common current interfaces rather than guarantee every environment.

### Ask how the geographic phenomenon moves or interacts

**Proximity is a scientific model of relationship before it is an algorithmic distance calculation.** Distinguish free-space physical separation, network-constrained travel, hydrological or ecological connectivity, and distance from/within a real-world object. Before choosing metric or optimization parameters, describe what geographic process makes two places "near" and at what scale.

A straight-line distance between building footprints answers a different question from walking time between public entrances. A planar buffer around a road centerline can describe a specified Euclidean zone of influence but is not necessarily an accessible service area, acoustic footprint, flood extent or legal right-of-way. Administrative and ecological boundaries can mediate interaction even when coordinate separation is small. Use the geometry and impedance model justified by the process, not an index's most convenient primitive.

**Parameter decision record:** object definition (boundary, centroid, entrance, address or raster cell), actual spatial relationship, distance or travel units, study extent, projection/geodesic selection, barrier/network assumptions, radius or cutoff source, tie/boundary policy and dominant sources of uncertainty. If the process is unknown, state that the resulting geometry is a *planar or geodesic proximity description*, not a claim about real-world movement.

## Make the consequential choices first

1. **Choose the metric.** Is the question minimum straight-line distance between whole geometries, distance from a specified anchor (centroid/point), an ellipsoidal point-to-point distance, membership within a radius, cell-to-cell raster distance, or network/cost distance? A polygon's minimum distance to another polygon is not its centroid distance. Intersecting geometries have zero distance. A nearest feature is not necessarily the nearest point of interest by travel time.
2. **Choose the coordinate model and units.** Most Shapely and GeoPandas geometry operations are planar Cartesian 2D. Longitude/latitude values are angular; their Euclidean difference is not a ground distance in meters. Use a suitable projected CRS for local planar work, with linear units and acceptable distortion for the area and scale. For global or explicitly ellipsoidal point-to-point distances, use a geodesic method. A projected CRS is not automatically meters or distortion-free.
3. **Specify geometry and tie behavior.** State whether measuring whole shapes or anchors; whether all equal nearest features should be returned; how to handle missing, empty, invalid geometries and no match inside a limit; and whether intersecting features count as nearest. Do not let index order accidentally decide a tie.
4. **Fit method to scale and output.** Use high-level spatial joins for typical vector nearest joins, spatial indexes for candidate search at scale, and raster algorithms for cell-valued surfaces. An index is an accelerator, not a different distance definition.

## CRS and data checks before computation

- Inspect `.crs`, coordinate ranges, geometry types, and active geometry columns for **each** layer. CRS metadata must be known, and source CRS definitions must be correct. Check whether coordinates look plausible for that CRS.
- Use `to_crs(...)` to transform coordinates. Use `set_crs(...)` only to attach a known CRS to coordinates that are currently unlabelled; it does not reproject coordinates. Never “fix” degrees-versus-meters by relabelling coordinates.
- For compact local extents, `gdf.estimate_utm_crs()` can suggest a working CRS, but judge area of use and distortion; do not use it blindly for multi-zone, polar, or global data. Consult CRS axis units; scale or convert output units explicitly when needed.
- Reproject both vector layers to the same analysis CRS before planar distance/join. For rasters, honor the raster's CRS, affine transform, pixel dimensions, and NoData mask; align/resample only when the analysis calls for it, and disclose resampling.
- Check null/empty geometries and validity. Repair only with a deliberate, documented method, then compare changed geometries and feature counts. Preserve stable source IDs before joins/explodes; GeoDataFrame indices are not guaranteed unique identifiers.

### Decide model fidelity before computational acceleration

An R-tree or STRtree shortens candidate search but cannot determine whether Euclidean distance is substantively right. An exact geometric nearest neighbor may be the wrong destination when one feature is closed, unreachable, across a river, or represented by an arbitrary polygon edge rather than its usable entrance. If a buffer or nearest join is requested for access, specify that it approximates access unless route impedance is modeled.

Select projection/ellipsoid using geographic extent and distortion tolerance, not solely computational convenience. For multi-zone or global features, determine whether the planar approximation remains adequate. Consider directional and time-dependent travel when the user's task involves people, goods or services. Only after the relationship and accepted error are established should the agent choose index settings, batching, vectorization or raster resolution. Preserve the same defined relationship when optimizing.

## Method selection and implementation

### A. Planar feature-to-feature distance or nearest join

For one-to-one aligned geometry series, Shapely/GeoPandas `.distance()` returns the minimum planar separation between each pair of geometries (not a centroid distance). For many-to-many “nearest feature for each left row”, use a spatial join:

```python
# left and right are GeoDataFrames with known CRS and appropriate projected CRS.
# Transform both to an explicitly selected analysis CRS before this call.
nearest = left.sjoin_nearest(
    right,
    how="left",
    distance_col="distance_crs_units",
    # max_distance=search_limit_in_crs_units,  # optional; justified by task
)
```

Interpret the distance in the CRS units, not automatically meters. A left join keeps left records with no qualifying match and represents unmatched right-side attributes/distance as missing; verify exact behavior for the installed version. Equidistant nearest or intersected matches can produce multiple output rows per left feature. `max_distance` limits candidates and can improve speed, but changes which records match; do not invent a cutoff merely for performance. If exactly one result is required, apply a transparent, stable tie-break rule (for example, minimum distance then stable right-side ID), retaining tie diagnostics when the choice matters.

For small aligned sets:

```python
# left_m and right_m have matching CRS, row alignment, projected linear units.
d = left_m.geometry.distance(right_m.geometry)
```

Do not use this paired operation as an all-pairs search: it compares by aligned row/index semantics. Use a join or index for spatial matching.

### B. Point-to-point ellipsoidal distance

When inputs are point longitudes/latitudes and the desired metric is ellipsoidal geodesic distance, use `pyproj.Geod` (coordinate order is longitude, latitude):

```python
from pyproj import Geod
geod = Geod(ellps="WGS84")
az12, az21, distance_m = geod.inv(lon1, lat1, lon2, lat2)
```

Distances are meters for the usual degree inputs. Confirm the ellipsoid and axis order. `Geod.inv` solves point-to-point inverse geodesics; it is not by itself a minimum geodesic distance between arbitrary polygon or line boundaries. For many point pairs, vectorized/list inputs are supported, but confirm shape and broadcasting in the installed pyproj API.

### C. Buffers and radius membership

Use `geometry.buffer(radius)` only when the intended operation is a planar geometric buffer in the analysis CRS units. For a point and a radius this approximates a circle with a polygon; segment resolution controls boundary approximation. For “find features within radius,” use a distance predicate/query or buffer-plus-intersection as appropriate, then check exact distances for candidates. Spatial-index bounding-box results alone are not exact distance results. Buffering a line or polygon expands the full geometry, not its centroid. A buffer is not a road catchment, travel-time isochrone, or cost surface.

### D. Spatial indexes and scale

GeoPandas spatial indexes and Shapely `STRtree` index geometry bounding boxes. Use them to reduce candidate comparisons; refine candidates using exact geometry distance/predicate. Keep returned tree positions aligned to the exact geometry sequence used to build the tree, then map positions back to stable IDs. Shapely 2.x APIs differ from older STRtree/GeoPandas versions. Shapely STRtree nearest search is 2D, ignores Z, and a single-nearest API may return only one of multiple ties with visit-order-dependent behavior; request all ties where supported or find and resolve ties explicitly. Large multipart geometries with loose bounding boxes can reduce index efficiency; measure performance rather than presuming an index helps.

### E. Raster proximity

Use GDAL proximity (or an equivalent raster method) when the question is distance from each raster cell to cells matching target values. Specify target values, output type, NoData, maximum distance, and distance units (`PIXEL` versus `GEO`) explicitly. GDAL defines proximity from pixel center to nearest target pixel center; this is not automatically distance to a vector boundary. Pixel-unit distances do not represent physical distances. In georeferenced units, inspect CRS units and grid geometry; unequal pixel sizes/rotation mean a simple pixel-step interpretation may be wrong for the desired metric. Preserve/check the output transform, CRS, resolution, extent, and NoData. For categorical vector-to-raster workflows, rasterization rules (pixel-center versus all-touched) and grid resolution affect which cells become targets.

## Expected outcomes

- Planar nearest/distance results should be nonnegative in analysis CRS units, with zero for intersecting/touching geometries and missing matches where no candidate qualifies under a cutoff/left-join policy.
- A nearest join can increase row count because of ties; do not assume one output row per left input. Validate how duplicates and unmatched records are represented.
- Buffers should have the source CRS and projected coordinate-unit radius, with expected geometry type and plausible extent. Curved boundaries are polygonal approximations.
- Geodesic point distances should be finite nonnegative meters for valid coordinates and selected ellipsoid.
- Raster distance surfaces should have meaningful target-zero cells, expected units, nodata behavior, transform and dimensions. Their precision is bounded by cell representation/resolution and the algorithm's cell-center semantics.

### Geographic counterexamples and recovery

Test a nearby pair with a physical barrier, a point just outside a declared radius, an intersecting polygon whose centroid is distant, and a cross-boundary candidate if these situations are relevant to the problem. Inspect whether the computed measure fits the geographic interpretation, not just whether it matches a known numeric solution.

If results are implausible, diagnose in this order: **object and observation meaning → CRS/units and projection extent → geometric support or network connectivity → distance/cutoff assumptions → join/index implementation**. For instance, a zero polygon distance may be geometrically correct even when no accessible entrance exists; do not fix it by arbitrarily moving features. A straight-line hotspot near a facility may disappear under realistic travel impedance; explain the barrier or routing mechanism. Report which conclusions depend on simplified distance assumptions.

## Verification: test the result, not just that code ran

1. **Independent small reference:** select sample features and calculate exact pairwise Shapely distances by brute force in the same projected CRS; compare chosen IDs and distances with index/join output. For geodesics, verify a known point pair independently using the same ellipsoid. Avoid comparing different metrics as if they should agree exactly.
2. **Adversarial geometries:** test a point inside a polygon (distance zero), intersecting/touching shapes, a long polygon whose boundary is close but centroid far away, equal-distance candidates, empty/null geometry, and no candidate inside `max_distance`. Check IDs, tie row counts, zero distances and null policy.
3. **Units and CRS:** assert the analysis CRS is present and appropriate, confirm CRS axis units and distance-column units, check coordinate ranges, and sanity-check one known/estimated baseline distance. Catch implausible degree-valued distances or factors of 1,000/feet-versus-meters.
4. **Cardinality and integrity:** retain stable input IDs; verify all expected left IDs appear for a left join, duplicates are explained by ties, no unexpected right IDs appear, and output distances recompute from matched geometries within a task-appropriate tolerance.
5. **Raster checks:** inspect CRS, transform, pixel dimensions, dtype, NoData, target-cell values and bounds. Hand-calculate horizontal/vertical/diagonal offsets in a tiny grid; test the edge of the requested maximum distance and verify whether beyond-range cells are nodata or another chosen sentinel.
6. **Visual sanity:** map a sample of inputs, selected neighbors, shortest connecting segments, and buffers in the same CRS. Visual checks expose swapped layers/CRS and implausible joins but do not replace numerical assertions.

Do not choose a universal tolerance. Derive tolerance from CRS distortion, raster resolution, source accuracy, geometry precision and application requirements. Record method/metric, analysis CRS and units, library versions, tie/no-match handling, cutoff and relevant accuracy assumptions in the result metadata or explanation.

## Common failure modes

- **Degrees mistaken for meters:** transform correctly or use geodesic method; never multiply angular coordinates by a constant to “convert” them.
- **CRS label changed instead of coordinates:** `set_crs` is metadata assignment; use `to_crs` for reprojection.
- **Centroid used unintentionally:** nearest boundary and nearest centroid answer different questions, especially for large/multipart polygons.
- **Assuming nearest means unique:** ties and intersections can yield multiple rows; STRtree single results can be nondeterministic. Preserve ties or apply a documented tie-break.
- **Ignoring Z:** Shapely/GeoPandas planar operations and STRtree searches ignore height. Use a suitable 3D model if elevation is material.
- **Treating an index query as exact:** bounding boxes are candidate filters; perform exact geometry distance/predicate refinement.
- **Unexamined nulls, invalids, or IDs:** geometry operations may error, skip or propagate missing data; joins can duplicate rows, and dataframe indices may be nonunique. Diagnose and retain stable keys.
- **Misreading raster distances:** default pixel units, NoData, target-value selection, pixel-center semantics and grid resolution can change interpretation. Set and inspect options.
- **Calling a straight-line buffer a route/coverage answer:** select network or cost-distance methods when barriers, roads, speed or travel cost matter.

## Evidence and validation status

The guidance is grounded in inspected official GeoPandas API/projection documentation, Shapely 2.0.4 STRtree documentation, pyproj 3.7.2 Geod documentation, and GDAL 3.10 proximity documentation. Their exact behaviors are version-scoped; consult the installed versions for later/older API differences. The decision rules link to the relevant source passages. This build has not run independent benchmark cases; recommendations for outcome checks are procedures for the future agent, not a claim that a dataset or helper was validated.

## Decision rules and supporting evidence

### metric_select

When: Before implementing any proximity request, identify whether output means straight-line vector distance, geodesic distance, a raster distance surface, buffered membership, or constrained network/cost distance.

Action: Match method to meaning: use Shapely/GeoPandas geometry distance or nearest join for planar straight-line geometry distance; pyproj.Geod.inv for point-to-point ellipsoidal geodesic distance; GDAL proximity for raster-to-raster-cell proximity; network/cost distance requires a routing or cost-surface model, not a planar nearest operation. Explicitly distinguish intersecting geometries (distance zero) from point/centroid-based distances.

Limits: Geod.inv directly measures point-to-point geodesic distance, not the minimum geodesic distance between arbitrary polygon or line boundaries without an additional method. GDAL proximity describes cell-center to target cell-center distance, not automatically vector-boundary distance. None of these imply road/network travel.

Check: For representative cases, compare the result to a calculation of the same metric (not a different one); include an intersecting geometry with expected zero, a known geodesic point pair, or hand-calculated pixel offsets. State metric, units, and whether distance is unconstrained.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [Geod - pyproj 3.7.2 documentation](https://pyproj4.github.io/pyproj/stable/api/geod.html), [gdal_proximity — GDAL documentation](https://gdal.org/en/release-3.10/programs/gdal_proximity.html)

### crs_units

When: Any planar distance or buffer is requested, or rasters/vector layers are combined for metric analysis.

Action: Inspect CRS metadata and coordinate ranges; transform coordinates to a suitable local/project-specific projected CRS with linear units appropriate to the requested distance. Use to_crs for coordinate transformation; use set_crs only to assign known missing metadata, never to convert coordinates. For broad/global extents or when geodesic truth is required, use an explicit ellipsoidal method or split/model area appropriately rather than relying on an unsuitable local projection.

Limits: A projected CRS is not automatically distortion-free or in meters. Select based on area of use, scale, and required accuracy; estimate_utm_crs is a convenience for suitable local extents, not a universal solution. Never use planar coordinates in longitude/latitude as meter distances.

Check: Check that both data layers have known compatible CRS before overlay/join; inspect CRS axis units and expected coordinate ranges; after transformation, compare a known baseline distance and ensure output units match the parameter units.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [https://geopandas.org/en/stable/docs/user_guide/projections.html](https://geopandas.org/en/stable/docs/user_guide/projections.html), [https://geopandas.org/en/stable/docs/user_guide/projections.html](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### geometry_semantics

When: Selecting nearest candidates, generating buffers, or reporting feature distances where input geometries are not necessarily points.

Action: Define whether the requested reference is the entire geometry (minimum geometry-to-geometry distance), centroid, interior representative point, or another anchor. For full geometry distance use geom.distance(target); use centroid/representative_point only when that anchor is the actual question. Use GeoPandas sjoin_nearest for nearest-feature joins and retain all equidistant matches when ambiguity matters. Specify no-match behavior for max-distance limits, handle null/empty/invalid geometries deliberately, and make tie resolution deterministic only with a documented secondary key.

Limits: Planar Shapely/GeoPandas geometry operations are 2D; Z does not affect distance. Nearest can be zero for intersecting geometries, so a nearest join may return overlapping features. A point buffer approximates a circle as a polygon, with tessellation-dependent boundary error; buffer membership is not equivalent to network reachability.

Check: Test geometries with distant centroids but nearby boundaries, overlapping/intersecting features, equal-distance ties, an empty or null geometry, and a query with no feature inside the maximum distance. Confirm feature IDs, row multiplicity, distance zero and explicit no-match handling.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [STRTree — Shapely 2.0.4 documentation](https://shapely.readthedocs.io/en/2.0.4/strtree.html)

### method_verify

When: Choosing a scalable implementation, setting a search radius, creating a raster distance product, or preparing a result for handoff.

Action: For moderate vector nearest joins use GeoPandas sjoin_nearest with distance_col and a suitable max_distance when scientifically justified; max_distance can prune search but changes unmatched behavior. For custom/high-volume vector workflows use a spatial index (GeoPandas spatial index or Shapely STRtree) for candidate search and exact geometry distance for final selection; preserve source indices/IDs, and do not assume a single returned tree neighbor resolves ties deterministically. For raster proximity choose target pixel values explicitly, select PIXEL versus GEO units, set meaningful nodata/max-distance behavior, and preserve/check transform, resolution and CRS. Report method, units, limits, no-match/tie handling, versions and output metadata.

Limits: Spatial indexes accelerate candidate search but do not define a new distance metric. GEO raster units mean georeferenced coordinate units; for rotated/sheared grids or unequal pixel dimensions, verify how the selected tool computes distances and whether that matches intended metric. Rasterization and grid resolution impose sampling error; do not treat cell-based output as exact vector-boundary distance.

Check: Check the selected API version and exact option semantics; compare a small sample against brute-force exact distances; assert output row counts and source-ID integrity, tie/no-match behavior, units, nodata, CRS/transform and expected bounds. For rasters, manually calculate a horizontal, vertical and diagonal known-cell offset.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [STRTree — Shapely 2.0.4 documentation](https://shapely.readthedocs.io/en/2.0.4/strtree.html), [gdal_proximity — GDAL documentation](https://gdal.org/en/release-3.10/programs/gdal_proximity.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Conceptual guidance only; no executable helper or package tests were created or run.
- No independently supplied reference cases were available; no independent validation or comparative improvement claim.
- Sources cover specific documentation versions (GeoPandas dev API, Shapely 2.0.4, pyproj 3.7.2, GDAL 3.10); check installed stack API behavior and version differences.
- Domain-dependent CRS choice, metric accuracy, acceptable tolerance, data quality and performance were not assessed against a concrete task or dataset.
- The skill does not implement 3D, network-routing, travel-time, or least-cost methods.
