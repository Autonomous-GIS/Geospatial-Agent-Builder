# Python GIS population estimate reconciliation

## Purpose and scope

Use this skill to assess whether population estimates are comparable, align them to a declared reference geography/date, reconcile them when a defensible control or method exists, and deliver auditable target-area values. Reconciliation is not automatically averaging: preserve competing estimates when they represent different concepts or no evidence supports choosing/blending them.

Assume inputs may be tables, polygons, rasters, or published estimates with incomplete metadata. Ask for or state the objective (e.g., authoritative denominator, common geography, planning scenario) and target date/geography. No country, source hierarchy, population definition, or input schema is presumed. This is not a population forecasting skill.

## Geographic meaning determines whether populations can be reconciled

**Reconciliation is a scientific decision about the population and geography represented, not a mathematical effort to force totals to agree.** Different population estimates may be valid for different definitions, collection periods, geographic boundaries or policy purposes.

1. **Identify the population concept:** Resident, daytime, usual residence, visitors, group quarters, survey universe and modeled estimates may legitimately disagree. Confirm reference date, coverage, observed versus projected status and whether the estimate refers to people or households before comparing.
2. **Define what geographic agreement would mean:** Decide whether a target is an official control total, population of a stable area, redistributed count for new zoning or a scenario estimate. Ensure that source and target boundaries have meaningful temporal correspondence.
3. **Investigate variation rather than suppressing it:** Spatially clustered source discrepancies may signal real migration, uneven enumeration, excluded communities, housing changes, boundary shifts or a different estimation model. Examine where discrepancies occur, not just the overall difference.
4. **Choose a reconciliation mechanism:** Preserve incompatible series when no supported control exists. For transferring additive counts, use authoritative crosswalks or justified area/dasymetric models with clear within-zone population assumptions; do not interpolate rates or medians as totals. If allocation contradicts known inhabited geography, revise the geographic model.
5. **Assess meaning and uncertainty:** Report original and adjusted values, differences, unallocated coverage and uncertainty. A total-preserving algorithm is not proof that residents were placed in plausible locations.

**Decision record:** population universe, dates and geographies, source authority for this use, conceptual disagreements, intended support and allocation, sensitivity and unresolved geographic limitations.

## Core concepts and decisions

### 1. Establish comparable estimands before combining

For each source record: population concept (resident/usual-place/household/group-quarters, etc.), count vs estimate/model, reference date, geography and boundary vintage, geographic coverage, source release/vintage, method, uncertainty/quality flags, exclusions, and units. “Population” is not self-defining. Estimates from a revised time-series vintage may replace earlier estimates for that series; retain both vintages only when a revision comparison is intended. Missing metadata is an explicit limitation, not permission to infer semantics from a column name.

If concepts/coverage/dates differ, do not call the difference an error or add/average counts. Seek metadata, stratify to a common definition when possible, or present separate estimates/scenarios. Source-level revisions can incorporate new inputs and methods.

### 2. Define the reconciliation objective and control

Distinguish: (a) selecting a best available estimate, (b) forcing subareas to sum to a trusted aggregate, (c) converting between boundary systems, and (d) adjusting to another date. These are different operations. Choose a control total only when its authority and intended use are documented. Preserve original values and report the adjustment/residual. Never silently average conflicting estimates or scale to a convenient total. If no defensible source ranking/weights exist, provide source-wise results and explain what evidence would resolve the choice.

A demographic accounting model can relate a base population to subsequent population through births, deaths, and net migration; it is not equivalent to arbitrary interpolation. Prefer official estimates for the desired date and a consistent vintage where available. If only two endpoint totals exist, simple linear interpolation is a transparent fallback for an interior date and assumes a constant absolute change rate. Avoid extrapolating without separate justification. Treat geography alignment separately from time alignment.

### 3. Transfer counts across incompatible polygons

Let source zone `s` have count `P_s`; target zone `t` intersects it. With area weighting, use `w_st = area(s ∩ t) / area(s)` and `P_t = sum_s(P_s * w_st)`. This assumes uniform population density within each source polygon; it is a baseline, not observed sub-area population. It conserves a source count only when target zones cover the source zone exactly once (or weights are deliberately normalized over the covered domain). Do not conceal uncovered territory by automatic renormalization.

Use dasymetric weighting when timely, relevant ancillary information (e.g., residential building floor area, residential land use, or a population grid with known provenance) plausibly improves within-source allocation. For nonnegative weights `q_st`, allocate `P_s * q_st / sum_t(q_st)` within each source zone. Record ancillary data date, resolution, population concept, exclusions and handling of zero-weight source zones. A modeled surface anchored to source counts can preserve source totals while still being wrong locally. Buildings, land cover, roads, nighttime lights, and model predictions are proxies, not people.

Where available, evaluate against independent finer-level counts or a defensible holdout design. Aggregate predicted fine values back to independent observed units and report errors/bias; do not validate only by reproducing totals used to construct weights. Compare area-weighted and plausible dasymetric scenarios where method choice materially changes results. For raster inputs, respect CRS, transform, nodata/mask, cell area, units (people/cell versus density), and boundary-cell inclusion; do not sum density without multiplying by cell area.

## Python implementation pattern

Use `pandas` for source inventories and accounting, `geopandas`/`shapely` for polygon crosswalks, `pyproj` via GeoPandas for CRS operations, and `rasterio` or a tested zonal-statistics tool for raster inputs. Pin or record package versions and check current API signatures. Do not assume a GeoPandas overlay is a one-to-one join: it produces intersection features and carries properties from both inputs.

Areal crosswalk sketch (adapt field names, CRS and edge-case handling; this is not a complete drop-in pipeline):

```python
import geopandas as gpd

# source: one valid polygon per source_id with nonnegative population `pop`
# target: one valid polygon per target_id
assert source.source_id.notna().all() and source.source_id.is_unique
assert target.target_id.notna().all() and target.target_id.is_unique
assert source.crs is not None and target.crs is not None
assert source.pop.notna().all() and (source.pop >= 0).all()

# Select a suitable local/equal-area projected CRS for the study region.
s = source.to_crs(equal_area_crs)
t = target.to_crs(equal_area_crs)
# Inspect invalid/empty geometries and make any repair explicit before overlay.
assert s.geometry.notna().all() and t.geometry.notna().all()
assert s.geometry.is_valid.all() and t.geometry.is_valid.all()

x = gpd.overlay(
    s[["source_id", "pop", "geometry"]],
    t[["target_id", "geometry"]],
    how="intersection",
    keep_geom_type=True,
)
x["overlap_area"] = x.geometry.area
x["source_area"] = x.source_id.map(s.set_index("source_id").geometry.area)
x["weight"] = x.overlap_area / x.source_area
x["allocated"] = x.pop * x.weight

# Check source coverage/weights before trusting totals. Partial coverage may be valid,
# but it must be measured and explained rather than silently normalized.
w = x.groupby("source_id").weight.sum()
# Compare w with expected coverage (usually 1 only for fully covered, non-overlapping targets).
result = x.groupby("target_id", as_index=False).allocated.sum()
```

This sketch intentionally does not auto-repair geometry, dissolve overlapping targets, renormalize weights, or round people. Handle those decisions explicitly. Use `overlay` rather than a point-in-polygon join for areal allocation. Area computations need a suitable projected CRS; geographic-coordinate areas are not reliable planar areas. For large datasets use spatial indexes/partitioning and test a small subset against a known example.

### Handling integer counts

Keep floating-point allocations through the workflow. If final output must be integer-valued, use a documented rounding scheme within each source zone (e.g. largest-remainder allocation) so allocated integers still sum to each controlled integer count. A global independent round can lose or create people. Retain unrounded values and record rounding deltas.

### Source reconciliation across categories or nested geographies

For estimates by age/sex or administrative hierarchy, verify that categories and geographic totals use matching definitions and are mutually exhaustive/non-overlapping before summing. If estimates must match known margins, use a documented constrained method such as raking/IPF only when margins are compatible and cells/structural zeros are understood; report convergence and residuals. Do not use a balancing algorithm to mask incompatible totals, structural impossibilities, or semantic differences.

### Optional tested tabular helper

`pop_reconcile.py` (beside this file) provides `allocate_counts(counts, intersections, tolerance=1e-9)` for applying an already-constructed long crosswalk to counts. It checks finite, nonnegative inputs, source IDs, and per-source weight sums of one; it returns unrounded floating target totals. It does **not** intersect geometries, establish coverage, choose weights, handle uncertain partial coverage, or make integer outputs. Inspect the helper and adapt its strict complete-allocation invariant if the task intentionally uses a partial study-area coverage; do not bypass that decision by renormalizing.

## Common high-impact failures

- Joining on nonunique or mismatched IDs, generating duplicated records, or silently dropping unmatched units.
- Using the wrong reference date, population concept, source release, or geography vintage.
- Calculating area in longitude/latitude; mixing CRS, units, or datum without transformation.
- Treating spatial joins as areal intersections; allowing invalid geometry, overlaps, gaps, slivers, or boundary mismatch to go unnoticed.
- Allocating by gross land area where water, industrial land, parks, or vacant areas dominate; using ancillary data from a mismatched date or population concept.
- Renormalizing partial crosswalk weights and thereby assigning uncovered people to covered targets without disclosure.
- Confusing cell counts with density, ignoring nodata, or counting raster boundary cells twice.
- Rounding each fragment early, forcing totals to match without preserving the original estimate, or calling conservation proof of accuracy.
- Reporting a model-derived target count as a direct census observation or uncertainty interval without calibrated evidence.

### Geographic reconciliation acceptance gate

Map the distribution of source disagreement, unallocated fractions and adjusted values by place. Review a large sparse polygon, a dense settlement, a shared boundary and any changed jurisdiction when present. If area weighting shifts residents to lakes, industrial land or other unsupported locations, diagnose the assumption and seek defensible auxiliary data or label the allocation as uncertain. Verify conservation where required, but separately assess whether target population patterns are geographically plausible. Distinguish source revisions, spatial redistribution and genuine demographic change in the final interpretation.

## Verification and expected outcomes

Expected output is a target-zone table/geometry with source lineage, source and target IDs, population concept, date/vintage, method, any allocation weights, and a reconciliation/coverage flag. Include an audit summary and map where geography matters. Report estimates at their precision; avoid false precision.

Minimum checks:

1. **Input/schema:** expected columns, unique non-null IDs, valid population units, no unexplained duplicates/missingness, known CRS and date/definition metadata.
2. **Geometry/coverage:** validity, empty geometries, geometry types, spatial extent, source/target overlaps and gaps, target overlap/double-counting, source-zone covered fraction, and anomalous sliver areas.
3. **Weights/accounting:** nonnegative finite weights; expected per-source weight sum (1 for complete exclusive coverage); allocated totals versus source counts and documented controls; explicit residual table before/after adjustment; no silent negative values. Use a numerical tolerance appropriate to units/precision.
4. **Join integrity:** record counts before/after each merge, unmatched IDs both ways, and duplicate expansion checks.
5. **Empirical accuracy:** where independent finer observations exist, compare predicted with observed using bias, MAE and RMSE (and scale-relative errors with care); inspect errors by settlement type/size and map spatial patterns. Conservation alone is not an accuracy test.
6. **Sensitivity/provenance:** compare plausible source choices, ancillary vintages, or allocation methods when consequential; save inputs/source URLs, transformations, code and package versions, parameters, logs, output CRS, and rounding method.

If metadata or validation data are unavailable, still report defensible descriptive totals and checks, but state precisely which interpretation or local accuracy claims cannot be verified. Separate accounting invariants (such as sum conservation) from empirical evidence that the allocations are close to actual population.

## Evidence and limitations

This guidance is supported by the U.S. Census Bureau's Vintage 2023 population-estimate methodology (specific to its resident-population program), GeoPandas overlay documentation, and research on area weighting and census-anchored dasymetric population mapping. The sources support the cited concepts and examples, not a universal source ranking, fixed error threshold, or guarantee that a particular interpolation method is best in every region. Linear interpolation is included as a stated fallback assumption, not as an official general standard. Always consult the applicable local statistical agency's definitions and current software documentation.

## Decision rules and supporting evidence

### semantic-comparability

When: Whenever two or more estimates are proposed for comparison, combination, or direct subtraction.

Action: Specify the real geographic population and decision the estimate should support; compare resident/other universes, observation periods, source authority, spatial coverage and boundary changes. Establish whether each source measures the same places and people before considering numeric reconciliation. Preserve different valid population concepts as separate series rather than forcing agreement.

Limits: Definitions vary by jurisdiction and product; the US Census source is an example, not a universal population definition. Missing metadata should be reported as uncertainty rather than guessed.

Check: Produce a per-source metadata table and explicitly flag unmatched population definitions, time points, coverage, and boundaries; verify metadata against source documentation rather than variable names alone.

Sources: [Untitled](https://wonder.cdc.gov/controller/pdf/Census-Bureau-Population-Estimates-Methods-Statement-v2023.pdf), [Untitled](https://wonder.cdc.gov/controller/pdf/Census-Bureau-Population-Estimates-Methods-Statement-v2023.pdf)

### source-choice-control

When: When source estimates disagree, a target total is required, or estimates from successive releases/vintages are both available.

Action: Do not average by default. Identify the reconciliation objective and which estimate, if any, is an authoritative control for that use; retain source-specific series or scenarios if no defensible hierarchy or weights exist. Report pre/post differences and residuals.

Limits: Official series can be revised and may have use-specific controls. The Census example is US-specific; it does not establish universal source priority or justify arbitrary blending.

Check: Show estimates and differences by source and geography before reconciling; name the selected control and its intended use; calculate and inspect post-adjustment residuals and preserve a reproducible source-to-output trail.

Sources: [Untitled](https://wonder.cdc.gov/controller/pdf/Census-Bureau-Population-Estimates-Methods-Statement-v2023.pdf), [Untitled](https://wonder.cdc.gov/controller/pdf/Census-Bureau-Population-Estimates-Methods-Statement-v2023.pdf)

### spatial-allocation

When: When counts are tabulated on source zones that do not match requested target zones.

Action: Choose a transparent allocation model: area weighting only as a baseline under uniform-within-source-zone density; use dasymetric weights (e.g., residential land/buildings or validated gridded estimates) when defensible ancillary data improve within-zone location. Intersect source and target polygons in an appropriate projected CRS, calculate within-source weights, normalize, and allocate each source count; label output as modeled.

Limits: Ancillary data may be stale, incomplete, or correlated imperfectly; dasymetric mapping does not reveal actual individual locations. Partial coverage, overlaps, slivers, water, and zero-weight populated units require explicit handling rather than silent renormalization.

Check: For each source zone verify overlap area / denominator, coverage, valid nonnegative weights, and sum of allocated counts against the source count (within a declared tolerance). Independently compare against finer observed counts if available; inspect boundary slivers, unmatched areas, and maps.

Sources: [Transforming geographic scale: a comparison of combined population and areal weighting to other interpolation methods](https://link.springer.com/10.1186/s12942-017-0102-z), [Disaggregating Census Data for Population Mapping Using Random Forests with Remotely-Sensed and Ancillary Data](https://doi.org/10.1371/journal.pone.0107042), [Set operations with overlay — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/set_operations.html)

### temporal-alignment

When: Estimates refer to different dates or an output is requested for an unobserved date.

Action: First prefer a source series built for the target date/vintage or a documented demographic accounting model. If only two endpoint totals exist and no demographic change components are available, simple linear interpolation is an explicit fallback for within-interval totals only; avoid extrapolation unless separately justified. Align geographic boundaries separately from time.

Limits: Linear interpolation assumes a constant absolute change rate between endpoints, not actual population dynamics; migration, births/deaths, shocks, and boundary changes can violate it. This source supports demographic components, not a universal interpolation rule.

Check: Report endpoint/reference dates, vintage, exact method, and whether interpolation or extrapolation occurred; check monotonicity/known demographic events and compare to independent intermediate counts or official estimates where available.

Sources: [Untitled](https://wonder.cdc.gov/controller/pdf/Census-Bureau-Population-Estimates-Methods-Statement-v2023.pdf), [Untitled](https://wonder.cdc.gov/controller/pdf/Census-Bureau-Population-Estimates-Methods-Statement-v2023.pdf)

### uncertainty-and-validation

When: Whenever spatial redistribution, source blending, temporal adjustment, or a modeled population surface affects the delivered estimates.

Action: Separate source disagreement, statistical uncertainty, temporal uncertainty, and spatial allocation uncertainty. Where finer observed counts exist, back-test allocations by aggregating predictions to holdout/finer units and report bias and error metrics; compare plausible allocation methods or input scenarios rather than claiming universal accuracy.

Limits: Matching source-zone totals is a conservation check, not proof that target-zone allocations are accurate. Do not invent confidence intervals or treat model spread as a formal interval without a calibrated model.

Check: Distinguish exact accounting invariants (mass balance, controls) from empirical accuracy tests (independent/finer counts); report MAE/RMSE or relative error with scale/context and include sensitivity results where input choices materially change allocations.

Sources: [Disaggregating Census Data for Population Mapping Using Random Forests with Remotely-Sensed and Ancillary Data](https://doi.org/10.1371/journal.pone.0107042), [Disaggregating Census Data for Population Mapping Using Random Forests with Remotely-Sensed and Ancillary Data](https://doi.org/10.1371/journal.pone.0107042)

### implementation-audit

When: Any Python GIS implementation transferring population estimates between polygon units or joining estimates to geometries.

Action: Validate identifier uniqueness and joins; assert known CRS; use a suitable projected CRS before area calculations; repair/flag geometry problems, use overlay to build crosswalk, and preserve raw input values, weights, metadata, code/version, and residual diagnostics. Keep integer rounding as a final documented step, not in intermediate allocations.

Limits: GeoPandas docs describe API semantics, not demographic validity. Projection choice is region-dependent; do not assume geographic-coordinate areas are square metres or use point spatial joins for polygon allocation.

Check: Run explicit checks for unique/non-null IDs, CRS, valid/non-empty geometries, overlay coverage, weight sums, count conservation, duplicate join expansion, and output read-back; independently recalculate a small hand-checkable polygon example.

Sources: [Set operations with overlay — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/set_operations.html), [Transforming geographic scale: a comparison of combined population and areal weighting to other interpolation methods](https://link.springer.com/10.1186/s12942-017-0102-z)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The allocation helper was checked only against four builder-authored arithmetic examples; no independently supplied test suite or GIS geometry integration test was available.
- The research supports core method concepts but does not establish a universal source hierarchy, preferred interpolation method, or fixed accuracy threshold.
- The Census Bureau methodology cited is specific to the U.S. resident-population program; local concepts and official methods must be checked for each task.
- Linear interpolation is presented only as a transparent fallback under an explicit constant-absolute-change assumption; it is not a universal demographic method.
- The skill has not been independently compared against a baseline or externally reviewed; publication does not prove semantic correctness.
