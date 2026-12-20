# Road-length measurement in Python GIS

## Purpose and scope

Use this guidance to calculate per-feature and aggregate lengths from vector road linework, optionally restricted to an explicit road-class selection or a study boundary. It covers geometry/CRS decisions, measurement, implementation, and quality checks with GeoPandas, Shapely, and pyproj.

A sum of road feature lengths is an **inventory of represented linework**, not a routing distance, travel distance, unique-road total, or proof of network completeness. It may count duplicate records, overlapping carriageways, ramps, or both sides of a divided road. Do not infer road eligibility from geometry alone. Ask for the intended population and quantity if unclear; if interaction is unavailable, state a narrow, visible assumption and report the alternatives that could materially change the result.

Assume a vector dataset with a known coordinate reference system (CRS). If its CRS is absent or unreliable, do not guess from coordinates or assign a CRS just to make a tool run. Determine it from authoritative metadata or stop short of reporting an absolute length. There is no universally correct projection, accuracy threshold, road-class rule, or duplicate policy.

## Geographic road assets determine what a length total means

Road length is meaningful only after specifying the **physical and functional road network** being measured. A line inventory can contain carriageway centerlines, duplicated source records, ramp geometry, shared route designations, trails and incomplete minor roads; counting all lines may not measure unique roadway provision, traversability or transport opportunity.

First identify whether the question concerns physical centerline inventory, length of eligible roads in a district, centerline by road class, right-of-way extent, lane-kilometers or traversable network distance. Choose mode and road eligibility accordingly. A divided motorway may have two mapped carriageways yet form one corridor; this is not necessarily duplicate data. One road crossing a regional boundary may contribute only its within-area geometric length to regional inventory but remain connected to the outside network for access analysis.

Choose numerator units, target geographical denominator/extent, source completeness and inclusion rule *before* CRS or measurement code. Check road classes, digitization scale, sources' updates and topology for real roads versus artificial fragments. Derive measurement projection/geodesic method from extent and desired positional accuracy. Do not merge parallel physical roads or drop short segments simply to obtain a cleaner total.

**Geographic decision record:** physical road entity and eligible modes, inventory source and date, boundary/road-class treatment, duplicate versus separate asset policy, chosen measurement model and supported interpretation. A sum of centerline geometries is not automatically roadway distance available to residents.

## Decide what is being counted

Before computation, distinguish:

- **Feature inventory:** length of each selected source feature, then sum. Feature splitting/segmentation does not necessarily change the sum, but duplicate/overlapping records do.
- **Selected road subset:** inventory after an explicit attribute filter. Confirm field meaning, categories, and null handling; do not assume a field such as `class`, `highway`, or `type` has a universal schema.
- **Length inside a study area:** intersect/clip road lines with the boundary, then measure the resulting lineal portions. A feature merely touching the boundary may produce a point and contributes no road length. Preserve IDs to relate clipped fragments to source features.
- **Network/trip distance:** not a geometry-length sum. Requires a network/routing model and is outside this skill.

Do not dissolve or deduplicate by default. A dissolve may remove duplicate overlaps or merge touching features and thereby change the meaning of a feature sum; it still does not establish which roads are eligible. Make duplicate treatment explicit (e.g., preserve records, or deduplicate by authoritative ID and documented rule).

## Choose a measurement model

### Planar measurement in a projected CRS — usual local/regional workflow

`GeoSeries.length` returns length in the units of the CRS. GeoPandas geometry operations are planar and 2D. Length in a geographic CRS with angular units (commonly degrees) is not a usable road distance. Reproject with `to_crs()` to a suitable projected CRS whose distortion is appropriate for the study extent and whose linear units are understood. Many local/regional tasks can use an appropriate national/state grid or local UTM zone; `estimate_utm_crs()` is a starting convenience, not a universal choice for multi-zone, large, polar, or global extents. Inspect the CRS definition and linear unit rather than assuming every projected CRS uses metres.

Convert units explicitly: for metre outputs, kilometres = metres / 1000; for feet or other units, use CRS axis/unit metadata and a validated conversion. Keep enough precision internally; round only for display.

### Ellipsoidal/geodesic measurement — broad extent or unsuitable projection

For a global, broad, high-latitude, or projection-boundary dataset, use `pyproj.Geod.geometry_length` on line geometries expressed in geographic longitude/latitude, with an explicit appropriate ellipsoid (often obtained from the geographic CRS). The result is in metres. Confirm x/y coordinate order is longitude/latitude; a projected geometry or swapped axes produces nonsense.

Geodesic length is the sum of ellipsoidal distances between stored vertices; it does not infer unrecorded road curvature. Conversely, reprojection is not a geodesic reconstruction: GeoPandas transforms stored vertices and treats connecting segments as lines in the source projection. Long sparsely vertexed lines, dateline crossings, and features crossing projection boundaries require an explicit segment model, possibly densification/segmentation or a geodesic method. Do not select a method solely because it gives the larger or more plausible-looking total.

## Geometry and data audit

Before and after operations, summarize row counts, geometry types, missing values, empties, validity, and stable identifiers. GeoPandas distinguishes missing (`isna()`) from empty (`is_empty`) geometries; check both. Expected road inputs are usually `LineString`/`MultiLineString`, but mixed layers and clip/overlay outputs can include points, polygons, or `GeometryCollection`s. Only lineal pieces contribute road length. A multipart line's represented components all contribute; do not accidentally retain only one part.

Do not silently repair invalid features, drop non-line geometries, flatten collections, or remove duplicate roads. Preserve an original identifier, log excluded/repaired counts and reasons, and compare counts and lengths before/after. A repair may change geometry type or path; inspect its result. Geometry validity does not certify that the road is real, connected, unique, correctly attributed, or complete.

## Python implementation pattern

The following is a pattern, not a universal drop-in script. Replace paths, CRS, filters, and field names using verified metadata and the requested quantity. Assumes the chosen projected CRS has metre units and line geometries have already been audited.

```python
import geopandas as gpd

roads = gpd.read_file("roads.gpkg", layer="roads")
if roads.crs is None:
    raise ValueError("Source CRS is unknown; establish it from authoritative metadata")

# Define this from the task/data schema; leave as all rows only if that is intended.
selected = roads  # e.g. roads.loc[roads["class"].isin(allowed_classes)].copy()

# For an in-boundary measure, align the polygon and roads to the same suitable
# projected CRS first. Use clip(..., keep_geom_type=False), then retain lineal
# results after reviewing mixed GeometryCollections and point-only touches.
target_crs = "EPSG:XXXX"  # PLACEHOLDER: choose and justify for this study extent
measured = selected.to_crs(target_crs)

# If measuring inside a boundary:
# boundary = gpd.read_file("study_area.gpkg")
# if boundary.crs is None: raise ValueError("Boundary CRS unknown")
# boundary = boundary.to_crs(target_crs)
# measured = gpd.clip(measured, boundary, keep_geom_type=False)

if measured.crs is None or not measured.crs.is_projected:
    raise ValueError("Expected a verified projected measurement CRS")

# Only appropriate after confirming that remaining geometries are lineal.
line_mask = measured.geometry.geom_type.isin(["LineString", "MultiLineString"])
non_line_count = int((~line_mask & measured.geometry.notna()).sum())
line_data = measured.loc[line_mask].copy()
line_data["length_m"] = line_data.geometry.length  # only if target CRS units are metres
line_data["length_km"] = line_data["length_m"] / 1000

total_km = line_data["length_km"].sum()
print({"input_rows": len(selected), "measured_line_rows": len(line_data),
       "non_line_rows_excluded": non_line_count, "total_km": total_km})
```

The simple type filter intentionally does not extract line components from `GeometryCollection`; implement and test that extraction when collections occur. Do not silently exclude them. Retain source IDs before clipping; clipping can yield multiple fragments per source. For per-source output, group fragment lengths by stable source ID only after deciding whether fragment-level or source-level reporting is wanted.

For geodesic length, after confirming geographic coordinate order and the intended ellipsoid:

```python
from pyproj import CRS

geographic = selected.to_crs("EPSG:4326")  # use verified geographic CRS/axis convention
geod = CRS(geographic.crs).get_geod()
# For audited LineString/MultiLineString geometries; geometry_length returns metres.
geographic["length_m"] = geographic.geometry.apply(
    lambda geom: geod.geometry_length(geom) if geom is not None and not geom.is_empty else 0.0
)
```

Check that this API exists in the installed pyproj/Shapely environment and validate line and multipart behavior before batch use. For missing geometries, prefer an explicit null/quality flag rather than treating missing as a genuine zero when reporting per-feature data. `0` is reasonable for an empty geometry's measurable contribution, but document the choice.

## Boundary clipping and order of operations

For in-area length, the important operation is geometric intersection with the study polygon, not selecting only features whose centroids or endpoints lie inside. GeoPandas `clip` requires both layers to share a CRS and intersects with the mask; it may return mixed types unless configured otherwise. Transform both to a suitable common CRS before clipping. For local/regional work, clipping and measuring in the same suitable projected CRS is often the clearest workflow. If the requested measurement is geodesic, document the clipping CRS and the geodesic interpretation of resulting segments; do not imply boundary intersection is exact beyond the coordinate precision and method.

If the boundary has multiple polygons, decide whether the intended region is their combined area. Overlapping road features or overlapping input datasets can double-count; a dissolved mask does not deduplicate roads. Boundary-edge convention (include shared edge or assign it to one area) matters for per-area reporting and should be specified where adjacent zones are summed.

### Geographic inventory counterexamples

Review a divided highway, overlapping route designations, duplicated download segments, a road crossing an area boundary and a network that is incomplete near the source footprint edge where relevant. Compare the resulting totals under defensible policies for distinct carriageways, class inclusion, clipping and actual road identities. A disagreement may reveal source completeness or asset definitions rather than a computational length error. Do not treat a high road-length total as proof of road accessibility, traffic capacity or infrastructure adequacy.

## Correctness checks and expected outputs

A defensible result should include per-feature lengths and an aggregate (unless only a total was requested), an explicit unit, the measurement method and CRS/ellipsoid, feature selection rules, study-area treatment, source/input counts, and excluded/repaired geometry counts. Include the data date/source when known. State important limitations such as duplicates, missing road classes, incomplete coverage, or assumptions about centerlines.

Use checks that can reveal an incorrect answer:

1. **CRS and units:** Verify source CRS is known, target CRS is appropriate to extent, output CRS is what was intended, and linear units/conversion are correct. Degree-valued lengths are a red flag.
2. **Geometry population:** Compare input, selected, clipped, lineal, and measured counts. Inspect missing/empty/mixed type/invalid records and verify multipart components are included.
3. **Aggregate invariant:** The reported total must equal the sum of the reported per-feature lengths (or the sum of clipped fragment lengths) before display rounding, within floating-point tolerance.
4. **Plausibility and independent spot checks:** Inspect minimum/maximum and representative short/long features. Recalculate selected features using a genuinely independent appropriate method or trusted GIS tool; projected/geodesic differences should be explainable by projection scale and segment semantics. No generic ratio or threshold is valid for every region.
5. **Spatial scope:** Map or inspect lines crossing the boundary, lying outside, touching only at points, and running along the edge. Confirm clipping retained the intended portions and no point-only result was counted as a line.
6. **Duplicates and overlaps:** Check stable IDs and spatially overlapping coincident features when a “unique road length” is requested; preserve duplicate records when the measure is record inventory.
7. **Reproducibility:** Preserve filters, method, CRS/ellipsoid, software versions, input layer/date, and rounding/conversion. Keep raw data unchanged and write derived measurements separately.

Common failure modes: measuring in degrees; assigning rather than transforming a CRS; assuming projected coordinates mean metres; using one arbitrary projection for a continent; summing all layers/road classes without a rule; clipping after calculating full-feature lengths when in-area length was requested; excluding multipart or collection pieces; silently fixing/dropping geometries; dissolving/uniquing records by default; and reporting a rounded total that cannot be reconciled to detailed rows.

## Evidence and limits

Guidance is grounded in official GeoPandas documentation for `length`, `to_crs`, missing/empty geometries, and `clip`, plus pyproj's geodesic line-length examples. The source behavior was inspected; no deployment-specific environment, road dataset, projection accuracy, or measured result was tested here. The code is an adaptable implementation pattern, not a validated production pipeline. No universal road classification, deduplication policy, accuracy tolerance, or projection can be chosen without task metadata.

## Decision rules and supporting evidence

### define_measure_before_calculating

When: Before summing road geometries, when the requested meaning of road length, eligible road population, or spatial scope is unspecified or ambiguous.

Action: Establish the real road asset, travel mode, and geographic purpose first: distinguish unique physical centerline from separate carriageways, ramps, mapped route segments, available travel distance and in-boundary stock. Clarify or explicitly state whether the result is source-feature inventory length, selected road-class length, clipped length inside a study area, or a network-derived quantity. For in-area length, transform roads and mask to a common suitable CRS and intersect/clip roads with the polygon before measuring. Filter classes only using an explicit schema/user rule. Preserve source-feature totals separately when helpful; do not dissolve or deduplicate unless the quantity explicitly calls for unique physical centerline length.

Limits: Clipping does not establish road eligibility or source completeness and can split features/change geometry types. A simple sum counts duplicate/overlapping feature records multiple times. Network distance/connectivity is outside this method.

Check: Document the population filter, boundary semantics, and whether duplicates count. Compare input/output row counts and total lengths; inspect lines crossing, touching, or outside the boundary and any mixed-type clip results.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://docs.geopandas.org/en/stable/docs/reference/api/geopandas.clip.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://docs.geopandas.org/en/stable/docs/reference/api/geopandas.clip.html)

### select_measurement_model

When: When calculating lengths from a geometry with an unknown, geographic, or projected CRS, or where projection distortion or dateline crossing may affect the answer.

Action: For local/regional datasets, require a trustworthy source CRS and choose a suitable low-distortion projected CRS with known linear units; reproject with to_crs and measure planar length, converting units explicitly. For broad/global, high-latitude or projection-boundary cases, use ellipsoidal geodesic length on longitude/latitude coordinates using an appropriate ellipsoid. Treat GeoPandas/Shapely length as 2D planar length; never report degrees as distance. If source line segments represent geodesic arcs and are long/sparsely vertexed, use geodesic calculation or densify/model semantics before projection.

Limits: No universal projection or accuracy threshold. to_crs transforms vertices and assumes straight segments in the source projection; dateline-crossing geometries may misbehave. Geodesic length follows stored vertices and the chosen ellipsoid, not unrepresented road curvature.

Check: Inspect source CRS, axis units and extent. Check output units and compare representative results against an independent appropriate method; investigate material disagreement and record CRS/ellipsoid, method and units.

Sources: [GeoPandas 1.2.1.dev5+gf7883f7fc.d20261027 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoSeries.length.html)

### interpret_reprojection_and_geodesy

When: When projected length appears suspect because the lines cover a large region, cross a projection boundary, or are encoded as sparsely vertexed geographic lines.

Action: Recognize that reprojection is applied to stored vertices, not as an automatic reinterpretation of every line segment as an ellipsoidal geodesic. Use pyproj.Geod.geometry_length for a Shapely line or multipart line in geographic longitude/latitude coordinates when ellipsoidal segment length is the intended model; preserve explicit ellipsoid choice and test current library compatibility.

Limits: Do not apply a geodesic routine to coordinates still in a projected CRS or with swapped axis order. Geodesic distance between vertices may not equal a surveyed road centerline length.

Check: Test a known simple line and confirm coordinate order, CRS, units (metres), and ellipsoid. Compare a subset with projected measurements suitable for that region; discrepancies should be explainable by projection scale, geometry semantics, or data quality.

Sources: [GeoPandas 1.1.3+0.gf5fe3ff.dirty documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.to_crs.html), [https://pyproj4.github.io/pyproj/stable/examples.html#geodesic-line-length](https://pyproj4.github.io/pyproj/stable/examples.html)

### audit_geometry_population

When: Before calculation, and after clipping, filtering, reprojection or repair, when the data may include null, empty, mixed-type, multipart, or invalid geometries.

Action: Audit missing and empty separately, geometry types and validity. Measure intended LineString and MultiLineString features; sum multipart components as represented. Exclude non-line geometries only under a stated rule. For GeometryCollections produced by overlay/clip, retain only lineal components for road-length measures and record discarded points/other pieces. Do not silently repair or discard: preserve original identifiers, log counts and compare before/after geometry and lengths; use make_valid only when warranted and inspect its output types.

Limits: Validity alone does not establish road network correctness or eliminate duplicate roads. Repairs/intersections can return collections and alter geometry types; do not apply polygon-specific assumptions to line repair. Missing/empty geometry represents no measurable road length but its records still belong in a data-quality report.

Check: Report counts of null, empty, invalid, line, multipart and other geometries. Check every dropped/repaired record by identifier, compare summed lengths and type counts, and ensure multipart line components were not lost.

Sources: [Missing and empty geometries — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/missing_empty.html)

### implement_and_check_length_pipeline

When: When implementing reproducible per-feature and aggregate length measurement in Python, especially with reprojection, filtering, or clipping.

Action: Read data and verify declared CRS before any coordinate operation. Keep stable source IDs; audit and apply explicit attribute filters; harmonize CRSs before spatial operations; do optional boundary clip before measurement when asking in-boundary length; reproject to measurement CRS or use geodesic method as selected; calculate per-feature length, convert units, and aggregate only after individual rows are validated. Retain original and measured geometry/CRS metadata and record software/library versions.

Limits: GeoPandas length returns coordinate-plane units (for projected CRS); results are planar 2D. Do not sum values in degrees or assume every projected CRS uses metres. Aggregates count each retained feature, including duplicate records unless explicitly handled. No universal tolerance: set validation tolerance from scale/accuracy requirements.

Check: Check CRS before and after conversion, correct axis/linear units, finite nonnegative per-feature values, expected zero-length/empty counts, and sum(per-feature lengths) equals reported total within floating-point tolerance. Spot-check selected features independently; map a sample and boundary intersections; record counts, filters, method and units.

Sources: [GeoPandas 1.2.1.dev5+gf7883f7fc.d20261027 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoSeries.length.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://docs.geopandas.org/en/stable/docs/reference/api/geopandas.clip.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Conceptual guidance and illustrative code pattern; no reusable helper implementation is included.
- No executable check suite is configured and no run_checks suite passed; only manual smoke checks of GeoPandas planar lengths, multipart summation, pyproj geodesic length, and missing-versus-empty flags were run in the workspace environment (GeoPandas 1.2.0, Shapely 2.2.0, pyproj 3.7.2).
- No independently supplied reference suite, external review, production road dataset, clipping workflow test, projection-accuracy assessment, or unseen-task evaluation was available.
- Projection choice, data-specific road inclusion, duplicates, source completeness, boundary semantics, and required accuracy remain task-specific.
