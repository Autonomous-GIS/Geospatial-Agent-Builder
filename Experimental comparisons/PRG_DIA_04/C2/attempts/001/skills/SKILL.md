# Python GIS: managing spatial relationships

## Purpose and scope

Use this guide to define, compute, and validate relationships between vector features in Python: topological predicates, spatial joins, distance/nearest relationships, and geometric overlays. It assumes point, line, and polygon data commonly handled with GeoPandas, Shapely, and pyproj. It does not cover raster analysis, routing, temporal joins, or enforcing a complete GIS topology model. Treat a spatial relationship as a task definition—not merely a call to `sjoin`: the requested meaning, boundary policy, units, expected cardinality, and desired output geometry must be made explicit.

If the task or input data do not specify these facts, inspect and report what is known, identify assumptions, and ask for a domain rule when the choice materially changes the answer. Do not manufacture a threshold, assign arbitrary ties, or infer a CRS solely from coordinate magnitudes.

## Geographic interaction governs spatial predicates

**A topological or distance predicate is a mathematical representation of a claimed geographic relationship.** Determine what places, features or processes interact before selecting within, intersects, touches, nearest or an overlay.

Define the entities: a road crossing a polygon, a residence in an administrative district, a stream entering a watershed, a hospital reachable from a community or an event associated with a place. Each requires distinct rules. An overpass visually crossing a road may not be a functional junction; a point on a political boundary may have legal membership that geometry alone cannot establish; two areas touching at one corner may be weakly connected or geographically separated for the process.

Specify whether a boundary contact counts, whether features can have several legitimate memberships, whether distance is point-to-point, full geometry, network or geodesic, and whether observation accuracy could make a crisp predicate unstable. Do not silently convert overlaps into one-to-one matching or enforce nearest-neighbor matches when multiple influences are scientifically expected. If the process involves network travel or temporal change, do not imply that a planar geometry relation solves it.

Use software only after recording the **real relationship, geographic and temporal support, source accuracy, predicate orientation, match cardinality, boundary policy and possible counterexamples**. Check actual consequences at borders, barriers, holes and multipart regions.

## 1. Define the relationship before coding

Write down:

- **Subject and target:** e.g. each address point against zoning polygons; distinguish left/right operands.
- **Question:** any contact, containment, distance within a limit, nearest target, or actual shared geometry?
- **Boundary policy:** does a point exactly on a polygon border belong? Can it belong to both adjacent polygons?
- **Cardinality:** one-to-one, one-to-many, many-to-many, or nearest with ties retained? What happens to unmatched subjects?
- **Output:** source geometry with related attributes, an explicit pair table, distance values, or new intersection geometries?
- **Measurement model:** planar distance/area in a selected projection or geodesic measurement; units and tolerance.

Topological predicates are not interchangeable. In common Shapely/GeoPandas semantics, `within`/`contains` express interior containment but do not count a boundary-only point as within; `covers`/`covered_by` include boundary points. `intersects` includes any shared point, including boundary contact, and can yield several matches on shared borders. `touches` is specifically boundary contact without interior intersection; `crosses` and `overlaps` encode narrower topological cases, not generic intersection. Predicate direction matters (`point.within(polygon)` differs in operand order from `polygon.contains(point)`). For points on borders, explicitly decide among exclusion, multiple memberships, a domain tie-break (e.g. authoritative zone priority), or a separate ambiguous status. Never quietly keep the first result.

**Choose the representation:**

| Need | Method | Result meaning |
|---|---|---|
| Attach attributes to geometrically related features | `GeoDataFrame.sjoin` | Rows of related feature pairs; retains one input geometry according to `how`; can multiply rows |
| Every pair within a distance threshold | `sjoin(predicate="dwithin", distance=...)` where supported, or a spatial-index candidate query followed by exact distance checks | All pairs within threshold, not just the closest |
| Closest target(s) | `geopandas.sjoin_nearest` | Nearest pair(s); ties may produce multiple rows; optionally add distance column and maximum distance |
| Build shared/partitioned geometry and carry both sides' attributes | `GeoDataFrame.overlay(how="intersection"/"union"/...)` | New geometries, often multiple fragments; not just an attribute join |
| Per-pair exact relation without tabular join | Shapely predicates / operations | Useful for diagnostics, custom logic, and small-sample reference calculations |

A spatial index (GeoPandas `.sindex`, Shapely `STRtree`) accelerates candidate selection. It is not a substitute for the exact predicate. Check available predicates through `gdf.sindex.valid_query_predicates`; do not assume an installed version/backend supports every predicate or parameter.

## 2. Inspect and prepare inputs

Before a relationship operation, inspect row counts, geometry columns and types, stable identifiers, CRS, nulls/empties, validity, duplicate IDs, and extent. Confirm source keys are truly unique if downstream logic assumes that. Preserve IDs rather than relying on DataFrame index labels, which may be duplicated or reset by operations.

```python
# GeoPandas dataframes left and right
for name, gdf in [("left", left), ("right", right)]:
    print(name, len(gdf), gdf.crs, gdf.geometry.name)
    print(gdf.geom_type.value_counts(dropna=False))
    print("null:", gdf.geometry.isna().sum(),
          "empty:", gdf.geometry.is_empty.sum(),
          "invalid:", (~gdf.geometry.is_valid & gdf.geometry.notna()).sum())
print("supported:", left.sindex.valid_query_predicates)
```

Missing, empty, and invalid are distinct conditions. Decide whether missing/empty features are excluded, retained as unmatched, or treated as an error. Examine invalidity reasons and affected features. Repair only deliberately: `make_valid()` may change geometry type or topology. Keep the original geometry/ID and an audit record, compare before/after shape and area/length, and check whether a repair creates a `GeometryCollection` or lines/points that matter. Do not use `buffer(0)` as an undocumented universal fix. Overlay APIs may default to attempting validity repair and/or retaining only a geometry type; set/check `make_valid` and `keep_geom_type` intentionally and inspect warnings/dropped results.

### CRS and units

A CRS gives coordinates their Earth-related meaning. Ensure both datasets have known, compatible CRS metadata before overlay or joining separate sources. `set_crs(...)` assigns the correct metadata to coordinates already expressed in that CRS; it does **not** move coordinates. `to_crs(...)` transforms coordinate values. Never fix a mismatch by relabeling coordinates.

Topological predicates in a common coordinate space can often be evaluated in geographic coordinates, but distances, buffers, areas, and tolerances in GeoPandas/Shapely are planar and use coordinate units. Thus degrees are not metres. For local metric work, choose a suitable projected CRS covering the study area, transform both layers, and document units/distortion. For continental/global work or high-accuracy geodesic distance, use an appropriate geodesic method rather than assuming one planar projection suffices. Confirm CRS area of use, coordinate units, transformed bounds, and a sample scale. A projected CRS is not automatically fit for every task.

## 3. Implementation patterns

### Predicate join

```python
# left points to right polygons; within excludes a boundary-only point
pairs = left.sjoin(right, how="left", predicate="within",
                   lsuffix="site", rsuffix="zone")

# If boundary points should qualify, use the reverse-direction predicate
# supported by the spatial index (point covered_by polygon), or another
# explicitly reviewed rule. Intersects also qualifies but can match both zones.
```

GeoPandas `sjoin` is an attribute/pair relationship: it does not cut geometries. Select `how="left"` when every left feature must remain (unmatched related columns are null); use `inner` when unmatched features should be omitted. The selected `how` also determines which input geometry is retained. Columns with colliding names get suffixes; inspect output fields and joined identifiers. One left feature matching several right features is several output rows, not a duplicate to remove without thought.

### Distance-within-all and nearest

```python
# Project BOTH layers first into a suitable CRS with linear units.
# Check support/signature in the installed GeoPandas version.
within_limit = left_m.sjoin(
    right_m, how="left", predicate="dwithin", distance=250
)

nearest = geopandas.sjoin_nearest(
    left_m, right_m, how="left", max_distance=2_000,
    distance_col="distance_m",
)
```

`dwithin` returns all qualifying pairs, not only one. `sjoin_nearest` returns the closest geometry or geometries; equal-distance targets (including multiple intersections at distance zero) can create multiple records for one input. A `max_distance` limits the search and changes the meaning to nearest within that cutoff: unmatched rows are not evidence that no target exists anywhere. Distances are in CRS units. If policy requires exactly one target, apply an explicit domain rule after preserving/diagnosing ties, and expose tie/unmatched status.

### Overlay

```python
shared = geopandas.overlay(
    left_m, right_m, how="intersection",
    keep_geom_type=False, make_valid=False,
)
```

Use overlay when the intersecting fragments, boundaries, or measures of the shared geometry matter. Select among `intersection`, `union`, `identity`, `symmetric_difference`, and `difference` based on the set operation needed. Overlay can split a feature into multiple pieces and produce lower-dimensional contacts; `keep_geom_type=True` may discard results of another geometry type. The sample deliberately uses `make_valid=False` to fail visibly if invalid inputs remain; either repair beforehand with an audit or make the repair choice explicit. Do not expect overlay output row count to equal either input count.

### Explicit boundary diagnostic helper

For pairwise QA (not a replacement for an indexed layer join), the optional `spatial_relations.py` helper accepts one point WKT and polygon WKT and classifies the pair as `inside`, `boundary`, `outside`, `missing`, or `empty`. It raises on invalid or wrong-type non-empty inputs instead of silently guessing. The helper is Shapely 2-compatible and is included for reusable edge-case tests; large datasets should use GeoPandas spatial joins and apply an explicit boundary policy. `boundary` is a diagnostic status, not a rule for assigning a feature to one of multiple adjacent polygons.

```python
from spatial_relations import classify_point_in_polygon
status = classify_point_in_polygon(point.wkt, polygon.wkt)
# decide explicitly whether status == "boundary" counts as a match
```

## 4. Performance without changing meaning

- Start with the high-level GeoPandas spatial join/overlay and built-in spatial indexing.
- Reduce input to relevant features using a valid study-area filter, and select only necessary attributes (while retaining IDs and geometry).
- For repeated predicates against one complex geometry, prepared geometries or vectorized Shapely operations may help; benchmark in the installed versions.
- For large data, consider spatially partitioned processing or a spatial database, but preserve exact predicate, CRS, boundary, and tie semantics. A bounding-box candidate hit is not an exact match.
- Avoid Python nested loops over every pair unless the dataset is small or the loop is a trusted validation baseline. Do not use a faster approximation without a quantified error policy.

### Geographic counterexample and failure diagnosis

Check a point on a shared border, a point in a polygon hole, a river touching a basin edge, overlapping service areas and two crossing but nonconnected roads where relevant. Confirm whether the geographic interpretation expects zero, one or many matches. If outputs differ, investigate whether the source coordinates, real-world connection, administrative rule, data resolution or predicate orientation explains it before editing SQL/GeoPandas operations. A passing geometry predicate is not independent evidence that two places are accessible to one another.

## 5. Verify the result

Verification should test the definition, not merely that the API ran or that the output looks plausible.

1. **Reconcile IDs/cardinality:** report input/output feature and row counts; count matched and unmatched left IDs, matches per ID, duplicate pair IDs, null related IDs, and duplicate source keys. Compare observed cardinality with the stated one-to-one/one-to-many expectation. A left join can have more rows than its left input.
2. **Check emitted pairs:** on a sample and on adversarial cases, re-evaluate the chosen exact Shapely predicate directly. Test an interior point, exterior point, boundary point, touching polygons, overlapping polygons, empty/null geometries, and equidistant nearest targets as applicable. Compare indexed results to an unindexed small-data baseline.
3. **Check distances:** assert distances are nonnegative and in the documented units; intersecting pairs have zero distance. Confirm every `dwithin` pair is within the threshold and, for nearest, no closer target exists in a small direct baseline. Test a point just below, at, and above the cutoff according to the documented inclusive/exclusive policy.
4. **Check overlay geometry:** each intersection fragment should lie within both input features (within numerical tolerance); sum areas/lengths only after deciding whether overlapping inputs cause double counting. Reconcile dropped geometry types and warnings.
5. **Check geometry/CRS integrity:** verify output geometry column, CRS, null/empty/invalid counts, geometry types, and plausible bounds. For repairs, compare changes to originals and domain invariants.
6. **Reproducibility:** record source IDs, method and operand order, predicate, join type, boundary policy, CRS/units, threshold and its inclusivity, geometry-repair decisions, software versions, and tie resolution. Keep ambiguous/unmatched cases visible.

Example audit snippets:

```python
# Replace 'site_id' and 'zone_id' with stable source identifiers.
match_counts = pairs.groupby("site_id")["zone_id"].count()
unmatched = pairs.loc[pairs["zone_id"].isna(), "site_id"].unique()
multiple = match_counts[match_counts > 1]

# Check that an intersection overlay did not leave invalid output.
assert shared.crs == left_m.crs
bad = (~shared.geometry.is_valid) & shared.geometry.notna()
assert not bad.any()
```

Do not interpret `count()` as a count of unique features without checking IDs. Do not call matches “correct” merely because geometry is valid; domain meaning, source quality, scale, positional uncertainty, and temporal currency remain assumptions outside geometric computation.

## Common failure modes

- **Wrong predicate or operand direction:** apparent plausible but wrong membership. Write the pair question in plain language and test boundaries.
- **Treating `intersects` as exclusive assignment:** shared borders legitimately produce multiple matches. Define ambiguity/tie policy.
- **Degrees mistaken for metres:** threshold may be off by orders of magnitude. Inspect CRS units and transform/use geodesic calculations.
- **`set_crs` used instead of `to_crs`:** coordinate values are mislabeled, shifting locations. Verify extents and known control points.
- **Silent row multiplication:** join result is aggregated as though one row equals one input feature. Audit stable IDs and per-feature matches.
- **Nearest assumed to be unique or global:** ties create multiple rows; a maximum distance excludes farther matches. Retain ties and distinguish beyond-cutoff from no candidate.
- **Repair/drop defaults unnoticed:** validity repair or geometry-type filtering changes results. Make choices explicit and audit changes/warnings.
- **Confusing relationship with overlay:** `sjoin` attaches attributes; overlay creates new pieces. Select based on required geometry.
- **Ignoring positional accuracy:** exact topology can overstate certainty when data have different scales/measurement error. Use a documented tolerance or uncertainty model only when justified; do not invent one.

## Assumptions and limits

These methods operate on 2D planar geometry in GeoPandas/Shapely; Z is not ordinarily part of planar relationship predicates. They do not establish real-world legal ownership, network connectivity, temporal validity, or positional certainty. A geometry predicate answers a mathematical question about supplied coordinates—not necessarily the user's full domain question. API signatures and supported predicates evolve; check the installed package versions and documentation, especially for `dwithin`, overlay repair options, and index behavior.

## Reference basis

- [GeoPandas `sjoin` API](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html) — predicates, join behavior, and supported-index predicate discovery.
- [Shapely predicates](https://shapely.readthedocs.io/en/latest/predicates.html) — topological predicate semantics including `covers`.
- [GeoPandas projections guide](https://geopandas.org/en/stable/docs/user_guide/projections.html) — CRS meaning, assignment, and reprojection.
- [GeoPandas `sjoin_nearest` API](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html) — distance units and tied nearest results.
- [GeoPandas `overlay` API](https://geopandas.org/en/stable/docs/reference/api/geopandas.overlay.html) — set operations, geometry type filtering, validity handling.

These references were inspected for the cited API semantics during this build. No installed-environment integration test or independent evaluation of this skill was available; verify API signatures against the future agent's installed software.

## Decision rules and supporting evidence

### predicate_semantics

When: A spatial match must represent a topological relationship, such as point-in-polygon or contact.

Action: Identify the actual geographic relation first—physical overlap, administrative membership, functional connection, neighborhood influence or transport reachability—and whether boundaries, barriers or positional uncertainty matter. Derive subject direction and boundary inclusion from the phenomenon; only then choose within/contains for interior relations or covered_by/covers for boundary-inclusive matching; use intersects/touches only when contact itself is the intended relationship. Confirm predicate support in the installed spatial index.

Limits: Predicate meaning depends on operand order. Intersects includes shared boundaries and may yield multiple matches for points on polygon borders. Do not use overlaps as a generic synonym for intersection. Predicate support varies by installed backend/version.

Check: Test representative interior, exterior, and exactly-on-boundary pairs, and inspect match multiplicity for shared boundaries.

Sources: [Predicates — Shapely 2.1.1 documentation](https://shapely.readthedocs.io/en/latest/predicates.html)

### crs_for_relationships

When: Inputs come from separate sources, or a relationship uses distance, area, buffer, or numerical tolerance.

Action: Inspect both CRS values and geometry coordinate units. Transform geometries with to_crs to a suitable common projected CRS for local planar metric work; use an appropriate geodesic method for broad/global distance work. Assign metadata with set_crs only when the coordinate reference is already known and missing.

Limits: Never repair a CRS mismatch by merely overwriting CRS metadata. A projected CRS is not automatically appropriate for every region or measurement; document distortion/units and use domain-appropriate projection. GeoPandas/Shapely geometric operations are planar.

Check: Check source CRS metadata and units before and after transformation; confirm transformed extents are plausible and sample distances have meaningful expected units and scale.

Sources: [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### geometry_audit_before_repair

When: Predicates or constructive operations encounter null, empty, or invalid geometries, or results differ unexpectedly.

Action: Count null, empty, and invalid geometries; inspect invalidity reasons and representative records. Decide explicitly whether to exclude, preserve as unmatched, repair with make_valid, or fail fast. Compare repaired geometries with originals and preserve an audit trail before relying on them.

Limits: Automatic make_valid can change geometry type or topology and is not a neutral cleanup. Do not silently drop failures or assume buffer(0) is equivalent. Ensure output geometry types are compatible with downstream assumptions.

Check: Report before/after null-empty-invalid counts; review changed types and geometry differences; test expected area/length/topological invariants or visually inspect sensitive repaired features.

Sources: [GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.overlay.html)

### match_output_to_method

When: Choose how to encode a relationship between two vector layers.

Action: Use sjoin for attribute linkage while retaining input feature geometry; choose left/inner/right deliberately and plan for one-to-many/many-to-many rows. Use sjoin_nearest for nearest-by-planar-distance matches and set a defensible max_distance when appropriate. Use overlay/intersection when the actual shared/partitioned geometries and their areas or lengths are required. For distance-within-all-pairs use dwithin, not nearest.

Limits: Nearest returns all equidistant nearest matches, so it may not be one result per input. Overlay creates new geometries and may change/drop geometry types; inspect keep_geom_type. Distances and overlays are planar and depend on suitable CRS. Check package version signatures, valid predicates, and output schema.

Check: Check each operation produces the intended geometry: joins should retain input geometry, nearest distances should be zero for intersecting pairs and nonnegative otherwise, and overlay intersections should lie in both source geometries. Compare a small sample to direct Shapely operations.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.overlay.html)

### audit_cardinality_and_results

When: A spatial relationship result will feed analysis, reporting, or persistence, especially where input keys are expected to be unique or one-to-one.

Action: Create stable unique source IDs before joining. Report input counts, matched/unmatched IDs, duplicates, rows per source feature, null geometry counts, and output geometry/CRS. Do not drop duplicates or select an arbitrary first match to force one-to-one; resolve multiple matches with explicit business logic or preserve them. Record method, predicate, CRS, tolerance, and relevant library versions.

Limits: A left join preserves unmatched left records but row count can increase for multiple matches. Index filtering is only a candidate-generation optimization; final exact predicate results are the relationship. Do not mistake row count for feature count.

Check: Assert key uniqueness at input where required; validate expected one-to-one/one-to-many cardinality; verify each emitted pair directly on a sample; reconcile matched and unmatched source IDs and compare counts to an independently computed baseline.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The executable helper was tested only with five self-authored point/polygon cases (interior, boundary, polygon hole, missing, empty); this does not validate the broader guidance or all Shapely versions.
- No independently supplied reference suite, independent semantic review, or skill-versus-baseline evaluation was available.
- GeoPandas join/overlay code examples are guidance only and were not run as an end-to-end project-data integration test; adapt to installed API versions, CRS, data schema, and domain boundary/tie rules.
- The scope is planar 2D vector relationship management; it does not determine legal/domain truth, network connectivity, temporal validity, or positional uncertainty.
