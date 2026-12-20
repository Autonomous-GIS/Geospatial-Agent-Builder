# Python GIS for Healthcare Data Aggregation

## Purpose and scope

Use this skill to create auditable geographic summaries of health events, persons, facilities, services, or indicators with Python. It covers tabular aggregation, point-to-polygon assignment, polygon-to-polygon harmonization, rates, quality checks, and safe handoff. Typical stack: pandas, GeoPandas, Shapely/pyproj; use the installed versions' docs because APIs and spatial-index predicates vary.

**Do not infer the task schema or governance context.** First establish jurisdiction, authorized workspace, record grain, outcome and time period, target geography and boundary vintage, denominator, disclosure policy, and intended use. This is not legal or clinical advice. Aggregation is not automatically de-identification, and ecological summaries do not describe each individual's risk or establish causation.

## Geography of health events precedes geographic aggregation

**A healthcare event or service observation belongs to a geography only under a defined population, place and observation process.** Before assigning records to polygons, decide whether the research concerns where patients live, where diagnoses are made, where hospitals operate, or where environmental exposure occurs. A clinical event reported at a facility is not automatically an event among residents of its census tract.

Establish the unit (person, encounter, admission, facility, episode), at-risk population, observation date, clinical/service definitions, deduplication policy and actual spatial support. Distinguish numerator residence from care location, population universe and the appropriate period/exposure denominator. The same person can have multiple admissions, but a person-level prevalence estimate cannot count every visit as an independent person.

Choose target geography according to the public-health or service-delivery question, and determine whether cross-border care, changed census geographies, geocoding uncertainty and suppressed small-area observations affect it. Spatial joins identify locations but cannot verify residency, infer population coverage or legitimately transfer confidential person-level counts. Use a documented crosswalk or explicitly modeled population allocation only if the source and target supports require and permit it.

**Decision sequence:** population/phenomenon -> spatial/temporal support -> legitimate geographic membership -> compatible numerator/denominator -> authorized transfer and privacy constraints -> calculation -> geographically informed uncertainty and plausibility checks. A reproducible groupby cannot establish epidemiologic validity.

## Make the estimand explicit before coding

Write a short specification:

- **Unit of record:** person, encounter, diagnosis, visit, facility, claim, or already-aggregated indicator. Define whether the output counts events or distinct people; repeat encounters may be valid events, not accidental duplicates.
- **Numerator:** inclusion criteria, code/value definition, exclusions, time window, and key used to deduplicate if the measure is people rather than events.
- **Denominator:** population at risk, eligible members, person-time, facilities, or another measure; ensure population, geography, strata, and period align with numerator. Never treat a missing denominator as zero.
- **Output measure:** count, crude rate (state scale, e.g. per 100,000), proportion, prevalence, utilization, or standardized rate. A rate is `numerator / denominator * scale`; denominator zero produces undefined/missing, not zero or infinity. For age-adjusted rates, use stratum-specific numerators/denominators and a stated standard population and method; do not average crude rates.
- **Geographic target:** stable ID, authoritative boundary source/vintage, coordinate/CRS, and whether zones are mutually exclusive and exhaustive for the study domain.

A rate is not automatically comparable across areas or periods. For example, denominator coverage, age structure, case definition, coding, time window, care access, and boundary vintage may differ. State limitations and uncertainty. Do not substitute area-level rates for individual-level risk.

## Choose the spatial operation that matches the data

1. **Existing trustworthy geography key:** prefer a validated key join over geocoding, if the identifier definition and boundary vintage match. Preserve unmatched keys for audit.
2. **Authorized geocoded point records to polygons:** create points from coordinates and use a spatial join. Transform coordinates, not labels: `set_crs` assigns known metadata; `to_crs` transforms coordinates and requires a correctly known source CRS. Do not guess CRS from how a map looks. For longitude/latitude in WGS84, use `gpd.points_from_xy(longitude, latitude, crs="EPSG:4326")` (x is longitude, y is latitude), then transform to polygon CRS. Confirm coordinate order, plausible ranges, extent, and known points.
3. **Polygons with exact common geographic IDs:** aggregate by those IDs.
4. **Different polygon systems / boundary vintages:** if the information is available only for source polygons, use areal interpolation only as an estimate. Simple area weighting assumes the value is uniformly distributed within each source polygon. Population-weighted or dasymetric methods distribute according to ancillary population/activity surfaces and may better reflect where people live, but depend on the ancillary layer's quality, time, and coverage. For health events, population weights need not match the distribution of disease or service use. Keep weights and method with outputs, test alternative plausible assumptions, and never label interpolated estimates as direct observations.
5. **Nearest geography/facility:** use only when the analytic question explicitly asks for nearest assignment, distance units and search radius are justified, and tie/multiple-neighbor handling is defined. Nearest is not a substitute for point-in-polygon when assigning administrative residence.

GeoPandas spatial operations are planar. For distance, area, or areal weights use an appropriate projected CRS (often equal-area for area weights, suitable local metric CRS for distance) for the study extent. Reproject each layer into the same CRS before spatial operations. Record CRS and boundary vintage.

### Point-to-polygon pattern (after authorization and QA)

```python
import geopandas as gpd

# Events must have a stable unique ID; coordinates have been authorized for use.
pts = gpd.GeoDataFrame(
    events.copy(),
    geometry=gpd.points_from_xy(events["longitude"], events["latitude"]),
    crs="EPSG:4326",
)
polys = gpd.read_file("target_areas.gpkg")
if pts.crs is None or polys.crs is None:
    raise ValueError("Establish the true CRS before spatial joining")
pts = pts.to_crs(polys.crs)

# `within` excludes points exactly on polygon borders. Select and document the
# predicate appropriate to the data; `intersects` can yield multiple matches.
matched = pts.sjoin(
    polys[["geo_id", "geometry"]], how="left", predicate="within"
)
# Audit event ID match cardinality and null geo_id before counting.
```

A spatial join can produce zero, one, or multiple matches per event. Do not immediately `drop_duplicates` to force one row per event: first diagnose overlapping polygons, boundary points, slivers, CRS errors, or invalid geography. Select a defensible, documented policy (e.g. known boundary assignment rule or authoritative point-on-surface rule); retain an ambiguity flag. If points on a boundary should count as matches, `intersects` may include adjacent polygons, so it does not on its own provide a unique assignment. Check predicate availability in the installed GeoPandas spatial index.

For records already assigned to exactly one zone, aggregate only after validating event grain and join cardinality. Merge results onto the **full authoritative target geography universe** so zero-event zones remain. Keep unmatched/out-of-scope records in the audit, not silently discarded.

## Minimal tested count/rate helper

`health_aggregation.py` beside this skill provides `aggregate_event_counts`. It assumes one eligible, already-deduplicated event per row, unique event IDs, a single assigned geography per event, and one population denominator per target geography. It checks common cardinality/denominator errors, preserves target zones with no events, reports missing/zero-denominator rates as NaN, and does not perform spatial assignment, rate standardization, suppression, or disclosure review.

```python
from health_aggregation import aggregate_event_counts

summary = aggregate_event_counts(
    events=assigned_events[["geo_id", "event_id"]],
    population=population[["geo_id", "population"]],
    denominator="population",
    rate_scale=100_000,
)
```

Use `event_id` only when one row is one distinct event. For a distinct-person count, deduplicate according to the measure's person/time/geography rules first and pass a unique person-period key. For stratified/age-adjusted measures, calculate stratum-level components and apply the declared standardization procedure rather than using this simple crude-rate helper. The helper raises errors for unassigned events, unknown zone IDs, duplicate event IDs, duplicate/missing geography IDs, and invalid denominators; investigate rather than bypassing these checks.

## Data quality, privacy, and reliability

- Preserve input data and IDs. Produce a record-flow audit: received, eligible, deduplicated, valid coordinates/geometries, assigned, unmatched, multiply matched, excluded. Document every repair and exclusion.
- Check null/duplicate keys, impossible or swapped coordinates, coordinate bounds, CRS, empty/invalid geometries, polygon overlaps/gaps, and changes between boundary vintages. Geometry repair is not neutral; preserve original and repaired geometry and quantify changed records/areas.
- Validate that aggregates conserve the eligible assigned records (or document why they do not). Distinguish true zero from missing, suppressed, unavailable, outside coverage, and not observed.
- Before any processing or release, confirm approved access, geocoding permissions, storage/output controls, applicable privacy and disclosure rules, and reviewer requirements. Do not use public geocoders or export precise location data unless explicitly authorized. Treat maps and combinations of tables as disclosures too; consider small cells, complementary suppression, differencing, linkage, and precise geographies. There is no universal small-cell threshold. Obtain the responsible data steward/privacy officer's decision; suppression and statistical reliability are separate questions.
- Small numerators may make rates unstable; small denominators can raise confidentiality issues. Thresholds and aggregation schemes depend on outcome rarity and purpose: a CDC surveillance study reported different population aggregation recommendations for its common and rare outcomes. Do not transplant its numerical thresholds as a default or mistake a privacy cutoff for reliability.
- If published, assess uncertainty and reliability appropriate to the design; avoid ranking sparse-area rates as precise. A choropleth of rates usually communicates relative rates better than raw counts, but its class breaks, missing/suppressed display, denominators, and uncertainty must be explained. Counts can be more relevant to service volume; the map choice follows the question.

## Reproducible implementation and output

Use explicit join keys, CRS, predicate, time window, deduplication rule, groupby keys, denominator, rate scale, missing-value behavior, and geography version. Keep per-record sensitive work in an approved environment; minimize exported fields. Save aggregate output with one stable geography ID per row and geometry from the target boundaries (not duplicated event geometries). Suggested metadata: input/source versions, data dictionary and definitions, time period, boundary source/vintage, CRS, method/weights, exclusions, software versions, validation findings, disclosure review, and output limitations. Never put identifiable data in logs, examples, or deliverables.

### Geographic and epidemiologic plausibility checks

Inspect an area containing a regional referral hospital, a sparsely populated region, a cross-border service user and a location with suppressed or inaccurately geocoded records when such cases exist. Determine whether a high count reflects referral activity, residents' health, repeated encounters, population size or recording differences. Compare area estimates with correct population denominators and geographic vintage; map excluded/unmatched areas before reporting disparities. Never treat a privacy-approved aggregate or a clean join as evidence of individual risk, causal exposure or complete surveillance.

## Verification checklist and expected result

A correct output should have the intended target geography universe, no unintended duplicate geography IDs, zero-event areas represented where their denominator and coverage are known, counts consistent with eligible assigned records, rates with correct units and compatible denominators, and no silent unmatched or multiply matched records. Spatial results should use a known common CRS and pass known-location/boundary checks. The handoff should state assumptions, missingness, interpolation/standardization choices, privacy controls, and known limitations.

At minimum:

1. Independently calculate one geography's numerator, denominator, and rate by hand.
2. Reconcile input events = assigned + unmatched + excluded, with multiply matched cases separately reported rather than double-counted.
3. Assert one output row per target `geo_id`; verify event totals and denominator coverage and inspect zero, null, and zero-denominator cases.
4. Inspect representative points and boundaries on a map or compare known reference assignments; check output CRS, extents, and boundary vintage.
5. For interpolation, inspect weights, verify mass conservation within documented coverage, and compare a plausible alternative method when conclusions may depend on assumptions.
6. Run disclosure review independently of statistical reliability review; inspect every map/table and combinations that could reveal suppressed cells.
7. Rerun from clean inputs and compare reproducibly; inspect exported schema and metadata.

## Evidence notes

Key methods follow the GeoPandas API's documented planar spatial operations, predicates, join semantics, and CRS transformation requirements. The interpolation distinction is informed by Comber & Zeng (2019), a review of ancillary-data-guided versus allocation approaches. Health threshold guidance is informed by Werner et al. (2020), *Developing a surveillance system of sub-county data: Finding suitable population thresholds for geographic aggregations*; its recommendations are study-specific. The recorded decision rules and their evidence are packaged separately. A direct legal interpretation has not been researched here.

## Validation status and limits

The helper was executed locally with self-authored assertions for ordinary counts/rates, zero-event geographies, zero and missing denominators, empty event input, duplicate event IDs, unassigned events, unknown geography IDs, duplicate geography IDs, invalid rate scales, and negative denominators. A two-case self-authored `run_checks` suite passed for a hand-computable count/rate and empty events with zero/missing denominators. These tests exercise the helper, not a complete GIS pipeline or production dataset. No independently supplied benchmark cases or independent agent comparison were available. Verify installed library versions, data-specific methods, governance, and privacy requirements before use.

## Decision rules and supporting evidence

### define_estimand_before_spatial_work

When: Before calculating counts, rates, prevalence, utilization, or transferring a health measure to a geography.

Action: First determine the public-health or service-geography question, whether events are attributed to residence or care location, and the actual observation/population universe. Then define the record unit (person, encounter, event or facility), eligibility, deduplication, time, numerator, matched population at risk, stratification/standardization and target geography; do not let available geocoded columns define the estimand. Use counts for event totals; compute rates only with a matched population/time denominator and label scale and units. Distinguish zero, missing, suppressed, and not observed. Never use area-weighted redistribution as if it were observed person-level assignment.

Limits: The appropriate denominator and deduplication logic are domain-specific and must come from the data definition and analytic question. Avoid causal or individual-level conclusions from area-level summaries. The study's example thresholds are context-specific, not defaults.

Check: Assert the chosen key rule (including uniqueness after deduplication); reconcile input eligible counts with assigned plus excluded/unmatched counts; independently recompute a hand-worked rate with its denominator and scale; check numerator<=denominator only where that relation is logically required; make denominator-zero rates missing, not infinite or zero.

Sources: [Developing a surveillance system of sub-county data: Finding suitable population thresholds for geographic aggregations](https://pmc.ncbi.nlm.nih.gov/articles/PMC8841954)

### choose_spatial_operation_and_crs

When: When converting spatial records or source-area summaries to target geographies.

Action: Use a point-in-polygon spatial join for authorized geocoded points and discrete geography assignment; align datasets' actual CRS by transforming known coordinates with to_crs, never by relabeling incorrect coordinates. Use an explicit predicate and join type; inspect boundary points and records with zero/multiple matches. For polygons to different polygons, use areal interpolation only when unavoidable: area-weighting assumes uniform within-source distribution; population-weighted/dasymetric methods require suitable ancillary population/activity data and still estimate rather than observe. Audit allocation weights. Dissolve only when intentionally changing geography.

Limits: Do not geocode identifiable healthcare records outside authorized systems or send them to unapproved services. Point-on-boundary ambiguity and overlapping polygons need an explicit policy. Use an appropriate projected/equal-area CRS for area calculations; boundaries and vintage must match the data period. Interpolation does not recover true within-zone location.

Check: Check both CRS values and coordinate extents before and after transformation; verify representative known coordinates against expected geography; compare unique source IDs before/after join and count zero/multiple matches. For interpolation, verify each source-zone's weights sum to 1 within tolerance for the intended allocation domain and allocations conserve totals except documented uncovered/overlapping portions. Quantify sensitivity to interpolation method/boundary vintage where material.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.to_crs.html](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.to_crs.html), [https://eprints.whiterose.ac.uk/147593/14/Comber_et_al-2019-Geography_Compass%20%281%29.pdf](https://eprints.whiterose.ac.uk/147593/14/Comber_et_al-2019-Geography_Compass%20%281%29.pdf)

### governance_and_small_area_release

When: Before accessing, geocoding, storing, mapping, or releasing healthcare records and geographic aggregates.

Action: Confirm data-use authorization, secure environment, permitted geocoding/location precision, disclosure review, and jurisdiction/institution rules before processing. Treat aggregation as risk reduction, not proof of de-identification. Apply the governing suppression/rounding/geography rules, evaluate differencing and linkage risk across all released tables/maps, and maintain a separately authorized unsuppressed working output. Do not invent a universal minimum-count threshold.

Limits: This is operational guidance, not HIPAA or other legal advice. Regulatory requirements vary by data and disclosure context; refer decisions to the data steward/privacy officer. A cell threshold for population size or count is not equivalent to de-identification or statistical reliability.

Check: Obtain documented approval and record the applicable disclosure policy/version; run an output scan for disallowed fields and small cells, test complementary suppression and subtraction/differencing across related outputs, and have the data steward/privacy reviewer approve before release. Keep disclosure checks separate from statistical reliability checks.

Sources: [Developing a surveillance system of sub-county data: Finding suitable population thresholds for geographic aggregations](https://pmc.ncbi.nlm.nih.gov/articles/PMC8841954)

### audit_missing_duplicates_and_assignment

When: After loading records and boundaries, and after spatial matching or aggregation.

Action: Preserve an immutable input snapshot and create a record-flow ledger: raw, eligible, deduplicated, valid-geometry/coordinate, matched, unmatched, and excluded counts. Validate required IDs, nulls, duplicates, coordinate order/ranges, geometry empties/validity, spatial join cardinality, and key uniqueness. Resolve anomalies through documented rules; do not silently drop, repair, or assign unmatched records to a guessed geography. Keep separate flags for zero, missing, unavailable, suppressed, and excluded. Use a left spatial join when retaining all input records is needed, then audit match status.

Limits: Do not assume duplicate patient or encounter IDs are errors without understanding data grain. Geometry repair can change boundaries/topology; retain original and repaired versions and quantify changes. Handle boundary edge cases explicitly.

Check: Assert input row counts flow into mutually exclusive documented categories; check each key's intended uniqueness, record 0/1/many spatial matches, compare aggregate totals before and after exclusions, and independently test known boundary/edge records. Confirm a left join did not duplicate input entities before aggregation.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### make_pipeline_reproducible

When: When implementing, reviewing, or handing off an aggregation workflow in Python.

Action: Use explicit identifiers, column names, CRS, spatial predicate, join type, group keys, denominator definition, and missing-value policy. Keep raw data immutable; perform pandas aggregation on assigned records and merge onto the full authoritative geography frame so zero-event areas remain represented. Save geometry once with a documented output CRS and publish data dictionary, source/boundary vintage, time window, exclusions, versions, methods, and validation summary. Add assertions for key uniqueness, permitted values, and total conservation; separate interim sensitive files from approved outputs.

Limits: GeoPandas method names and supported predicates can vary by installed version; inspect installed API and pin versions. The zero-filled geography result is valid only when the geography universe and denominator coverage are authoritative. Do not write sensitive intermediates to unapproved locations.

Check: Run the same pipeline on a small hand-checkable fixture including zero-event zones, missing/zero denominators, unmatched/multiple matches, and CRS mismatch; verify exact expected output and conservation; rerun from clean inputs and compare results. Inspect exported schema, CRS, geography coverage, and metadata.

Sources: [https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.to_crs.html](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.to_crs.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Provisional: only self-authored executable checks were run; no independently supplied benchmark suite or independent agent comparison was available.
- The helper covers simple event counts and crude rates after spatial assignment; it is not a full spatial pipeline, age-standardization method, interpolation engine, or privacy review.
- No jurisdiction-specific privacy/legal requirements were researched; obtain data steward/privacy officer approval and follow applicable rules.
- GIS operations and predicates depend on installed GeoPandas/GEOS versions; validate with actual data, boundary vintages, CRS, and governance controls before use.
