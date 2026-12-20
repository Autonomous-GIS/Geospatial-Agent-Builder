# Python GIS environmental observation deduplication

## Purpose and scope

Help a Python GIS agent identify exact copies and defensible **candidate** near-duplicates in environmental observation tables or point layers, then produce an auditable decision. The input schema, observation type, CRS, timestamp resolution, and definition of duplicate are unknown. Assume records may describe samples, sensor observations, or field measurements with some combination of identifiers, time, location, values, method, and provenance. Adapt the workflow to the source; do not infer a universal duplicate rule.

Deduplication is a data-quality decision, not merely a geometry operation. Preserve source rows and provenance. When the evidence does not establish whether two records are duplicate submissions or intentional replicates, report candidates for review rather than dropping data.

## Geographic observation identity before deduplication

Environmental observations may intentionally coincide in both space and time: monitoring replicates, collocated instruments, vertical profiles, repeated samples, and sampling along an environmental gradient are evidence about a *process*, not automatically duplicate records. The agent must define the observation as a geographic and scientific object before selecting keys or tolerances.

**Scientific decision sequence:** (1) identify whether each row is a sample event, sensor reading, laboratory determination, replicate, site visit or administrative submission; (2) establish the sampled property, medium, method, location support including depth/altitude, collection interval and instrument resolution; (3) determine which sources can legitimately yield distinct observations at one position/time; (4) define exact-copy evidence separately from spatiotemporal *candidate* evidence; (5) only then select coordinate tolerance, timestamp windows and deduplication policy.

Distance thresholds reflect geolocation precision and phenomenon scale, not convenient rounding. Two river observations one meter apart may lie in separate channels or at different depths, while the same station's reported coordinates can shift between years without representing a different site. A duplicate-looking hotspot may reflect a real concentrated monitoring campaign. Test these explanations against sampling protocols and provenance before deleting.

**Required record:** scientific observation unit; property, medium and time support; location/depth accuracy; provenance; exact versus candidate rules; when independent replicates must survive; and unresolved geographic uncertainty. An apparent reduction in row count is not itself data-quality improvement.

## Core concepts and decision logic

Distinguish at least these classes:

- **Exact row/copy:** same values in a chosen set of fields; a useful mechanical signal, but the chosen fields and normalization determine the meaning.
- **Repeated submission / duplicate representation:** the same underlying record imported twice, possibly with formatting changes or different source IDs. Strong provenance or stable event identifiers are useful.
- **Near-duplicate candidate:** records sufficiently similar in space, time, identity, and observation attributes under an explicit policy. Similarity is evidence for review, not automatic proof.
- **Intentional replicate:** field duplicates, lab replicates, split samples, colocated instruments, or repeated observations can be collected specifically to estimate precision or variability. They are distinct observations and often scientifically valuable. EPA monitoring guidance describes field duplicates collected at the same place and time to estimate sampling and laboratory precision; do not merge these merely because they are close.

Before matching, establish which categories the task intends to flag versus collapse. Read data dictionaries, field/lab QA plans, sample event tables, sensor deployment logs, and source-system identifiers. A single station can legitimately have many observations at the same coordinates. Same location alone is never a sufficient rule.

## Recommended workflow

### 1. Inventory and preserve

- Keep a read-only copy of the input. Add a stable `source_row_id` before sorting, concatenating, or reprojecting; retain original identifiers and raw columns.
- Inspect columns, types, row counts, null patterns, coordinate ranges, geometry types, CRS, time zone/precision, units, method, QA/QC flags, and source/provenance fields. Detect duplicate IDs that refer to conflicting payloads; an ID collision is not proof that one row is disposable.
- Normalize only in derived matching columns. Parse timestamps with explicit timezone semantics; standardize units only with known conversions; preserve the original string/numeric representation. Do not round coordinates or measurements by default.
- Missing, invalid, empty, or non-point geometry and unknown CRS should be separately flagged. Exact table checks can still proceed without spatial metadata.

### 2. Define evidence tiers and keys

First establish whether the source records are independent geographic measurements, intentionally repeated sampling, or alternate representations of the same observation. Consider site, horizontal/vertical support, method and sampling event before using technical identifiers. Then use the strongest available evidence in this order:

1. A stable authoritative observation/sample/event ID plus compatible source/provenance and payload.
2. Exact duplicate over a defined record key (e.g., event/sample ID, analyte or measurement type, timestamp, result, method, and source as appropriate).
3. Approximate matching on an explicitly constrained combination of same measurement/event context, compatible time, nearby coordinates, and compatible values/methods.

Choose key fields according to the scientific meaning. Exclude ingestion timestamp or mutable metadata only when justified. Include analyte, depth, sample fraction, method, units, replicate/QC code, sensor/channel, or result qualifier when they distinguish valid records. Values with qualifiers such as `<`, `ND`, censored, or below detection limit cannot safely be treated as ordinary numeric equality.

Pandas `DataFrame.duplicated(subset=..., keep=False)` marks every member of repeated selected-key groups. Default `keep='first'` marks later rows only and is not a principled survivor policy. This reports equality under pandas semantics; it does not define scientific identity. Null key components, float representations, text case/whitespace, coordinate rounding, and unit conversions require an explicit policy and tests. Avoid filling all nulls with a common sentinel: two records missing the same critical ID are not thereby proven identical.

```python
# Illustrative exact-key audit: flag, do not discard.
key = ["station_id", "observed_at", "analyte", "result", "unit", "method"]
# Confirm these fields actually distinguish records for this project.
dup_mask = df.duplicated(subset=key, keep=False)
exact_candidates = df.loc[dup_mask].sort_values(key)
```

### 3. Generate spatial-temporal candidates

Treat location and time as blocking/candidate features, not as a complete decision. Filter or partition by meaningful context (e.g., analyte, sample medium, station/event, method) before expensive comparisons. Avoid all-pairs matching at scale: use a spatial index, projected spatial join, or database spatial index to generate local pairs, then exact-filter candidate pairs. Ensure each unordered pair is evaluated once and exclude self-pairs.

For planar distance, verify the CRS and units and transform to an appropriate local projected CRS first. GeoPandas documents that distances use CRS units and that distance operations in a geographic CRS are inaccurate. For very large regions, high latitudes, antimeridian crossings, or where projection distortion matters, use suitable geodesic distance methods or partition into valid local projections. Do not confuse `set_crs` (declare known CRS) with `to_crs` (transform coordinates). Check for missing CRS rather than guessing from coordinate magnitudes alone.

Candidate constraints might include:

- spatial distance no more than a defensible radius based on coordinate accuracy, sampling footprint, and GPS/source precision;
- absolute time difference no more than the source's time resolution or observation process permits;
- same compatible analyte/medium/depth/method and units;
- values compatible within a scientifically justified tolerance, or an explicit rule for censored/qualifier values;
- no known distinction from QC, replicate, sensor, or event identifiers.

Do not choose universal distance/time/value thresholds. Derive candidate limits from metadata and intended use, record units and inclusive/exclusive boundaries, and inspect distributions near limits. If the time, location, or measurement field is absent, say which evidence is unavailable and narrow the conclusion; do not silently substitute another feature.

`geopandas.sjoin_nearest` can return multiple equidistant matches and its distance is in CRS units; nearest-only results are not equivalent to “all pairs within radius.” Prefer a radius-based candidate query when every possible match matters. Check the installed GeoPandas/Shapely/GEOS API and supported predicates; do not assume `dwithin` support across versions. A spatial join can duplicate rows when multiple neighbors qualify; keep pair IDs and calculate final pair metrics explicitly.

### 4. Score and decide pairs, not just points

Create a pair table with stable left/right source IDs and diagnostic columns such as distance, time delta, identifier agreement, method/analyte agreement, value difference, and QC conflict. Separate hard exclusions from soft evidence. Prefer transparent rule-based tiers (e.g., exact confirmed, strong likely, ambiguous, known distinct) over an opaque score. If scoring is used, explain weights, missing-feature treatment, calibration labels, and review cutoff; do not call an uncalibrated score a probability.

Do not assume fuzzy matches are transitive. If A is near B and B is near C, A may not be near C; blindly taking connected components can create overly broad clusters. Inspect every pair/group, use complete-linkage or other all-members constraints where appropriate, or keep unresolved edges as a candidate graph. A high-density cluster is not proof of a duplicate record.

### 5. Resolve conservatively and preserve an audit trail

Default to annotating or exporting candidate pairs, not deleting rows. For authorized automatic removal of high-confidence copies, document the class eligible for removal and use a deterministic, defensible representative policy (e.g., source authority, verified provenance, completeness, QA status—not arbitrary input order). Do not average duplicate values or geometries unless that is a separate scientific aggregation decision. Never collapse valid field/lab replicates to make a cleaner-looking map.

Keep a decision table with candidate/group ID, member source IDs, evidence/features, rule/version/thresholds, decision (`confirmed_copy`, `retain_replicate`, `review`, `not_duplicate`), reason, reviewer, timestamp, and retained-record mapping. Preserve raw rows and an output of all excluded records. Store CRS, software versions, and run configuration. If no adjudication authority is available, publish flagged candidates and uncertainties, not a “cleaned truth.”

## Python implementation pattern

The following is an adaptable pattern, not a complete turnkey function: column names, temporal parsing, CRS selection, units, candidate query API, and compatibility rules are dataset-specific. Verify the installed package signatures before use.

```python
# 1. Immutable source identity and exact-key flags (pandas)
df = df.copy()
df["source_row_id"] = range(len(df))  # use persistent source IDs when available
exact = df.duplicated(subset=key_columns, keep=False)

# 2. Spatial candidates (GeoPandas; pseudocode around the version-sensitive query)
# Validate: gdf.crs is known; geometry is valid/nonempty; geometries are points if expected.
# projected = gdf.to_crs(projected_crs)  # choose CRS appropriate to area/accuracy
# pairs = spatial_index/query or sjoin(dwithin/radius) to obtain ALL nearby pairs
# remove self-pairs and duplicate orientation; retain stable source IDs
# compute exact projected distance and absolute time delta for every candidate pair
# filter by justified, documented rules; keep diagnostic columns and review status
```

For a small dataset, a transparent pairwise implementation may be easier to inspect, but has O(n²) comparisons; use it only at a scale where it is practical. For large data, spatial indexing reduces candidate comparisons but does not replace final distance or semantic checks. Persist candidate pairs in a table/GeoPackage layer separate from the source; avoid writing lossy formats that truncate IDs, timestamps, or field names without checking round-trip behavior.

## Common errors to avoid

- Deleting every row after the first by `drop_duplicates` without first defining keys and survivor policy.
- Treating collocation, same station, same time bucket, or equal measured values as proof of duplication; intentional replicate measurements can differ precisely because they estimate variability.
- Matching longitude/latitude with Euclidean thresholds in degrees or treating CRS units as automatically meters.
- Silently assigning a CRS based on coordinate values; confusing CRS assignment with transformation.
- Using nearest-neighbor-only matching when multiple within-radius records are relevant; ignoring ties or join-induced row multiplication.
- Using broad rounding, string cleanup, unit conversion, null imputation, or tolerance to force matches without retaining original values and documenting effects.
- Comparing values across different analytes, units, methods, sample media, depth intervals, qualifiers, or measurement bases.
- Letting missing keys or missing geometry create misleading matches/nonmatches; report the evidence gap.
- Treating connected components as duplicate groups despite chaining, or retaining an arbitrary cluster representative.
- Reporting only a row-count reduction; not checking which exact records disappeared and why.

### Geographic false-positive and false-negative tests

Inspect sites with many observations, coincident sensors, sampling transects, different depths or repeated time series. Require known independent replicates to remain distinguishable; require true duplicate submissions to be linkable to the preserved original record. Test whether candidate pairs concentrate along monitoring-site coordinates, river crossings, urban monitor networks or regions with lower positional accuracy. If two observations share longitude/latitude but differ in depth, sensor, method or measured event, do not collapse them based on distance. If a site was relocated, do not join records without documented station history. Document how merging would change spatial coverage, temporal trends or apparent hotspots before committing a removal.

## Verification and expected outcome

The expected output is not necessarily fewer rows. It may be an unchanged authoritative dataset plus an exact-duplicate flag, candidate-pair layer/table, review disposition, and a reproducible audit log. Only remove rows when policy authorizes it and evidence supports it.

Before release:

- Check row counts and stable ID uniqueness; ensure every removed record maps to a retained record and has a recorded reason. Reconcile counts according to the output model (retained, removed, and review/flagged are mutually understood categories).
- Verify CRS, projected distance units, coordinate ranges, timestamp timezone and parsing failures, and threshold boundary behavior. Inspect nearest ties and ensure all qualifying pairs were considered.
- Review representative true-match examples and hard nonmatches: nearby independent stations, same location at distinct times, field/lab replicates, same ID with conflicting values, different analytes/depths/methods, and missing metadata.
- Test exact duplicates with one field changed; null key components; identical geometry with distinct IDs; no geometry/empty input; pair orientation; zero/threshold distances; exact time-boundary cases; and an A–B–C chain where A–C fails the pair threshold.
- Compare before/after counts and spatial, temporal, analyte, QA/QC, and value summaries. Look for improbable drops in rare classes or a changed distribution that signals overmatching.
- Re-run with identical input/configuration and verify deterministic candidate and survivor results. Independently adjudicated labeled pairs, when available, help estimate false-match and missed-match behavior; procedural checks alone do not prove scientific correctness.

## Evidence and limits

Key references consulted: pandas `DataFrame.duplicated` API (selected-column equality and keep behavior); GeoPandas `sjoin_nearest` API (CRS-unit distances, inaccurate distance results in geographic CRS, and possible multiple equidistant matches); and US EPA monitoring QA/QC guidance illustrating that field duplicates are intentional precision checks. These sources establish software/API and an environmental QA example, not universal matching thresholds or a universal definition of environmental duplicates. Package versions and specific project QA requirements must be checked for each deployment.

## Decision rules and supporting evidence

### define-duplicate-classes

When: Before deduplicating any environmental observation dataset, especially if field/laboratory QC metadata or sampling events exist.

Action: Define the actual geographic measurement and sampling design first—including physical property, medium/depth, spatial support, instrument/site identity and collection interval. Then distinguish byte/row copies and duplicate submissions from intentional field/lab replicates, collocated instruments, repeated sensor readings and independent samples; preserve each observation whose scientific role differs. Consult project metadata and preserve records identified as QC replicates; spatial/time proximity alone is only a candidate signal.

Limits: EPA example is river monitoring guidance and does not define all environmental domains. If record intent is unknown, flag candidates rather than declaring/removing duplicates.

Check: Inspect sampling/QC design and source identifiers; test that known field duplicate pairs remain represented and are not collapsed as accidental duplicate rows.

Sources: [Quality Assurance, Quality Control, and Quality Assessment Measures](https://archive.epa.gov/water/archive/web/html/132.html)

### exact-duplicate-key-policy

When: When exact duplicates are being identified or records are being grouped by selected key columns.

Action: Use pandas duplicated on a deliberately selected subset to flag candidate identical keys; use keep=False when the goal is to mark every member of a repeated group. Preserve original values and specify normalization explicitly; keys should include all fields that distinguish real records.

Limits: API row-equality semantics do not decide which columns are scientifically appropriate. Avoid broad lossy rounding/case/unit normalization; missing key components should not be treated as strong identity evidence without an explicit policy.

Check: Test duplicate masks on hand-built exact repeats, nonmatching records distinguished by one important field, nulls, and normalized variants; compare keys to source rows.

Sources: [pandas 3.0.6 documentation](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html), [pandas 3.0.6 documentation](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html)

### crs-aware-spatiotemporal-matching

When: When identifying approximate duplicates using geometry and timestamps.

Action: Validate geometry type and CRS, then use a suitable local projected CRS for planar distance matching or geodesic calculations; generate local spatial candidates using a spatial index/dwithin/nearest join and apply temporal, identity, method, and measurement compatibility filters. Set thresholds from positional uncertainty, timestamp resolution, and sampling design.

Limits: No universal distance/time/value threshold exists. Do not use degrees as metric distance or nearest-only matching when all qualifying pairs are needed. Address antimeridian/large-area/high-latitude cases and geometry missing/invalid status explicitly.

Check: Assert CRS and intended linear units before distance calculation; inspect match distances/time deltas, boundary comparisons, equidistant pairs, known duplicates and valid nearby observations.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### preserve-audit-trail

When: After forming exact-match groups or fuzzy candidate pairs and before producing a cleaned output.

Action: Retain immutable input and stable source row IDs; output pair/group membership, scores/features, reasons, decision status, and representative mapping. Auto-collapse only high-confidence true copies under an approved policy; keep ambiguous groups for review and use a deterministic documented survivor rule only when dropping has been authorized.

Limits: Connected components of pairwise matches can chain records farther apart than the threshold; do not assume fuzzy pair matching forms safe equivalence classes. Never choose a survivor by input order without recording the criterion, and preserve QC replicate identity.

Check: Check each removed source ID maps to exactly one retained record and has recorded evidence; reconcile counts; inspect clusters for chaining and known replicate rows.

Sources: [pandas 3.0.6 documentation](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html), [Quality Assurance, Quality Control, and Quality Assessment Measures](https://archive.epa.gov/water/archive/web/html/132.html)

### verify-dedup-results

When: Before publishing any deduplicated dataset, candidate report, or analysis derived from it.

Action: Run deterministic checks for input/output counts, unique/stable IDs, groups and survivor mappings; validate CRS units and candidate-pair distances; inspect match and nonmatch examples including threshold edges, missingness, QC samples, and equidistant alternatives. Compare attribute/spatial/temporal summaries before and after and retain the full review log.

Limits: These checks establish procedural integrity, not scientific truth; absence of observed errors does not prove recall. Evaluate with labeled examples or independent domain review when the cost of missed/false matches is material.

Check: Use hand-labeled true duplicates and hard nonduplicate counterexamples; test empty/no-geometry data, missing keys, time zone/precision cases, exact-threshold boundaries, ties and transitive chains; reproduce outputs from the same data and policy.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [pandas 3.0.6 documentation](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance; it contains an adaptable illustrative implementation pattern, not a tested runnable helper or end-to-end package.
- No executable checks were run, and no independently supplied reference suite or external semantic review was available.
- No input schema, target environmental domain, CRS, sampling design, thresholds, package versions, or project-specific QA policy were supplied; future use must establish these and review candidate pairs before any lossy removal.
- Source evidence supports selected pandas/GeoPandas API semantics and an EPA field-duplicate example, not universal duplicate definitions or thresholds.
