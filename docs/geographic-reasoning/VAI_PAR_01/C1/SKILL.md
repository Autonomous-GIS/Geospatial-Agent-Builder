# Demographic Rate Aggregation in Python GIS

## Purpose

Use this skill to aggregate demographic counts and calculate rates across geographic areas using Python GIS tools. The central rule is:

> **Aggregate the numerator and denominator separately, then calculate the rate. Do not average area-level rates unless the weighting method is explicitly justified.**

A demographic rate commonly has the form:

\[
R_g = k \times \frac{N_g}{D_g}
\]

where:

- \(g\) is the reporting geography,
- \(N_g\) is an event or population count (the numerator),
- \(D_g\) is the population at risk or other exposure (the denominator),
- \(k\) is the reporting scale, such as 100, 1,000, or 100,000.

Examples include births per 1,000 population, disease cases per 100,000 people, and unemployment rates as a percentage of the labor force.

## When to apply this skill

Apply this workflow when:

- Combining demographic counts from smaller areas into larger areas.
- Changing the geographic boundaries used to report a rate.
- Calculating rates from event counts and population or exposure denominators.
- Allocating source-area counts to target areas using a geographic crosswalk.
- Comparing rates across places or time periods where geography, definitions, or populations may differ.

Do not use this workflow blindly for:

- Aggregating already age-adjusted or otherwise standardized rates.
- Estimating rates when numerator and denominator definitions do not match.
- Treating area-weighted counts as precise estimates when population is unevenly distributed.
- Interpreting an aggregate rate as the rate for every person or subarea within the aggregate.

## Core concepts

### Numerator and denominator

The numerator and denominator must describe compatible populations, time periods, and geographic coverage.

Examples:

- Numerator: deaths among residents in a calendar year.
- Denominator: resident population in the same area and year, or a suitable annual average population.
- Numerator: unemployed people.
- Denominator: civilian labor force, not total population.

Check whether the denominator is a population count, a person-time estimate, households, eligible population, or another exposure measure. Use the denominator required by the rate definition.

### Aggregate counts before calculating rates

For disjoint areas \(i\) that make up target area \(g\):

\[
R_g = k \times \frac{\sum_i N_i}{\sum_i D_i}
\]

This is equivalent to a denominator-weighted average of the component rates only when all component rates use the same definition and scale:

\[
R_g = \frac{\sum_i D_i R_i}{\sum_i D_i}
\]

An unweighted arithmetic mean of component rates is generally not an aggregate demographic rate.

### Geographic units and crosswalks

A **crosswalk** maps source areas to target areas. Each row identifies a source-target relationship and, when necessary, the fraction of the source quantity allocated to the target.

- If each source area belongs wholly to exactly one target area, use a one-to-one assignment.
- If source areas cross target boundaries, use an allocation method and record the resulting weights.
- A spatial intersection identifies geometric overlap; it does **not** by itself identify the correct way to allocate people or events.

### Allocation methods

Choose the allocation method based on the data and question:

1. **Exact assignment or aggregation**  
   Use when source units are nested within target units or a valid official crosswalk exists.

2. **Area-weighted interpolation**  
   Allocate counts by the fraction of source land area intersecting each target. Use only when no better ancillary information is available and population or events are plausibly distributed uniformly across the source area. It can be especially misleading for large, sparsely populated, or heterogeneous areas.

3. **Population-weighted or dasymetric interpolation**  
   Allocate using a finer-resolution population surface, residential parcels, address points, or other relevant ancillary data. Prefer this when available and appropriate to the numerator and denominator.

4. **Point-in-polygon assignment**  
   Use for geocoded events or population points when point locations are available and reliable. Confirm that points are assigned exactly once and that boundary cases are handled consistently.

5. **Raster-based allocation**  
   Use when a suitable gridded population or exposure surface exists. Align grids, projections, cell masks, and nodata handling before zonal summaries.

Use the same allocation geography and weights for numerator and denominator only when that is substantively justified. For example, an event count may be better allocated using event locations, while a population denominator may be allocated using a population grid.

## Recommended workflow

1. **Define the measure**
   - State numerator, denominator, population at risk, time period, rate scale, and target geography.
   - Decide whether the desired result is a crude rate, a stratum-specific rate, or a standardized rate.

2. **Inspect source data**
   - Confirm unique geographic IDs.
   - Check units, missing values, suppression codes, duplicate records, and time coverage.
   - Confirm that numerator and denominator use compatible demographic definitions.

3. **Choose the geographic method**
   - Prefer exact aggregation or an authoritative crosswalk.
   - Otherwise select and document an interpolation method.
   - Use an appropriate projected or equal-area CRS for area calculations.

4. **Create and validate the crosswalk**
   - Ensure weights are nonnegative.
   - For complete allocation, ensure weights sum to 1 for each source area.
   - Investigate sources with no target match, multiple unexpected matches, or incomplete coverage.

5. **Allocate counts**
   - Allocate numerator and denominator as counts or exposures, not as precomputed rates.
   - Preserve original counts and weights for auditing.
   - Expect fractional allocated values from interpolation; do not round each allocation before aggregation.

6. **Aggregate and calculate the rate**
   - Sum allocated numerator and denominator by target area.
   - Calculate the rate after aggregation.
   - Return `NaN` or another documented missing value when the denominator is zero or unavailable.

7. **Validate results**
   - Compare totals before and after allocation.
   - Check rates, denominator coverage, geography coverage, and edge cases.
   - Document method, source data, CRS, and assumptions.

## Python implementation: allocate counts and calculate rates

This table-based implementation works with an existing crosswalk. It does not create spatial weights; those must be created using a suitable geographic method and validated first.

```python
import numpy as np
import pandas as pd


def aggregate_demographic_rate(
    source: pd.DataFrame,
    crosswalk: pd.DataFrame,
    *,
    source_id: str,
    target_id: str,
    numerator: str,
    denominator: str,
    weight: str = "weight",
    rate_scale: float = 1_000,
    require_complete_allocation: bool = True,
    weight_tolerance: float = 1e-6,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Allocate source-area numerator and denominator to target areas, then
    calculate a crude rate.

    Parameters
    ----------
    source:
        One row per source area, containing numerator and denominator counts.
    crosswalk:
        One row per source-target pair, with a nonnegative allocation weight.
    source_id, target_id:
        Geographic ID column names.
    numerator, denominator:
        Count/exposure column names in source.
    weight:
        Crosswalk allocation-weight column. For complete allocation, weights
        should sum to 1 for each source area.
    rate_scale:
        Rate multiplier, e.g. 100 for percent or 100_000 per 100,000.
    require_complete_allocation:
        If True, require crosswalk weights to sum to 1 for every source area.
    weight_tolerance:
        Numerical tolerance for weight-sum checks.

    Returns
    -------
    result:
        One row per target area, including allocated totals and rate.
    audit:
        One row per source area with its crosswalk weight sum and input totals.
    """
    required_source = {source_id, numerator, denominator}
    required_crosswalk = {source_id, target_id, weight}

    missing_source = required_source - set(source.columns)
    missing_crosswalk = required_crosswalk - set(crosswalk.columns)
    if missing_source:
        raise ValueError(f"Missing source columns: {sorted(missing_source)}")
    if missing_crosswalk:
        raise ValueError(f"Missing crosswalk columns: {sorted(missing_crosswalk)}")

    if source[source_id].isna().any():
        raise ValueError("Source contains null geographic IDs.")
    if crosswalk[[source_id, target_id]].isna().any().any():
        raise ValueError("Crosswalk contains null source or target IDs.")

    if source[source_id].duplicated().any():
        raise ValueError("Source must have one row per source ID. Resolve duplicates first.")
    if crosswalk.duplicated([source_id, target_id]).any():
        raise ValueError("Crosswalk has duplicate source-target pairs.")

    numeric_cols = [numerator, denominator]
    if source[numeric_cols].isna().any().any():
        raise ValueError("Source numerator or denominator contains missing values.")
    if not np.isfinite(source[numeric_cols].to_numpy(dtype=float)).all():
        raise ValueError("Source numerator or denominator contains non-finite values.")
    if (source[numeric_cols] < 0).any().any():
        raise ValueError("Negative counts or exposures require explicit review.")

    cw_weights = pd.to_numeric(crosswalk[weight], errors="coerce")
    if cw_weights.isna().any() or not np.isfinite(cw_weights.to_numpy()).all():
        raise ValueError("Crosswalk weights must be finite numeric values.")
    if (cw_weights < 0).any():
        raise ValueError("Crosswalk weights cannot be negative.")

    cw = crosswalk[[source_id, target_id]].copy()
    cw[weight] = cw_weights

    unknown_sources = set(cw[source_id]) - set(source[source_id])
    if unknown_sources:
        raise ValueError(
            f"Crosswalk references source IDs absent from source data "
            f"(examples: {list(unknown_sources)[:5]})."
        )

    weight_sums = cw.groupby(source_id, dropna=False)[weight].sum()
    source_ids = pd.Index(source[source_id], name=source_id)
    weight_sums = weight_sums.reindex(source_ids, fill_value=0.0)

    if require_complete_allocation:
        bad = ~np.isclose(
            weight_sums.to_numpy(),
            1.0,
            atol=weight_tolerance,
            rtol=0.0,
        )
        if bad.any():
            examples = weight_sums[bad].head(10).to_dict()
            raise ValueError(
                "Crosswalk weights must sum to 1 for every source area. "
                f"Examples of invalid sums: {examples}"
            )

    audit = source[[source_id, numerator, denominator]].copy()
    audit["crosswalk_weight_sum"] = audit[source_id].map(weight_sums)

    allocated = cw.merge(
        source[[source_id, numerator, denominator]],
        on=source_id,
        how="left",
        validate="many_to_one",
    )
    allocated["_allocated_numerator"] = allocated[numerator] * allocated[weight]
    allocated["_allocated_denominator"] = allocated[denominator] * allocated[weight]

    result = (
        allocated.groupby(target_id, as_index=False, dropna=False)
        .agg(
            numerator=("_allocated_numerator", "sum"),
            denominator=("_allocated_denominator", "sum"),
        )
    )

    result["rate"] = np.where(
        result["denominator"] > 0,
        rate_scale * result["numerator"] / result["denominator"],
        np.nan,
    )
    result["rate_scale"] = rate_scale

    return result, audit
```

Example:

```python
result, audit = aggregate_demographic_rate(
    source=source_counts,
    crosswalk=source_to_target,
    source_id="source_geoid",
    target_id="target_geoid",
    numerator="cases",
    denominator="population",
    weight="allocation_weight",
    rate_scale=100_000,
)

# result contains target-level numerator, denominator, and rate per 100,000.
```

If partial allocation is intentional—for example, only a portion of the source data lies inside a study boundary—do not simply disable weight checks without review. Define what the partial weights mean, document the excluded coverage, and adjust the audit and interpretation accordingly.

## Creating a geographic crosswalk

For area-based weights, use a suitable projected CRS, preferably an equal-area CRS for area calculations. Do not calculate areas in longitude/latitude coordinates.

A typical area-weight workflow is:

1. Reproject source and target polygons to an appropriate equal-area CRS.
2. Repair invalid geometries where appropriate and document any changes.
3. Intersect source and target polygons.
4. Calculate intersection area.
5. Divide each source’s intersection area by the source area to obtain source-based allocation weights.
6. Verify weight sums and inspect unmatched areas.

Conceptual GeoPandas outline:

```python
import geopandas as gpd

# source_gdf and target_gdf must have stable IDs and valid polygon geometries.
# Choose a CRS appropriate to the study region; this is only an example.
area_crs = "EPSG:6933"

source_area = source_gdf.to_crs(area_crs).copy()
target_area = target_gdf.to_crs(area_crs).copy()

# Check and, if needed, repair invalid geometries before overlay.
source_area["geometry"] = source_area.geometry.make_valid()
target_area["geometry"] = target_area.geometry.make_valid()

source_area["_source_area"] = source_area.geometry.area

intersections = gpd.overlay(
    source_area[[ "source_id", "_source_area", "geometry" ]],
    target_area[[ "target_id", "geometry" ]],
    how="intersection",
    keep_geom_type=True,
)

intersections["_intersection_area"] = intersections.geometry.area
intersections["weight"] = (
    intersections["_intersection_area"] / intersections["_source_area"]
)

area_crosswalk = intersections[["source_id", "target_id", "weight"]]
```

This is an **area-weighted** crosswalk, not a population-weighted one. For population-weighted interpolation, intersect targets with a suitable population grid or finer-resolution population units and allocate according to population mass. For geocoded events, assign events from their point coordinates instead of allocating counts by polygon area.

### Spatial join cautions

A spatial join using `intersects` can produce multiple matches for points on polygon boundaries or for overlapping polygons. Do not sum joined records until you have confirmed that each feature is assigned exactly once or have applied an explicit allocation rule.

Use spatial joins for relationship discovery or point-in-polygon assignment with a documented boundary policy. Use overlay/intersection or an authoritative crosswalk when area weights are required.

## Stratified rates and standardization

### Age-, sex-, or category-specific aggregation

When data are stratified, aggregate counts within each stratum first:

\[
R_{g,s} = k \times \frac{\sum_i N_{i,s}}{\sum_i D_{i,s}}
\]

where \(s\) is a stratum such as age group. Preserve strata during aggregation; do not combine incompatible groups prematurely.

### Standardized rates

An age-adjusted or otherwise standardized rate is not generally recoverable by summing or averaging published standardized rates. If standardization is required:

1. Aggregate numerator and denominator within each stratum.
2. Calculate target-area stratum-specific rates.
3. Apply the specified standard population and standardization method.
4. Preserve the standard population, weights, and method in the output metadata.

Keep crude and standardized rates clearly distinguished.

## Assumptions to make explicit

Document the assumptions that affect the estimate:

- Numerator and denominator refer to compatible populations and periods.
- Source counts are valid and use consistent definitions.
- Geographic units are correctly identified and boundaries are appropriate for the period.
- The selected crosswalk represents how counts or exposures are distributed across boundaries.
- Allocation weights are complete and non-overlapping when complete allocation is intended.
- Area-weighted interpolation assumes uniform distribution within source areas.
- Population-weighted interpolation assumes the ancillary population surface is appropriate for the quantity being allocated.
- Fractional allocated counts are estimates; they are not observed fractional people or events.
- Rates may be unstable or misleading where denominators are small.
- Aggregation can conceal within-area differences and should not be interpreted as individual-level risk.

## Common errors and how to avoid them

| Error | Why it is a problem | Prevention |
|---|---|---|
| Taking the arithmetic mean of local rates | Gives small and large populations equal influence | Sum numerators and denominators, then calculate the rate |
| Averaging rates with the wrong weights | The result may not represent the target population | Use denominator weights only when definitions and populations align |
| Allocating a rate instead of its counts | Rates are not additive | Allocate compatible numerator and denominator counts separately |
| Using area weighting without disclosure | Can bias estimates where people or events are clustered | Prefer better ancillary data; label area-weighted estimates |
| Using `intersects` and summing every match | Duplicates boundary or overlapping features | Enforce one assignment or use explicit allocation weights |
| Calculating polygon area in a geographic CRS | Areas are distorted and often measured in unsuitable units | Reproject to an appropriate equal-area CRS |
| Rounding allocated counts before aggregation | Creates avoidable conservation error | Keep full precision until final display |
| Treating missing values as zero | Changes totals and rates without justification | Distinguish zero, missing, suppressed, and not applicable values |
| Treating suppressed counts as zero | Understates totals and may distort rates | Preserve suppression status; use approved estimation methods if needed |
| Mixing time periods or population definitions | Produces a numerator-denominator mismatch | Align reference periods and definitions before calculation |
| Ignoring duplicate source IDs | Can multiply counts during joins | Validate one row per source ID or aggregate duplicates deliberately |
| Reporting a rate where the denominator is zero | Produces an undefined result | Return `NaN` or a clearly documented undefined status |
| Aggregating standardized rates as if they were crude rates | Loses the standardization logic | Recompute standardized rates from stratum-level counts |
| Comparing rates across different methods or boundaries | Apparent differences may be methodological | Harmonize definitions, geography, allocation, and period |

## Expected outcomes

A successful aggregation should produce:

- One output record per target geography.
- Target-level numerator and denominator totals.
- A calculated rate with a clearly specified scale and definition.
- An audit trail showing source-to-target weights and coverage.
- Documented treatment of missing, suppressed, zero, and fractional values.
- Metadata describing source data, target geography, time period, CRS, allocation method, and assumptions.

Interpolated counts may be fractional. This is expected when weights are fractional; it does not imply that fractional individuals were observed.

## Verification and quality checks

### 1. Validate identifiers and joins

- Confirm that source IDs are unique before allocation.
- Confirm that every crosswalk source ID exists in the source table.
- Check for duplicate source-target pairs.
- Report source areas with no crosswalk match and target areas with no allocated data.
- Confirm the expected number of output target areas.

### 2. Check weight coverage

For complete source-area allocation:

```python
weight_sums = source_to_target.groupby("source_geoid")["weight"].sum()
assert np.allclose(weight_sums.to_numpy(), 1.0, atol=1e-6, rtol=0.0)
```

Inspect exceptions rather than silently normalizing all weights. A source area that is only partly covered may need an intentional partial-coverage policy.

### 3. Check conservation of totals

When every source area is fully allocated exactly once and the same source universe is used:

```python
input_num = source_counts["cases"].sum()
output_num = result["numerator"].sum()

input_den = source_counts["population"].sum()
output_den = result["denominator"].sum()

assert np.isclose(input_num, output_num)
assert np.isclose(input_den, output_den)
```

If conservation fails, investigate incomplete weights, missing matches, excluded areas, duplicated pairs, or inconsistent filtering. For partial study-area coverage, compare output totals to the expected in-scope totals rather than all source totals.

### 4. Recompute a small case manually

Select one target area and verify:

- Which source areas contribute.
- Each allocation weight.
- The allocated numerator and denominator.
- The final rate calculation.

This is an effective way to catch reversed weights, wrong join keys, and unintended duplicates.

### 5. Check rate behavior

- Confirm the rate scale: `100`, `1_000`, or `100_000`.
- Confirm rates are nonnegative where counts are nonnegative.
- Confirm zero denominators yield an undefined value, not infinity.
- Flag unexpectedly high or low rates and investigate small denominators, outliers, and definition mismatches.
- Do not impose generic bounds without considering the measure; a rate may exceed 100% if the numerator and denominator are not a subset relationship or if person-time is involved.

### 6. Compare against independent references

Where available, compare totals or rates to:

- Official published aggregates for the same definitions and period.
- Known control totals.
- A second implementation or independently generated crosswalk.
- Maps and summary statistics that reveal spatial gaps or implausible patterns.

Document any differences in boundary vintages, suppression handling, denominator estimates, or allocation methods.

## Reporting checklist

Before publishing results, state:

- What the numerator and denominator represent.
- The reference year or period.
- The target geography and boundary vintage.
- The rate scale and whether the rate is crude or standardized.
- The source-to-target allocation method.
- Whether allocated counts are fractional estimates.
- How missing, suppressed, and zero-denominator cases were handled.
- Whether totals conserve and any known coverage limitations.