# Python GIS demographic rate aggregation

## Purpose and scope

Use this guidance to aggregate demographic counts and derive rates for GIS areas without changing the statistical question accidentally. Suitable for census/survey, administrative, and population-exposure data where geography, numerator, denominator, period, units and metadata can be identified. It supports tabular and vector workflows; it is not a substitute for the source's sampling, suppression, disclosure, or epidemiologic guidance.

Before coding, establish the estimand: **what events/people are counted, among which population or exposure, where, and over what time?** Do not infer this from column names. Record source, geography vintage, population universe, time span, numerator and denominator definitions, units, rate multiplier (1, 100, 1,000, etc.), missing/suppressed codes and available uncertainty. Clarify whether the requested result is a crude aggregate rate, mean of local rates, or standardized comparison. These answer different questions.

## Geography-first definition of a population rate

**A demographic rate is an event or condition observed among a specified population at risk in a particular place and period, not merely the quotient of two mapped columns.** Identify who is counted and where: events at a service site may not be events among residents of the site's census area; a period flow may require person-time rather than a one-day population snapshot.

Define the scientific comparison before arithmetic. A crude aggregate rate describes the pooled population; the unweighted average of local rates describes the average geographic unit; a directly standardized rate asks what differences remain under a declared common group composition. These estimands should never be exchanged to simplify code or favor particular rankings.

Check source and boundary vintages, population universe, spatial support, geographic suppression/missingness and small-area denominators. If changing reporting areas, prefer supported IDs/crosswalks and recognize that area-weighted allocation assumes uniform within-area distribution. Preserve extensive numerator and denominator quantities under justified coverage and recalculate the rate from them; do not distribute percentages as though they were counts.

**Decision record:** phenomenon, numerator and at-risk denominator, residential/recording geography, period, crude/adjusted target, population strata, boundary/allocation assumptions, uncertainty and limits on individual-level or causal interpretation.

## Choose the calculation

### Crude aggregate rate (usual regional total)

For compatible, non-overlapping records, calculate `scale × sum(numerator) / sum(denominator)`. The denominator must measure the population at risk or other specified exposure for the same definition, population, geography and time. For a subset proportion, verify numerator is part of the denominator's universe. A numerator from a period flow (e.g. events during a year) may require person-time or another exposure denominator, not an arbitrary population snapshot.

This calculation is equivalent to a denominator-weighted average of component rates only if component rates share the same definition and scale and their denominators are valid weights. **Do not average local rates equally** to estimate an aggregate population rate. An unweighted mean is valid only when the target estimand is explicitly the average area rate.

### Standardized rates

Use direct age standardization only when a geographic comparison seeks to separate population age-composition differences from differences in age-specific rates and sufficiently comparable age-specific numerators and denominators are available. Choose one justified common standard population rather than standardizing by habit or to change the apparent ranking. Calculate each area's age-specific rates, multiply by proportions from one declared standard age distribution, and sum. Use identical age bands, rate units, age coverage and standard weights across places/time. This is a comparative index, not the observed crude rate or a literal population risk. Do not choose standard weights opportunistically. If strata are missing, incompatible, or too sparse, disclose that and do not silently renormalize weights; consider a suitable alternative or return no standardized estimate. Complex-survey estimates need their survey-specific variance method.

### Existing rates only

If only rates are available, do not sum them. A denominator-weighted average can reconstruct a combined crude rate only when denominator weights are available and rates are compatible, consistently scaled, and refer to the same time/population definitions. Without weights, a combined population rate is generally not identifiable. Avoid presenting a mean of published percentages as the area's percentage unless that is explicitly the requested estimand.

## Python pattern for count-based crude rates

Use pandas for the statistical aggregation; keep numerators and denominators as separate columns. Validate input types and denominators before aggregation. This sketch assumes one row per source area and group and that each row belongs wholly to exactly one target group (no spatial redistribution):

```python
import numpy as np
import pandas as pd

def aggregate_rate(df, by, numerator, denominator, scale=1.0):
    """Aggregate compatible counts. Missing count inputs invalidate that group."""
    by = [by] if isinstance(by, str) else list(by)
    required = by + [numerator, denominator]
    if not required or any(c not in df.columns for c in required):
        raise KeyError("missing required columns")
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("scale must be finite and positive")

    work = df[required].copy()
    # Missing is not zero. Do not silently treat suppressed values as zero.
    complete = work[numerator].notna() & work[denominator].notna()
    valid = complete & (work[numerator] >= 0) & (work[denominator] > 0)
    if (complete & ~valid).any():
        raise ValueError("negative counts or nonpositive denominator; review source data")
    work["_valid"] = valid
    # Exclude incomplete records from sums but preserve their presence as a flag.
    work["_n"] = work[numerator].where(valid)
    work["_d"] = work[denominator].where(valid)
    out = work.groupby(by, dropna=False).agg(
        numerator_sum=("_n", "sum"), denominator_sum=("_d", "sum"),
        n_rows=(numerator, "size"), n_valid=("_valid", "sum"))
    out["rate"] = scale * out["numerator_sum"] / out["denominator_sum"]
    out["has_incomplete_input"] = out["n_valid"] < out["n_rows"]
    # Do not present partial coverage as a complete group estimate.
    out.loc[out["has_incomplete_input"], "rate"] = np.nan
    out.loc[out["n_valid"] == 0, ["numerator_sum", "denominator_sum", "rate"]] = np.nan
    return out.reset_index()
```

A tested JSON-friendly version is also provided in [`rate_helpers.py`](rate_helpers.py) (`aggregate_rate_records` and `direct_standardized_rate`). This function uses a strict policy: any complete row with a negative count or nonpositive denominator raises an error; incomplete rows are excluded from the partial sums but flagged; the group rate is null if any input row is incomplete, and a group with no valid records has null totals/rate. Tailor missing-data policy to the source and task. It does not detect duplicate geographic records, overlapping areas, incompatible metadata, suppression sentinels encoded as numbers, or population universes; validate those before calling it. Zero numerator is a valid zero rate when denominator is positive. Set scale explicitly and document it. If fractional/weighted estimates can be negative under the source design, use a method appropriate to that estimator rather than this count helper.

For a direct standardized rate, the central computation is `sum(age_specific_rate * standard_population_weight)` across the **same complete age strata**. Validate unique area-age keys; positive compatible denominators; finite rates; common strata; no missing required stratum; weights finite, nonnegative and summing to one within numeric tolerance. Report the standard population and rate scale. Survey standardization requires design-based uncertainty as well as point estimates.

## GIS workflow and spatial assumptions

1. **Prefer identifiers over spatial matching.** Join table to boundary layer using stable geographic codes after normalizing types, leading zeros and vintage. Check identifier uniqueness on the side expected to be unique, duplicate keys, unmatched codes and geography vintage. Use a left join from the authoritative target geography when every target must remain present. A table join does not make the data geographically compatible by itself.
2. **For point-to-polygon assignment**, use GeoPandas `sjoin` with a deliberate predicate (`within`, `covered_by`, etc.) and inspect points on boundaries and points with zero or multiple matches. `intersects` can match boundary contacts and multiple polygons; it is a predicate, not an allocation rule.
3. **For polygon-to-polygon changes**, use an authoritative crosswalk where possible. Otherwise use an explicit, documented areal/population interpolation model. Area weighting assumes uniform population/events within each source unit; population-weighted allocation is usually preferable if appropriate fine-grained ancillary data exist. Overlay alone does not distribute counts. Preserve allocation weights, identify unmatched/out-of-coverage pieces, check each source area's weights sum to one (or explain the remainder), and reconcile allocated totals. Allocated counts are modeled estimates, not exact observations.
4. Check and document CRS. GeoPandas geometric operations are planar; use an appropriate projected/equal-area CRS for area-based weights, not geographic degrees. Test geometries for missing/invalid values and inspect repair effects. Keep source and target boundary versions and output geometry provenance.
5. Aggregate numeric counts only after the area assignment/crosswalk is justified. Do not use `dissolve(..., aggfunc="sum")` on rate columns; sum numerator and denominator, then derive the rate. Preserve targets with no data and distinguish them from observed zero counts.

Typical stack: pandas for tables/groupby/joins; GeoPandas for vector I/O, CRS, spatial predicates, overlay and geometry; NumPy for numeric validation. Check installed library versions/signatures rather than assuming current online examples match a project environment.

## Uncertainty, privacy and interpretation

- Missing, suppressed, not applicable and true zero are different states. Keep status/flags and never replace suppression or null with zero without documented justification. A zero denominator makes a rate undefined, not zero.
- Survey estimates are not exact counts. For ACS-derived sums and proportions, use the Census Bureau's method to derive associated margins of error; do not add MOEs directly. Other surveys and modeled sources may require different variance methods. Aggregation can improve reliability but does not make uncertainty disappear.
- Small numerators can produce unstable rates. Apply only a suppression/reliability rule supplied by the data owner or governing policy; do not invent a universal cutoff. Retain appropriate precision internally, round for display only, and avoid precision claims unsupported by source data.
- Rates with different denominators or populations can be numerically comparable but have different meanings. State whether the rate is crude or standardized, denominator, period, scale, geography vintage, and relevant uncertainty/limitations. Neither a rate nor a map implies causation.

## Common failures and expected outcomes

- **Mean of percentages used as regional percent:** usually wrong for a population aggregate; instead recompute from totals or denominator-weight rates.
- **Mismatched denominator (age, sex, residency, time, risk set):** produces a misleading estimate despite correct division; stop and resolve, or label as an explicitly different measure.
- **Duplicate/many-to-many table join:** silently inflates sums. Check key cardinality before summing and reconcile counts before/after join.
- **Spatial `intersects` treated as allocation:** can multiply counts at boundaries or assign a whole source area to each target. Use point assignment or a defensible crosswalk/allocation and validate conservation.
- **Geography vintages differ:** boundary codes/areas may not correspond; use a valid crosswalk or retain source geography, not a guessed code substitution.
- **Zero or null silently converted:** confuses no events, no denominator and no observation. Preserve distinct states.
- **Incorrect rate scale / premature rounding:** outputs a factor-of-100/1000 error or distorts aggregates. Set scale, compute from unrounded totals, verify units.
- **Uncertainty ignored:** creates false certainty, especially with survey data and small counts. Use source methods and caveats.

Expected output: one row/feature per intended target and grouping, with summed numerator, summed denominator, derived rate and scale metadata, data completeness/quality indicators, geography identifier/vintage, and uncertainty/status where supported. Retain geometry from the authoritative target layer. Empty-data targets should remain distinguishable from zero-rate targets.

### Geographic validation before interpreting disparities

Map surprising high/low/undefined rates with their numerators, denominators, collection coverage and geography vintages. Test whether an apparent hotspot follows small denominators, reporting location versus residents' location, new boundaries, aggregation, suppression or missing observations. Recompute rates at an alternative defensible scale or with the scientifically warranted standardization if it materially changes the comparison. If the geographic conclusion depends on these choices, report that dependence rather than treating numerical precision as evidence of a real disparity. Area-level rate differences cannot establish individual-level risk or causation.

## Verification checklist

- Re-open input metadata and confirm numerator/denominator compatibility, time, units, geography coverage, and rate definition.
- Check row/key uniqueness and join cardinality; quantify unmatched, duplicated and incomplete records. Compare input totals with post-join totals before aggregation.
- Independently recompute a few groups by hand and the entire result from a second expression: `scale * sum(numerator) / sum(denominator)`. For compatible component rates, check equality against denominator-weighted rates; use a counterexample to catch an erroneous unweighted average.
- Test invariants: positive denominators for reported rates; finite results; valid subset proportions within 0–1 (allowing source-estimation conventions where appropriate); zero numerator returns zero; null/suppressed and zero-denominator cases remain flagged/undefined; aggregation conserves counts unless explicit allocation or exclusions are reported.
- For standardization, verify common age groups and standard weights, their sum, complete strata, and direct recalculation of the weighted rate.
- For spatial workflows, inspect CRS and geometry validity; map/check unmatched areas and boundary cases; ensure one-to-one target output; verify allocation weights and count conservation.
- For uncertainty, reproduce source-specific derived MOE/variance calculations and document assumptions; do not claim independent validation without tests or source review.
- Inspect maps for unexpected spatial gaps, duplicates, outliers and artifacts, but treat visual plausibility as a diagnostic—not proof of arithmetic correctness.

## Evidence basis and limits

The reviewed source material is purpose-specific: [Census ACS handbook, Chapter 8](https://census.gov/content/dam/Census/library/publications/2018/acs/acs_general_handbook_2018_ch08.pdf) for aggregating estimates and deriving proportions/MOEs; [CDC BRFSS 2016 direct age adjustment guide](https://cdc.gov/brfss/annual_data/2016/pdf/2016_DirAgeAdjDUsrsGde.pdf) for comparison and age-standardization examples; [GeoPandas `sjoin` API](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html) for spatial predicate behavior; and [GeoPandas `GeoSeries.area` API](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html) for CRS requirements when calculating areas. The APIs and source details have been reviewed, but no user dataset, local GIS environment, or independent benchmark was available here. The helper was executed against self-authored arithmetic and edge cases; it was not independently validated. Any code example should be run against the actual environment and representative data before production use. The CDC weights/examples are data-specific and are not a universal standard population.

## Decision rules and supporting evidence

### aggregate-compatible-counts-first

When: Before deriving an aggregate rate from counts across places, times, or population subgroups.

Action: Confirm numerator/denominator universe, definitions, time basis, units, coverage, and non-overlap. Sum compatible numerator and denominator records separately and divide, then label the scale and estimand.

Limits: Do not combine incompatible or overlapping geographies, universes, or periods. A numerical ratio does not establish comparability or causality.

Check: Independently recompute rate from aggregate sums; check numerator subset constraints where applicable, denominators, scale, and reconciliation of totals.

Sources: [8. Calculating Measures of Error for Derived Estimates](https://census.gov/content/dam/Census/library/publications/2018/acs/acs_general_handbook_2018_ch08.pdf)

### select-rate-aggregation-estimand

When: When combining per-area rates or producing comparable rates for populations with different age composition.

Action: Prefer aggregate numerator / aggregate denominator when counts and compatible exposures are available; this equals a denominator-weighted mean of compatible rates. Do not use an unweighted mean unless the desired estimand is explicitly the mean area rate. For age-adjusted comparison, calculate age-specific rates and weight them by a declared, common standard age distribution; retain age strata and method.

Limits: Standardized rates are comparative indexes rather than observed crude risks. Do not apply standardization if age groups/periods or standard population do not align, or if required strata lack valid estimates. Design-based survey data may require survey-specific variance calculations.

Check: For crude rates, compare computed total ratio with sum(weight_i * rate_i), where weights are denominator_i / total denominator. For standardized rates verify identical age strata, declared standard weights sum to 1, and output equals sum(rate_age * standard_weight).

Sources: [2016 BRFSS Direct Age Adjustment](https://cdc.gov/brfss/annual_data/2016/pdf/2016_DirAgeAdjDUsrsGde.pdf), [2016 BRFSS Direct Age Adjustment](https://cdc.gov/brfss/annual_data/2016/pdf/2016_DirAgeAdjDUsrsGde.pdf)

### spatial-allocation-and-join-checks

When: When attaching counts to target polygons or aggregating them into new spatial zones.

Action: Use an exact identifier join when source and target geography keys/vintages correspond. For point-to-polygon matching, choose the spatial predicate deliberately and diagnose boundary/multiple matches. For changed polygon systems, use an explicit allocation model rather than treating an intersects join as apportionment.

Limits: A spatial join matches a geometry predicate; it does not distribute population or counts. Area-weighted allocation assumes uniform within-unit density unless improved weights are supplied. Crosswalks require compatible coverage and documented geography vintage.

Check: Check CRS definition, key uniqueness, join multiplicity, unmatched features, geometry validity and coverage. For allocation, require source-unit weights to sum approximately to one and compare pre/post totals.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### retain-uncertainty-and-undefined-states

When: When inputs include survey estimates, suppressed/missing observations, small numerators, or zero denominators.

Action: Keep missing, suppressed, and zero-denominator cases distinct; report undefined rates as missing with a reason, not zero. Carry source uncertainty and compute derived uncertainty using the source's documented method; for ACS-derived estimates, calculate associated MOEs rather than merely summing MOEs. Flag low counts or instability according to source/jurisdiction policy.

Limits: Do not invent universal small-count cutoffs or apply a simple independent-Poisson formula to complex survey data without justification. Do not imply uncertainty vanishes when rates are aggregated.

Check: Audit null/suppression/zero-denominator counts separately; inspect precision and uncertainty output against the source's technical guidance and ensure valid rates stay finite.

Sources: [8. Calculating Measures of Error for Derived Estimates](https://census.gov/content/dam/Census/library/publications/2018/acs/acs_general_handbook_2018_ch08.pdf), [8. Calculating Measures of Error for Derived Estimates](https://census.gov/content/dam/Census/library/publications/2018/acs/acs_general_handbook_2018_ch08.pdf)

### project-before-area-allocation

When: When calculating polygon areas or area-based crosswalk weights with GeoPandas.

Action: Reproject geometries to an appropriate planar CRS before calculating areas; select an equal-area or otherwise suitable local projection for the region and task, and retain CRS metadata.

Limits: A projected CRS is not automatically equal-area or suitable for every region. Area-weighting remains a within-source uniformity assumption and is not exact demographic redistribution.

Check: Inspect CRS units and area of use; check calculated areas are positive and in expected units, and recompute sample weights after projection.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Only self-authored executable cases were run; no independently supplied reference suite or unseen-task evaluation was available.
- No user dataset, production GIS environment, or third-party semantic review was available. The helper's metadata compatibility, duplicate geography detection, geometry allocations, and source-specific survey uncertainty must be validated for each application.
- Source materials are scoped: ACS guidance is specific to ACS-derived estimates; CDC BRFSS age-adjustment examples and weights are not a universal standard population; GeoPandas references document API behavior, not statistical validity of allocations.
