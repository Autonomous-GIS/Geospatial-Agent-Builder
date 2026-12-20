# Python GIS: spatial aggregation and reconciliation

## Purpose and scope

Use this guide when assigning observations to zones, summarizing spatial records, transferring totals between boundary systems, or investigating disagreements among geographic summaries. The goal is a defensible estimate or accounting result—not merely a successful spatial operation.

Assume tabular data plus vector geometries and a Python stack such as pandas, GeoPandas, Shapely, and pyproj. Raster workflows may use rasterio. Check installed versions and API support before relying on current documentation. No jurisdiction, variable, boundary vintage, CRS, or authoritative source has been specified; choose these from the task and document them. This guide does not supply a universal tolerance, official crosswalk, or one-size-fits-all allocation model.

## Geographic change of support precedes aggregation

**A spatial aggregate represents a population or phenomenon under a specified geographic partition.** The source and target supports may describe different real units; simply intersecting them and distributing totals does not make the resulting statistics observed facts.

Identify what a row counts—people, jobs, events, area, length, facilities, survey estimates or categories—and whether observations overlap in person/time. Determine the intended target geographic meaning: administrative jurisdiction, lived neighborhood, service catchment, grid, watershed or policy region. Choose the estimand *before* spatial joins, dissolve or interpolation.

When geographies differ, check boundary vintages and source observation support. Prefer a credible official crosswalk when it represents the same population/period; area weighting presumes uniform distribution, while dasymetric weights impose assumptions informed by residential land or other validated ancillary evidence. Rates, percentages and medians are not additive totals; carry their compatible components or preserve source support.

For a surprising hotspot or aggregate discrepancy, inspect shifting boundaries, small denominators, source gaps, event location versus residence, duplicated cross-boundary records and allocation weights. Accounting conservation is required in suitable additive complete-coverage cases, but cannot establish where residents or events actually occurred.

**Geographic decision record:** real-world measured quantity and universe, source/target geographic support and time, redistribution assumptions, allocation evidence, uncertainty/coverage and what the new units can legitimately represent.

## Decide what quantity means before choosing an operator

Classify each field and its units:

- **Extensive quantity**: counts, totals, volume, or money that add across disjoint units. Sum only when records are mutually exclusive and use compatible definitions/time periods. Splitting a total across boundaries requires an explicit allocation model.
- **Intensive quantity**: rates, proportions, density, averages. Do not sum. Recompute from compatible numerator and denominator where possible. If only rates are available, combine with appropriate denominators/weights; otherwise explain why aggregation is not supported.
- **Categorical/nominal value**: do not average or sum. Use a domain rule such as mode only if meaningful, retain multiple categories, or summarize shares.
- **Geometry**: assignment, overlap, boundary partition, and aggregation are different operations. A method that returns plausible polygons does not prove the attributes were assigned correctly.

Distinguish a true count at a point from a count reported for a polygon. A point event can be assigned by location. A polygon-level total is not known to be uniformly distributed within its polygon.

## Choose the spatial method

| Need | Method | Key decision and failure mode |
|---|---|---|
| Assign points/events to zones | `geopandas.sjoin(points, zones, predicate=...)` | Select predicate to match policy. `within` excludes a point exactly on the polygon boundary; `intersects` can match both neighbors on shared boundaries. Audit multiple and unmatched matches before counting. |
| Find overlap areas between zone layers | `geopandas.overlay(..., how="intersection")` | Use when overlap geometry/area is needed. This creates fragments, not automatically valid allocation weights. Check coverage, slivers, duplicate overlap, and geometry type. |
| Summarize records already carrying zone IDs | pandas `groupby` or GeoPandas `dissolve(by=..., aggfunc=...)` | Specify aggregation for every variable. GeoPandas dissolve's default is `first`; that can silently keep an arbitrary attribute rather than summarize it. |
| Allocate source-zone extensive totals to target zones | Area-weighted or ancillary-variable areal interpolation | Appropriate only when the assumed within-source distribution is acceptable. Area weighting assumes uniform density within the source; consider populated land, parcels, addresses, buildings, or a vetted official crosswalk when better aligned to the phenomenon. Retain uncovered amounts and uncertainty. |
| Aggregate fine zones to a coarser nested geography | ID crosswalk/groupby/dissolve | Prefer authoritative membership codes if the hierarchy and vintage match. Confirm each source unit maps once and totals reconcile. |
| Summarize lines or polygons by intersection | Overlay/length or area weighting | Use the relevant measure (intersection length/area); avoid counting a feature once per zone if it crosses zones unless that is intended. Rates and attributes need separate semantics. |

A spatial join is a relationship-based match, not an overlay that cuts geometry. Spatial joins may produce one-to-many rows. GeoPandas geometry operations are planar and ignore the third dimension; do not treat them as 3D or geodesic calculations.

## Reconcile boundaries and totals

1. **Align meaning first:** compare source, target, and benchmark geography definitions, identifiers, vintage, time period, units, inclusion/exclusion rules, and suppression/rounding. Key mismatches may explain disagreement before geometry does.
2. **Use an authoritative crosswalk when appropriate:** confirm that it is for the exact source and target vintages and whether its weights are counts, land area, population, or another basis. Preserve its provenance and mapping rows.
3. **Otherwise create an intersection table:** project both polygon layers to a suitable area-measuring CRS, calculate source-target intersection geometry and areas, and compute source-normalized candidate weights `intersection_measure / source_measure`. Check source coverage `sum(intersection_measure) / source_measure` and target coverage separately. Geometry overlap alone does not justify the allocation assumption.
4. **Allocate extensive values explicitly:** for source total `x_i`, target estimate `y_j = sum_i(x_i * w_ij)`. State what `w_ij` represents. Basic area weights encode uniform density within each source polygon. Ancillary weights encode distribution proportional to the ancillary quantity and depend on that data's completeness, temporal fit, and representativeness.
5. **Keep residuals visible:** report source values not assigned because of gaps, exclusions, invalid geometries, or partial coverage. Do not silently renormalize incomplete overlap to 100%. If a policy requires normalization, retain both original coverage and normalized weights and explain the policy.
6. **Compare rather than conceal:** where decisions are consequential, compare credible alternatives (for example area vs building-weighted) and report sensitivity. Interpolated fine-scale values are estimates, not newly observed facts. Aggregation across changed boundaries can change distributions and statistics (MAUP); never imply false precision.
7. **Investigate disagreement:** reconcile missing IDs, duplicate membership, boundary overlap/gaps, null or suppressed values, temporal mismatch, rounding, and method assumptions separately. Report signed residuals and denominators, not just percent agreement. Avoid adjusting to benchmarks without a documented reconciliation policy and retained pre-adjustment values.

For a rate, normally aggregate components: `rate = sum(numerator) / sum(denominator)` for compatible, exhaustive component data. Never take an unweighted mean of zone rates unless that is the intended estimand. If only rates remain, weighting requires a suitable denominator not a convenient proxy.

## CRS, geometry and precision preparation

Before spatial calculations inspect `gdf.crs`, bounds, geometry types, missing/empty geometries, and validity on both inputs. A CRS defines how coordinate values represent places. `set_crs` assigns known CRS metadata; it does not transform coordinates. `to_crs` transforms coordinates. Do not guess an absent CRS or change it just to silence a warning.

For local distances/areas select a suitable projected CRS with meaningful linear units and acceptable distortion for the extent; for broad or cross-region area weighting use an appropriate equal-area CRS or geodesic method suited to the task. Degrees in a geographic CRS are not square metres. No planar projection is distortion-free. Confirm projected units, extent and distortion suitability rather than choosing an EPSG code by habit.

Check `is_valid`, null and empty geometries; inspect invalid examples. Repair only with a recorded method (for example Shapely `make_valid` where supported) and inspect changed geometry types, area, bounds, and coverage. A repair can split polygons or yield geometry collections. Do not silently buffer(0), precision-snap, discard slivers, or drop non-polygons; define a scale-based policy and quantify effects. Small slivers may be topology artifacts or genuine narrow features.

## Implementation pattern (adapt field names; not a plug-and-play function)

```python
import geopandas as gpd

# Check IDs and CRS; retain original stable IDs for audit.
assert points["event_id"].is_unique
assert zones["zone_id"].is_unique
assert points.crs is not None and zones.crs is not None
points = points.to_crs(zones.crs)  # only if zone CRS is suitable for the operation

# Inspect matches before aggregation. Choose predicate from boundary policy.
matched = gpd.sjoin(points, zones[["zone_id", "geometry"]],
                    how="left", predicate="within")
match_n = matched.groupby("event_id")["zone_id"].nunique(dropna=True)
ambiguous = match_n[match_n > 1]
unmatched = matched.loc[matched["zone_id"].isna(), "event_id"].drop_duplicates()
# Resolve or report these; do not silently keep the first match.

counts = (matched.dropna(subset=["zone_id"])
          .groupby("zone_id", as_index=False)
          .agg(event_count=("event_id", "nunique")))
result = zones.merge(counts, on="zone_id", how="left", validate="one_to_one")
```

For area weights, overlay first, then calculate intersection area only in a suitable area CRS. For example, `pieces = source.to_crs(area_crs).overlay(target.to_crs(area_crs), how="intersection")`, then `pieces["overlap"] = pieces.geometry.area`; group overlap by source and divide by the source's original area. Do not use `pieces.geometry.area` in a geographic CRS. Ensure the source ID survives overlay, validate that denominators are nonzero, preserve uncovered fraction, and apply allocation only after weights and measure semantics are reviewed. When an ancillary surface is used, replace overlap area with the ancillary amount within each intersection and normalize by its source-zone total; audit zero/absent ancillary values separately.

### Optional tested helper

`allocate.py` supplies `allocate_by_overlap(source_totals, source_measures, overlaps)` for the arithmetic/audit stage after geometry intersections (or ancillary quantities) have already been computed. Each overlap is a mapping with `source_id`, `target_id`, and nonnegative `measure`. The helper combines multiple fragments for the same source-target pair and returns target totals and per-source coverage, allocated value, and residual. It **does not** compute geometry, validate CRS/topology, decide whether area weighting is meaningful, or renormalize incomplete coverage. Coverage above 1 and negative residuals are retained as warnings in the numbers rather than hidden. Use appropriate matching measure units in numerator and denominator; review any coverage substantially different from 1. Its self-authored executable cases cover complete split, partial coverage, zero overlap/signed totals, and duplicate fragments/overcoverage. The tests are arithmetic fixtures, not independent GIS validation.

Use explicit pandas aggregations (`sum`, `count`, `nunique`, weighted mean, etc.) and explicit null semantics. Decide whether all-null sums should remain null or become zero; pandas' defaults may encode a different choice than the data contract. Use merge validation (`validate=...`) where the expected relationship is known. Keep the crosswalk/intersection rows as an auditable intermediate rather than only saving final totals.

### Geographic support and allocation diagnosis

Map source–target mismatches, uncovered source populations and estimates that change sharply at new boundaries. Inspect a populated enclave within a large uninhabited source area, a boundary-crossing event and a target with incomplete source coverage when present. Compare any areal interpolation with a physically defensible alternative or source distribution evidence. Check conservation where applicable, but separately report how assumptions about within-area distribution affect inferred neighborhood differences. Do not interpret crosswalk artifacts as demographic change.

## Verify correctness and expected outcomes

A correct result is traceable to inputs and method, has expected key/cardinality behavior, explains unmatched cases, uses defensible geometry/measure assumptions, and accounts for total differences. Run checks appropriate to the operation:

- **Identity/cardinality:** IDs are unique where expected; compare input and output feature counts; verify one-to-one/one-to-many relationships; inspect duplicate and null IDs and unmatched features.
- **Spatial coverage:** summarize source and target area/length coverage; inspect overlap sums, gaps, overlaps, slivers, and out-of-study-area features; check whether zones intended to partition the domain actually do so. A visual spot check can expose CRS shifts and edge cases but cannot replace numerical checks.
- **Accounting:** for complete source coverage, source-normalized weights sum to approximately one under a documented tolerance. Check `source total = allocated + unallocated` by source and overall (subject to numerical precision); compare target sums with independently available published totals. Do not force equality when definitions differ.
- **No accidental multiplication:** compare pre/post sums and row counts after spatial joins. A point matching two adjacent polygons counted twice is a common silent inflation. For rates verify numerator and denominator separately.
- **Robustness:** hand-calculate a tiny fixture with exact polygons and known values; include a boundary point, a point outside zones, partial coverage, overlapping zones, a null value, and a source polygon split across targets. Test relevant predicates and package-version behavior.
- **Geometry and files:** compare validity, bounds, geometry types and area before/after repair; reopen written outputs and verify CRS, row/key counts, schema, and numeric totals.
- **Uncertainty:** provide residuals and allocation model, coverage, data vintages and assumptions. For high-impact results compare plausible models or validate against finer/independent observations.

Set tolerances based on coordinate precision, units, data provenance and intended use; report the tolerance and rationale. There is no universal acceptable residual. Null, zero, missing, suppressed, and out-of-coverage are distinct states unless the data contract says otherwise.

## Common failure patterns

- Treating `set_crs` as reprojection; comparing unrelated coordinate systems.
- Calculating area in degrees or assuming a locally suitable projection is valid over a continent.
- Using `intersects` and counting boundary matches twice, or silently dropping unmatched records with an inner join.
- Treating a many-to-many join as a simple attribute merge and inflating sums.
- Using GeoPandas `dissolve` default `first` for a count or rate; summing rates, or averaging rates without denominator weights.
- Allocating polygon totals by land area without acknowledging the uniform-density assumption; converting estimated allocations into claims of observed small-area counts.
- Assuming equal CRS means aligned boundaries or identical vintage; failing to check gaps, overlaps, slivers, and different definitions.
- Silently repairing invalid geometries, dropping nulls, normalizing partial weights, or replacing missing values with zero.
- Comparing totals that differ by year, unit, suppression, coverage, or definition, then “correcting” numbers without an audit trail.

## Evidence and limitations

Official GeoPandas documentation was inspected for spatial-join predicates and planar behavior, CRS setting versus reprojection, overlay partition semantics, and dissolve aggregation behavior (including `first` as its default). These sources support software semantics, not the statistical validity of any specific allocation model. This build did not obtain jurisdiction-specific boundary/crosswalk requirements or independently validate an allocation against benchmark microdata. The optional helper passed four builder-authored arithmetic cases; these are not independently supplied cases and do not independently validate geospatial methods or establish superiority to a baseline. Verify API behavior against the installed GeoPandas/Shapely versions before implementation.

## Decision rules and supporting evidence

### choose-spatial-operator

When: Before aggregating observations or reconciling source and target polygons, determine whether the goal is attribute transfer/assignment, summation by membership, geometry partitioning, or redistribution of an extensive total.

Action: Define the geographic population/event or feature to be counted and the meaning of source versus target regions first, including boundaries, time, residence/reporting location and appropriate transfer assumptions. Then use a spatial join for specified relationships with explicit multiple matches; use overlay/intersection only where shared geometry or justified areal allocation is the intended operation; use dissolve for grouped geometry plus explicitly specified aggregations; use weighted areal allocation only for extensive quantities when its distribution assumption is defensible. Never area-average rates or categories as if they were counts.

Limits: The GIS operation itself cannot establish a variable's statistical meaning. GeoPandas joins are planar; area weights are not defensible merely because they are easy. Boundary points and overlapping zones may generate multiple matches.

Check: Check intended feature cardinality, duplicate/unmatched IDs, and known edge/boundary cases. For allocated totals, compare source totals to allocated plus explicit residual; independently calculate a small hand-checkable example.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html), [Set operations with overlay — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/set_operations.html), [Aggregation with dissolve — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://docs.geopandas.org/en/stable/docs/user_guide/aggregation_with_dissolve.html)

### prepare-crs-and-geometries

When: Before distances, areas, overlays, buffers, or spatial assignment, inspect CRS, coordinate units, geometry type, empties, and validity on both inputs.

Action: Set CRS metadata only when source CRS is known but missing; use to_crs to transform coordinates into a fit projected CRS for local planar area/distance or an appropriate equal-area CRS for area weights. Check geometry validity and assess any repair's type/area/coverage impact before proceeding.

Limits: No projection is distortion-free, and GeoPandas operations are planar. Geographic degrees are not linear area units. Never assign a CRS by guessing from coordinates; don't silently make_valid or precision-snap without evaluating changes.

Check: Assert both layers have known compatible CRSs; verify projected units and extent suitability; compare feature/area totals and geometry types before and after repair; inspect invalid/empty geometries and samples near boundaries.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### reconcile-zones-and-totals

When: Source and target zones differ in boundary vintage or granularity, or observed totals disagree after aggregation.

Action: Prefer an authoritative, same-vintage key crosswalk when one exists. Otherwise build source-target intersections in a suitable projected CRS; calculate explicit overlap weights and coverage. For extensive totals allocate by weights that reflect a stated model (area, residential area, buildings, or another defensible ancillary distribution), retain uncovered mass separately, and disclose that the result is an estimate. Reconcile identifiers and temporal definitions before interpreting residuals.

Limits: Intersection geometry is not itself a valid population or service allocation. Area weighting assumes uniform within-source density; ancillary weighting inherits its own coverage and representativeness limitations. Never silently renormalize partial overlaps to 100%; do so only when the domain policy justifies it and preserve original coverage diagnostics.

Check: Report source-side and target-side coverage, weights summing by source where fully covered, source total versus allocated plus explicitly unallocated residual, target totals versus published benchmarks, and a sensitivity comparison of plausible weighting methods for consequential outputs.

Sources: [Set operations with overlay — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/set_operations.html), [Set operations with overlay — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/set_operations.html)

### auditable-python-pipeline

When: Implementing the spatial workflow or merging spatial matches with attributes; especially when a one-to-one assumption or reconciliation total matters.

Action: Preserve stable source and target IDs, assert expected key uniqueness, use explicit join predicates and aggregation functions, audit unmatched/duplicate matches before collapsing rows, and retain intermediate intersection/weight tables with source lineage. Record library versions, CRS, data vintage, null handling, and method parameters.

Limits: Spatial index candidates are not a business rule for tie-breaking. A successful join/overlay or passing geometry validity check does not prove completeness, semantic validity, or correct reconciliation.

Check: Use explicit assertions for expected input/output row counts and key cardinality; audit null/duplicate keys; rerun a small hand-built fixture with points on boundaries, partial zone coverage, null attributes, and known totals; independently compare totals, geometry coverage, and saved outputs.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html), [Aggregation with dissolve — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://docs.geopandas.org/en/stable/docs/user_guide/aggregation_with_dissolve.html), [Aggregation with dissolve — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://docs.geopandas.org/en/stable/docs/user_guide/aggregation_with_dissolve.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independently supplied reference cases or unseen-task evaluation were available; helper tests are self-authored arithmetic fixtures.
- The helper allocates provided overlap measures but does not perform/validate GIS geometry operations or establish statistical validity of area/ancillary weights.
- No jurisdiction-specific official crosswalks, CRS rules, or reconciliation standards were researched; confirm local metadata and requirements.
- GeoPandas/Shapely APIs vary by version; check installed versions and behavior before applying code examples.
