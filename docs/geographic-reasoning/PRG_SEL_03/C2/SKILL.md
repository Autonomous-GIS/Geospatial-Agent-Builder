# Python vector spatial extraction

## Purpose and assumptions

Use this guide to extract vector features by an area of interest (AOI) or another vector layer with Python GIS tools. It covers record selection, geometric clipping, and overlay—not rasters, geocoding, networks, or remote sensing. A request for “extract” is ambiguous: do not assume it means clip. Ask if possible; otherwise state whether you retain complete features or trim geometries. Preserve raw inputs and provenance.

Examples use GeoPandas with Shapely. Check installed versions and API support: GeoPandas/Shapely and spatial-index backends evolve. Check actual CRS and source metadata; never invent missing CRS. Geometry operations are planar and operate on stored coordinates; they do not establish source accuracy, legal boundary status, or completeness.

## Geographic meaning precedes vector extraction

**Extracting features is a choice about which geographic entities and portions of space belong in the analysis—not simply a clipping command.** First determine whether the AOI is a physical process boundary, an administrative reporting region, a sampling footprint or a convenience window. For roads, streams, parcels, watersheds and populations, preserving the whole feature or retaining only its in-zone portion may yield substantively different answers.

1. **Define the unit and boundary:** Is the question about roads that serve a district, roads with any length inside it, parcels intersecting a zone, or hydrologic features connected to a catchment? A border contact does not always constitute meaningful membership; a river or transit route may matter beyond the AOI.
2. **Choose whole-feature versus partial-feature semantics:** Select complete source features for a list of interacting objects; clip for in-area geometry and measurements; overlay when source/target zones and attributes jointly determine output. Splitting road segments or ecological patches can alter their apparent length, topology, identity or landscape function.
3. **Decide what to do with shared or artificial borders:** A feature crossing jurisdictions can be relevant in more than one place, but it should not automatically be counted as the full feature length in each. Overlapping AOIs can produce legitimate multi-membership or double counting depending on the desired estimand.
4. **Respect spatial evidence:** Inspect source coverage, scale, CRS, positional precision, invalid edges and the location of any multipart feature. Fast rectangular queries often only find candidates; exact geographic claims require the appropriate spatial relation.
5. **Diagnose output geography before optimizing:** A gap following the AOI border may be from clipping; a disconnected network may be a study-window artifact; a duplicated boundary feature may be multi-matching rather than two independent objects.

**Decision record:** geographic question, entity meaning, AOI and its role, inclusion/boundary rule, whole versus clipped feature, measurement and connectivity implications, and uncertainty. Select the Python operation only after these are established.

## Pick the operation by output meaning

| Need | Method | Output semantics |
|---|---|---|
| Retain each source feature that meets a spatial condition, with its complete original geometry | `geopandas.sjoin` then select source records (or filter with an explicitly chosen predicate) | Attributes/geometry remain from the source side; spatial join can produce repeated source rows for multiple AOI matches. |
| Keep only geometry within an AOI boundary | `geopandas.clip` | Cuts geometries at the total boundary of the mask; it does not merely select records. |
| Compute spatial intersection and carry attributes from both datasets | `geopandas.overlay(..., how="intersection")` | Produces new intersection geometries and joined attributes. Specify geometry-type retention and repair policy. |
| Restrict by non-spatial criteria | Pandas attribute filter | Does not perform any spatial test. Combine explicitly with a spatial condition if required. |

`clip` with multiple mask polygons uses the total boundary (their combined footprint), so it does not inherently preserve which AOI polygon produced each piece. Use overlay or an explicitly grouped approach if per-AOI identity matters. A four-number rectangle mask can use a faster approximate/edge-case-specific path; prefer a polygon mask/full topology operation where exact edge behavior matters.

## State the predicate, including boundaries

Choose the predicate that expresses the requirement, not the one that merely returns a plausible count.

- `intersects`: any shared space, including point/line boundary contact. Good for “any part touches/overlaps AOI.”
- `within` / `contains`: directional; use `feature.within(aoi)` or `aoi.contains(feature)` for complete containment. Boundary-only cases are not the same as an interior point.
- `covered_by` / `covers`: directional containment that allows boundary points; use when edges should count as inside. Equivalent direction is `covered_by(feature, AOI)` or `covers(AOI, feature)`.
- `touches`: shared points only at boundaries; useful when boundary contact alone is a distinct class.
- For distance-based inclusion (`dwithin`, buffer), establish a suitable projected CRS and documented units first. Do not apply metre thresholds to longitude/latitude degrees.

Before processing, test representative geometries wholly inside, outside, crossing, touching only, and lying along the boundary. Confirm the predicate direction and the intended inclusion of every case. The `sjoin` predicate set is spatial-index/backend-dependent; inspect `left.sindex.valid_query_predicates` or `right.sindex.valid_query_predicates` for the installed environment.

## CRS and coordinates

1. Inspect each layer's `.crs`, bounds, and representative coordinates; check geometry types and intended geography. Extents that do not plausibly overlap often signal wrong/missing CRS, axis/coordinate errors, or truly disjoint data.
2. If CRS metadata are present but differ, transform one layer using `.to_crs(common_crs)`. If CRS is absent, recover it from authoritative source metadata, then use `.set_crs(...)` only to assign known metadata. `set_crs` labels/interprets existing coordinates; it does not transform them. Never “fix” a mismatch by assigning the other layer's CRS blindly.
3. For distance/area, select a fit-for-purpose projected CRS appropriate to location, extent and units. Geographic CRS coordinate-space operations are not metric measurements. Projection/datum choices can introduce distortions; disclose assumptions relevant to precision.

## Practical implementation patterns

Use stable, unique source identifiers in place of the placeholder `source_id`. Read the intended file layer explicitly for multi-layer formats and preserve an untouched input copy. Paths below are illustrative.

```python
import geopandas as gpd

features = gpd.read_file("features.gpkg", layer="features")
aoi = gpd.read_file("areas.gpkg", layer="areas")

# Validate CRS before transforming. Never guess a missing CRS.
if features.crs is None or aoi.crs is None:
    raise ValueError("Resolve missing CRS from authoritative metadata first")
if features.crs != aoi.crs:
    aoi = aoi.to_crs(features.crs)  # choose common CRS deliberately

# Choose/confirm a stable, unique identifier; create one only as a temporary
# row key if input has no durable identifier and preserve provenance.
features = features.copy()
features["_source_row"] = range(len(features))

# Whole-feature selection; predicate is an explicit semantic choice.
joined = gpd.sjoin(
    features,
    aoi[["geometry"]],
    how="inner",
    predicate="intersects",
)
selected = features.loc[
    features["_source_row"].isin(joined["_source_row"].unique())
].copy()

# Different task: trim the geometries to the AOI union boundary.
clipped = gpd.clip(features, aoi, keep_geom_type=False)

# Different task again: intersection pieces with attributes from both sides.
# Overlay may repair invalid inputs by default; decide and audit that behavior.
intersections = gpd.overlay(
    features, aoi, how="intersection", keep_geom_type=False, make_valid=False
)
```

Notes:

- The temporary `_source_row` is only a run-local key; replace it with a durable source key if one exists. If one source feature intersects multiple AOI features, `joined` may contain multiple matches, while `selected` above deliberately emits each source row once. Preserve the join table or AOI ID if the task needs match relationships.
- The shown overlay uses `make_valid=False` to fail instead of silently altering invalid input. On failure, inspect invalid geometries; repair a working copy explicitly, record affected IDs and types, and rerun. If setting `make_valid=True`, audit what changed. GeoPandas overlay supports uniform input geometry types; verify the installed API and data types.
- For polygon-only outputs, set `keep_geom_type=True` only when dropping line/point results is intended; otherwise retain/report mixed/lower-dimensional results. In `clip`, `keep_geom_type` has its own type-retention behavior. Don't silently discard warnings or components.
- `sjoin` is a predicate join, not an intersection geometry operation. Its output geometry comes from the retained side (`how` controls join style); it does not cut features. Confirm left/right orientation and join type.
- At large scale, leverage index-backed joins, a database spatial query, or GDAL/OGR rather than Python loops. A bounding-box query is only a candidate prefilter; apply the exact predicate after it. Validate the large-data route against a small, hand-checked sample.

## Preflight, common failures, and recovery

- **Empty output:** first inspect CRSs, bounds, valid predicate, predicate direction, null/empty geometries and true spatial disjointness. Do not call it a successful extraction until diagnosed.
- **Unexpectedly large output:** check whether boundary-touching features count, whether a join duplicates features for multiple AOI matches, and whether a broad/incorrect AOI or CRS is in use.
- **Invalid geometry/topology error:** report invalid IDs/reasons; repair only on a working copy using a documented method. Check post-repair type, components and area/length changes; `make_valid` can change geometry types. Do not silently drop failures.
- **Unexpected lower-dimensional or multipart outputs:** intersections at polygon edges can be lines/points; clipping and overlay may change geometry type. Decide whether those results matter and make type retention explicit.
- **CRS mismatch or wrong placement:** transform coordinates with `to_crs` only after confirming source CRS; do not relabel coordinates. Compare bounds and location before/after transformation.
- **Schema changes or output corruption:** stable IDs and field names/types may be altered by drivers or file formats. Inspect available layers and round-trip the saved output rather than trusting a successful write call.
- **Antimeridian/global data, precision tolerances, or legally significant boundaries:** simple planar workflows may be inadequate. State limitations and choose a domain-specific geodetic/topological process; do not imply a tolerance or accuracy not requested.

### Geographic validity check

Test a route crossing a jurisdiction, a stream touching an area boundary, a polygon with a hole, a multipart feature and overlapping reporting areas when applicable. Verify whether selected output rows still represent complete geographic features and whether clipped pieces should count independently. Compare length/area or aggregated totals before and after extraction on the *same* geographic support; do not interpret clipped-network disconnections or new AOI-edge gradients as physical barriers or natural patterns. Review sample features visually and preserve stable IDs for cross-boundary reconciliation.

## Verification and expected outcome

A defensible run can explain the chosen semantics and predicate; input/output CRS; software versions; source layers and IDs; invalid/empty handling; counts and any duplicates/drops; output schema/geometry types; and output location. Keep a small processing log and avoid overwriting the originals.

Check correctness in layers:

1. **Input inventory:** layers, feature counts, stable IDs, schema, CRS, bounds, geometry type, null/empty/invalid counts.
2. **Semantic test:** hand-check inside/outside/crossing/touching examples; selection keeps original geometries, clipping yields intersections, and overlay carries required attributes.
3. **Invariants:** for selection, each output ID exists in source and each selected geometry is unchanged (topological equality or stable WKB as suitable); each selected feature satisfies the chosen predicate against AOI. For clipped/intersection geometry, result should be within/intersect the AOI as intended and be topologically equal to source∩AOI where the operation specifies that; check nonempty results and expected type policy.
4. **Cardinality and provenance:** compare distinct source IDs with row count; explain one-to-many AOI matches and any deduplication, dropped rows, repair, or component filtering. Do not require output row count to equal input count for clipping or one-to-many joins.
5. **Output round-trip:** write to a new path, reopen it, and compare CRS, schema, feature and distinct-ID counts, geometry types, empties/validity, and sample geometries. For important work, compare a small sample with an independently computed Shapely predicate/intersection or a trusted GIS implementation.
6. **Visual sanity check:** plot source/AOI/output together for representative areas, particularly boundaries and anomalous features. Visual inspection supplements—not replaces—predicate and geometry checks.

Do not claim correctness solely because code ran, a map looks plausible, or output is nonempty. Report unresolved metadata and assumptions; descriptive extraction may still be useful when a noncritical field is unknown, but an unresolved CRS or output-semantic ambiguity can invalidate the spatial result.

## Evidence and scope notes

This guidance is based on inspected official GeoPandas API/user-guide material for `sjoin`, `clip`, CRS management and `overlay`, and the Shapely predicate reference. API pages evolve; verify installed versions and current signatures. No end-to-end GIS dataset or output was available here, so the example workflow is guidance, not validation on a user's data.

## Decision rules and supporting evidence

### choose-output-semantics

When: The request says extract/select features, but does not clearly say whether geometries should be cut at the AOI.

Action: Establish what geographic entities and actual in-region relationships are requested before deciding whether feature identity or only in-AOI geometry matters. Define the role of the study boundary (jurisdiction, real barrier, reporting mask or sampling window) and consequences for length, topology and counting. Then choose sjoin/filter to retain whole features, clip to measure in-area geometry, or overlay for explicit intersection units and attributes. Use clip or intersection overlay for truncation; use overlay if resultant geometries and attributes from both layers are needed.

Limits: Clip is not equivalent to selecting records. Spatial joins can create multiple rows per source feature for multiple matching AOI features; retain or deduplicate matches according to the output requirement and a stable source identifier.

Check: Compare one input feature crossing the boundary: selection retains its full geometry, while clipping truncates it. Verify that output geometry and row cardinality match the stated meaning.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.clip.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### require-crs-integrity

When: Inputs have different CRS metadata, missing CRS, suspicious coordinate bounds, or distance/area thresholds are involved.

Action: Inspect CRS and plausible bounds before processing. Reproject one layer with to_crs to a shared suitable CRS; never use set_crs as a substitute for transformation. If metadata are missing, recover authoritative CRS from source metadata/provider before setting it; if uncertain, stop geometric overlay and report unresolved CRS rather than guessing. For distance/area, choose a fit-for-purpose projected CRS with relevant units/extent.

Limits: Matching CRS identifiers do not guarantee source-coordinate correctness or accuracy. Avoid treating projected output as geodetically exact; datum transformations and projection distortion may matter.

Check: Log each input CRS, chosen common CRS, transformation, and units. Inspect bounds/location before and after reprojection and confirm the two extents sensibly overlap.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.clip.html), [Projections — GeoPandas 1.1.2.dev104+g3a911eb2c.d20260617 documentation](https://geopandas.readthedocs.io/en/latest/docs/user_guide/projections.html)

### match-predicate-to-inclusion

When: The task does not explicitly define what counts as inside/intersecting, especially for features touching AOI boundary or aligned with target polygons.

Action: Specify predicate and orientation before coding. Use intersects for any shared space, including boundary touch; within for source geometries completely inside AOI (with boundary behavior per DE-9IM semantics); covered_by to include boundary-aligned/on-boundary components; use contains/covers with AOI as left operand where applicable. For 'any part within' and arbitrary crossing lines, intersects is generally appropriate. Test direction: covers(AOI, feature) and covered_by(feature, AOI) correspond.

Limits: Do not treat within, contains, covers, and intersects as interchangeable. Predicate availability for sjoin is spatial-index dependent; test valid_query_predicates. Geometric predicates are planar and exact to stored coordinates, not uncertainty-aware.

Check: Construct explicit inside, outside, crossing, touching-only, and boundary-contained test geometries and assert expected predicate results; include zero-result and boundary cases.

Sources: [Predicates — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/predicates.html), [Predicates — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/predicates.html), [Predicates — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/predicates.html)

### preserve-and-audit-data

When: Geometries are missing, empty, invalid, or output feature counts/types/schema differ unexpectedly from inputs or expected results.

Action: Keep immutable source copy and stable source IDs. Before operations, count null/empty and invalid geometries; document exclusions or apply explicit repair (e.g. make_valid) to a working copy, then inspect changed types and components. For clip/overlay, decide whether lower-dimensional output types are valid for the task; make keep_geom_type behavior explicit and account for dropped components. After writing, read the file back and compare schema, CRS, IDs, geometry types, counts, empties, and validity.

Limits: Repair changes geometry and may create multipart or mixed-dimensional results; automatic repair is not a substitute for examining outcomes. File formats may truncate field names, alter types, or have constraints.

Check: Retain a processing report with input/output counts, missing/empty/invalid counts, repair/drop counts and IDs. Round-trip the output and assert CRS/schema/IDs, nonempty geometries, validity where required, and predicate/intersection invariants.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.overlay.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.overlay.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.clip.html)

### select-implementation-and-check

When: Choosing a Python implementation or optimizing extraction for moderate-to-large vector layers.

Action: Use GeoPandas read_file with explicit layer/engine when needed, sjoin for attribute-preserving selection, clip for geometric trimming, and overlay intersection when both sides' attributes matter. For large data, use a spatial index-backed join, bbox prefilter only as a candidate step (not final predicate), or database/GDAL processing; verify software version and predicate support. Avoid one-geometry-at-a-time Python loops where vectorized GeoPandas/Shapely or indexed queries are available.

Limits: APIs and predicate support vary by GeoPandas/Shapely/spatial-index backend versions. GeoPandas clip with a four-value rectangle uses a faster but potentially less exact edge-case algorithm; use polygon mask/full intersection when exact topology matters. Large data may exceed memory; scale via storage/query engine appropriate to workflow.

Check: Record Python and GIS-library versions, I/O engine, predicate and output semantics. Confirm predicate support from `.sindex.valid_query_predicates`; run a small hand-verifiable sample, then verify output count and geometries after serialization.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.clip.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independently supplied reference suite or user dataset was available; all six executable cases are builder-authored synthetic geometries and test selected predicates/semantics only.
- The examples were run with the workspace's GeoPandas 1.2.0 and Shapely 2.2.0; other versions, drivers, spatial-index backends, CRS transformation grids, and file formats require local verification.
- No claim is made that the skill has been evaluated on unseen operational tasks or improves a baseline agent.
- Planar topology examples do not establish geodetic accuracy, dataset completeness, legal boundary validity, or suitability for global/antimeridian datasets.
