# Road-length measurement with Python GIS

## Purpose and scope

Use this skill to calculate and audit horizontal lengths of road linework from vector GIS data, per feature or in aggregate. It supports GeoPandas/Shapely/pyproj workflows, but the same decisions apply to other GIS software. No input schema, jurisdiction, road-identity definition, accuracy tolerance, or library versions are assumed. Ask for missing details when they change the estimand; otherwise state a defensible assumption and continue with a clearly labeled result.

This is not routing, network accessibility, road extraction, engineering survey, or authoritative legal measurement. Geometry length measures stored linework—not necessarily road centerline distance, traveled distance, pavement width, or terrain-following distance. Ordinary GIS length is 2D; vertical elevation (Z) does not add to the result.

## Physical road assets and geographic purpose determine length

**A line's calculated length describes the digitized feature under a specified measurement model; it is not automatically the distance travelers can drive, the pavement extent or the amount of unique road infrastructure.** Define which real transport assets belong in the measurement before choosing geometry functions.

Road inventories may include parallel carriageways, ramps, ferry links, centerline duplicates, private access, seasonal roads and route designations that overlap the same physical corridor. Distinguish source-record total, unique physical road centerline, length of eligible mode-accessible roads within a zone, network path length between locations, and lane-kilometers. Each requires different identity, topology and clipping decisions. A bridge crossing another road does not necessarily create an intersection, and two highways carrying several route numbers do not necessarily add physical length.

Establish road classification, accessibility mode, inventory source and date, line digitization/positional precision and regional boundary meaning. Decide whether in-boundary fragments or complete roads crossing the area are required; a road system serving a settlement may pass outside its census polygon. Select a suitable projected/geodesic 2D length model from the study extent, source accuracy and units, not a universal EPSG code. Do not deduplicate parallel lines by distance alone without real-world asset evidence.

**Required decision record:** physical road entity, population of included linework, intended geographic support, duplicate/carriageway policy, actual versus implied connectivity, CRS/distance model, uncertainty and claims the result does not support.

## Decide what length means before coding

1. **Choose the population:** define road classes/statuses, dates, access rules, and any spatial boundary. A spatial clip measures in-area fragments; selecting roads that intersect an area and measuring their entire features is a different calculation.
2. **Choose the feature interpretation:** a record-sum counts every included record. It counts both carriageways, duplicated features, and coincident segments more than once. Segmentation alone does not change a sum, but overlap and duplicate records do. Never silently deduplicate: geometry coincidence does not prove road identity. A line union is a topology operation, not a semantic road deduplicator; it may split/node linework or collapse shared segments.
3. **Choose a measurement model and units:** report per-feature values and sums in an explicit unit, with the CRS/projection or ellipsoid and scope. Do not present false precision; keep full precision for aggregation and round only in presentation.

If the intended measure is unclear, provide the transparent record-sum of eligible line features as a provisional descriptive statistic, flag its interpretation, and identify what definition is needed for a unique physical-road total.

## CRS and measurement method

- Read and inspect the dataset CRS; confirm it is present and plausible for the coordinate values. A CRS label describes coordinates—it does not transform them. Never assign a guessed CRS just to remove a warning.
- **Local/regional planar method:** choose a projected CRS appropriate to the study extent and accuracy requirement, with known linear units and limited distortion in that area. Transform geometries with `to_crs(...)`, then use `.length`; output is in the target CRS axis units. Convert units explicitly (for example, feet to meters). A local UTM estimate can be a starting point for a compact area, not a universal answer. Avoid treating Web Mercator or an arbitrary projected CRS as ground-accurate without assessing distortion and area of use.
- **Ellipsoidal method:** when the area is broad, spans projection zones, or the requested convention is geodesic, transform coordinates to longitude/latitude and use `pyproj.Geod.geometry_length` with an explicit ellipsoid (or one appropriate to the source datum). This returns ellipsoidal geodesic length in meters. It connects successive stored vertices by geodesic segments; sparse or generalized road vertices still limit how well this approximates the actual curved alignment.
- Projected length is grid length, not automatically ground distance. Ground distance corrections may be required for high-accuracy survey work. If the requirement concerns sloped/3D distance, ordinary GeoPandas/Shapely length is not suitable; use a documented terrain/3D method and appropriate elevations.
- `to_crs` transforms vertices, not whole curves: the transformed coordinates are joined as straight segments. Dateline/projection-boundary crossings and long sparse segments need special treatment (split/resegment appropriately, or use a geodesic workflow). Do not use degree-valued planar lengths as meters.

GeoPandas `GeoSeries.length` reports geometry length in CRS units and warns that geographic degree-based length may be invalid; its operations are planar and ignore Z. Shapely is likewise a planar geometry engine. `pyproj.Geod.geometry_length` is the ellipsoidal alternative for Shapely line geometries.

## Geometry and data checks

Before measuring, record row count, CRS, geometry types, missing values, empty geometries, validity, and relevant attribute nulls. Missing and empty are distinct conditions; check both. Decide whether to measure only `LineString`/`MultiLineString`; do not accidentally report a polygon perimeter as road length, coerce mixed geometry collections, or drop records silently. A non-line geometry may be a schema problem or a legitimate excluded feature—inspect it.

Invalid geometry repair is not a harmless preprocessing step. Repair only for a justified reason; preserve originals and compare geometry type, length, components, and counts before/after. Record the repair method and changed features. Validity does not guarantee positional accuracy or that a line represents a real road. Zero-length lines may be legitimate degenerate records or errors; count and inspect them rather than imposing a universal threshold.

`explode()` is useful for inspecting or reporting multipart components, but a multipart geometry's total length already sums its components. Exploding and summing should preserve the total absent filtering or precision changes; retain a parent ID to avoid confusing component counts with road-record counts.

## Python implementation pattern

For a GeoDataFrame, retain the original data and calculate a separate result column from a transformed copy. Example, after independently choosing a suitable CRS:

```python
roads_m = roads.to_crs(target_crs)       # source CRS must already be correct
roads["length_m"] = roads_m.geometry.length  # only when target units are meters
```

If the projected CRS uses feet or another unit, convert using CRS axis metadata or an explicit documented conversion. Check `roads.crs` and `target_crs`; do not assume `.length` always returns meters. For a geodesic workflow, use `pyproj.Geod.geometry_length` on geometries transformed into geographic coordinates. In both workflows keep a result aligned to input IDs and make exclusions explicit.

A tested small helper is provided in [`road_length.py`](road_length.py). It accepts an iterable of Shapely geometries (or GeoJSON geometry mappings) plus an explicit source CRS and returns a length list aligned to inputs (meters) and counts by outcome. `method="projected"` requires `target_crs`; `method="geodesic"` uses the source CRS ellipsoid by default; an explicit ellipsoid override is supported. It measures only valid nonempty LineString/MultiLineString geometries. Missing, empty, invalid, and other types get `None` and a status count. It does not repair, deduplicate, read/write files, infer CRS, or decide which roads belong in the analysis. Review its limitations and adapt for the installed pyproj/Shapely versions; it uses current public APIs and requires both packages.

Example:

```python
from road_length import measure_line_lengths
result = measure_line_lengths(
    roads.geometry, roads.crs,
    method="projected", target_crs="EPSG:326xx"  # replace with suitable CRS
)
roads["length_m"] = result["lengths_m"]
print(result["counts"])
```

`EPSG:326xx` is a placeholder, not a valid CRS choice. Select the correct CRS from the data's actual area and requirements. For workflows using GeoPandas itself, prefer its CRS-aware `to_crs` and geometry series methods; verify CRS axis units before labeling results.

## Aggregation and reporting

Sum unrounded lengths only for the explicitly included records. Group by requested attributes only after checking category nulls and whether categories are mutually exclusive. Preserve source IDs. Do not mistake a length-weighted total for unique network length. If removing duplicates is requested, establish an identity/tolerance rule using source IDs, attributes, topology, and spatial review; report the before/after total and excluded records. Do not apply `union_all` or dissolve as an unexplained cleanup.

A concise results statement should identify: input/layer and date if known; eligibility filters and boundary rule; eligible and excluded counts; measurement model, CRS/ellipsoid and units; whether total is a feature-record sum or another method; repair/deduplication decisions; output total and meaningful precision; and checks performed. State unresolved uncertainty rather than implying dataset completeness or accuracy.

### Geographic road-identity and boundary checks

Inspect a divided highway, a shared route designation, an overlap of two downloaded features, a bridge/grade-separated crossing and a road crossing the study boundary when present. Test whether summed results follow the documented physical infrastructure and eligibility rather than accidental duplicate linework or missing roads. Check distances in a second appropriate metric when projection distortion matters and preserve information about clipped fragments. An exact sum of line lengths does not establish travel time, connectivity, road coverage or infrastructure adequacy.

## Verify results

Use checks that can expose errors:

- **CRS/unit:** confirm coordinate ranges and CRS metadata against known geography; inspect target projection, area of use, axis units, and transformation. Verify meter conversion with a simple known segment.
- **Known geometries:** a projected 3-4-5 segment should be 5 coordinate units; multipart length should equal the sum of part lengths; an equatorial one-degree WGS84 geodesic is about 111.319 km. These test code and units, not source-data correctness.
- **Accounting:** output count must equal input count; measured + missing + empty + invalid + unsupported counts must reconcile. Confirm no unexplained negative, NaN, or infinite values. Zero values warrant review. For a record-sum, sum per-feature values and compare with reported aggregate within floating-point tolerance.
- **Independent comparison:** sample roads distributed across the study area and compare against an independent method (geodesic vs appropriate projected method, trusted GIS output, or known control). Explain expected differences due to projection scale, vertices, datum, or model; investigate large/unstructured discrepancies.
- **Spatial and semantic review:** map long/short outliers, inspect duplicates/overlaps and geometry repairs, verify road filters and spatial clipping, and compare a small hand-calculated sample. A numerically plausible total can still represent the wrong road population.
- **Reproducibility:** record source dataset/layer, software versions, CRS definitions, transformation, code/configuration, filters, repair policy, aggregation formula, and output precision.

## Common failure modes

- Measuring longitude/latitude degrees as if they were meters.
- Using `.set_crs()` as if it reprojected coordinates; use `.to_crs()` only when source CRS is already known.
- Choosing a projection solely because its units say meters, or using Web Mercator without checking distortion.
- Summing duplicates or two carriageways while claiming unique physical-road length; or dissolving/unioning and assuming this preserves road identity.
- Silently ignoring missing/empty geometries, invalid records, unexpected types, or Z coordinates.
- Repairing/simplifying geometries without documenting length changes; rounding each feature before summing.
- Comparing methods without recognizing that a projected straight segment and an ellipsoidal geodesic between sparse vertices are different definitions.
- Reporting decimals unsupported by source accuracy or treating the line geometry as a surveyed road alignment.

## Evidence and limits

The linked official GeoPandas, pyproj, and Shapely documentation establishes API behavior and core measurement semantics. It does not establish the correct CRS, road inclusion rule, duplicate policy, or accuracy for a particular dataset; those remain task-specific. No independent user-provided validation cases were available during this build. The helper is a convenience implementation, not a certified surveying workflow.

## Decision rules and supporting evidence

### use-crs-aware-length-model

When: Before calculating length, whenever coordinates may be geographic, projected in unknown units, outside a projection's intended region, or accuracy/model requirements are unspecified.

Action: Require an identified source CRS. For a local/regional study, transform to a suitable local projected CRS with documented linear units and calculate planar lengths; convert units explicitly. For broad/global work or a geodesic measurement requirement, calculate ellipsoidal geodesic length from geographic coordinates using pyproj.Geod and an explicit ellipsoid. State that result is horizontal 2D line length, not terrain-following distance.

Limits: A projected CRS has distortion and its map/grid length is not necessarily ground distance; assess suitability/scale factor for the area and accuracy needed. Geod length follows the geodesic between stored vertices and may differ from the intended curved road alignment between sparse vertices. Do not label degree-valued planar lengths as meters, assign a CRS to guess coordinates, or assume a universal correct model.

Check: Check CRS is defined and matches coordinate values; inspect projected axis units, area of use, and chosen transformation. Test a known segment and compare a representative spatially distributed sample with an independent geodesic or trusted control. Report measurement model, output units, CRS/ellipsoid, and comparisons.

Sources: [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoSeries.length.html), [https://pyproj4.github.io/pyproj/stable/api/geod.html](https://pyproj4.github.io/pyproj/stable/api/geod.html), [GeoPandas 1.1.2.dev104+g3a911eb2c.d20260617 documentation](https://geopandas.readthedocs.io/en/latest/docs/reference/api/geopandas.GeoDataFrame.to_crs.html)

### audit-geometry-before-measure

When: Before measuring any dataset, and whenever a length call errors, returns unexpected zeros, or silently excludes features.

Action: Classify missing, empty, invalid, and geometry types; define the eligible line/multiline set. Keep excluded features and reasons visible. Use explicit repair only when justified by data semantics; compare type, count, and lengths before/after repair and audit changes. Do not silently coerce polygon boundaries or discard mixed geometry collections.

Limits: A validity predicate is not a measure of positional accuracy or semantic correctness. Some line crossings/self-intersections are valid. Repair can change dimensions or components, and the helper supports only LineString/MultiLineString. Missing and empty are distinct in current GeoPandas semantics.

Check: Retain counts for null, empty, invalid, eligible lines, and excluded types; inspect map and sample geometries; ensure the measured result count reconciles with eligible records. If repair is performed, record method/software and compare each changed geometry's length and type.

Sources: [Missing and empty geometries — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/missing_empty.html)

### define-what-total-means

When: Whenever reporting totals across records, by category/area, or after dissolving, deduplicating, clipping, or splitting roads.

Action: Identify whether the real-world quantity is road asset length, mapped line inventory, eligible mode-accessible links, in-region infrastructure stock or a route traveled; distinguish parallel carriageways from duplicate records using source evidence. Define target as record-sum of included features only when that is the intended estimand. State whether divided carriageways, parallel/overlapping alignments, and all network classes count. Treat duplicate/overlap removal as a separate, documented analysis, not an automatic cleanup; a geometric union is a topology operation and does not establish road identity. For clipping to an area, state boundary rule and whether clipped fragments or whole intersecting roads are counted.

Limits: Summing feature lengths includes duplicate linework and counts carriageways separately. Dissolve changes segmentation/attributes; geometric union may node lines or collapse coincident linework, and cannot know whether overlaps represent duplicates or distinct physical assets. No universal road-length total exists without inclusion and identity rules.

Check: Report feature count, included/excluded categories, aggregation method, unit, and scope. Reconcile sum of per-feature lengths to group totals; investigate near-identical geometries and a visual sample before any deduplication. If union is used, compare totals pre/post and justify geometric assumptions.

Sources: [Shapely 2.1.1 documentation](https://shapely.readthedocs.io/en/latest/reference/shapely.union_all.html)

### implement-and-check-lengths

When: Implementing a repeatable measurement pipeline, computing per-feature fields, or reviewing results produced by a GIS library.

Action: Use CRS-aware GeoPandas geometry lengths only after projection into a suitable linear CRS; for Shapely/pyproj workflows use explicit transformations and unit conversion, or Geod.geometry_length for ellipsoidal lengths. Preserve one output per input record, represent excluded geometries explicitly, sum unrounded values, and round only for presentation. Keep original geometry and source attributes; write measurement metadata and software versions.

Limits: GeoPandas/Shapely planar lengths operate in XY; Z is ignored. Projection transforms vertices and connects transformed points with straight segments, not projected geodesics. APIs differ by versions; verify installed library signatures. Don't trust stale precomputed length fields without knowing their method/CRS.

Check: Test known Euclidean geometry (3-4-5), explicit unit conversion, geographic-degree rejection for planar mode, multipart summation, null/empty/type accounting, and geodesic equatorial control. Reconcile per-feature sum to aggregate and independently compare representative sample lengths; validate geometry/map alignment and check no NaN/negative/implausible values.

Sources: [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoSeries.length.html), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoSeries.length.html), [https://pyproj4.github.io/pyproj/stable/api/geod.html](https://pyproj4.github.io/pyproj/stable/api/geod.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independently supplied reference tests were available; three self-authored code cases passed, plus additional direct manual checks. This is implementation-level checking, not independent scientific validation.
- The helper supports only valid nonempty LineString/MultiLineString geometries (and GeoJSON geometry mappings), does not repair/deduplicate or read/write GIS files, and requires a user-selected source CRS and suitable measurement model.
- CRS suitability, road inclusion/identity rules, positional accuracy, network completeness, and legal/survey requirements remain dataset- and task-specific; the skill does not certify measurements.
- GeoPandas, Shapely, and pyproj APIs and transformation resources vary by installed version; verify the local environment and datum transformation requirements. No unseen-task comparison or independent improvement claim is made.
