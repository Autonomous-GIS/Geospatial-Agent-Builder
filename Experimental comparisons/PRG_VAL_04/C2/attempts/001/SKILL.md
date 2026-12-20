# Python GIS demographic rate aggregation

## Purpose and scope

Use this guidance to aggregate demographic counts across geographies and calculate interpretable rates or proportions in Python, optionally attaching results to target-area geometries. Inputs can be tabular or spatial; GIS technology does not change the statistical definition of the rate. First establish the requested measure, population universe, numerator/denominator definitions, time period, target geography, geography vintage, scale (e.g. per 1,000 or 100,000), and whether crude or standardized estimates are wanted. Do not infer these from column names alone.

This skill is not jurisdiction-specific disclosure policy, causal analysis, or a substitute for official estimates. If the data source, age bands, geographic crosswalk, or uncertainty method is undocumented, state that limitation rather than making up a method. Decision evidence is linked in the recorded rules. References include NCHS Statistical Notes 20 on direct age adjustment, Census ACS guidance on derived-estimate uncertainty, and GeoPandas spatial-join API documentation.

## Geographic population at risk determines the rate

**A demographic rate is an observation about a defined population and place, not the quotient of any two columns sharing a geographic ID.** Before aggregating, determine the phenomenon: residents with a condition, events at service locations, people exposed to a hazard, employment among a working-age population or another outcome. Establish who is eligible for the numerator and denominator, where they are attributed, and the relevant time/person-time period.

Different geographic constructs produce different scientific estimands: a pooled crude rate, the unweighted average of geographic-unit rates and a directly standardized comparison are not interchangeable. Use crude pooled numerator/denominator when the objective is the aggregate population experience; consider age-standardization only when composition is an intended comparison issue and compatible age-specific counts and a justified standard exist.

Check whether rates belong to residents or facilities, whether source/target boundaries reflect the same population, and whether suppression, sampling design or small denominators produce unreliable apparent spatial extremes. Transfer additive counts using a defensible crosswalk and underlying geographic distribution; area weighting presumes within-zone uniformity, which may be particularly implausible in mixed urban/rural areas. Never allocate a published percentage as though it were a population total.

**Decision sequence:** population/phenomenon and geography -> numerator/denominator/time -> raw vs standardized comparison -> legitimate geographic support and crosswalk -> computation -> uncertainty and geographically grounded interpretation. Treat apparent disparity as descriptive unless evidence supports the stronger claim.

## Core concepts and estimands

- **Count aggregation:** for a target region, sum mutually exclusive, compatible event/person counts. Counts can be added across areas only when they describe the same event/measure, period, population universe, and non-overlapping coverage.
- **Crude pooled rate:** `scale * sum(events) / sum(denominator)`. This estimates an overall rate from pooled exposure/population. Sum numerators and denominators separately; do not add rates or take their unweighted mean. A population-weighted mean of component rates is equivalent only if weights are exactly the corresponding compatible denominators and coverage is complete.
- **Proportion/percentage:** numerator divided by its specifically defined base population, multiplied by 100 for percent. Check that the numerator is a subset of the denominator; a general event rate and a proportion are not interchangeable.
- **Age-specific rate:** event count in age stratum divided by the matching age-specific population or person-time. Ensure exact age-band alignment.
- **Direct age-standardized rate:** calculate age-specific rates, multiply by weights from one explicitly named standard population, then sum. It controls for age composition for comparisons; it is an artificial comparative summary, not the population's observed crude burden. The selected standard and age groups must be disclosed. Never infer or silently change the standard. If age-specific inputs are absent, do not calculate direct standardization from all-age totals.
- **Denominator semantics matter:** population-at-midpoint, person-years, eligible population, households, and survey weights answer different questions. Use the denominator that matches the numerator and specify it.

A useful hand check: 2 events among 200 people and 8 among 800 gives a pooled rate of 1,000 per 100,000, not the mean of 1,000 and 1,000 by coincidence; use a contrasting example to expose bad averaging. Rates can exceed 100% when they are event rates, so do not impose proportion bounds unless the metric is known to be a proportion.

## Choose the aggregation pathway

1. **Same geography or authoritative IDs/crosswalk already supplied:** use tabular groupby on explicit target and strata keys. This is usually preferable to spatial overlay.
2. **Point observations to polygons:** use a spatial join with a deliberate predicate and boundary/tie policy. A spatial join can return multiple matches; it does not itself decide which one is the intended assignment. `intersects` includes boundaries, so a point on a shared boundary may match both polygons. Resolve deterministically or flag the ambiguity.
3. **Source and target are different polygon systems:** prefer an authoritative geographic crosswalk. If one is unavailable, areal interpolation is an assumption, not a neutral operation. Simple area weighting assumes a uniform within-source distribution and may poorly allocate demographic counts; use appropriate population/dasymetric weights if available and justified. Never place the full source count in every intersecting target. If allocating counts fractionally, record the weight source, vintage, allocation assumptions and coverage; check that allocated totals reconcile to covered source totals.
4. **No defensible correspondence:** do not force a result. Report that target-level rate cannot be supported with available inputs, or present a clearly labeled approximation with assumptions and sensitivity checks.

## Python implementation pattern

Keep a row at the grain of each unique geography × time × age/sex/etc. combination. Normalize join keys without converting identifiers to numbers (leading zeros may matter). Validate key uniqueness and merge cardinality. Example for a table that is already crosswalked to `target_id`:

```python
import pandas as pd

keys = ["target_id", "year"]  # add strata only if aggregating within strata
assert counts[keys].notna().all().all()
assert counts["events"].notna().all()
assert counts["population"].notna().all()
assert not counts.duplicated(keys + ["age_group"]).any()  # adapt to input grain

# For crude all-age results, sum compatible event counts and denominators.
agg = (counts.groupby(keys, as_index=False)
       .agg(events=("events", "sum"), population=("population", "sum")))
agg["rate_per_100k"] = (100_000 * agg["events"] / agg["population"])
agg.loc[agg["population"] <= 0, "rate_per_100k"] = float("nan")

# Geometry attributes should have one row per target ID.
assert boundaries["target_id"].is_unique
result = boundaries.merge(agg, on="target_id", how="left", validate="one_to_many")
```

Adapt merge validation to the actual grain: if `agg` has one row per target/year and boundaries one row per target, `one_to_many` is expected. If output is one selected year, filter first and use `one_to_one`. Do not suppress merge errors by dropping duplicates. More robustly join on all keys, or attach a one-year result to geometry after verifying the year. Use pandas `groupby` with explicit keys; never rely on implicit index alignment. Keep exact counts and unrounded rates internally; round only presentation fields.

For GeoPandas, inspect `crs`, `is_valid`, missing/empty geometries and the installed API version. `to_crs()` reprojects coordinates; assigning a CRS label is not reprojection. Use a suitable projected CRS for area/distance calculations. Spatial joins are predicate-based and GeoPandas operations are planar; inspect `sindex.valid_query_predicates`, unmatched records and match multiplicity. Use `overlay` only when actual geometry intersections are needed, not as a substitute for a statistical crosswalk. Preserve target geometry and identifiers; write to a suitable geospatial format (e.g. GeoPackage) and reopen to verify.

For an age-standardized estimate, align event/population tables and standard weights by an explicit age-group key (not row order), reject missing bands, calculate `events/population` for every target-age row, then sum `weight * age_specific_rate` within target. Weights must be nonnegative and sum to one across exactly the included age groups. Store the standard population name/vintage, bands and scale with the result.

Reusable pure-Python rate functions with input validation are in `rate_helpers.py` beside this file. They are small arithmetic helpers only: they do not align geography, age labels, uncertainty, privacy flags, or time periods. Validate those upstream. For example:

```python
from rate_helpers import pooled_rate, direct_standardized_rate
pooled_rate([2, 8], [200, 800])  # 1000 per 100,000
# Two age groups: 1/100 and 20/1000, with standard weights .25 and .75
rate = direct_standardized_rate([1, 20], [100, 1000], [.25, .75])
```

## Data quality and uncertainty

Before calculations, make a compact audit: row counts; duplicate keys; missing/suppressed/zero/not-applicable values separately; invalid or zero denominators; unmatched IDs; age/time/population-universe coverage; source totals; and geography vintage. Missing or suppressed values are not zero. Do not convert blank numeric cells to zero or silently drop them from only one side of a rate. If source counts are estimates (e.g. ACS), retain estimates and their margins of error and use the source's prescribed formula for derived counts, ratios and rates. Census ACS guidance gives a root-sum-square approach for aggregated count MOEs under its stated procedure; do not apply that count formula indiscriminately to rate MOEs or unrelated survey designs. Follow local disclosure/reliability policy; no universal suppression cutoff is assumed here.

### Geographic disparity falsification

Inspect a region containing a large referral hospital, a sparsely inhabited high-rate area, source units crossing revised boundaries and areas with suppressed estimates when relevant. Determine whether extreme rates follow event-location assignment, tiny denominators, population composition or allocation assumptions rather than differences in the underlying process. Reconcile source and target counts on consistent geographic support and test whether a justified standardization or crosswalk changes the interpretation. Do not infer individual risk or cause from a spatially aggregated rate.

## Verification and expected outcomes

A credible result is a table with one row per intended target and time/stratum, nonduplicated geometry IDs, numerator and denominator alongside the derived rate, documented units/formula, and explicit missing/invalid status. The result should reconcile to the input coverage, not necessarily to all-source totals where the target omits territory or valid allocation weights cover only part of it.

Verify in layers:

1. **Definition:** write formula and units; hand-compute several records. Confirm proportion bounds only if it is a proportion. For direct standardization, verify age-band match, standard identity, nonnegative weights and weight sum 1.
2. **Table logic:** assert unique expected keys, merge cardinalities and row counts; count unmatched keys; independently recompute sample outputs from raw values. Check totals before/after aggregation and explain any difference.
3. **Geography:** verify CRS on both layers, target IDs, geometry validity, area/coverage and point-to-polygon match counts; inspect boundary ambiguities. For weighted allocation, check per-source allocation weights and totals.
4. **Output:** reopen exported file and verify IDs, fields, geometry, CRS, nulls and selected computed values against the in-memory result. Record code/library versions, inputs, filters, crosswalk, formulas and rounding.
5. **Adversarial checks:** test a zero denominator, missing value, duplicate key, unmatched geography, multiple spatial matches, and mismatched age bands. Errors should be explicit, not silently converted into plausible values.

A numerically plausible choropleth is not proof of correctness. Verify tabular arithmetic and spatial assignment independently; map rates only after validating the underlying numerator/denominator and documenting suppression or instability.

## Decision rules and supporting evidence

### choose_rate_estimand

When: A task asks for demographic rates or comparison across areas/time, especially where age composition may vary.

Action: Begin with the actual geographic and demographic phenomenon, population-at-risk and attribution of events to residence versus service locations. Define compatible numerator and denominator, survey/observation period, geographic support and target of comparison before selecting a crude pooled or standardized rate. For a pooled crude population rate, sum compatible events and exposures within that defined population, then compute their ratio, not an average or sum of mapped area rates. For proportions, use numerator divided by its explicitly defined base population. If aligned age-specific counts/denominators and a specifically selected standard population exist, direct-standardize by calculating age-specific rates and weighting them by the standard distribution; label this as age-adjusted, not observed crude burden. Do not silently substitute a standard.

Limits: Pooled rates require compatible event definitions, denominators, time and coverage. Direct standardization requires aligned age bands, valid denominators, and standard weights covering those bands. Other methods and complex-survey variance need their own methods.

Check: Hand-calculate a small pooled example. For standardized rates, verify weights sum to one, age bands align, and result equals weighted age-specific rates. Report units and selected standard.

Sources: [Statistical Notes No. 20 (1/01)](https://cdc.gov/nchs/data/statnt/statnt20.pdf)

### assign_geography_defensibly

When: Source records must be assigned or translated to target polygons and no exact, authoritative target ID is already available.

Action: Prefer an official ID crosswalk or documented source-to-target correspondence. For point observations, select an explicit spatial predicate and deterministic tie/boundary policy; GeoPandas sjoin returns spatial matches, not a unique demographic allocation by itself. For areal count data with mismatched boundaries, use an appropriate population/dasymetric or other defensible crosswalk only when weights and assumptions are available; area weighting assumes uniform within-source distribution and is not automatically valid for demographic rates. Do not duplicate full small-area counts into every intersecting target. If no defensible assignment exists, report limitation rather than fabricate allocation.

Limits: Spatial operations need same CRS; area/distance operations require suitable projected CRS. GeoPandas operations are planar. Point-on-boundary or overlapping polygons can produce multiple matches; resolve and audit. Polygon interpolation can be sensitive to boundary vintage and ancillary data; do not claim precision unsupported by crosswalk.

Check: Check source and target CRS, geometry validity, target-key uniqueness, unmatched features, and count of matches per source ID; verify assignment policy for boundary cases. For weighted allocation, validate weights per source sum to expected covered fraction and reconcile allocated totals.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### audit_compatibility_uncertainty

When: Input counts, denominators, strata, survey estimates, suppression markers, or missing values are being combined into an aggregate rate.

Action: Before aggregation, align category definitions, time period, population universe, age bands and geography vintage; distinguish zero from missing, suppressed, not applicable, and invalid denominator. Reject or explicitly handle duplicate keys and incomplete categories. For ACS-derived estimates, carry uncertainty through the derived numerator/denominator/rate using the applicable Census procedure; the handbook gives a root-sum-square method for aggregated count MOEs, but ratio/rate MOEs need separate formulas and assumptions. Do not treat missing/suppressed cells as zero or hide unstable estimates without documenting policy.

Limits: The simple root-sum-square MOE calculation is specific to Census ACS guidance and its assumptions; estimates may have dependence/design details needing another method. Local disclosure rules and reliability thresholds vary; do not invent universal suppression cutoffs.

Check: Produce a data-quality summary with null/suppressed/zero counts, duplicate keys, unmatched join rows, invalid/zero denominators, period/universe agreement, and source-total reconciliation. Where estimates have MOEs, verify calculations using the source-specific prescribed method and retain estimate/MOE metadata.

Sources: [8. Calculating Measures of Error for Derived Estimates](https://census.gov/content/dam/Census/library/publications/2018/acs/acs_general_handbook_2018_ch08.pdf)

### implement_auditable_pipeline

When: Implementing tabular joins, spatial joins, group aggregation, and output generation in Python.

Action: Use stable, normalized geography IDs and explicit aggregation keys; assert uniqueness before merge and use pandas merge validation (for example, validate='many_to_one') where cardinality is expected. Aggregate numerator and denominator independently, derive rate afterward, then attach results to target geometry with a validated key merge. Use GeoPandas sjoin only for predicate-based matching with deliberate join type/predicate and inspect unmatched/multiple matches; use overlay/intersections only when the analysis requires geometry intersections. Keep canonical counts unrounded, preserve units and provenance, and export metadata including CRS, geography vintage, formula, scale, period, and source.

Limits: Library APIs change; check installed versions and actual parameter signatures. Spatial joins are planar, so do not assume geodesic or 3D behavior. Avoid blind geometry repair or reprojection without preserving/auditing the original CRS and feature identity.

Check: Assert expected row counts and join cardinality, source and target total reconciliation, no unexpected null results, valid output geometries and CRS, and independently recompute selected rows. Reopen exported output and compare its schema, CRS, IDs, counts, and rates against the in-memory result.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Verification suite is self-authored arithmetic/helper cases only; no independent reference suite or unseen-task evaluation was available.
- Spatial crosswalking and allocation choices remain dataset-specific; no single universally valid boundary interpolation method is prescribed.
- Uncertainty, survey-design variance, disclosure suppression thresholds, and jurisdiction-specific reporting requirements require source- and context-specific methods.
