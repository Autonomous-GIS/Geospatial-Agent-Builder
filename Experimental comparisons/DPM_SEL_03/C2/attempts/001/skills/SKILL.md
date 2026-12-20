# Python GIS road feature selection

## Purpose and scope

Use this skill to select **road features** from vector data by attributes, spatial relationships, proximity, or combinations of these. It covers GeoPandas/Shapely-style workflows, not routing, network connectivity, map matching, raster analysis, or jurisdictional policy. Selection means deciding which source records qualify; it does not automatically mean cutting their geometries.

Inputs and schemas vary. Never presume a road-class field, unique ID, CRS, geometry validity, or a specific GeoPandas/Shapely version. Ask or infer only what can be established from the task/data; make uncertain assumptions explicit. If a missing detail changes the result (e.g. “in” means any intersection vs fully contained, or buffer distance/unit), resolve it or return a conditional result rather than silently picking a rule.

## Geographic meaning must govern road selection

**A road feature represents a transportation connection or managed asset, not merely a line matching a Boolean predicate.** Define the scientific or planning meaning of the selected set before using an intersection or containment algorithm.

1. **Specify the road universe:** publicly drivable streets, freight corridors, walkable access, bridges, centerlines, or jurisdiction-owned assets. Legal access, direction, connectivity, class and period may each affect the correct inclusion rule.
2. **Define what the boundary means:** Ownership and reporting borders differ from physical movement barriers. Decide whether the question needs roads touching a zone, fully within it, with any segment inside it, or only the clipped length actually inside.
3. **Specify geographic/topological cases:** A single vertex touching a zone contributes zero in-zone length; parallel carriageways can be distinct; an overpass is not automatically a junction at an apparent 2D crossing.
4. **Diagnose unexpected selections by place:** Check source coverage, classes, geometry generalization, split road records and cross-border routes before loosening filters.
5. **Implement and verify the substantive rule:** Apply the justified predicate, coordinate model and clipping strategy only after the geographic definition is clear; test real boundary, bridge and multipart cases.

**Decision record:** geographic road definition, boundary meaning, allowed classes/direction/access, chosen relation, whole versus clipped geometry, and geographically meaningful exceptions. A nonempty selection is not proof of correct transportation geography.

## 1. Turn the request into a predicate

Start by defining the geographic transportation or management objective: which actual roads or usable connections qualify and whether jurisdiction boundaries denote ownership, reporting or a selection extent. Then specify which source rows qualify, boundary contact semantics, multiplicity and whether output geometry remains whole or clipped. Make boolean logic explicit (`AND` vs `OR`); handle null attribute values intentionally.

- **Attribute selection:** use a pandas boolean mask after inspecting actual field names, values, types, nulls, and category conventions. Do not assume casing, coding, or that a field called `class` has standard meaning.
- **Spatial selection:** choose the predicate to match the request, not because it is a convenient default. `intersects` includes shared boundaries and interiors; it can select roads that only touch a polygon edge. `within`/`contains` are directional and imply full containment; orient the road and mask operands correctly. “Crosses”, “touches”, “overlaps”, and “near” are not synonyms. Use a defined distance predicate for proximity, not `intersects` or an invented buffer.
- **Combination:** apply spatial and attribute tests to the same intended road records and document precedence/logic.
- **Whole feature vs clipped geometry:** row filtering / a spatial join can identify qualifying source roads while retaining their original road geometry. `geopandas.clip` intersects source geometries with the mask, changing geometry and potentially geometry type. Use clipping/overlay only when the user asks for the portion inside/intersection, not merely roads that touch or enter the area.

A spatial join may yield multiple records per road when it matches multiple mask features. Decide whether those match-pairs are meaningful. If the requested deliverable is one row per source road, deduplicate on a verified stable road identifier (or build a boolean match keyed to source rows); do not blindly drop duplicates when zone-level matches matter.

## 2. Inspect data and coordinate systems before spatial work

Start by inspecting schema, row count, geometry column/type, CRS, null/empty/invalid geometry counts, stable IDs and duplicate IDs. Inspect coordinate extent and a plotted sample if CRS metadata or geometry location seems suspicious. A CRS label is metadata, not proof that it correctly describes coordinates.

Both layers must have compatible CRS for a spatial comparison. Reproject with `.to_crs(...)`; do not confuse that with `.set_crs(...)`, which declares/corrects metadata but does not transform coordinate values. Only set CRS when the correct CRS is established independently. For distance, buffer, length, or area thresholds, use a suitable local projected CRS and check its units/area of use (or use an explicitly geodesic method). Longitude/latitude coordinates are angular degrees, not meters. Do not infer a distance threshold from a dataset or choose a CRS solely because it is projected.

Empty/missing/invalid geometries can fail predicates or be silently excluded. Report their count and treatment. Repair only when needed; geometry repair may change shape/topology, so retain original data and verify repairs rather than applying them without explanation. Road layers commonly contain `LineString` and `MultiLineString`; inspect types and unexpected geometries instead of assuming or coercing them.

## 3. Choose an implementation to fit semantics and scale

For simple attribute selection, use a boolean mask and preserve columns/geometry. For one-to-many spatial matching, `sjoin` is often convenient; check `left.sindex.valid_query_predicates` against the requested predicate and installed stack. GeoPandas uses spatial indexes automatically for common operations such as `sjoin`, `overlay`, and `clip`; custom index work is usually for advanced workflows. For large layers, favor indexed operations over naïve all-pairs comparisons. For a small dataset or test sample, direct geometry predicates are easy to audit. A nearest join is appropriate only when nearest-feature semantics are intended; ties can produce multiple matches. `dwithin`/distance-based filtering requires an explicit threshold, units, CRS, and library support.

Illustrative pattern (adapt names and predicates to the actual task):

```python
import geopandas as gpd

roads = gpd.read_file("roads.gpkg", layer="roads")
areas = gpd.read_file("areas.gpkg")

# Inspect before proceeding; CRS must be known and correct.
print(roads.crs, roads.geometry.geom_type.value_counts(dropna=False))
print(roads.columns, roads.geometry.isna().sum(), roads.geometry.is_empty.sum())
if roads.crs is None or areas.crs is None:
    raise ValueError("Establish both CRS values from reliable metadata before spatial selection")
areas = areas.to_crs(roads.crs)

# Example ONLY: whole road records that intersect any area, including boundary contact.
# Confirm 'intersects' matches the requested meaning and road_id is a stable identifier.
if roads["road_id"].isna().any() or not roads["road_id"].is_unique:
    raise ValueError("Use a verified unique, non-null source-row key")
if "intersects" not in roads.sindex.valid_query_predicates:
    raise ValueError("Requested spatial predicate is unsupported by this environment")
matched = roads.sjoin(areas[[areas.geometry.name]], how="inner", predicate="intersects")
selected = roads.loc[roads["road_id"].isin(matched["road_id"])].copy()
```

The illustrative join may have no `road_id` column unless the source has one; replace it with a verified key and resolve join output column names. Alternatively use `roads.geometry.intersects(unary_union_of_areas)` for a boolean whole-road mask when union semantics fit; on large data the spatial index/join may be preferable. If combining attribute logic, build named masks (e.g. `class_ok`, `space_ok`) and combine with `&`/`|`; check null handling explicitly. Do not treat GeoDataFrame index as a persistent ID unless source data and processing confirm it.

Avoid assuming a particular API signature across versions. Check installed versions and relevant method docs. Spatial operations are planar in common GeoPandas/Shapely workflows; Z does not generally make a 2D selection predicate altitude-aware. If 3D semantics matter, these tools alone may not answer the task.

## 4. Common failure modes

- **CRS mismatch or incorrect CRS assignment:** operations may error or return plausible but wrong results. Check CRS, units, bounds and known locations; reproject, do not relabel coordinates to make them appear aligned.
- **Boundary ambiguity:** an edge-touch may be included by `intersects`, excluded by containment, or treated differently by another predicate. Explicitly test a road touching only the boundary.
- **Using degrees as meters:** distance/buffer thresholds become meaningless. Reproject appropriately and verify units.
- **Clipping when only selection was requested:** loses outside segments and changes geometry. Compare selected output geometry with source geometry.
- **Join multiplicity mistaken for road count:** multiple mask matches duplicate a source road in a join result. Count distinct road IDs and retain match pairs only if required.
- **Wrong predicate orientation/default:** containment predicates depend on left/right operands; defaults may not express user intent. State predicate explicitly.
- **Assumed schema/IDs or category semantics:** inspect actual field values and verify ID uniqueness before filtering/deduplication.
- **Invalid/empty geometry, silent omissions, or unexamined repair:** count and explain excluded/problem records; check sample locations and output completeness.
- **Misleading success criterion:** a nonempty output or plausible map does not prove correct selection. A zero-row output can be valid, but investigate CRS, predicate, IDs and data coverage before concluding so.

### Geographic diagnosis before predicate repair

Investigate false-looking inclusions or omissions using a map of nearby real roads, source classes, restricted access, divided carriageways, source tiling and grade-separated crossings. A road may be split into multiple source features; one line touching a polygon can meet an intersects predicate while contributing no interior length. Verify retained road IDs and whether full or clipped geometry expresses the real transportation question. Correct the scientific inclusion rule before optimizing or changing code.

## 5. Verify selection correctness and report outcomes

Treat verification as part of the operation, not an optional visual flourish.

1. **Predicate examples:** construct or identify cases expected to pass/fail: road wholly inside; crossing/interior intersection; boundary-only touch; outside; and, for distance, comfortably inside, exactly/near threshold, and outside. Verify expected IDs and document the boundary/tolerance rule.
2. **Invariants:** for row-only selection, selected stable IDs must be a subset of source IDs, satisfy the predicate, and be unique if the deliverable is one row per road. Check attribute conditions, counts, null/problem feature handling, expected geometry types, and that source geometry is unchanged. For clipping, verify geometries lie within the mask and acknowledge changed lengths/shapes/types.
3. **Independent check:** compare selected IDs with a direct per-road predicate or independently constructed boolean mask on a hand-checkable sample. For joins, compare distinct road IDs rather than raw match rows when appropriate. Counts are diagnostic, not proof.
4. **Spatial/CRS sanity:** inspect extent, CRS and units after transformation; plot roads and selection boundary with distinct styles. Check representative edge and outlier features, not just a broad overview.
5. **Output integrity:** if saving, reopen the result and verify row/distinct-ID counts, CRS, fields, geometry type, nulls, and expected geometry. Record predicate, CRS, thresholds and any geometry repair/deduplication so the result is reproducible.

Expected outcome is a documented, reproducible set of qualifying road records (and optionally match information) with original geometries preserved unless geometry editing was explicitly requested. If important metadata or criteria remain unknown, report the affected uncertainty and avoid presenting an arbitrary selection as definitive.

## References and evidence scope

- GeoPandas `GeoDataFrame.sjoin` API: predicate meanings, predicate availability, and join-side geometry behavior: https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html
- GeoPandas projections guide: CRS metadata and reprojection: https://geopandas.org/en/stable/docs/user_guide/projections.html
- GeoPandas `clip` API: CRS requirement and intersection/clipping behavior: https://geopandas.org/en/stable/docs/reference/api/geopandas.clip.html
- GeoPandas spatial indexing guide: automatic indexing in common operations and direct-index use: https://geopandas.org/en/v1.1.1/docs/user_guide/spatial_indexing.html

These references are official GeoPandas documentation, but the inspected API pages are from the current/stable documentation and may not match an older installed stack exactly. Check local versions, available predicates and signatures. Advice about task-specific predicate choice, output requirements, and validation remains conditional on the user's actual objective/data.

## Decision rules and supporting evidence

### predicate-not-vague-spatial-selection

When: The request asks for roads near, in, crossing, touching, contained by, or spatially associated with another geometry.

Action: First define real road entities and whether the question concerns presence, partial in-zone length, containment, access or ownership. Derive geographic inclusion rules before choosing the predicate: intersects for any boundary/interior contact or within/contains for actual containment with oriented operands. A boundary touch is not automatically meaningful in-zone road length. For proximity, define distance units and threshold from task requirements. Use attribute filtering for schema values and combine boolean masks explicitly. If selecting whole road features, filter rows; use clip/overlay only when the requested geometry should be cut or intersected.

Limits: Intersects includes boundary contact; within/contains direction matters and boundary-only cases may not satisfy strict containment. sjoin may produce multiple rows for a road matching multiple mask features; deduplicate by a stable road ID only when the desired output is one row per source road. Predicate availability depends on spatial index; don't imply a spatial join itself edits geometries.

Check: Create explicit representative cases for interior cross, boundary-only touch, wholly inside, outside, and a road matching overlapping mask features. Confirm selected stable IDs and whether each output geometry equals the source or is clipped.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.clip.html)

### crs-properly-transform-before-measurement

When: Spatial operation compares layers or computes distance/buffer/area/length, or input CRS may be missing or incompatible.

Action: Inspect both CRS values and coordinate units; establish whether they genuinely describe the coordinates. Reproject one dataset to the other's appropriate CRS with to_crs before cross-layer operations. For distance/buffer, choose an appropriate local projected CRS with meaningful linear units (or a geodesic approach) and document it. Only set/assign CRS when correcting missing or wrong metadata based on independent evidence; setting CRS does not transform coordinates.

Limits: A projected CRS is not automatically suitable everywhere and may use feet or other units; verify its area of use, distortion and units for the task. Missing CRS cannot safely be inferred from coordinate magnitudes alone. Avoid numeric distance operations in longitude/latitude degrees.

Check: Assert non-null and compatible CRS before spatial operations; inspect CRS axis units; reproject and inspect known locations/extents; independently check distances near threshold using a suitable method.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### select-method-matches-output-intent

When: Choosing a Python method for attribute, spatial, proximity or combined road selection.

Action: Inspect columns, geometry type, IDs, nulls, CRS, and versions first. Use pandas boolean masks for attribute predicates; use GeoSeries/Shapely geometry predicates or sjoin for spatial matching; use spatial indexes/sjoin for many-to-many feature matching; use dwithin or sjoin_nearest only when proximity semantics and units are explicit and supported. Preserve stable source IDs and keep the original road geometry for whole-feature selection. Use clip/overlay only to create new intersected geometries.

Limits: sjoin retains the geometry column from the chosen side and can create one output record per match, so cardinality need not equal source-road count. Right/left orientation changes containment meaning. Available predicates depend on actual index backend/version; consult sindex.valid_query_predicates. Don't rely on a DataFrame index as a durable feature ID unless verified.

Check: Run a tiny hand-checkable example, compare returned stable IDs against direct expected predicates, verify row cardinality/duplicate matching behavior, and confirm output geometry unchanged for selection-only operations.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.clip.html)

### validate-selection-and-output

When: Before treating a road selection result as complete or saving/delivering it.

Action: Validate inputs and outputs against the stated predicate: record source and selected counts; inspect null/empty/invalid geometries and ID uniqueness; test boundary and near-threshold cases; verify attribute values and spatial matches; ensure no unintended duplicates or lost fields; confirm geometry equality for row-only selection or expected geometric change for clip. Reopen exported data and check CRS, schema, IDs, geometry types and counts.

Limits: Counts alone do not prove correctness, and geometry equality can be sensitive to serialization/precision; use topological equality or documented tolerance only where justified. Visual inspection detects gross errors but does not establish completeness. Repair invalid geometry only when necessary and record that repair can alter topology.

Check: Recompute expected IDs independently on a small sample or with direct per-feature predicates, assert predicate-specific invariants, write and reopen a test output, then visually inspect a representative map including boundary cases.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.clip.html), [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### use-indexed-spatial-workflow-when-scaled

When: Spatial comparisons involve many roads and geometries, and direct pairwise predicates would be expensive.

Action: Prefer GeoPandas operations such as sjoin (or overlay/clip when semantically appropriate) that apply spatial indexes automatically; use direct index queries for advanced matching not covered by those operations. Preserve the exact predicate after index prefiltering and verify matches against geometry predicates on a sample.

Limits: Indexes prefilter possible matches and do not replace exact predicates; small or simple cases may be clearer as direct operations. Performance depends on geometry complexity, spatial distribution and stack/version; benchmark representative data rather than promising fixed speedups.

Check: For a representative sample, compare indexed join IDs against direct per-feature geometry predicate results; benchmark on actual data only if performance matters.

Sources: [Spatial indexing — GeoPandas 1.1.1+0.ge9b58ce.dirty documentation](https://geopandas.org/en/v1.1.1/docs/user_guide/spatial_indexing.html), [Spatial indexing — GeoPandas 1.1.1+0.ge9b58ce.dirty documentation](https://geopandas.org/en/v1.1.1/docs/user_guide/spatial_indexing.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance; no executable checks are included in the package, and no independently supplied reference suite was available. A hand-built GeoPandas 1.2.0/Shapely toy exercise checked boundary intersection versus containment, whole-feature selection versus clipping, and duplicate join matches, but this is not broad semantic validation.
- GeoPandas documentation was inspected, including API references that may differ from older installed versions; future agents must check their actual library versions and predicate availability.
- No real user dataset or task-specific road schema, CRS, threshold, or output requirements were provided; rules deliberately require those to be established per task.
