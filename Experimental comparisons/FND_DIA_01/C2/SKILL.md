# Python GIS demographic estimate ranking

## Purpose and scope

Use this skill to rank geographic areas using demographic estimates in Python and GIS workflows, and to explain what the ordering does and does not establish. The user has not specified a country, data product, population, geography, indicator, period, ranking direction, or decision purpose. Do not invent these. Ask in an interactive task when they change the result; otherwise make bounded assumptions explicit. This guide uses U.S. Census Bureau American Community Survey (ACS) estimates as a common, source-specific example. For other sources, inspect their own definitions, geography, uncertainty and suppression documentation; ACS rules do not automatically transfer.

A rank is a descriptive ordering, not a test of meaningful difference, a causal explanation, or a policy priority. No particular composite score or “best” geography is prescribed.

## Geographic interpretation must precede ranking

A ranking is a **comparison of places under a selected population and geographic definition**, not an intrinsic hierarchy of neighborhoods. Before sorting, identify what policy or scientific question the order is meant to answer and whether it concerns total burden, proportion among those at risk, change in comparable units, or some other construct. A metropolitan area can lead a count ranking simply because it is large; a sparsely populated area can lead a rate ranking because its denominator is tiny.

Geographic reasoning order:
1. Specify whose condition is being ranked and the relevant population, period, geographic support and data-production method. Check whether source units are commensurable rather than assuming identical names mean comparable populations.
2. Choose a **substantively meaningful measure**, not whichever column yields the widest numeric spread. If the user wants the number of affected people, use totals; if relative prevalence, use a matched denominator and assess small-area reliability.
3. Consider MAUP, boundary/vintage shifts, urban–rural composition and heterogeneity inside large areas; these can change rank without a real change in the underlying phenomenon.
4. Examine observation uncertainty, missingness and geographic concentration of low-quality estimates before calling a place first or last. Explain when adjacent ranks are not distinguishable.
5. Interpret geographic extremes with at least one competing explanation (actual population process, scale/composition, sampling error, unmatched geography, or change of support), rather than presenting sorted values as causal geographic evidence.

**Required output distinction:** numerical ordering of reported estimates versus substantive evidence of a meaningful geographic disparity. Report the measure's geographic support, denominator and uncertainty beside any rank used in interpretation.

## 1. Define the estimand before computing a rank

Write down: **who/what is counted**, **measure and unit**, **numerator**, **denominator/universe**, **geography**, **reference period**, **source/product/vintage**, and **direction** (largest first or smallest first). Select the metric from the user's objective:

- **Count** answers “where are the most people/cases?” and is strongly affected by area/population size.
- **Rate/share/percentage** answers a relative question. Use the denominator from the same universe and compatible period; never divide by total population by habit. A percentage is not interchangeable with a count.
- **Change** needs comparable definitions and periods; distinguish absolute change from relative percent change. A percent change is unstable or undefined at/near a zero baseline.
- **Composite** requires explicit indicator choice, direction, scaling, weights, and missing-data policy. Show sensitivity to plausible choices. Do not silently invent weights or treat different units as directly additive.

For ACS, confirm the table/variable's universe and whether a published field is an estimate (often `E`) or margin of error (often `M`) in the selected API product's variable metadata. Names and suffix patterns are not a substitute for checking product documentation. ACS 5-year estimates describe a pooled period; overlapping periods share observations, so avoid presenting adjacent five-year estimates as independent annual change. Prefer nonoverlapping periods for time comparisons and state the period.

If deriving a rate, calculate `100 * numerator / denominator` (or the requested scale) only when the denominator is valid and positive. If combining areas, aggregate compatible numerator and denominator first and then divide; do not take an unweighted mean of area percentages. For ACS, derived measures need derived MOEs too. Use the Census handbook's appropriate formula; for summed ACS counts its published method combines MOEs by root-sum-of-squares. Do not apply that count formula to ratios or to a non-ACS product without checking assumptions.

## 2. Confirm geography and data compatibility

Prefer the source's estimate for the target geography and join to boundaries at that same geographic level and vintage. In Census data, use a stable full GEOID where available, not a name. Keep identifiers as strings (leading zeroes are meaningful). Check state/county/tract components and parent geography rather than assuming a code is globally unique. Names are useful for human review, not primary keys.

In pandas/GeoPandas, select only needed fields, normalize keys without dropping leading zeros, check key uniqueness, and make join cardinality explicit (`merge(..., validate="one_to_one")` or the actual expected relationship). Compare row counts before/after, list unmatched keys on each side, and investigate duplicates rather than dropping them. Match boundary year/vintage to estimate geography. A spatial join is not a substitute for an attribute-key join when IDs define the match.

If custom areas cross published units, prefer an official/custom crosswalk or defensible population allocation. Area-weighting estimates implicitly assumes uniform population across source polygons and may badly allocate demographic populations. Document weights and uncertainty, and reconcile totals. Geometry operations do not repair mismatched universes, definitions, or time. Reproject to an appropriate CRS for area/distance calculations; do not use longitude/latitude degrees as planar area units.

## 3. Prepare estimates without hiding data problems

Preserve raw values, source metadata, and a cleaned numeric column separately. Parse API/file values according to that product's documentation. Do not coerce suppressed, unavailable, special-code, or malformed values to zero. Keep missing reason/quality flags if available; distinguish genuine zero from not reported. Check for negative counts, impossible percentages, zero denominators, infinities, estimate/MOE unit mismatches, and unexpected duplicate geography-period-variable records. Use unrounded values for calculation and rank; round only for display.

Keep at minimum: geography ID/name; estimate; unit; numerator/denominator if derived; uncertainty/quality indicator; source/table/variable; geography and boundary vintage; period; and rank method. Record exclusions and unmatched geographies.

## 4. Rank explicitly and reproducibly

Choose direction and tie behavior deliberately. Typical pandas patterns:

```python
# Largest estimate first; equal values share the first rank (1, 1, 3).
df["rank"] = df["estimate"].rank(method="min", ascending=False, na_option="keep")

# Dense ties (1, 1, 2) or deterministic ordinal ranks are alternatives.
```

Before ranking, isolate eligible finite estimates; do not silently rank nulls, special codes, or rounded values. If ordinal ranks are needed, use a stable documented secondary key for ties; otherwise equal values should remain tied. Keep rank separate from estimate, and disclose tie rule, direction, eligibility/exclusion policy, and displayed precision. A tiny point-estimate difference can reverse adjacent positions without meaningfully separating the areas.

A map is a display of the computed ordering, not validation of the estimate. A sequential palette generally communicates low-to-high values; label direction, units, period, missing areas, and rank/metric. Keep estimates and MOEs available in a table or pop-up. Verify map joins and inspect for unexpected holes, duplicates, clipping, CRS/display errors, and misleading class breaks. Do not imply that choropleth color classes are inferential categories unless justified.

## 5. Handle uncertainty and claims

First identify whether the source provides sampling error, confidence intervals, model uncertainty, quality flags, or none. Explain what it measures and what it omits. For ACS, published MOEs are 90% MOEs; they represent sampling uncertainty, not all nonsampling error. Retain each estimate alongside its MOE. A point estimate ranking is still computable descriptively, but exact rank positions may be unstable.

For a suitable comparison of two ACS estimates with applicable independence assumptions, convert each 90% MOE to SE (`SE = MOE / 1.645`), calculate `z = (estimate1 - estimate2) / sqrt(SE1**2 + SE2**2)`, and compare `abs(z)` with the critical value for the stated confidence level (1.645 at 90%). Do not use overlapping confidence intervals as a general significance test. This simple comparison may be inappropriate for correlated estimates, shared/derived denominators, complex derived measures, or many pairwise comparisons; use source-specific methods or state uncertainty rather than overclaim. Statistical significance is not practical importance.

Before describing a high-ranked place as substantively different, inspect its population size, uncertainty, source geography/vintage and any geographic composition or aggregation effect; compare the adjacent estimates on their own terms. Consider whether adjacent areas are distinguishable before narrating them as “higher” in a substantive sense. A useful output can give descriptive point ranks plus uncertainty, uncertainty-aware groups/rank bands, or sensitivity of rank to plausible values. Do not call simple MOE interval overlap a significance test, and do not imply uncertainty can always be summarized with a unique rank. For non-ACS products, use their documented methods or avoid inferential claims.

## 6. Python implementation and checks

Use pandas for tidy estimate tables and merge validation; GeoPandas for boundary loading, attribute joins and maps; rely on their installed versions and inspect signatures/docs if behavior differs. Avoid API code that hardcodes a current year or assumes field names: discover variables, geographies, units and MOE fields from the selected release metadata. Store raw response and query parameters for reproducibility. Large ACS API requests may have query/variable limits; split requests carefully and verify that resulting keys and row counts reconcile.

A small dependency-free helper at [`rank_utils.py`](rank_utils.py) implements stable rank assignment with explicit direction/tie policy and leaves missing values unranked. Use it when that behavior fits; otherwise adapt the principle and test the replacement. It does not validate the source data or establish statistical significance.

Minimum verification:

1. Independently recompute the measure for a few rows from source fields; verify units, universe, period, denominators, bounds and direction.
2. Assert geography key uniqueness and expected join cardinality; compare pre/post row counts and inspect all unmatched/duplicate IDs.
3. Check that finite eligible values are ordered in the requested direction; verify ties, missing values, rank range and exclusion counts. Check that no estimate was rounded before sorting.
4. For ACS, verify MOEs correspond to the exact estimates and units; reproduce at least one derived estimate/MOE or comparison by hand using official guidance. Do not label unsupported differences significant.
5. Reconcile aggregated totals and crosswalk weights; review geographic outliers and a sample of joined records.
6. Ensure output tables/maps preserve rank, estimate, uncertainty, units, period, source and missingness. Inspect actual map appearance when it matters.

### Geography-driven diagnosis and recovery

If the top-ranked locations unexpectedly concentrate at a study boundary, among very small populations, or inside large low-density polygons, inspect changed source support, missing areas, denominator definition, count-versus-rate choice, and survey error **before** changing the sort rule or excluding outliers. Compare original estimates and one defensible alternative measure or geographic support when it is material to the user question; identify changes in ordering attributable to a changed scientific definition. Do not use significance testing as a generic way to erase real uncertainty or make ranking thresholds appear objective. Clearly label rankings as descriptive if the available estimates cannot support differences between places.

## Expected outcome

A reproducible table (and optional map) of areas, estimate/metric, units and reference period, explicit direction/tie method, descriptive rank, uncertainty or quality information where available, geography/source metadata, and exclusions/limitations. A credible result may still contain unknown uncertainty or unmatched records; describe those gaps rather than silently filling them or abandoning every descriptive result. State that ranking describes these estimates under these definitions and does not prove causation, actionable priority, or statistically meaningful separation.

## Decision rules and supporting evidence

### acs-estimand-and-period

When: The source is ACS and the ranking involves rates, derived measures, aggregation, or comparisons across years.

Action: Define the population universe, numerator/denominator, unit, ACS product and reference period before ranking. Use published estimates and MOEs for the exact measure when possible. If constructing proportions or aggregates, apply the ACS handbook's derived-estimate formulas and carry their MOEs. For change using five-year ACS, prefer nonoverlapping periods; do not interpret a rank or point difference alone as meaningful change.

Limits: ACS-specific guidance only. Derived estimates may require covariance-aware/formula-specific treatment; do not apply a simple independent-error formula indiscriminately. Five-year estimates are period estimates, not single-year snapshots.

Check: Check source table and variable metadata, recompute the ranking from unrounded estimates, inspect denominators and bounds, and retain the source MOE for every ranked derived quantity.

Sources: [ 8. Calculating Measures of Error for Derived Estimates](https://census.gov/content/dam/Census/library/publications/2020/acs/acs_general_handbook_2020_ch08.pdf), [Period Estimates in the American Community Survey](https://census.gov/newsroom/blogs/random-samplings/2022/03/period-estimates-american-community-survey.html)

### geography-safe-join

When: Joining tabular estimates to GIS boundaries or combining Census API data with boundary files.

Action: Use geography codes (preferably fully qualified GEOIDs) rather than names; keep identifiers as strings with leading zeros. Confirm geographic type, parent geography, year/vintage and any boundary relationship. Enforce expected one-to-one or many-to-one cardinality, check unmatched IDs, and stop on unexpected duplicates. Prefer boundaries for the same Census geography/vintage; do not dissolve/overlay into new areas without a documented crosswalk.

Limits: A valid ID does not make incompatible boundary vintages or geographies equivalent. Names are labels, not stable keys. Crosswalk allocation introduces assumptions and can misallocate population.

Check: Assert unique keys on each side at the intended level, check join row counts and unmatched IDs, and compare a sample of joined GEOIDs and names against source metadata.

Sources: [Census Data API User Guide](https://census.gov/data/developers/guidance/api-user-guide/ucgid-predicate.html), [Census Data API User Guide](https://census.gov/data/developers/guidance/api-user-guide/ucgid-predicate.html)

### uncertainty-aware-order

When: Publishing a ranking from estimates with published uncertainty, particularly ACS MOEs.

Action: First establish comparable population universes, geographic support, source period and whether the geographic question is about counts, rates or change; retain estimate and uncertainty together. When ACS pairwise comparisons are scientifically warranted and their assumptions are met, convert published 90% MOE to SE by dividing by 1.645; to compare two estimates use the handbook test based on difference divided by sqrt(SE1²+SE2²), with threshold 1.645 at 90% (subject to applicable independence/covariance assumptions). Do not infer significance from overlapping CIs. Label rank ordering as descriptive unless distinctions are supported; consider tie/indeterminate groups or rank stability analysis rather than claiming exact precision.

Limits: ACS MOEs quantify sampling error, not nonsampling errors; significance tests do not establish practical importance or make ranks certain. Dependence, shared denominators, derived ratios, multiple comparisons and complex survey features can require more tailored methods. Never generalize ACS conversion to other products.

Check: Validate MOEs are nonnegative and in the estimate's units; reproduce SEs/test statistics independently and compare to handbook examples; report estimates/MOEs and avoid unsupported pairwise claims.

Sources: [7. Understanding Error and Determining Statistical Significance](https://census.gov/content/dam/Census/library/publications/2018/acs/acs_general_handbook_2018_ch07.pdf)

### spatial-units

When: The requested units differ from source estimate geographies, or estimates must be aggregated to custom regions.

Action: First determine whether the source publishes estimates at the target geography. If aggregating ACS areas, sum compatible counts and derive MOE using the ACS method; derive rates from summed numerator and denominator rather than averaging area rates unless using explicit population/exposure weights. If boundaries cross source units, do not use area-weighted counts as if exact population; find a valid demographic crosswalk or dasymetric/interpolation method, document assumptions, and reconcile totals. Avoid spatial joins when an ID join expresses the intended relationship.

Limits: Area-weighted allocation assumes uniform population within source zones and is often weak for demographic populations; MOE aggregation formulas carry assumptions. Spatial overlays do not resolve incompatible universes or time periods.

Check: Compare custom-geography estimate totals with the sum of constituent source areas where boundaries nest; for crosswalk allocation inspect weights, confirm weights sum appropriately, and quantify total and local discrepancies.

Sources: [ 8. Calculating Measures of Error for Derived Estimates](https://census.gov/content/dam/Census/library/publications/2020/acs/acs_general_handbook_2020_ch08.pdf)

### transparent-ranking

When: Creating ranked table/map from estimates with missing values, ties, or uncertain differences.

Action: Set rank direction explicitly; sort only finite, eligible values; keep missing/suppressed/invalid estimates as missing with an exclusion reason, not zero. Choose and disclose tie policy (competition, dense, or ordinal) and preserve displayed estimate precision separately from full-precision ranking. Report a descriptive rank together with estimate, unit, denominator/context, MOE/quality flag, source/geography/time metadata, and method. When estimates are close relative to uncertainty, avoid false precision: report rank bands or sensitivity/stability rather than declaring exact meaningful separation.

Limits: A rank never indicates causation or policy priority. Rank stability analysis is descriptive and cannot replace an appropriate inferential design; multiple pairwise significance testing raises multiplicity concerns.

Check: Test missing and suppressed values, exact and near ties, ascending/descending choices, and stable ordering; assert rank values and ordering manually on a small fixture and compare table and map attributes.

Sources: [7. Understanding Error and Determining Statistical Significance](https://census.gov/content/dam/Census/library/publications/2018/acs/acs_general_handbook_2018_ch07.pdf)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Evidence and methods are centered on U.S. ACS products; consult source-specific metadata and uncertainty methods for other demographic sources.
- Ranking helper checks cover only rank ordering behavior, not source correctness, join integrity, statistical significance, GIS visual quality, or scientific validity.
- Only self-authored executable checks were available and passed; no independently supplied benchmark or external review was available.
- ACS significance comparisons and derived margins can require covariance-aware/source-specific methods beyond the simplified case described.
