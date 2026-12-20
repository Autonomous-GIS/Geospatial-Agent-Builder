# Python point-in-polygon GIS analysis

## Purpose and scope

Use this skill to answer questions such as “which polygon contains each point?”, “which points are in/on/outside these polygons?”, and “how many eligible observations fall in each polygon?” It covers vector workflows with GeoPandas, Shapely and pandas. It does not decide legal boundary ownership, coordinate accuracy, or domain-specific tie-breaking. Ask for clarification when boundary or overlap policy changes the requested answer; if unattended, state a defensible assumption and preserve ambiguity rather than silently forcing one match.

Inputs are presumed to be GeoDataFrames with point and polygon geometries and (ideally) stable unique IDs. Confirm this rather than presuming file schema or coordinate reference system (CRS). Keep source data immutable; work on copies and preserve provenance.

## Geographic assignment precedes point-in-polygon predicates

**Point-in-polygon is a decision about the relationship between an observed event and an area, not merely a geometry predicate.** Establish what a point represents (home address, event site, geocoded institution, sensor, population-weighted origin), what an area represents (jurisdiction, service district, ecological zone, hazard region), and why it is being assigned.

1. **Define substantive membership:** Administrative residence may require official addresses, not just spatial inclusion; a monitor point represents an instrument, not necessarily the entire region. Spatial inclusion cannot independently prove service eligibility or jurisdiction.
2. **Choose boundary semantics from geography:** An address on a county border may be ambiguous, while a hazard event touching a boundary may legitimately count. If zones overlap and represent real multiple memberships, preserve them; only force one unit if a defensible priority or assignment rule exists.
3. **Assess observational accuracy:** Rounded, generalized or geocoded points can be less precise than the target polygons; a strict inclusion decision may be unwarranted near a boundary. Record unresolved positional uncertainty.
4. **Define the counting unit:** Repeated rows may be multiple observations, duplicate uploads or a single person/event. Choose rows, distinct events, people or weighted observations deliberately.
5. **Implement CRS matching and polygon predicate only after defining the above**, retaining original IDs and geometry.

**Decision record:** observed point, polygon meaning, source accuracy/date, actual membership, boundary and overlap policy, count units and limitations. A technically correct spatial join need not prove a correct geographic assignment.

## Decide before coding

1. **What geographic assignment is actually required?** Identify what the observed point and polygon represent and why assignment is needed (physical inclusion, legal membership, descriptive location or event aggregation). Only then choose a spatial join for matching attributes, overlay for constructing intersection geometries or direct Shapely predicates for small sets. The software operation must follow the geographic membership rule.
2. **What does “inside” mean?** `within` (point as left geometry) excludes polygon boundary; `covered_by` includes boundary. `intersects` with points left also includes boundary. Confirm supported predicates via `points.sindex.valid_query_predicates`. For adjoining polygons, an edge/vertex point may match more than one under boundary-inclusive logic. Holes are excluded from polygon interiors. Multipart polygons work as one geometry but may need separate feature IDs if the task is component-level.
3. **Can results be unmatched or ambiguous?** The correct cardinality may be zero, one, or many matches per point. Preserve stable IDs and a match table; do not call `drop_duplicates()` to disguise overlaps or shared edges. Resolve one-to-one only from an explicit business/domain rule.
4. **What is the unit to count?** A source row, distinct point ID, or weighted observation can yield different totals. Decide whether duplicate records count and whether a multi-matching point contributes to each polygon, one polygon, or none.
5. **Are geometries and coordinate metadata fit for use?** Inspect CRS, bounds, null/empty geometries, geometry type, and validity. Never infer missing CRS from plausible-looking coordinate values alone.

## CRS and geometry preparation

- Inspect `points.crs` and `polygons.crs`. If either is missing, find authoritative metadata before proceeding. `set_crs()` assigns meaning to existing coordinates; it does **not** reproject them. `to_crs()` transforms coordinates and requires a known source CRS.
- For a topological point-in-polygon test, ensure both layers represent coordinates in the same CRS; reproject a copy of one if necessary. For distance/area thresholds or area summaries, use an appropriate projected CRS with understood units. GeoPandas/Shapely geometry operations are planar and do not use Z for matching.
- Check geometry quality first: `.geometry.isna()`, `.geometry.is_empty`, `.geometry.is_valid`, and `.geometry.geom_type`. Distinguish missing/empty from valid outside points. Polygon and MultiPolygon are usually expected; unexpected GeometryCollections need inspection.
- Do not automatically “fix” all geometries. If repair is justified, use a copy, choose and document a method based on source meaning, then inspect changed shapes and types. `make_valid` can return a GeometryCollection or non-polygonal output; filter components only under a documented policy. Holes and multipart components have meaning. Keep before/after diagnostics and an audit trail.

## Implementation pattern: spatial join

```python
import geopandas as gpd

# Inputs: points and polygons, each with stable unique IDs.
point_id = "point_id"
polygon_id = "polygon_id"

assert points[point_id].notna().all() and points[point_id].is_unique
assert polygons[polygon_id].notna().all() and polygons[polygon_id].is_unique
if points.crs is None or polygons.crs is None:
    raise ValueError("Determine CRS from authoritative metadata before matching")
if points.crs != polygons.crs:
    points = points.to_crs(polygons.crs)  # only if each source CRS is correct

# Inspect support instead of relying on defaults/version assumptions.
valid = points.sindex.valid_query_predicates
predicate = "within"  # strict interior; boundaries do not match
if predicate not in valid:
    raise ValueError(f"Predicate {predicate!r} not supported: {valid}")

# Left join keeps unmatched points; it can still yield >1 row per point.
right = polygons[[polygon_id, "geometry"]]  # add only needed attributes
matches = gpd.sjoin(
    points[[point_id, "geometry"]], right,
    how="left", predicate=predicate,
)
```

Use `predicate="covered_by"` when the task explicitly includes boundary points and the installed spatial-index backend supports it; alternatively test `intersects` with points on the left. Never rely on the default (`intersects`) without considering boundaries. Check the installed GeoPandas/Shapely/GEOS versions if the API or predicate set differs. `sjoin` transfers attributes; it does not create an intersection geometry.

For a small direct check, Shapely predicate orientation matters: `polygon.contains(point)` corresponds to `point.within(polygon)` and excludes the polygon boundary; `polygon.covers(point)` includes it. For repeated checks against one geometry, Shapely prepared geometry can improve speed. For large layers, prefer GeoPandas spatial-index-backed joins over nested Python loops, while verifying exact predicate behavior on a sample.

## Assignment diagnostics and aggregation

```python
# A stable polygon ID is carried through the join; null means no match.
per_point = matches.groupby(point_id)[polygon_id].nunique(dropna=True)
zero = per_point.reindex(points[point_id], fill_value=0).eq(0)
multiple = per_point.gt(1)

# Example counts distinct point IDs per polygon; define eligibility first.
matched = matches.loc[matches[polygon_id].notna()]
counts = (matched.groupby(polygon_id)[point_id]
          .nunique().rename("n_points"))
polygon_summary = polygons.merge(counts, on=polygon_id, how="left")
polygon_summary["n_points"] = polygon_summary["n_points"].fillna(0).astype("int64")
```

If each point must count once globally, do not sum polygon counts until zero- and multi-match cases have been handled according to the explicit policy. To count input rows instead of unique entities, use row count after excluding unmatched rows, and explain possible duplicate records. For weighted sums or means, define null/weight treatment. Preserve polygons with zero matches by starting from all input polygons and left-merging grouped counts.

## Common failure modes

- **CRS mismatch or wrong CRS label:** coordinates can look plausible but lie elsewhere. Do not “fix” by assigning a CRS merely to silence a warning.
- **Boundary policy hidden by default predicate:** `within` excludes boundary; `intersects`/`covered_by` include it. Adjacent polygons can create multiple matches.
- **Assuming one point = one join row:** spatial joins may expand on overlaps and retain unmatched records in a left join. Inspect per-ID cardinality before aggregating.
- **Counting left-join nulls:** unmatched points have null polygon attributes; exclude them from counts. A left join also does not guarantee one row per point.
- **Automatic geometry repair or dissolving:** can alter boundaries, merge distinct features, create non-polygon types, or erase meaningful holes/parts. Diagnose and document.
- **Unexpected record loss or inflation:** check null/empty/invalid rows, duplicate IDs, filters, join type, and whether counts use IDs or rows.
- **Using a spatial join when geometric output is wanted:** use overlay for intersection geometries; use `sjoin` for spatially relating records.
- **Treating a visual map as proof:** plotting can reveal gross misalignment but does not establish predicate correctness, CRS truth, or boundary authority.

## Optional match-pair audit helper

`pip_helpers.py` provides dependency-free `summarize_match_pairs(point_ids, polygon_ids, pairs)` for auditing an already computed join. Pass unique input IDs and `(point_id, polygon_id)` pairs; use `None` for the polygon ID of an unmatched left-join row. It reports per-point match counts, zero/multiple matches, per-polygon distinct point counts (including zeros), and duplicate pair count. It rejects null or duplicate input IDs and unknown references. It does **not** perform geometry predicates, repair features, or choose ownership; decide those upstream. Test cases are in `pip_cases.json`.

### Geographic membership and attribution tests

Review known border cases, administrative offices versus true event locations, overlapping service regions, polygon holes and locations whose positional uncertainty spans multiple units. Determine whether unmatched observations result from incorrect CRS, true outside locations, missing polygon coverage or imprecise coordinates. If small point shifts materially alter area counts, disclose the spatial sensitivity. Reconcile real event identities and relevant denominators; a spatial join with expected row counts can still assign events to the wrong population or jurisdiction.

## Verification and expected outcomes

Before accepting results:

1. Check CRS non-null/equal at the operation, ID uniqueness, input row counts, null/empty/invalid geometry counts and expected geometry types.
2. Build a tiny known fixture with a point strictly inside, outside, on an edge, at a vertex, in a hole, and (if applicable) in overlapping polygons. Assert expected results under the selected predicate.
3. On a representative subset, compare sorted `(point_id, polygon_id)` pairs from `sjoin` against a direct Shapely predicate check. Include no-match and multi-match examples.
4. Summarize matches per point as 0/1/many; inspect every many-match case and a sample of unmatched points. Map selected points and polygons where spatial context helps.
5. Reconcile totals: for a one-to-one exhaustive assignment, each eligible point contributes once and the sum of polygon distinct-point counts equals eligible matched unique point IDs. Explain unmatched/multiple matches or duplicate IDs when it does not. Verify zero-match polygons remain in output when requested.
6. Report chosen predicate and boundary semantics, CRS, repair/filter actions, counts of unmatched and multi-matched points, and any unresolved policy. Save an audit-friendly output with stable IDs; avoid implying greater positional precision than the sources support.

Expected results: a left join retains point-side records (but may create multiple rows per point); an inner join drops unmatched points; a strict `within` query excludes exact boundary points; a boundary-inclusive query may match multiple polygons; polygon summaries may include zero-count polygons if explicitly merged back to the full polygon input.

## Evidence and limits

The important API semantics below are tied to reviewed official documentation. GeoPandas and Shapely APIs evolve; check the installed versions and runtime predicate support. The workflow has not been independently validated against a supplied dataset. No domain-specific boundary ownership policy or positional-accuracy model is assumed.

- GeoPandas `sjoin`: https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html
- GeoPandas projections: https://geopandas.org/en/stable/docs/user_guide/projections.html
- Shapely `contains`: https://shapely.readthedocs.io/en/latest/reference/shapely.contains.html
- GeoPandas `make_valid`: https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.make_valid.html
- Shapely `make_valid`: https://shapely.readthedocs.io/en/2.1.2/reference/shapely.make_valid.html

## Decision rules and supporting evidence

### crs-align

When: Before any spatial join or predicate, especially when the two layers have missing or different CRS metadata, or when distances/areas are also requested.

Action: Inspect both .crs values and source metadata. If CRS is absent, do not assign one until known from authoritative metadata; set_crs labels coordinates, whereas to_crs transforms them. Transform one layer to the other's CRS for topological matching. For distance/area, choose an appropriate projected CRS and units; do not treat longitude/latitude degrees as planar distances/areas.

Limits: Coordinate-range plausibility is only a diagnostic, not proof of CRS. Reprojection does not fix positional accuracy or datum/epoch issues. GeoPandas operations are planar and ignore Z.

Check: Assert both input CRSs are non-null and equal immediately before the join; inspect bounds/known control locations after any transformation; report CRS, projection units, and any unresolved CRS uncertainty.

Sources: [Projections — GeoPandas 1.1.2.dev104+g3a911eb2c.d20260617 documentation](https://geopandas.readthedocs.io/en/latest/docs/user_guide/projections.html)

### boundary-semantics

When: When matching point geometries to polygons and task requirements mention interior-only, including boundary points, or do not specify boundary behavior.

Action: Determine the geographic membership, boundary meaning and positional accuracy first. Then choose within for strict interior or covered_by/intersects (point first) for boundary-inclusive matching. If legal, service or source-record membership differs from geometric location, apply the authoritative domain rule rather than equating one geometry predicate with truth. Explicitly distinguish holes (outside polygon interior) from outer boundary. Do not assume every boundary point belongs to exactly one polygon.

Limits: Predicate availability depends on the spatial-index backend/version; inspect the runtime valid_query_predicates. In adjacent polygon coverages, boundary-inclusive predicates can legitimately match multiple polygons. A coordinate tolerance/snapping rule changes the problem and must be specified separately.

Check: Create a tiny fixture with one interior, one exterior, one edge, one vertex, and one hole point; assert expected matches for the selected predicate and record counts for each class.

Sources: [Shapely 2.1.1 documentation](https://shapely.readthedocs.io/en/latest/reference/shapely.contains.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### match-cardinality

When: After any point-to-polygon join, especially if output is expected to be one row per point or polygon features overlap/share boundaries.

Action: Give both layers stable unique IDs, use a left join from points when unmatched points must remain, and inspect joined rows per point ID. Keep a long one-to-many match table when ambiguity is meaningful. If a one-to-one result is required, resolve multi-matches using explicit domain rules (e.g. boundary ownership or hierarchy), never arbitrary first-row/drop_duplicates behavior; preserve an ambiguity log.

Limits: An inner join omits unmatched points; a left join preserves left-side records but can still expand to multiple rows when several polygons match. Spatial join transfers attributes, not geometry intersections; use overlay only when new geometries are required.

Check: For each stable point ID, calculate number of matching polygon IDs; summarize zero/one/multiple; reconcile output rows against input points plus expected extra rows from one-to-many matches; inspect IDs for duplicate input records.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### inspect-repair

When: When geometry inputs include null/empty/invalid values, unexpected geometry types, or a topology operation fails.

Action: Profile missing, empty, invalid, and geometry-type counts before matching. Preserve raw inputs and stable IDs. Exclude/report null and empty geometries rather than treating as valid nonmatches. For invalid polygons, choose a repair strategy appropriate to source intent, apply only to a copy, then recheck validity, type, part count and shape changes. Retain polygonal components deliberately; do not silently coerce arbitrary repair output or discard collapsed line/point pieces.

Limits: A valid geometry is not necessarily the intended authoritative boundary. Repair may change shape or geometry type; the structure repair assumes shells/holes were correctly categorized. Holes and multipart members are part of polygon semantics, not errors to flatten away.

Check: Compare before/after validity, type, empties, part counts, area (if an appropriate projected CRS), and visual overlays of repaired features; manually review changed and non-polygonal cases and record repair method.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/2.1.2/reference/shapely.make_valid.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.make_valid.html)

### select-join

When: When choosing implementation for a point-to-polygon query or scaling from exploratory analysis to larger layers.

Action: Use gpd.sjoin(points, polygons, how='left' or 'inner', predicate=...) as the default attribute-transfer workflow; choose left when preserving unmatched points matters. For repeated scalar checks against one/few polygons, Shapely predicates (or prepared geometries) can be clearer. For large layers, use GeoPandas/Shapely spatial indexing through sjoin rather than nested Python loops. Inspect sindex.valid_query_predicates and package versions before selecting less common predicates; compare a representative subset to direct exact predicates.

Limits: Spatial index is a candidate-pruning strategy, not a substitute for exact predicate semantics. API availability differs by GeoPandas/Shapely/GEOS/backend version. Spatial join does not create clipped geometries; use overlay for geometric intersection products.

Check: On a small sample, compare sorted pairs of stable point/polygon IDs from sjoin against an explicit Shapely predicate loop, for chosen boundary semantics; test no-match and multi-match fixtures and record installed versions.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### aggregate-points

When: When output requires counts or summaries per polygon after matching, particularly when polygons with no points must remain or when points can match multiple polygons.

Action: First define the count unit (input rows, unique point IDs, or weighted observations) and multiplicity policy. Aggregate the resolved match table by stable polygon ID; do not count a left-join null row as a point. To retain polygons with zero matches, left-join grouped counts back onto the original polygon table and fill only missing counts with zero. If points match multiple polygons, disclose that totals may exceed unique point count or resolve multiplicity by an explicit policy before aggregation.

Limits: Duplicate source records and one-to-many spatial matches can inflate counts. A zero count is not the same as missing/invalid polygon data. Use numeric sum/mean policies that explicitly handle null attribute values and weights.

Check: Reconcile polygon summary counts to point-polygon match pairs; compare sum of polygon counts to number of eligible unique points when assignment is one-to-one, and explain any difference for unmatched/multi-matched points. Ensure original polygon IDs/count remains unchanged and zero-match polygons are present.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Validated with builder-authored helper tests and a local GeoPandas/Shapely geometry fixture only; no independently supplied reference suite or external review was available.
- The tests check match-pair auditing and selected predicate examples, not all GeoPandas versions, CRS transformations, geometry repair outcomes, or real datasets.
- No policy for legal boundary ownership, source positional accuracy, domain tie-breaking, or topology repair is assumed. Verify installed library versions and dataset provenance for each task.
