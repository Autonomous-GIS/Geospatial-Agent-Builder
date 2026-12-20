# Python GIS geographic attribute validation

## Purpose and scope

Use this skill to assess attributes attached to geographic features, including ordinary schema/value quality and consistency with geographic context. Inputs may be vector layers, tables keyed to feature IDs, or coordinate tables. Assume the caller supplies the intended data contract, feature identity, reference layers, temporal vintage, and assignment semantics. Do not invent jurisdictional codes or assume a field is authoritative because its name looks familiar.

This is validation, not automatic correction or certification. Geometry validity/topology, geocoding quality, legal boundary interpretation, and domain-specific policy are out of scope except where they affect whether an attribute check is trustworthy. If requirements or authoritative reference data are absent, do the checks that remain meaningful and report the rest as not evaluated.

## Geographic attribute truth precedes validation rules

**A feature attribute is geographically valid only if it correctly describes the intended place, entity and observation period.** An attribute may pass a type/range check yet belong to the wrong county, road, sensor site or boundary vintage.

1. **Specify entity and authority:** Does an attribute describe a legally bounded jurisdiction, a physical feature, a reporting site, a demographic population or a modeled zone? Determine applicable code system, issuing authority, geographic level and effective period before treating a key or value as valid.
2. **Define geographic consistency, not mere proximity:** A station can be recorded inside an operating district yet measure a downstream water body; an address geocoded to a parcel centroid can appear on a different side of a boundary than the true entrance. Spatially nearest or polygon-contained is not always the authoritative assignment.
3. **Select checks from real relationships:** Coordinate-to-zone comparisons require known CRS, source positional accuracy, authoritative boundary versions, and explicit handling of border contacts and overlapping areas. If source/target units differ, test a documented crosswalk rather than falsely declaring inconsistent values.
4. **Explain anomalous attributes:** Differences may be data errors, administrative changes, site relocations, temporal updates, source quality limitations or legitimate multi-jurisdiction membership. Preserve uncertainty and original values before making corrections.
5. **Separate verdicts:** Format, domain membership, key integrity, spatial consistency and semantic/authoritative correctness must be assessed independently.

**Decision record:** geographic entity and meaning, reference period and authority, supported spatial relationship, source-location precision, rule provenance, failure evidence and remaining uncertainty.

## Core concepts and decision path

1. **Make the rule explicit before examining outcomes.** A rule should state the input field(s), expected condition, unit/normalization, applicable feature/time scope, severity, and evidence source. Separate hard requirements from plausibility warnings. A rule derived from observed data (for example, “all values currently present are valid”) is not an independent correctness test.
2. **Confirm the data contract and identity.** Inspect layer/table names, fields, types, nulls, row counts, key uniqueness, geometry column/type, CRS, and provenance. IDs such as postal codes, administrative codes, and census identifiers are strings when leading zeros or exact formatting matter. File-reader dtype inference is not a semantic specification.
3. **Run non-spatial checks first.** Check required columns and nullability, field types/parseability, allowed values, numeric/date ranges, uniqueness at the specified grain, and cross-field invariants. Use `pandas.isna`/`notna` across dtypes. Avoid using truth-value tests on nullable values. A null is missing, not automatically zero, empty string, or a domain violation unless the contract says so. Pandas may infer floats for integer columns with missing data; nullable `Int64` is available when appropriate. Do not coerce in place just to make a check pass.
4. **Only test geographic consistency when prerequisites hold.** Require credible CRS metadata for both layers; inspect known extent/coordinate ranges when CRS or coordinates are suspect. `set_crs` assigns interpretation to coordinates; `to_crs` transforms coordinates. Never use metadata assignment as a substitute for transformation. If CRS is unknown/suspect, spatial checks are not evaluated pending resolution.
5. **Specify geographic relationship semantics.** Identify the feature geometry being tested, reference layer and release/vintage, coordinate precision, temporal applicability, predicate, and expected match cardinality. `within` is strict interior membership; boundary points may not match. Use boundary-inclusive `covered_by`/`covers` when the rule says boundaries count. `intersects` includes boundary and interior and can yield multiple matches. Report zero, one, and multiple candidates distinctly; never select the first candidate arbitrarily. For points or polygons assigned administrative codes, compare stable normalized codes, not labels alone. A point on a shared boundary may be ambiguous rather than wrong.
6. **Interpret, report, then consider repairs separately.** Emit reproducible findings without modifying source data. Distinguish a demonstrated failure from review-needed ambiguity, a pass, and a rule not evaluated because prerequisites are missing. A clean report means only that the evaluated rules passed; disclose omitted and untestable checks.

## Useful checks and when to use them

- **Schema / missingness:** required fields, unexpected fields (only if closed schema required), empty/null values, and unexpected geometry absence. Useful before all other rules. For CSV imports, preserve codes as strings and parse candidate numeric/date fields into temporary values to identify failures without destroying originals.
- **Domains / ranges / patterns:** use exact caller-supplied code sets, units and ranges. Normalize whitespace/case only when the domain specification permits it; preserve raw value to explain normalization. Regex is for format, not proof that a code exists.
- **Identity / relations:** check stable key nulls and duplicates at the declared entity grain; check foreign-key coverage and one-to-one/one-to-many expectations. Do not confuse dataframe index with durable feature ID. Duplicate IDs can multiply joins or make findings impossible to map back.
- **Cross-field / temporal consistency:** express explicit invariants (e.g., start date ≤ end date, status-specific fields required). Check that reference data are valid for the feature's relevant date; boundary changes and code-list editions can make historical values legitimate.
- **Geographic attribute consistency:** use `GeoDataFrame.sjoin` against an authoritative reference for tests such as “reported district equals district containing the site.” Choose `predicate` from the rule, confirm it is supported by installed spatial index (`sindex.valid_query_predicates`), keep the original feature key through the join, and inspect per-feature candidate counts before comparing values. Do not turn a one-to-many result into a silent one-to-one assignment.
- **Geometry conditions that gate attribute checks:** flag missing/empty/invalid geometries, unexpected geometry types, and gross extent anomalies when they prevent reliable overlay. Repairing geometry can change overlay results; validate and retain a before/after record rather than silently fixing it. Full geometry/topology validation is separate.

## Implementation pattern

Use GeoPandas for vector I/O and spatial joins, pandas for tabular checks, Shapely predicates for geometric semantics, and pyproj CRS objects as needed. APIs and spatial-index capabilities vary by installed versions; record versions and inspect runtime support instead of assuming an online example applies unchanged.

A rule table is usually clearer than hard-coded ad hoc filters. For each rule, store a stable ID, description, scope, required inputs, severity, reference/provenance, and evaluator. Each finding should carry `rule_id`, status, feature key, field(s), observed value, expected condition, explanation, and reference/version where applicable. A run summary should include input counts, evaluated/pass/fail/warning/not-evaluated counts, skipped reasons, key fields, CRS, reference vintage, timestamp, and software versions. Keep rule definitions and raw values so another analyst can reproduce a result.

Illustrative spatial-check shape (adapt column names, keys, and policy; this is a pattern, not a complete validator):

```python
# Preconditions: both CRS values are known and verified; ref_code is unique
# only if the reference specification guarantees one polygon per code.
if features.crs is None or regions.crs is None:
    raise ValueError("Spatial check not evaluated: CRS metadata missing")
regions = regions.to_crs(features.crs)

predicate = "covered_by"  # choose from the rule; boundary-inclusive policy
if predicate not in features.sindex.valid_query_predicates:
    raise ValueError(f"Predicate unsupported by runtime: {predicate}")

left = features[["feature_id", "reported_region", features.geometry.name]].copy()
right = regions[["ref_code", regions.geometry.name]].copy()
candidates = left.sjoin(right, how="left", predicate=predicate)
counts = candidates.groupby("feature_id")["ref_code"].count()
# Emit separate findings for count == 0, count > 1, and unique candidate
# whose code differs from reported_region. Do not take first match before counts.
```

Guard against column-name collisions, duplicate/null feature identifiers, empty geometries, and null join results. A spatial join can duplicate a left feature; compute results and totals at feature-rule granularity, not raw joined-row count. GeoPandas operations are planar (do not evaluate Z); do not use them for vertical or 3D correctness.

## Findings and expected outcomes

- **Fail/error:** a fully specified rule was evaluated and the observed value violates it (e.g., a required code is outside the authoritative domain for the applicable date).
- **Warning/review:** suspicious or ambiguous result that needs adjudication (e.g., boundary point assigned to two regions, plausible but unverified coordinate offset).
- **Pass:** evaluated rule condition is satisfied.
- **Not evaluated:** rule cannot be assessed (e.g., no trusted CRS, reference coverage absent, required field missing). State the specific prerequisite; never quietly treat it as pass.

Report both counts and representative feature-level evidence. Do not say “dataset valid” without naming scope, rules, reference versions, and untested portions. Preserve source and reference snapshots/identifiers or checksums when feasible. If users request correction, present proposed changes separately with old/new values, method, confidence, and approval requirement; write to a new output only after authorization.

## Common errors to avoid

- Reprojecting by `set_crs`, or assigning a guessed CRS merely to make `sjoin` run.
- Treating CRS labels alone as proof that source coordinates are correct; sanity-check extents and provenance.
- Comparing display names with inconsistent spelling/case rather than stable codes and an agreed normalization policy.
- Dropping nulls, coercing identifiers to numbers, filling missing values, or stripping zeros before recording originals.
- Treating `contains`/`within` as boundary-inclusive; choosing `intersects` without checking multi-matches; selecting `.iloc[0]`/first hit.
- Ignoring spatial-join row multiplication, duplicate keys, unmatched features, stale reference boundaries, or geometry defects.
- Using `sjoin_nearest` as proof of membership. Proximity is a separate rule requiring a meaningful projected CRS, distance units, threshold, tie policy, and uncertainty handling.
- Reporting zero failures while omitting untestable counts, geometry dimension/planarity limitations, or reference-date assumptions.
- Repairing values/geometries in place during validation, losing the original evidence and audit trail.

### Geographic contradiction and diagnosis

Review representative attributes for points near shared boundaries, changed administrative areas, reused locality names and locations with imprecise geocodes. For each apparent mismatch, compare with a trusted source in the same geographic vintage and ask whether spatial position should define membership. Do not replace a documented administrative assignment with the first intersecting polygon or nearest feature. Mark unresolved disputes separately from clear format violations; a flawless column schema does not establish geographic correctness.

## Verification checklist

Before trusting a result, test the validator with small known fixtures: valid and invalid domain values; nulls across pandas dtypes; leading-zero identifiers; duplicate/missing keys; numeric/date boundary values; missing columns; interior, boundary, and outside point; overlapping reference polygons; no reference match; unknown and differing CRS; empty/invalid geometry; and one-to-many join. Assert expected per-rule findings, not just that the script exits. Check that source row counts and raw values remain unchanged, finding counts reconcile to feature-rule evaluations, join candidates are not silently dropped, and rerunning with the same inputs/rules yields the same results. Manually inspect representative failures and ambiguous cases on a map where appearance matters.

## Assumptions and limits

No jurisdiction, input schema, accuracy tolerance, CRS, reference release, or mandatory output schema is implied here. The caller must supply these. If only attributes are available and no geometry/reference layer exists, perform schema/value/cross-field checks and label geographic checks not evaluated. This guidance does not provide legal certification or guarantee that a reference layer is authoritative/current.

## Optional tested primitive

`validation_core.py` beside this skill provides a dependency-free `validate_field` example for requiredness and exact allowed-value membership over record mappings. It does not perform GIS, type, uniqueness, pandas.NA, normalization, cross-field, or provenance checks. Inspect its docstring and treat it as a small building block, not a complete validator. `cases.json` contains self-authored behavioral cases for that helper.

## Primary references

- GeoPandas `GeoDataFrame.sjoin` API: https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html
- GeoPandas projections guide: https://geopandas.org/en/stable/docs/user_guide/projections.html
- Shapely predicates: https://shapely.readthedocs.io/en/stable/predicates.html
- pandas missing data guide: https://pandas.pydata.org/pandas-docs/stable/user_guide/missing_data.html

Checked against the documentation passages linked in the skill's evidence ledger. This build did not execute a reusable validation helper or independent evaluation suite; examples are guidance and should be tested against the runtime and task-specific contract.

## Decision rules and supporting evidence

### values_need_contract

When: A dataset is being checked for missingness, domains, types, or numeric constraints.

Action: Define what real geographic entity and time a field is supposed to describe; determine whether its values reflect official jurisdiction, service territory, sampled location or estimated population before validating format. Then translate caller-supplied data contract into explicit per-field checks. Use pandas.isna/isna-style checks for missing values, preserve identifier fields as strings when leading zeros or codes matter, and distinguish parseability checks from destructive coercion. Report required-field, allowed-value, range, uniqueness, and cross-field violations as separate rule findings; mark checks not defined by the contract as not evaluated.

Limits: Do not infer official codes, legal ranges, or uniqueness from observed data alone. A pandas dtype inferred during file reading is not itself proof of the source field's intended semantic type.

Check: Run checks against small fixtures containing nulls of multiple representations, duplicate keys, a leading-zero code, out-of-domain values, and valid edge values; verify only the specified rule findings are emitted and inputs are unchanged.

Sources: [Working with missing data — pandas 2.1.4 documentation](http://pandas.pydata.org/pandas-docs/version/2.1/user_guide/missing_data.html)

### crs_precondition

When: A validation uses geometry to test a geographic attribute against another spatial layer.

Action: Establish which geographic relationship can substantiate attribute assignment—administrative membership, physical site, temporal boundary or domain-specific linkage—and identify positional uncertainty before running a spatial validation predicate. Then before the join, require known, credible CRS metadata for both layers; verify coordinate ranges/extent against expected location where possible; transform one layer using to_crs to match the other. Use set_crs only to assign metadata when coordinate values are already known to be in that CRS, never as a coordinate conversion.

Limits: A matching CRS label does not establish correct source coordinates or datum accuracy. If CRS is unknown or suspect, stop the spatial rule and report it as not evaluated pending metadata resolution.

Check: Test a correctly transformed two-CRS fixture and a missing-CRS fixture. Check transformed coordinates/extent and ensure unknown CRS does not silently proceed.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/v1.1.4/docs/user_guide/projections.html)

### spatial_predicate_semantics

When: An attribute is expected to agree with the region containing/intersecting a point or feature.

Action: Choose predicate to match rule semantics: use within for strict point-in-polygon interior or covered_by/covers when shared polygon boundaries should count; for intersects expect possible multiple matches. Check expected cardinality and flag zero or multiple candidates separately. Compare normalized stable codes, not display names, and record reference layer vintage/source.

Limits: A mismatch is definitive only if feature geometry, boundary vintage, reference coverage, and assignment policy are appropriate. Boundary points, overlapping jurisdictions, disputed areas, and ambiguous features require warning/manual review rather than arbitrary first match. Spatial joins do not calculate a unique answer by themselves.

Check: Use an interior point, exact boundary point, outside point, and deliberately overlapping polygons. Verify results reflect chosen predicate and that multiple/zero matches are not collapsed to an arbitrary record.

Sources: [Predicates — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/predicates.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### findings_and_uncertainty

When: A validation run emits findings or cannot reliably evaluate a rule.

Action: Emit findings rather than editing source rows. Each finding should identify rule, stable feature key (or explicitly note missing key), field(s), observed and expected value/condition, status/severity, explanation, and relevant reference source/version. Separate fail (rule demonstrated violation), warning/review (ambiguity or soft issue), pass, and not evaluated (missing prerequisites); summarize tested/untested counts and retain run provenance.

Limits: Do not claim a dataset is valid merely because no failures were detected if rules were omitted or untestable. Do not auto-correct based on nearest polygon or first spatial-join hit. Counts should be based on source features/rule evaluations, not duplicated join rows.

Check: Inspect a fixture with one true violation, one ambiguous boundary case, and one unavailable-reference case; confirm distinct statuses, stable identifiers, no mutation, and totals reconcile to eligible feature-rule pairs.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### safe_python_validation

When: Implementing repeatable validation with pandas/GeoPandas over caller-provided data.

Action: Keep an immutable input snapshot or copy; check required columns and key uniqueness before joins; use explicit masks and avoid lossy casting. For spatial joins, inspect valid_query_predicates, retain left feature IDs, inspect join cardinality, and aggregate to per-feature findings deliberately. Record library versions and input/reference identifiers, CRS, and timestamps; use small fixtures to exercise rule edge cases.

Limits: GeoPandas API and spatial-index predicate support vary by version/backend; check installed signatures/capabilities rather than assuming current online docs match runtime. Do not assume a join is one-to-one or that missing values behave like ordinary booleans.

Check: Run a fixture with missing required field, duplicate IDs, one-to-many spatial match, unsupported requested predicate, and null values; confirm explicit failure/diagnostic, no dropped or multiplied source features, and reproducible counts.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [Working with missing data — pandas 2.1.4 documentation](http://pandas.pydata.org/pandas-docs/version/2.1/user_guide/missing_data.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independently supplied test suite or unseen-task comparison was available; the four helper cases are self-authored and cover only required/domain field checks, not GIS spatial behavior.
- The included helper is a dependency-free illustrative primitive, not a full validator; it does not support pandas.NA/NaT, CRS, spatial joins, uniqueness, type validation, or schema normalization.
- Guidance assumes callers provide authoritative rules and reference data; no legal/official correctness certification or jurisdiction-specific schema is included.
