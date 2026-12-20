# Python GIS socioeconomic statistic aggregation

## Purpose and scope

Use this guidance to aggregate socioeconomic indicators from records or source areas into target areas using Python. The goal is a statistically meaningful, spatially defensible, reproducible descriptive result—not simply a groupby or a mapped field. Applicable to counts, rates, proportions, averages, indices, categories and spatially transferred polygon totals. No geography, data source, indicator, vintage, survey design or output schema is assumed. Ask for consequential missing details; state bounded assumptions when continuing. Follow source-specific statistical methods, official crosswalks, disclosure controls and privacy rules where they apply.

## Geographic reasoning governs socioeconomic aggregation

**Aggregation is a choice of population, spatial support and social meaning, not simply a groupby operation.** Determine the real geographic question before selecting sums, weighted averages or polygon transfers.

1. **Define the social process and population:** Are observations persons, households, jobs, establishments, recorded events or sample estimates? Define eligibility, denominator, period and whether different source areas represent comparable populations.
2. **Select meaningful target geography:** Official administrative zones may be relevant to a policy decision but need not describe lived neighborhoods, functional regions or economic networks. Check boundary vintages and the modifiable areal unit problem (MAUP); do not present an areal statistic as an individual-level result.
3. **Choose aggregation by measurement construct:** Sum compatible extensive counts; compute pooled rates from numerator and denominator; rebuild means from valid weights; do not sum medians, scores or rates. For standardized indicators preserve the standard population or index composition across comparison units.
4. **Choose transfer assumptions geographically:** Use exact identifiers when the same areas are represented, authoritative crosswalks when suitable, and modeled areal/dasymetric allocations only when their within-zone spatial assumptions are justifiable. A road, building or residential mask can improve allocation only if related to the measured population.
5. **Diagnose geographic anomalies:** New hotspots may come from target boundary changes, uneven sampling, source overlap, rural low-denominator instability, missing neighborhoods or unsupported allocation. Trace a few unexpected places to contributing records before interpreting a disparity.

**Decision record:** social question, observed population, source and target geographic supports, measure/denominator, transfer model, source coverage and uncertainty, and the intended limitations of the result.

## Start with the estimand and source metadata

Before coding, establish (or mark unknown):

- **What is being counted/measured?** Definition, units, population universe/eligibility, numerator, denominator, reference period, age adjustment or other standardization, and whether the field is a count, rate, mean, median, index or category.
- **What does one row represent?** Unique individual, event, household, source-area estimate, sample estimate, or already-aggregated record. Check whether observations overlap or duplicate.
- **What are the geographic supports?** Stable IDs, boundary vintage, source and target CRS, geographic level, and whether values are attached to points or whole polygons. Names are not reliable join keys.
- **What does the user want?** Sum/ratio for a larger region, values on a different boundary system, a population-weighted mean, an equal-area mean, or a descriptive distribution. These are different estimands.
- **What uncertainty/quality information exists?** Margins of error, weights, suppression flags, imputation, survey design, missingness, and published status. Preserve these; do not imply that a descriptive aggregation accounts for survey uncertainty.

If essential definitions are absent, do not silently guess from column names. Produce only the supportable descriptive result and label unresolved assumptions and limitations.

## Choose an aggregation valid for the statistic

| Input | Typical valid aggregation | Do not do this |
|---|---|---|
| Additive count or total | Sum non-overlapping component counts over the same period/universe. | Sum duplicated, overlapping, suppressed or differently defined counts without resolving them. |
| Rate/proportion/percentage | If compatible components exist, sum eligible numerators and denominators separately, then divide; retain numerator and denominator. | Sum rates or average local percentages without deciding what each area should weigh. |
| Mean/average | Rebuild from compatible totals and counts/weights, e.g. total income / eligible persons; otherwise use a justified weighted mean. | Take an unweighted mean of local means unless equal weight per area is the intended question. |
| Median, quantile, index, standardized/composite rate | Use a source-specific recomputation method or preserve the original support; often requires underlying distribution or components. | Sum or area-weight as though additive. |
| Categorical share | Aggregate category counts over a common universe, divide by the appropriate total, and retain unknown/unclassified category separately. | Drop unknowns without reporting denominator/coverage effects. |
| Growth rate | Derive from compatible start/end aggregates using the correct formula and time intervals. | Average growth rates blindly or sum rates. |

For local rates `r_i = n_i / d_i`, the regional rate is ordinarily `sum(n_i) / sum(d_i)` when definitions and eligible universes match; this equals a denominator-weighted average of the local rates. The unweighted mean instead gives each area equal importance and generally is not the same quantity. Confirm that denominator weights are valid for the indicator, not merely an available population field. Rates may use different exposure/person-time denominators; rates standardized to a reference population cannot be rebuilt as raw component ratios unless the applicable method supports it. See the recorded `rebuild_rates_from_components` rule.

### Missing, zero, and suppressed are distinct

A true zero is an observed value; null, not reported, not applicable, invalid, and disclosure-suppressed have different meanings. Preserve source flags and missingness. Calculate coverage using expected eligible units and denominators, not just non-null row counts. A sum over observed counts may be a partial subtotal, not a complete total. A mean/rate over reporting areas can be biased when nonresponse is selective. Never silently convert null to zero, discard missing units without disclosing the effect, or use a suppressed value as zero. Follow official imputation, survey, and disclosure rules. When appropriate, report sensitivity/bounds rather than unsupported point estimates. See `avoid_imputing_missing_as_zero`.

## Choose spatial support/transfer method

Use the strongest applicable option, in this order:

1. **Exact geographic ID match:** preferred when source and target geography definitions and vintage are identical. Normalize identifier types/leading zeros; use validated merge cardinality and report unmatched IDs.
2. **Official crosswalk:** preferred when boundaries/vintages differ and a trustworthy, purpose-appropriate crosswalk exists. Inspect source/target vintage, allocation basis, weights, geographic coverage, and whether weights are suitable for this variable. Apply it to additive components; do not automatically transfer a rate as if additive.
3. **Point-in-polygon:** for genuinely point-located records or events. Reproject to a common CRS first. Test the selected predicate (`within`, `covered_by`, etc. as supported) and explicitly handle points on shared boundaries, overlapping zones, missing points and unmatched points. A spatial join can yield multiple rows per observation: measure and resolve that multiplicity rather than blindly summing.
4. **Areal interpolation/overlay:** when polygon totals are on incongruent areas and no better crosswalk exists. Intersect source and target polygons in a suitable projected CRS and calculate allocation fractions. Basic area weighting assumes a uniform within-source distribution; it estimates values, not observed target counts. If credible ancillary population/building/land-use data exist, a population-weighted or dasymetric method may be more plausible, but document and validate it. Avoid implying increased precision.
5. **No defensible mapping:** keep the statistic on its original geographic support or ask for a crosswalk/clarification; do not quietly substitute nearest polygon or an unrelated administrative level.

For area weights, let `A_ij` be the area of source polygon `i` intersecting target `j`, and `A_i` the relevant source area. Basic allocation is `w_ij=A_ij/A_i`, with target estimate `sum_i(x_i*w_ij)`. This is only coherent for additive `x_i` and only when source/target coverage and the denominator area are appropriate. Exclude water/uninhabitable land only when the data and question justify an inhabited-area denominator. Reproject before area calculation: GeoPandas reports planar areas in CRS units and warns that area may be invalid in a geographic CRS with degrees. Choose an appropriate projected CRS for the analysis region and desired area measurement. Check whether source polygons overlap; overlaps can duplicate mass. Account for target coverage gaps, source portions outside the study region, and multipart/invalid geometries explicitly. See `choose_spatial_transfer_by_support`.

## Python implementation patterns

Common tools: `pandas` for tabular validation and grouping; `geopandas` for vector joins/overlay/dissolve; Shapely through GeoPandas for geometry; PyProj/GeoPandas for CRS. Check installed versions and API signatures in the execution environment rather than assuming a specific version.

### Tabular additive totals and rates

```python
import pandas as pd

# Keep IDs as strings (especially codes with leading zeroes).
assert facts["source_id"].notna().all()
assert not facts["source_id"].duplicated().any()  # if one row per source is expected

# Validate a many-to-one lookup instead of allowing silent row multiplication.
joined = facts.merge(crosswalk, on="source_id", how="left", validate="one_to_many", indicator=True)
# Inspect joined["_merge"] and crosswalk weights before aggregation.

out = joined.groupby("target_id", dropna=False).agg(
    numerator=("eligible_numerator", "sum"),
    denominator=("eligible_denominator", "sum"),
    contributing_rows=("source_id", "nunique"),
)
out["rate"] = out["numerator"].div(out["denominator"].where(out["denominator"].ne(0)))
```

The example is a pattern, not a universal schema. `one_to_many` is appropriate only when one source legitimately maps to several targets; verify allocation weights and partial coverage, and do not apply an unweighted repeated source value to every target. Pandas reductions can skip nulls: calculate/report missing coverage explicitly instead of treating a resulting sum as complete by default. For weighted means, compute `sum(value*valid_weight)/sum(valid_weight)` on eligible non-null values only if the weight has the right statistical meaning.

### Point-to-zone assignment

```python
points = points.to_crs(zones.crs)
matched = points.sjoin(zones[["zone_id", "geometry"]], how="left", predicate="within")
# Audit unmatched point IDs and point IDs matched more than once before grouping.
```

A point exactly on a boundary can be excluded by `within`; `intersects` may instead produce multiple matches. Set and test a consistent boundary policy appropriate to the source and objective. Don't resolve a tie by arbitrary row order.

### Polygon crosswalk via overlay (outline)

```python
src_p = source_areas.to_crs(area_crs)
tgt_p = target_areas.to_crs(area_crs)
# Validate/repair geometries deliberately; inspect changes. Ensure IDs are retained.
pieces = geopandas.overlay(src_p, tgt_p, how="intersection", keep_geom_type=True)
pieces["piece_area"] = pieces.geometry.area
src_area = src_p.set_index("source_id").geometry.area
pieces["fraction"] = pieces["piece_area"] / pieces["source_id"].map(src_area)
# Allocate additive components by fraction, then group by target_id.
```

This sketch requires `import geopandas`, unique IDs, valid geometry handling, consistent area units, appropriate treatment of overlapping source/target coverage, and completeness checks. It is not a tested standalone helper. For source values already aggregated over populated land or a special statistical area, geometric area may be an inappropriate denominator. For valuable/high-stakes results, prefer a vetted crosswalk or established method and quantify sensitivity.

### Joins, dissolve, and output

- For attribute merges, assert expected key uniqueness and use `validate=` (`one_to_one`, `many_to_one`, etc.) when appropriate. Count matched/unmatched keys and compare input/output row counts. Check that IDs were not numerically coerced or stripped of leading zeros.
- `sjoin` returns records based on a spatial predicate; `how="left"` retains left-side features, not a guarantee of one row per feature. Check multiple matches. GeoPandas spatial operations are planar and ignore Z.
- Use `dissolve(by=...)` to combine geometries and aggregate attributes only when zones are truly being merged; choose per-column aggregation functions deliberately. It is not a substitute for recomputing rates from numerator/denominator.
- Preserve a target geometry table and left-join the aggregate back if zones with no observations must remain visible. Distinguish zero from no data.
- Persist stable IDs, units, time period, definitions, source/vintage, method/weights, CRS, exclusions, missingness/coverage, and software/data versions in fields or accompanying metadata. Avoid lossy field names/formats and inspect exported values after read-back.

### Small tested component-aggregation helper

`aggregation.py` beside this file provides `aggregate_ratio(rows, group_key, numerator_key, denominator_key, scale=1.0)` for plain Python mapping rows. It returns one result per group with component sums, row and complete-row counts, a `complete` flag, and rate. Missing component rows are excluded from partial sums but withhold the reported rate for that group; zero denominator yields `rate=None`. This helper is for compatible nonnegative-denominator components only; it does not validate statistical meaning, survey weights, geographic assignment, or coverage against an expected universe. Review the function before use, and do not interpret partial sums as complete totals. The helper has current self-authored executable checks for weighted ratio arithmetic, zero denominator, missing components, and preserving zero-valued groups; these checks do not independently validate the statistical assumptions or GIS workflow.

### Geographic plausibility and change-of-support checks

Map unmatched source areas and the geography of omitted or low-quality populations. Examine high/low target zones and border discontinuities against source numerator/denominator, zone geometry and allocation weights. Compare at least one meaningful target-area choice or allocation assumption when it affects a scientific conclusion. If an apparently strong socioeconomic pattern appears only after changing zoning or weighting, report the scale/support dependence; do not present it as evidence of a causal process. Arithmetic conservation alone validates neither the social universe nor the within-area location assumptions.

## Validation: test the result, not just the code path

Before delivery, produce diagnostics suited to the method:

1. **Table integrity:** expected record counts; uniqueness and null checks for IDs; valid types/ranges; numeric conversion failures; duplicate observations; unmatched join IDs and match rates.
2. **Statistical checks:** component totals reconciled to source totals; rate recomputed from aggregated components; valid denominators positive or correctly handled at zero; percentages in meaningful bounds where applicable; no aggregate reported for incompatible universes/periods. Review whether weights and MOEs/survey design require specialized uncertainty propagation.
3. **Spatial checks:** known and matching CRS; plausible bounds/locations; valid, non-empty geometries; source/target overlaps and gaps; unmatched or multiply matched points; intersection coverage; allocation fractions per source sum to expected covered fraction (not necessarily 1 when study extents differ); no accidental duplication of source totals. Area fractions and allocated totals should reconcile within a documented floating-point tolerance.
4. **Coverage/missingness:** expected versus observed eligible areas/records and denominator coverage; list suppressed, missing and out-of-scope units separately. Do not label a partial total complete.
5. **Independent spot checks:** hand-calculate a few zones, inspect a map/table of outliers and boundary cases, compare aggregate totals to a trusted source or independent implementation when available, and run a sensitivity alternative for material interpolation assumptions.
6. **Output read-back:** reload the exported file and check zone count, IDs, CRS, geometry validity, values/units and missingness; inspect that nulls and leading-zero IDs survived.

Expected outcome: one record per requested target geography (unless the requested output is a crosswalk), with unchanged/valid target geometry, interpretable aggregate fields, explicit missingness and coverage, and reproducible method/provenance. If diagnostics fail, fix the cause or qualify/withhold unsupported results; a plausible choropleth is not validation.

## Common failure modes

- Summing rates/percentages, or averaging local rates without identifying the estimand and appropriate weights.
- Treating medians, indices, standardized rates, or published estimates as additive counts.
- Joining by names, mismatched vintages, wrong key cardinality, or IDs with lost leading zeroes.
- Assuming `sjoin` gives a unique area assignment; points on borders, overlapping polygons and shared boundaries create multiple/no matches.
- Area computation in longitude/latitude degrees, assigning CRS metadata instead of transforming coordinates, or using a projection unsuitable for area across the study region.
- Areal interpolation interpreted as direct measurement; ignoring uniform-density assumptions, overlapping source units, off-study portions, or coverage gaps.
- Null/suppressed values converted to zero, or skip-null reductions represented as complete statistics.
- Recomputing rates from numerator/denominator that differ in eligibility, time, coverage, or population definition.
- Dissolving geometries while accidentally summing a non-additive field or dropping empty target zones.
- Reporting point estimates without source uncertainty, confidentiality treatment, method assumptions or sensitivity where those materially affect interpretation.

## Evidence and limitations

This guidance draws on FAO's statistical aggregation standard for sums, means, ratios, weighting and missingness; GeoPandas API documentation for spatial joins/planar operations and CRS-dependent area; and a practical areal-interpolation reference describing the uniform-within-source assumption. Refer to source-specific metadata and current installed-library documentation for implementation details. The references support general decision principles, not the suitability of any particular dataset or estimator. No runnable helper or independent evaluation has been validated as part of this draft.

## Decision rules and supporting evidence

### rebuild_rates_from_components

When: Aggregating a rate, proportion, percentage, or other ratio across areas where compatible underlying numerators and denominators are available.

Action: Determine whether the geographic question concerns the pooled population's prevalence, the average area, or a standardized comparison, and verify populations, period, eligibility and support are compatible. For a pooled population rate, sum eligible numerators and denominators separately and recompute; use a denominator-weighted mean only with that same exposure denominator.

Limits: Components must have same concept, reference period, eligibility, and compatible coverage. A composite/standardized rate or mean with different weighting/design cannot be reconstructed by this rule. Never sum rates; an unweighted mean answers equal-area rather than population-weighted question.

Check: Compare the resulting aggregate to sum(numerator)/sum(denominator) on complete compatible test data; validate numerator/denominator eligibility and denominator totals against source metadata.

Sources: [Data aggregation](https://openknowledge.fao.org/server/api/core/bitstreams/9965d142-f4da-40d8-bc3e-e45d417a91cc/content)

### avoid_imputing_missing_as_zero

When: Some areas lack an indicator value, numerator, denominator, or weight during aggregation.

Action: Represent missing separately from genuine zero; identify missingness mechanism/coverage, include only valid compatible components for the calculation, and report observed/eligible coverage and omitted-unit counts. If defensible, provide bounds or sensitivity variants rather than silently imputing.

Limits: Do not claim complete regional totals or representative rates when component coverage is incomplete. Missing-data assumptions such as zero contribution or response representativeness require source-specific justification; follow official survey estimation and disclosure guidance where applicable.

Check: Retain source-row status and explicit nulls; reconcile expected versus observed IDs and denominators, then test how results vary under plausible missing-data treatments.

Sources: [Data aggregation](https://openknowledge.fao.org/server/api/core/bitstreams/9965d142-f4da-40d8-bc3e-e45d417a91cc/content)

### choose_spatial_transfer_by_support

When: Source statistics and target areas are not directly keyed to identical, same-vintage geographies.

Action: Define which geographic support and within-area distribution of the measured social population the question requires. Prefer authoritative geographically and temporally appropriate crosswalks; use point-in-polygon only for genuinely located records, or a transparently modeled areal/dasymetric allocation for incompatible polygon totals. Reject an allocation assumption that contradicts known settlement or population geography. For area weighting, reproject to an appropriate area-measuring projected CRS, calculate intersection fractions, and allocate each source total by source-area fraction; consider population/dasymetric weights if validated ancillary data better represent the variable distribution.

Limits: Area weighting assumes uniform within-source density; it is a model, not observed target counts. Rates and averages should not be allocated as if additive: transfer numerator and denominator/components separately when support allows. Point boundary ties need a documented policy. Do not rely on nearest assignment without an accepted distance rationale.

Check: Check source-target intersection coverage and overlap, geometry validity and CRS, sum of allocation fractions per source (within declared tolerance), unallocated/out-of-study-area totals, and compare estimates against a plausible alternative crosswalk or weighting model.

Sources: [Areal Interpolation in R](https://mirror.las.iastate.edu/CRAN/web/packages/areal/vignettes/areal.html), [https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html)

### audit_joins_and_spatial_ops

When: Implementing tabular or spatial aggregation with GeoPandas/pandas where plausible errors may arise from duplicate keys, join multiplicity, CRS mismatch, or accidental group collapse.

Action: Validate key uniqueness and expected cardinality before joins; use explicit merge validation where possible, retain diagnostics on unmatched IDs, and treat spatial joins as potentially one-to-many. Specify spatial predicate and join type deliberately, preserve target-zone rows with a left join when appropriate, aggregate to one row per target ID, and run geometry/CRS/coverage and conservation checks before export.

Limits: Spatial predicates can legitimately match boundaries to multiple polygons; do not arbitrarily drop duplicate matches without a documented assignment policy. GeoPandas operations are planar and do not account for Z; results depend on valid geometries and appropriate CRS. Strict numeric equality may need tolerance for floating-point allocation.

Check: Assert intended key cardinality, output target IDs unique, inspect anti-joins/multiply matched features, confirm geometries valid and CRS known, and compare additive totals before/after transformation within numeric tolerance.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Executable checks are self-authored and cover only a small pure-Python ratio aggregation helper; they do not validate GIS workflows or statistical suitability for any particular dataset.
- No independently supplied reference suite or unseen-task evaluation was available. Source interpretation and the guidance require domain review for the chosen indicator, geography, survey design, and official disclosure requirements.
- Areal interpolation and survey-uncertainty guidance is conceptual; examples are sketches and were not executed end-to-end against user data. Verify current installed GeoPandas/pandas APIs and projection suitability in the deployment environment.
