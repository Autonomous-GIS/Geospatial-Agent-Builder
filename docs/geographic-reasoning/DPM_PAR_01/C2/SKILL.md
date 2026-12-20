# Python GIS monitoring-data harmonization

## Purpose and scope

Use this guidance when combining environmental or other geospatial monitoring observations from multiple providers, schemas, instruments, or periods. The aim is **defensible interoperability without erasing scientific meaning**, not simply making files look alike. Inputs may be tables with coordinates, vector/raster layers, time series, or mixed archives. Assume Python tools such as pandas, GeoPandas, pyproj and Shapely are available, but confirm installed versions and source-specific specifications before implementation.

No domain, target schema, CRS, resolution, acceptable uncertainty, quality threshold, or downstream analysis is specified here. Establish these with the data owner/user. If unavailable, produce a documented, conservative integration layer and clearly mark unresolved mappings; do not silently decide for them. Technical harmonization does not prove that observations are scientifically comparable.

## GIScience-first harmonization decisions

**Harmonization is a scientific comparison of observations embedded in different places and times, not a schema-merging exercise.** The agent must determine whether two values refer to the same phenomenon at compatible geographic, temporal and observational support before concatenating or converting them.

For every source, reason through the following before implementation:

1. **What is observed, where, and by whom?** Distinguish environmental process, property/analyte, feature of interest, sensor location, instrument, sampling footprint, depth/height, time interval, and reported value. A station location is not automatically the geographic footprint of the observation.
2. **Why might sources disagree geographically?** Consider sensor placement, site accessibility, calibration, collection protocol, reporting coverage, detection limits, terrain, land cover, political boundaries, and spatially clustered missingness. Disagreement is not necessarily an engineering duplicate or a source error.
3. **What constitutes scientific equivalence?** Compare property definitions, units and measurement basis, collection procedures, vertical reference if relevant, spatial support, and time windows. A technically reversible conversion does not make incompatible measurements comparable.
4. **What spatial support can the joint product defend?** Decide whether to retain sites and measurements individually, aggregate to the same zone/time period, interpolate only with an explicitly justified model, or maintain separate source strata. Treat change of support and the modifiable areal unit problem as scientific choices.
5. **What can be preserved without inventing information?** Retain originals and provenance; preserve unknown CRS, ambiguous timestamps, non-detects, and missingness as explicit unknowns until evidence resolves them. Choose a conservative common layer only for semantically compatible fields.
6. **What must be tested?** Examine mapped coverage, outliers, gaps and source-specific spatial distributions, in addition to numeric schema checks. If a geographic mismatch survives the tests, qualify the integration instead of masking it.

**Decision record:** observed property and method; geographic/time support per source; source-quality evidence; permitted equivalences; incompatible strata; location matching and aggregation assumptions; unresolved bias. Use it to guide crosswalk choices and the meaning of the delivered dataset.

## Core model: preserve what was observed

Treat a monitoring record as an observation event/result attached to an observed property and a feature of interest, produced by a procedure. Keep distinct concepts distinct: site/station vs observation; parameter label vs parameter definition; measured result vs unit; phenomenon time vs result/availability time; point location vs spatial sampling support; missing vs censored vs below detection; source quality flag vs your derived validation status.

Build a crosswalk from each source's data dictionary, protocol and metadata into the agreed target. Retain source-native ID, source name/version, original field/value/unit/time/coordinates/CRS/flags, and row-level lineage whenever feasible. Add normalized fields instead of overwriting source fields. Map synonymous codes only when definitions support equivalence; otherwise keep source-specific concepts or separate comparable strata. Record mapping method, evidence, confidence, and unresolved cases. OGC Observations & Measurements can inform a neutral conceptual model, but it does not mandate a local schema or certify equivalence.

## Decision workflow

### 1. Discover and profile before transforming

Inventory files, layers, tables, field names/types, feature counts, declared CRS, geometry types, coordinate extents, date ranges, value distributions, categorical codes, null patterns, duplicate candidates, and provider/version. Read metadata and protocols; do not infer semantics from column names or values alone. Detect ambiguous numeric parsing, sentinels (e.g., -9999), mixed types, locale-dependent decimal/date formats, timezone omissions, coordinate order, and unit labels.

Create a per-source mapping table: source field/value; target concept; transformation; assumptions/evidence; confidence; treatment of unknown/invalid values. Agree the target's observation grain, identifiers, semantic distinctions, geometry, time representation and unit policy before concatenation. A long observation table is often useful (one record per observation), but do not force data at incompatible grains into it without an explicit aggregation/disaggregation rule.

### 2. Check scientific comparability before merging values

For each measured property, compare definition/analyte, matrix or medium, fraction/basis, method/instrument, calibration, sampling design, detection/quantification limits, quality flags, temporal support and spatial support. For example, a sample result, continuous sensor average, and model estimate may share a label but not the same estimand. Unit conversion cannot fix these differences. When comparability is incomplete, preserve method/source strata and report which comparisons are supportable.

Normalize units only after the property and basis are compatible. Keep raw value and source unit; use machine-readable unit codes (e.g., UCUM where appropriate) and a tested conversion library or explicit, reviewed conversion table. Check dimensions, conversion direction, scale, offset and special units (temperature offsets, logarithmic units, concentrations on different bases). Never apply a guessed conversion, treat an unrecognized unit as unitless, or infer equivalence from similar ranges. For censored values, retain censoring qualifier and bound; do not replace with zero or an arbitrary fraction of the detection limit unless a downstream method specifically requires and documents it.

### 3. Normalize time without inventing temporal precision

Identify the meaning of each time field: time the phenomenon was measured/applies, time the result became available, or validity interval. These may differ. Retain raw timestamp, source precision and interval semantics. Parse using known formats and a documented timezone. Normalize known offset-aware instants to UTC for joins/comparison if useful, retaining the original zone/offset. A naive timestamp is not UTC by default: localize only when the source timezone is known and ambiguous/nonexistent daylight-saving times have an explicit policy. Date-only records remain dates or intervals; do not fabricate a time of day. Report parse failures rather than silently coercing them away (pandas `to_datetime(errors="coerce")` converts invalid values to `NaT`; count and inspect them if used).

Aggregate or resample only when necessary for the stated use. Match bin boundaries, timezone, sampling frequency, missing-data treatment, weighting and statistic to the measurement process. A mean is not automatically appropriate for irregular sampling, event maxima, cumulative totals, or changing stations. Keep original observations and document aggregation method and input coverage.

### 4. Harmonize spatial reference and support

Confirm coordinate reference system (CRS) and axis order from authoritative metadata, not numeric guesswork alone. Validate coordinate bounds and known locations, longitude/latitude order, units and expected region. Distinguish coordinate columns from a geometry and point locations from sample area, sensor footprint, route, raster cell, catchment, or station representative area. Preserve positional accuracy/uncertainty and source precision; reprojection does not make a location more accurate.

In GeoPandas, `set_crs(...)` assigns/declares the CRS for unchanged coordinate values; use it only when the actual CRS is known. `to_crs(...)` transforms coordinates from a known source CRS. Do not use one in place of the other. Choose an analysis CRS fit for area, distance, region and required accuracy; angular degrees are not linear distance units, and a local projection may be inappropriate for a broad or multi-zone dataset. Handle datum transformation requirements and transformation grids according to the source's accuracy needs. Check transformation output and geometry validity; document the source/target CRS and operation if material. For x/y creation, verify whether x means longitude/easting and y means latitude/northing; APIs may differ in axis conventions.

Spatial matching is a decision, not merely a join. Prefer stable station IDs when valid. If spatial joins/nearest matching are needed, use a suitable projected CRS, define a justified distance tolerance from positional uncertainty and monitoring design, inspect ties and ambiguous matches, and retain match distance/method. Do not snap, buffer, interpolate, aggregate to cells/areas, or treat a site as representative of a polygon without a use-case rationale.

### Geographic source disagreement is a diagnosis problem

Before prioritizing one dataset or averaging conflicting measurements, map where and when disagreements occur if the data permit. Ask whether differences coincide with changes in land use, elevation, sampling access, administrative boundaries, sensor method, or observation time. Apply fitness-for-use criteria—lineage, positional accuracy, attribute validity, temporal currency, completeness, and relevant geography—rather than declaring the newest or most complete source universally correct.

Differentiate **repeat samples of a real process**, **co-located sensors with different procedures**, **resubmitted duplicate records**, and **spatially generalized locations**. A hash match or a distance threshold alone cannot establish observation equivalence. For missing values, examine the spatial arrangement of missing stations, inaccessible regions, seasons and instruments; a small overall missing percentage does not guarantee representative geographic coverage. Retain separate strata or uncertainty flags when evidence does not support resolution.

### 5. Handle quality, missingness, conflicts and duplicates transparently

Interpret provider flags using that provider's code list. Preserve original flag and add a separate harmonized status if mapping is justified. Distinguish not reported, not sampled, failed/invalid, censored/below detection, zero, and unknown wherever metadata allow. Keep questionable records available with a status unless the user-defined analysis excludes them. Outlier checks are review aids, not automatic deletion: consider physical plausibility, method changes, seasonal context, neighboring observations and source flags.

A duplicate candidate must be defined with domain-relevant keys (e.g., source record ID, site, property, phenomenon time, replicate/sample ID). Equal values or nearby coordinates alone do not prove duplicate records; repeated measurements may be intentional. Never deduplicate or impute silently. Preserve conflicts and record selected resolution or leave them unresolved. For every transformation, exclusion, correction, aggregation or match, maintain an audit trail: input identifiers, rule/version, result, reason and any uncertainty.

## Python implementation pattern

Use staged, reproducible transformations rather than a single opaque concatenation:

1. **Load** each source using explicit formats, encodings, dtypes and layer names; retain immutable raw inputs and file checksums when appropriate.
2. **Profile** source schemas, counts, types, nulls, distinct codes, units, date/coordinate ranges and geometry/CRS. Save the profile and mapping decisions.
3. **Normalize structure** with explicit per-source rename/cast/crosswalk functions; add `source_id`, source record key, processing version and provenance. Avoid broad fuzzy mappings that silently resolve ambiguous labels.
4. **Normalize values and units** only through reviewed mappings; retain raw columns and conversion metadata.
5. **Normalize time** by field role and timezone; keep parse-error/ambiguous-time records visible for review.
6. **Build/transform geometry** only from validated coordinates and known CRS; assert source CRS before reprojection.
7. **Validate** every source and the integrated result before export. Prefer explicit exceptions and diagnostics over silent coercion.
8. **Write** to an appropriate format (e.g., GeoPackage/GeoParquet/Parquet as appropriate), preserve field types/CRS/metadata limitations, and reopen the output to verify serialization.

Illustrative snippets (adapt to installed versions and verified metadata):

```python
import pandas as pd
import geopandas as gpd

# Only after confirming x=longitude and y=latitude and source datum is WGS 84:
gdf = gpd.GeoDataFrame(
    df.copy(),
    geometry=gpd.points_from_xy(df["longitude"], df["latitude"]),
    crs="EPSG:4326",
)
# Reprojection, unlike set_crs, changes coordinate values:
metric = gdf.to_crs(target_crs)  # choose target_crs for this extent/task

# Offset-aware timestamps can be parsed to UTC. Do not use this to guess
# a timezone for naive local timestamps; resolve those from source metadata.
t = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
parse_failures = df.loc[df["timestamp"].notna() & t.isna()]
```

The example's EPSG:4326 is valid only when supported by source metadata; `utc=True` is suitable for offset-aware instants and pandas behavior should be checked for the installed version. For local naive time, parse first and localize with the documented zone and explicit ambiguous/nonexistent handling. The snippet is a pattern, not a complete production pipeline.

A deliberately narrow stdlib parser is provided in [`temporal_utils.py`](temporal_utils.py): `parse_offset_iso8601` accepts ISO-8601 strings with an explicit UTC offset, normalizes valid instants to UTC, and reports missing, invalid, or timezone-missing values separately. It does not infer a local timezone or accept arbitrary provider date formats. Its self-authored cases are in `temporal_cases.json`; these test the stated helper policy and ordinary datetime semantics, not an independent validation of a real source dataset.

### GIScience review before publishing a harmonized dataset

Alongside the existing mechanical checks, test at least one geographically meaningful contrast when supported by the sources: sites in different environments/coverage regions, stations with different sampling methods, boundary cases, and measurements with different temporal supports. Compare source maps before and after harmonization and investigate any new clusters, gaps, apparent trends, or cross-border discontinuities. Verify that downstream rates or summaries preserve the correct denominators and measurement support.

If values change substantially after harmonization, separate the effect of unit conversion, temporal realignment, spatial assignment, quality filtering and source selection. Report which transformations are factual corrections and which are model assumptions. **A harmonized file may be technically clean while remaining unsuitable for pooled geographic inference.** Mark incompatible source groups and interpretive limits in the final product.

## Validation and expected outcomes

A good harmonization package yields a usable target representation **and** the evidence to understand its limits. It should include a source inventory, target schema and crosswalk, assumptions/open questions, methods and software versions, transformation/quality logs, counts and summaries before/after, and known comparability limits. Outputs should retain source lineage, raw values and meaningful flags, with unmapped/uncertain fields visible.

Check at minimum:

- **Schema/types:** required fields, stable identifiers, expected numeric/string/date types, nullability and allowed categories; no unexpected columns silently dropped.
- **Counts/lineage:** input-to-output count reconciliation by source and reason for any change; every output traces to source records; every dropped/aggregated row is explained.
- **Value/unit:** known-case conversions, dimensional compatibility, plausible ranges reviewed against domain knowledge, raw/converted round trips within chosen numeric precision, and censored values preserved.
- **Time:** parsing success/failure report, known offset examples, timezone and interval boundaries, valid ordering, retained precision, and explicit aggregation coverage/logic.
- **Spatial:** declared CRS and units, coordinate bounds/axis order, geometry validity/empties, before/after known control points and extent, plausible transformations, and appropriate metric CRS for distances/areas. Map representative samples and anomalies when visual inspection is relevant.
- **Quality/reproducibility:** flag distributions by source, missingness and duplicate candidates, changed-record review, deterministic reruns, versioned crosswalk/config, and successful read-back of exported files with CRS/types intact.
- **Comparability:** report strata not safely combined. A successful schema check or map overlay is not evidence that measurement methods or populations are equivalent.

## Common failure modes

- Treating a common label or matching units as proof of common phenomenon/method.
- Overwriting raw values/flags or flattening distinct concepts; coercing parse errors without a report.
- Replacing missing/censored values with zero; using detection-limit substitutions without a method.
- Assuming all naive dates are UTC or confusing sample time with result time; converting date-only values into artificial midnight observations.
- Assigning CRS based on a guess, confusing `set_crs` with `to_crs`, swapping x/y, measuring in degrees, or choosing an unsuitable projection.
- Merging nearby stations or deduplicating repeated samples based on proximity/value alone.
- Applying a generic outlier cutoff, resampling, spatial interpolation, aggregation, or QA-flag interpretation across sources without protocol evidence.
- Treating a technically valid file/schema as scientifically harmonized; ignoring loss of CRS, timezone, precision or metadata in export.

## Scientific comparability acceptance criteria

A harmonized record is usable for geographic inference only when its measured property, sampling procedure, time interval, geographic footprint and uncertainty are compatible with those of the records it is compared with. Inspect disagreements and missingness by location and period rather than relying on a single global percentage. When source areas or measurement footprints differ, explicitly choose whether to preserve original support, produce separate strata, or use a justified change-of-support model. Validate that unit conversions preserve physical meaning and that spatial assignments do not manufacture equivalence. Document source-specific limitations and do not pool incompatible observations simply because their columns, coordinate systems or units now match.

## Evidence and assumptions

This skill uses OGC Observations & Measurements as a conceptual observation model; official UCUM material for unambiguous machine-readable units; GeoPandas' projections guide for CRS semantics; and pandas 2.1 datetime documentation for parsing caveats. These references support the cited concepts, not any particular provider's definitions, flag meanings, or installed package version. Check the current official documentation and domain metadata at execution time. No source dataset or end-to-end production pipeline was supplied or validated for this build; recommendations beyond the cited API/standard semantics are conservative workflow guidance and must be tested against the actual monitoring domain.

## Decision rules and supporting evidence

### scope-preserve-semantic-observation

When: When integrating sources or designing a common observation table, before renaming or collapsing fields.

Action: Model an observation as a result about an observed property of a feature of interest made using a procedure, while preserving each source's native identifier, field and source metadata. Normalize only fields whose semantics are evidenced; keep source-specific method, sampling support and unmapped concepts as explicit fields or separate strata.

Limits: The OGC model is a useful conceptual scaffold, not a mandated target schema; it does not establish equivalence of source terms or prescribe a domain-specific schema.

Check: Review a sample of source records and dictionaries against the mapped observation, feature, property, procedure, result and original ID fields; ensure unrecognized concepts remain traceable rather than merged.

Sources: [Untitled](http://opengis.net/om/2.0)

### measurement-only-map-verified-units

When: When mapping variables or converting measurement values across monitoring sources.

Action: Compare parameter definitions, matrix/media, basis (for example dissolved vs total), method, detection limits, sampling support and quality flags. Map labels only when definitions are demonstrably equivalent; keep uncertain mappings separate. Normalize units with explicit codes and tested conversions only after semantic compatibility is established; preserve raw value and raw unit.

Limits: UCUM encodes units and dimensional relations but cannot establish analyte/method equivalence or treatment of censored values. Do not convert across dimensions or assume all conversions are multiplicative; temperature offsets and logarithmic units need special care.

Check: Test conversions with known examples and dimension checks; compare raw and normalized values and round-trip within an explicit numeric tolerance; inspect methods, flags and definition mappings by source.

Sources: [Untitled](http://opengis.net/om/2.0), [About UCUM](https://ucum.org/about)

### spatial-crs-assign-vs-transform

When: When converting coordinate columns to geometry, reconciling layers, computing distances/areas, or exporting a target CRS.

Action: Establish source CRS from trustworthy metadata; check coordinate order and plausible bounds/known locations. Use set_crs only to declare a known CRS for unchanged coordinates; use to_crs to transform coordinates. Choose a target CRS suitable for the geographic extent and intended metric operation, and retain source geometry/CRS and transformation provenance where material.

Limits: Do not guess CRS from numeric bounds alone, assign a CRS to unknown coordinates, or interpret a transformation as improving positional accuracy. Geographic degrees are not metric units; local projected CRS may be unsuitable for large/multi-zone areas.

Check: Assert source and output CRS; check coordinate bounds and selected known control points; inspect sample geometry before/after; verify expected extent, units, validity and plausible displacement. Compare distances/areas in a suitable projected CRS.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/v1.1.4/docs/user_guide/projections.html), [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/v1.1.4/docs/user_guide/projections.html)

### temporal-preserve-time-roles

When: When parsing timestamps, aligning source observations, assigning time bins, or comparing time series.

Action: Keep phenomenon/observation time distinct from result/availability time and valid-time intervals. Parse according to source format and documented timezone; retain original timestamp and precision. For known offset-aware instants, normalize to UTC for comparisons while preserving source zone/offset; localize naive local times only with a documented zone and daylight-saving policy. Represent date-only and interval values without inventing a precise instant.

Limits: UTC normalization does not resolve ambiguous/missing local times or identify what timestamp means. Do not silently use errors='coerce' without reporting failures. Aggregation and interval boundaries depend on sampling semantics and analysis objective.

Check: Test known timestamp examples with zones/offsets, invalid and ambiguous local times, day/month boundaries and date-only values; report parse failures; confirm UTC conversion preserves instants and leave intervals/precision unchanged.

Sources: [Untitled](http://opengis.net/om/2.0), [Untitled](http://opengis.net/om/2.0)

### quality-retain-audit-trail

When: When handling missing values, quality flags, suspected duplicates, outliers, conflicting records, or exclusion/imputation decisions.

Action: Preserve raw values, flags, identifiers and source rows. Add explicit normalized/derived fields and transformation/exclusion reasons; distinguish source-missing, not measured, censored, invalid and unknown where source semantics support it. Treat duplicate detection as a review candidate based on domain keys and time/space tolerances; do not delete or impute without a documented analytical rule. Retain a source-to-output lineage and mapping confidence.

Limits: No universal quality-flag interpretation, outlier threshold, deduplication key, imputation or positional tolerance exists. Do not equate blank/zero, collapse conflicting records, or discard flagged rows merely because one source differs.

Check: Reconcile row counts through each step; report missingness, flags, duplicates and exclusions by source and reason; inspect changed records; test that raw source values remain recoverable and reruns are deterministic.

Sources: [Untitled](http://opengis.net/om/2.0), [Untitled](http://opengis.net/om/2.0)

### implementation-stage-and-assert

When: When writing a repeatable ETL pipeline for heterogeneous table and geospatial monitoring sources.

Action: Implement per-source, staged transformations with explicit schema/crosswalk configuration, source lineage and validation rather than opaque coercive concatenation. In GeoPandas distinguish CRS declaration (`set_crs`) from coordinate transformation (`to_crs`); in pandas report invalid datetime parse results if coercing. Pin/document relevant software and CRS operations, write output, reopen it, and assert schema, counts, CRS and types.

Limits: These APIs do not supply domain-specific schema, timezone meaning, a valid CRS, measurement equivalence, or thresholds. Confirm current package docs/versions and validate actual inputs; do not interpret API success as scientific correctness.

Check: Run source-specific and adversarial tests for missing/invalid metadata, parse failures, unknown units, CRS mismatch, empty/invalid geometries and duplicates; check invariants, row-count accounting and deterministic reruns; reopen exports and verify CRS/schema/data types.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/v1.1.4/docs/user_guide/projections.html), [pandas 2.1.4 documentation](https://pandas.pydata.org/pandas-docs/version/2.1/reference/api/pandas.to_datetime.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No monitoring domain, source dataset, target schema, jurisdiction, acceptable uncertainty, or downstream analysis was supplied; source-specific equivalence, quality flags, CRS/timezone assumptions and thresholds must be established at use time.
- The helper temporal_utils.py is intentionally limited to offset-aware ISO-8601 instants. It does not resolve naive local time, arbitrary provider formats, DST ambiguity, measurement-unit conversions, geospatial transformations, or provider-specific QC semantics.
- The seven passing checks are builder-authored tests for that helper and are not independent reference cases, validation of a production dataset, or evidence that the guidance improves performance over a baseline.
- Cited standards/API documentation support selected modeling and software semantics only; verify current package versions and authoritative domain-specific protocols.
