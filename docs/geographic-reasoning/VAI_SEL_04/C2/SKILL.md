# Python GIS air-quality data completeness

## Purpose and scope

Use this skill to assess and explain whether air-quality data exist and pass the stated validity rules for a defined temporal or spatial target. Inputs may be station observations, monitor metadata/QA flags, rasters or gridded/areal products, and GIS boundaries. First discover the actual schema and user's target; do not assume a pollutant, jurisdiction, cadence, product, or threshold.

**Completeness is not accuracy, precision, representativeness, regulatory compliance, or fitness for purpose.** EPA's QA definition describes completeness as valid data obtained compared with data expected under correct, normal conditions [40 CFR 58 Appendix A](https://www.law.cornell.edu/cfr/text/40/appendix-A_to_part_58). A high percentage can still conceal biased times, locations, or episodes. Missingness means the expected observation was not available under the chosen accounting rules; a numeric zero can be a valid reading.

## Atmospheric sampling geography determines completeness

**Air-quality data completeness describes what part of an expected monitoring process was actually observed—not how comprehensively a region's air conditions are known.** Establish the scientific question and observation universe before calculating a completeness percentage. A station running continuously for three months and another scheduled only weekly are not comparable from raw row counts; neither one's data necessarily represent an entire county.

Define the pollutant, required averaging interval, actual monitor activation/deactivation dates, site location/inlet type and QA policy, time zone/daylight-saving semantics and geographic domain. Establish expected opportunities **from the operating schedule**, not merely from all possible timestamps. Missing values during a wildfire or high-pollution episode may be disproportionately important despite a high annual percentage; observation season and event windows can therefore matter more than total valid rows.

For geographic completeness, distinguish *monitor spatial coverage*, *sample representativeness of real air masses*, and *valid gridded footprint*. More monitors in the city do not automatically represent rural mountains or a downwind valley; a raster with 95% valid cells can omit the populated area of greatest interest. Source siting, wind, terrain, emissions and population distribution affect where geographic inference is defensible. Derive meaningful population/area-weighted summaries only when a scientifically supported spatial coverage model is available.

**Decision record:** pollutant and temporal target, eligible sites and schedules, spatial observation support, expected-versus-valid definitions, meteorological/geographic gaps, source QA standards, denominator and what the completeness metric cannot establish.

## First pin down the accounting contract

Before calculating, identify (or state as unresolved):

- target pollutant/monitor, statistic, time range, temporal aggregation, units, and purpose (descriptive recovery, product QA, or regulatory determination);
- expected cadence and eligible operating/sampling dates, including seasonal schedules and site start/stop dates;
- timestamp semantics (UTC, local standard time, local civil time), boundary convention, and daylight-saving treatment;
- authoritative validity/QC flags, invalid/suspect rules, duplicate resolution, and treatment of substituted or imputed values;
- spatial domain, mask, resolution/unit, and intended denominator (area, cells, sites, population, or exposure).

If critical details are missing, ask where possible. In unattended use, give a bounded descriptive result using only defensible assumptions, label them, and leave threshold/compliance conclusions unresolved. Do not create a continuous expected schedule over periods when monitoring was not planned or required.

## Temporal completeness: account for opportunities, not rows

For a monitor and requested period, define expected opportunities from the monitoring schedule. Reconcile each expected timestamp/interval to at most one canonical observation, after timezone normalization and applying documented validity flags. Report at least:

- expected opportunities, QA-valid observations, missing opportunities, QA-invalid observations, duplicates and out-of-window rows;
- completeness = valid / expected, with numerator and denominator alongside the percentage;
- periods with zero expected opportunities as **undefined/not applicable**, not 0% or 100%.

A row count is not a completeness denominator. Duplicate readings cannot increase coverage; do not silently average duplicates unless a documented method requires it. Do not infer validity from non-null/nonzero concentration alone. Keep absent, null, invalid, flagged, imputed, and valid-zero cases distinguishable. If validity is uncertain, report counts by flag and avoid silently treating unknown as valid.

In pandas, parse timestamps explicitly, localize naive values only when their source timezone is known, convert consistently, sort and audit duplicate keys, and construct the expected index from the monitor schedule. Reindex/merge against that expected index to expose missing slots; use `resample` for binning/aggregation only after the expected schedule and timestamps are established. Bin edges, `closed`/`label`, origin, time zone, and DST can change results; test the chosen settings. See the [pandas resample API](https://pandas.pydata.org/docs/reference/api/pandas.Series.resample.html); it is an aggregation mechanism, not a definition of expected data.

For daily/monthly/annual means, compute the correct underlying statistic and the applicable period-validity rule first. Preserve each period's expected and valid counts. A large aggregate denominator can hide long gaps or systematic missingness; also inspect time plots, missing-hour/day patterns, and completeness by monitor and season.

## Thresholds and pollutant-specific rules

Do not invent a universal cutoff. Separate a descriptive valid/expected percentage from a decision that a daily or annual statistic is eligible for reporting, or that a regulatory criterion is met. Use thresholds only after identifying the exact current jurisdictional rule for pollutant, statistic, averaging period, seasons, denominator, and exceptions. Cite/version the rule and reproduce its handling rather than applying a generic percentage.

For example—not a general default—U.S. ozone Appendix I says an 8-hour average is valid with at least 75% of hourly averages [40 CFR Part 50, Appendix I](https://www.law.cornell.edu/cfr/text/40/appendix-I_to_part_50). The same appendix defines a monitoring day using the number of valid 8-hour averages and allows a particular high-maximum exception. This illustrates why criteria and exceptions must be applied at the relevant statistic level; copying the 75% number to another pollutant or a generic annual recovery calculation is wrong. Check the current primary governing text when making a compliance claim.

## Spatial completeness: make the denominator explicit

First distinguish **station network coverage** from **gridded/areal product coverage**.

- **Station network:** report the number and distribution of active sites; optionally calculate nearest-site distance, area/population inside a stated distance, or another justified measure. These are proxies for access/coverage, not proof that every location is monitored or that exposure is represented. State domain, date, distance/weighting assumption, and population/exposure dataset if used. A station count alone is not a spatial completeness percentage.
- **Grid/areal product:** calculate valid cells or valid area divided by all eligible cells/area in an explicit spatial mask and time window. Distinguish nodata/outside-mask from valid zero; include temporal coverage and, when relevant, weight cell/area summaries by the stated population/exposure layer. Report mask and resolution.

For GIS operations, validate geometries and CRS; reproject to an appropriate local projected CRS before distance/area calculations, not merely assign a CRS label. Use GeoPandas spatial joins to assign points to polygons with an explicit predicate, and inspect boundary points/overlapping polygons and unmatched features. GeoPandas documents that operations are planar, so do not mistake planar calculations in a geographic CRS for geodesic distance/area. A spatial join labels relationships; it does not measure air-quality coverage or establish representativeness. Map both coverage and gaps over the analysis domain, with boundaries and no-data clearly differentiated.

## Implementation pattern

1. Preserve immutable raw inputs and record source, retrieval date, versions, units, timezone, CRS, and QA documentation.
2. Normalize fields into a canonical observation table keyed at minimum by monitor, pollutant, timestamp, and averaging interval. Retain original fields and exclusion reasons.
3. Validate metadata joins, monitor active dates, cadence, QA values, duplicate keys, nulls, units, timestamps, geometries, CRS, raster nodata/scale, and analysis masks.
4. Create an explicit expected-opportunity table/mask from the documented schedule; reconcile observations to it one-to-one. Retain separate observed, QA-valid, imputed, and derived indicators.
5. Calculate counts and ratios at the requested period and spatial unit; apply only supplied/verified eligibility criteria. Keep incomplete periods visible rather than silently dropping them.
6. Export a tidy summary and diagnostics: numerator/denominator, percent, missing/invalid/duplicate counts, assumptions, rule/version, spatial denominator/mask, and software versions. Map gaps as well as valid coverage.

### Sketch, not a drop-in function

```python
# 1. Parse/normalize timestamps using the source's actual timezone semantics.
# 2. Build `expected` from the monitor's documented schedule over its active window.
# 3. Reduce duplicates only under the documented source rule and label the result.
# 4. Join/reindex observed records to `expected`; set `valid` from explicit QA rules.
# 5. Group by the requested site/pollutant/period and aggregate:
#    expected_n = number of scheduled opportunities
#    valid_n = count(valid expected opportunities)
#    completeness = valid_n / expected_n if expected_n else NaN
# Preserve missing, invalid, duplicate, imputed and valid-zero counts separately.
```

Do not count imputed values as observed completeness unless the requested metric explicitly defines substituted values as valid; report original-data recovery separately in either case.

## Expected outcomes and common failure modes

A defensible result states what data were expected, which were valid, the ratio and denominator, its temporal/spatial scope, how QA and missingness were handled, the threshold source if any, and limitations. It may return a descriptive percentage even when policy thresholds are unknown; it must not label that result compliant or complete for a regulatory purpose without the governing rule.

Common errors: counting rows instead of scheduled slots; treating zero as missing; conflating absent and QC-invalid data; letting duplicates inflate counts; using UTC dates when rules apply to local monitoring days; ignoring leap years/DST or interval boundary conventions; averaging before applying validity rules; silently dropping incomplete bins; applying ozone thresholds universally; computing areas/distances in degrees; mismatching CRS; counting nodata as zero or omitting it from the denominator; and describing interpolation as observed spatial coverage.

### Geographic sampling completeness counterexamples

Examine a highly monitored urban core, a rural area with few instruments, a downwind valley or mountain barrier, a station that changed schedules, and a pollution episode with disproportionate missing values when relevant. Determine whether apparently high completeness is driven by a subset of sites, easy-to-observe periods or a raster footprint that omits critical locations. Compare expected sampling opportunities with independently documented site schedules and valid data rules. Do not infer representativeness, safe air or regulatory attainment from an apparently complete table.

## Verification checklist

- Reconcile source records = retained + categorized exclusions; every expected slot is matched no more than once.
- Independently hand-check a small example including a valid zero, missing slot, QC-invalid row, duplicate, window boundary, timezone/DST transition, leap day, and no-expected-data period.
- Assert `0 <= valid <= expected`, missing/invalid categories do not overlap unless expressly defined, and percentages are within [0, 100] when denominator > 0.
- Hand-calculate period eligibility under the exact cited rule, including exceptions; if no rule was found, ensure no pass/fail claim appears.
- For spatial summaries, use a toy geometry/grid with known covered units, inspect CRS and mask, test shared-boundary behavior, and compare mapped numerator/denominator against tabular counts. Test all-nodata and empty-site inputs.
- Inspect time series and maps for structured gaps and verify one or more source records against the raw file. Plausible maps and successful execution alone do not establish correctness.

## Evidence and limits of this build

The principal definition and examples above were inspected in the cited CFR text; the pandas resampling API and GeoPandas spatial-join documentation were reviewed for software semantics. The build environment provided no executable check runner or publication tool, so no helper or independent benchmark was validated. Verification procedures above are guidance, not reported test results. Regulatory material cited through Cornell's CFR mirror should be checked against the current official eCFR text before operational compliance decisions; the ozone example is intentionally narrow. Spatial coverage metrics are use-case-specific and require an explicitly justified domain and denominator.

## Decision rules and supporting evidence

### count-valid-opportunities

When: When asked for temporal completeness, first obtain the monitor's scheduled sampling interval, eligible operating period, requested temporal window, timezone/clock convention, and validity/QC rules.

Action: Construct expected sampling opportunities from the schedule over the eligible window; reconcile each opportunity to one canonical observation. Count only records the supplied QA policy accepts as valid; report expected, valid, missing, invalid, duplicate, and out-of-window counts separately. Define completeness = valid opportunities / expected opportunities, with undefined result when denominator is zero. Preserve numeric zero as a possible valid observation; never use value != 0 as validity. Resolve duplicate timestamps with source-specific policy rather than silently double-counting or averaging. Normalize to timezone before binning; honor inclusive/exclusive boundaries and daylight-saving behavior. Use pandas reindex/date_range for explicit expected slots and resample for aggregation, not as a substitute for defining the expected schedule.

Limits: Completeness is a valid-versus-expected measure, not an accuracy measure. Schedules can be irregular, seasonal, intermittent, or instrument-specific; do not generate a generic continuous grid if the monitor was not scheduled then. Do not infer a QA validity flag from numeric plausibility alone.

Check: On a hand-built series with six scheduled hourly slots, one explicit zero, one absent slot, one QC-invalid reading, and one duplicated timestamp, independently reconcile each slot exactly once. Assert expected=6, valid=4 if zero is valid and duplicate handling keeps one, missing=1, invalid=1, ratio=4/6; separately test empty schedule gives undefined rather than divide-by-zero.

Sources: [40 CFR Appendix A to Part 58 - Quality Assurance Requirements for Monitors used in Evaluations of National Ambient Air Quality Standards](https://law.cornell.edu/cfr/text/40/appendix-A_to_part_58), [https://pandas.pydata.org/docs/reference/api/pandas.Series.resample.html](https://pandas.pydata.org/docs/reference/api/pandas.Series.resample.html)

### period-eligibility-specific-rule

When: When producing period aggregates or claiming regulatory/policy completeness, use a threshold only if the task's jurisdiction, pollutant, averaging statistic, time basis, and governing rule are identified.

Action: First distinguish descriptive data recovery from eligibility to report an aggregate or regulatory statistic. Aggregate using the required averaging windows and validity rules; keep period counts and incomplete periods visible. Record the source and version of any threshold, exception, seasonal scope, and year/period denominator. If no governing criterion is supplied, present observed counts/ratio without a pass/fail label and ask for or clearly flag the missing standard. Example of why rules are specific: U.S. ozone Appendix I treats an 8-hour average as valid with at least 75% of hourly averages, and a monitoring day as valid with 18 of 24 valid 8-hour averages, with an exception for a daily maximum above the standard; that is not a universal rule for other pollutants or summaries.

Limits: Do not generalize ozone's threshold to other pollutants, averaging times, jurisdictions, data products, or nonregulatory completeness reporting. A simple annual percentage may not reproduce regulatory computations, which can include exceptions and prescribed handling of incomplete years.

Check: Locate and read the current authoritative provision for the exact pollutant/statistic and reproduce its period construction and any exceptions on a hand-checkable example. Independently count component observations and period eligibility; compare outputs before and after applying the criterion. If no exact rule is located, verify output has no unsupported compliance/pass label.

Sources: [40 CFR Appendix I to Part 50 - Interpretation of the 8-Hour Primary and Secondary National Ambient Air Quality Standards for Ozone](https://law.cornell.edu/cfr/text/40/appendix-I_to_part_50)

### spatial-coverage-not-site-count

When: When completeness concerns geographic coverage, first classify the product as monitoring locations, gridded observations, or areal summaries, and define the target domain and intended population/area/feature denominator.

Action: First identify the real geographic air mass and population of interest, monitor siting and representativeness, meteorological barriers and where valid observations were expected. For monitoring networks, report eligible active site counts and density as coverage context, using distance-to-monitor or area/population within a justified radius only as a clearly labeled geometric proxy, not automatic concentration coverage. Avoid claiming sites measure every intervening location. For grids or areal products, calculate valid-cell/valid-area fraction over a clearly defined land/analysis mask; distinguish no-data from valid zero and assess coverage through time as well as space. Use GeoPandas spatial joins for point-to-polygon assignment only after validating CRS and boundary predicates; use a projected suitable CRS for metric distances/areas, and inspect points on shared boundaries or overlapping polygons. Prefer explicit denominators; if weighting population or exposure, name and document the weighting source.

Limits: A station network's spatial coverage is inherently use-case-dependent; neither a universal buffer radius nor station count guarantees representativeness. Spatial joins only associate geometries under a predicate; they do not prove monitoring coverage or environmental representativeness. GeoPandas operations are planar, not geodesic/3D.

Check: Use a toy domain with known points and grid/polygon cells: hand-count covered versus total denominator and check boundary behavior under the chosen predicate. Confirm CRS equality before join, confirm an appropriate projected CRS before metric buffers/area, compare output mapped over the domain, and test an all-nodata / empty-site input.

Sources: [GeoPandas 1.0.0+0.gd8e14e1.dirty documentation](https://geopandas.org/en/v1.0.0/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.0.0+0.gd8e14e1.dirty documentation](https://geopandas.org/en/v1.0.0/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### auditable-pipeline-and-diagnostics

When: Whenever implementing or reviewing a completeness pipeline, especially if output will inform comparisons, mapping, policy, or downstream aggregation.

Action: Preserve raw input and make each exclusion reason traceable. Build a canonical table keyed by site/monitor, pollutant, timestamp, and averaging period; retain original timestamp/timezone, units, QA flags, and source identifiers. Audit schema, duplicates, impossible time ranges, nulls, zeros, units, monitor operating dates, station metadata joins, geometry validity, CRS, and raster nodata/scale. Keep separate fields for observed, QA-valid, imputed, and derived values; do not count imputed values as observed completeness. Use explicit masks and denominators; handle missing denominator as undefined. Write summaries with numerator, denominator, percentage, time/domain definition, QA rule, aggregation method, threshold source/version, CRS and software versions. Verify by independently reconciling input = retained + excluded records (with categorized exclusions), manually checking sample timestamps/period bins, mapping missingness, comparing aggregate results with a second implementation or hand-calculation, and testing boundary, leap-year, DST, duplicates, all-missing/all-valid and zero-valued cases.

Limits: A successful code run or plausible map is not evidence of semantic correctness. Preserve uncertainty in undocumented QA flags or incomplete metadata; report descriptive results with caveats where possible rather than treating all unknown records as valid or discarding all records automatically.

Check: Create tests for known synthetic cases that assert counts, ratios, period eligibility, invariants, and CRS/geometry behavior; rerun after dependency/API changes. Compare outputs to hand calculations and independently inspect maps. No independent automated test runner is available in this build; record that limitation and do not call examples validated unless actually executed.

Sources: [40 CFR Appendix A to Part 58 - Quality Assurance Requirements for Monitors used in Evaluations of National Ambient Air Quality Standards](https://law.cornell.edu/cfr/text/40/appendix-A_to_part_58)

## Build verification status

provisional. This does not establish superiority to the base model.

- Conceptual guidance only: no runnable helper or current executable test cases were included or run.
- No independently supplied reference suite is configured; no independent evaluation or improvement comparison was performed.
- Threshold examples are U.S.-specific and the ozone example is limited to 40 CFR Part 50 Appendix I; verify current official regulations for the actual jurisdiction, pollutant, and statistic before regulatory use.
- Spatial coverage definitions remain task-specific; the skill does not provide a universally valid station buffer, representativeness test, or population-weighting method.
- Source material was inspected, but evidence acceptance does not establish semantic correctness; further domain review and unseen-task evaluation are needed.
