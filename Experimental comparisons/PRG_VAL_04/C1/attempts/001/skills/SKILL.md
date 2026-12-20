# Python GIS Skill: Demographic Rate Aggregation

## Purpose

Aggregate demographic counts and rates correctly across geographic units using Python. This skill covers:

- Aggregating counts and denominators across existing units
- Recalculating crude rates at a larger geography
- Transferring counts between mismatched polygon boundaries
- Choosing and documenting spatial allocation assumptions
- Verifying results and communicating limitations

Use this skill whenever a task combines demographic counts, population or other denominators, rates, and geographic boundaries.

## Core principle

**Aggregate the numerator and denominator separately, then calculate the rate.**

For geographic units \(i\), with event count \(N_i\) and denominator \(D_i\), the combined rate is:

\[
R = \frac{\sum_i N_i}{\sum_i D_i} \times S
\]

where \(S\) is the rate scale, such as 1,000 or 100,000.

Do **not** ordinarily take the arithmetic mean of unit-level rates. A simple mean gives a small unit the same influence as a large one. A denominator-weighted mean is equivalent to the formula above only when the underlying rates and denominators are compatible.

---

## Key concepts

### Numerator, denominator, and rate

- **Numerator:** Events, cases, deaths, births, or other counted outcomes.
- **Denominator:** Population at risk, total population, person-time, households, or another exposure measure.
- **Rate or proportion:** A derived measure formed from a numerator and denominator.
- **Scale:** The multiplier used to make the rate readable, such as 1,000 or 100,000.

Check that numerator, denominator, population at risk, time period, and geographic coverage are compatible. A count of events during a year cannot generally be divided by a denominator representing a different population or period without justification.

### Crude rates versus standardized rates

A **crude rate** is calculated from total numerator divided by total denominator. It is generally aggregable from compatible counts and denominators.

An **age-standardized** or otherwise standardized rate is not an ordinary crude rate. Do not add, average, or denominator-weight standardized rates across areas. To create a combined standardized rate, aggregate the relevant numerator and denominator within each stratum, calculate stratum-specific rates, then apply the chosen standard-population weights.

### Spatial support and boundaries

A demographic value belongs to the geography used to produce it. When source and target boundaries differ, values may need to be allocated from one set of polygons to another. This is a modeling step, not a simple join.

The **modifiable areal unit problem (MAUP)** means that calculated rates and spatial patterns may change when boundaries or aggregation scales change. The **ecological fallacy** is the mistake of inferring individual-level relationships from area-level results.

### Missing and suppressed values

Missing, suppressed, and true zero values are different:

- **Zero:** A known count of zero.
- **Missing:** No usable value is available.
- **Suppressed:** A value is intentionally withheld, often for privacy.

Do not silently convert missing or suppressed counts to zero. Document any estimation or exclusion rule.

---

## Choose the right method

### 1. Same geography, compatible units

Use a key-based table join and aggregate numerator and denominator within each target group. This is the preferred method when boundaries already match.

### 2. Source geographies nest within target geographies

Assign each source unit to one target unit, then sum counts and denominators. Confirm that every source unit maps to exactly one target and that the crosswalk is appropriate for the relevant vintage.

### 3. Source and target polygons do not align

Choose an allocation method based on what is known:

- **Area-weighted interpolation:** Allocate each source count by the share of its area intersecting each target. Use only when no better distribution data exist and a uniform within-source distribution is a defensible approximation.
- **Population-weighted or dasymetric interpolation:** Allocate using finer-scale population, residential land, address points, building floor area, or another relevant ancillary surface. Prefer this for human population when suitable data are available.
- **Point-in-polygon assignment:** Use for point events or point-level population records with reliable coordinates. Define how points on boundaries are assigned and check for geocoding and positional error.
- **Official crosswalk:** Prefer an authoritative, time-appropriate crosswalk where available, especially when agencies provide one for changing census or administrative geographies.

Do not use area weighting by default when population or exposure is concentrated unevenly across space.

---

## Recommended workflow

1. **Clarify the requested measure.** Identify the numerator, denominator, rate scale, time period, population at risk, source geography, target geography, and whether the requested output is crude or standardized.
2. **Inspect input data.** Check keys, duplicates, nulls, types, units, geometry, CRS, vintage, and whether polygon units overlap or leave gaps.
3. **Align definitions.** Confirm that numerator and denominator refer to compatible periods, populations, and boundaries.
4. **Choose an aggregation or allocation method.** Preserve original counts when boundaries align. For boundary changes, document the allocation model and its assumptions.
5. **Aggregate components separately.** Sum or allocate numerator and denominator independently; calculate the rate only afterward.
6. **Preserve diagnostics.** Track unallocated counts, coverage, missingness, allocation fractions, and any suppressed records.
7. **Verify results.** Check arithmetic, totals, coverage, spatial validity, and plausibility before returning the output.
8. **Document limitations.** State the method, assumptions, vintage, rate scale, and material caveats.

---

## Implementation: aggregate compatible units

This pattern is appropriate when each row is already assigned to the correct target group and numerator and denominator are compatible counts or exposures.

```python
import numpy as np
import pandas as pd

def aggregate_crude_rate(
    df,
    group_cols,
    numerator_col,
    denominator_col,
    scale=1_000,
):
    """
    Aggregate compatible counts/exposures by group and calculate a crude rate.

    Missing values are rejected intentionally. Resolve missing or suppressed
    values according to a documented policy before calling this function.
    """
    required = [*group_cols, numerator_col, denominator_col]
    missing_cols = set(required) - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {sorted(missing_cols)}")

    data = df[required].copy()

    if data[[numerator_col, denominator_col]].isna().any().any():
        raise ValueError(
            "Null numerator or denominator found. Do not silently treat "
            "missing or suppressed values as zero."
        )

    for col in (numerator_col, denominator_col):
        data[col] = pd.to_numeric(data[col], errors="raise")
        if not np.isfinite(data[col]).all():
            raise ValueError(f"{col} contains non-finite values.")
        if (data[col] < 0).any():
            raise ValueError(f"{col} contains negative values.")

    result = (
        data.groupby(group_cols, dropna=False, as_index=False)
        .agg(
            numerator=(numerator_col, "sum"),
            denominator=(denominator_col, "sum"),
        )
    )

    result["rate"] = np.where(
        result["denominator"] > 0,
        result["numerator"] / result["denominator"] * scale,
        np.nan,
    )
    result["rate_scale"] = scale
    return result
```

A zero denominator produces an undefined rate, represented here as `NaN`, not zero. Preserve the unscaled numerator and denominator in the output so the result is auditable.

---

## Implementation: area-weighted polygon allocation

Use this method only when source and target polygons do not align and a uniform within-source distribution is an acceptable approximation. It allocates numerator and denominator separately using the fraction of each source polygon’s area intersecting each target polygon.

Requirements:

- Both layers use the same projected CRS with suitable area units.
- Source and target IDs are unique and non-null.
- Source polygons and target polygons are internally non-overlapping, unless overlap has an explicitly intended interpretation.
- Input values are complete and valid under the chosen missing-data policy.

```python
import numpy as np
import geopandas as gpd

def area_weighted_transfer(
    source,
    target,
    source_id,
    target_id,
    numerator_col,
    denominator_col,
    scale=1_000,
    tolerance=1e-8,
):
    """
    Allocate source numerator and denominator to target polygons by
    intersection-area / source-area.

    Returns:
        target_result: target geometries with allocated totals and rate
        source_coverage: fraction of each source area covered by targets
        target_coverage: fraction of each target area covered by sources

    Fractions are not renormalized. If targets cover only part of a source
    polygon, only the intersecting share of its values is allocated.
    """
    for name, frame, id_col in (
        ("source", source, source_id),
        ("target", target, target_id),
    ):
        if frame.crs is None:
            raise ValueError(f"{name} layer has no CRS.")
        if id_col not in frame.columns:
            raise ValueError(f"{name} layer lacks ID column {id_col!r}.")
        if frame[id_col].isna().any() or frame[id_col].duplicated().any():
            raise ValueError(f"{name} IDs must be non-null and unique.")
        if frame.geometry.isna().any() or frame.geometry.is_empty.any():
            raise ValueError(f"{name} contains missing or empty geometries.")
        if (~frame.geometry.is_valid).any():
            raise ValueError(
                f"{name} contains invalid geometry. Repair and document "
                "geometry changes before overlay."
            )

    if source.crs != target.crs:
        raise ValueError("Reproject both layers to the same CRS first.")

    if source.crs.is_geographic:
        raise ValueError(
            "Area weighting in a geographic CRS is not appropriate. "
            "Reproject to a suitable projected CRS first."
        )

    required_source = [
        source_id, numerator_col, denominator_col, "geometry"
    ]
    missing_cols = set(required_source) - set(source.columns)
    if missing_cols:
        raise ValueError(f"Source layer lacks columns: {sorted(missing_cols)}")

    src = source[required_source].copy()
    tgt = target[[target_id, "geometry"]].copy()

    for col in (numerator_col, denominator_col):
        src[col] = np.asarray(src[col], dtype="float64")
        if not np.isfinite(src[col]).all():
            raise ValueError(f"{col} contains null or non-finite values.")
        if (src[col] < 0).any():
            raise ValueError(f"{col} contains negative values.")

    src["source_area"] = src.geometry.area
    tgt["target_area"] = tgt.geometry.area

    if (src["source_area"] <= 0).any() or (tgt["target_area"] <= 0).any():
        raise ValueError("All polygons must have positive area.")

    pieces = gpd.overlay(
        src,
        tgt,
        how="intersection",
        keep_geom_type=True,
    )

    if pieces.empty:
        raise ValueError("Source and target layers have no polygon overlap.")

    pieces["intersection_area"] = pieces.geometry.area
    pieces = pieces.loc[pieces["intersection_area"] > 0].copy()
    pieces["weight"] = pieces["intersection_area"] / pieces["source_area"]

    # Do not silently normalize weights: missing target coverage should remain
    # visible in coverage diagnostics and unallocated totals.
    pieces["allocated_numerator"] = (
        pieces[numerator_col] * pieces["weight"]
    )
    pieces["allocated_denominator"] = (
        pieces[denominator_col] * pieces["weight"]
    )

    allocated = (
        pieces.groupby(target_id, as_index=False)
        .agg(
            numerator=("allocated_numerator", "sum"),
            denominator=("allocated_denominator", "sum"),
        )
    )

    target_result = tgt[[target_id, "geometry"]].merge(
        allocated, on=target_id, how="left"
    )
    # No intersection is not the same as evidence of a zero count.
    # Keep nulls for targets with no source coverage.
    has_allocation = target_result["numerator"].notna()
    target_result["rate"] = np.nan
    valid_rate = has_allocation & (target_result["denominator"] > 0)
    target_result.loc[valid_rate, "rate"] = (
        target_result.loc[valid_rate, "numerator"]
        / target_result.loc[valid_rate, "denominator"]
        * scale
    )
    target_result["rate_scale"] = scale
    target_result = gpd.GeoDataFrame(
        target_result, geometry="geometry", crs=target.crs
    )

    source_coverage = (
        pieces.groupby(source_id, as_index=False)["weight"]
        .sum()
        .rename(columns={"weight": "fraction_covered"})
    )

    pieces["target_area_fraction"] = (
        pieces["intersection_area"]
        / pieces[target_id].map(tgt.set_index(target_id)["target_area"])
    )
    target_coverage = (
        pieces.groupby(target_id, as_index=False)["target_area_fraction"]
        .sum()
        .rename(columns={"target_area_fraction": "fraction_covered"})
    )

    # Values above 1 can indicate overlapping polygons or geometry problems.
    if (source_coverage["fraction_covered"] > 1 + tolerance).any():
        raise ValueError(
            "Some source areas are covered more than once by target polygons. "
            "Check for overlapping target geometries."
        )
    if (target_coverage["fraction_covered"] > 1 + tolerance).any():
        raise ValueError(
            "Some target areas are covered more than once by source polygons. "
            "Check for overlapping source geometries."
        )

    return target_result, source_coverage, target_coverage
```

### Interpreting the coverage outputs

- `source_coverage.fraction_covered` is the share of each source polygon’s area covered by target polygons. A value below 1 indicates that some source area—and therefore some allocated value—was not transferred.
- `target_coverage.fraction_covered` is the share of each target polygon’s area covered by source polygons. A value below 1 indicates incomplete source coverage within the target.
- Coverage near 1 is expected only when the source and target layers cover the same study area without gaps or overlaps.
- Do not automatically renormalize incomplete weights. Renormalization assigns all of a source value to the portion covered by targets and can inflate results. Use it only when that is the explicit analytical intent.

The code checks for overlaps that cause summed coverage above one, but a value at or below one does not prove geometries or source data are otherwise correct. Perform separate geometry and boundary checks.

---

## Alternative allocation methods

### Population-weighted allocation

If a fine-resolution population surface or population polygons are available, calculate the share of each source area’s population falling in each target intersection. Use those shares instead of area shares to allocate both numerator and denominator when that is a justified model.

Document:

- The population surface and vintage
- How it was intersected or zonal-summed
- How zero-population intersections were handled
- Whether the same weights are appropriate for the event numerator

The numerator may be concentrated differently from the general population. For example, allocating disease cases by total population may be less appropriate than using a population-at-risk surface.

### Point-based assignment

For point records:

1. Validate coordinates and coordinate system.
2. Reproject points and polygons to compatible CRSs.
3. Spatially join points to target polygons.
4. Check unmatched points, duplicate assignments, and points on boundaries.
5. Apply a deterministic boundary rule if a point can match multiple polygons.

Point location error, incomplete geocoding, and confidentiality perturbation can affect assignments.

---

## Standardized-rate guidance

For strata \(k\), such as age groups, first aggregate numerator \(N_k\) and denominator \(D_k\) within each stratum. Calculate:

\[
r_k = \frac{N_k}{D_k}
\]

For direct standardization with standard-population weights \(w_k\) that sum to 1:

\[
R_{\text{std}} = \left(\sum_k w_k r_k\right) \times S
\]

Use the same standard population and stratum definitions for all areas being compared. Do not combine published standardized rates as if they were counts. If inputs are published only as standardized rates, obtain the underlying stratum-specific data or report that a valid combined standardized rate cannot be reconstructed from those rates alone.

---

## Assumptions to state

For every result, document the assumptions that materially affect interpretation:

- Numerator and denominator definitions, units, and time periods
- Rate scale and whether the rate is crude or standardized
- Geographic boundary vintage and any boundary crosswalk
- Allocation method and ancillary data, if used
- For area weighting: uniform distribution within each source polygon
- Treatment of missing, suppressed, zero, and unmatched records
- CRS used for area calculations
- Whether any weights were normalized
- Whether source and target polygons were assumed to be non-overlapping
- Rounding or display rules

An allocated count may be fractional. That is expected for modeled allocation; do not round intermediate values. Round only for presentation, while retaining full precision for calculations.

---

## Common errors to avoid

- Averaging rates instead of combining their numerators and denominators.
- Summing or averaging rates across areas, years, age groups, or incompatible populations.
- Treating a standardized rate as a crude rate.
- Dividing by a denominator that does not represent the population at risk or relevant exposure.
- Converting suppressed or missing counts to zero without justification.
- Joining tables on non-unique, mismatched, or incorrectly formatted geographic IDs.
- Mixing boundary vintages or assuming that a geographic code has the same meaning across years.
- Calculating polygon area in longitude/latitude coordinates.
- Applying area weighting to highly unevenly distributed populations without acknowledging its limitations.
- Renormalizing allocation weights without checking whether the target layer covers the full source area.
- Ignoring overlapping polygons, geometry gaps, unmatched points, or duplicate records.
- Rounding allocated counts before aggregation or rate calculation.
- Comparing rates that use different definitions, denominator vintages, time spans, or scales.

---

## Verification checklist

### Arithmetic and table checks

- Recalculate selected rates manually using `numerator / denominator * scale`.
- Confirm that aggregated numerators and denominators equal the sums of the contributing records.
- Confirm that zero denominators yield undefined rates, not misleading zero rates.
- Check for nulls, non-finite values, negatives, duplicate keys, and unexpected data types.
- Confirm that rates fall within plausible domain-specific ranges. Do not assume every valid rate is bounded by 100.

### Allocation and spatial checks

- Confirm that source and target CRS match and are projected for area calculations.
- Check geometry validity, empty geometries, and zero-area polygons.
- Inspect source and target coverage fractions; investigate gaps or unexpected values.
- Check for polygon overlaps, duplicate assignments, sliver intersections, and unmatched areas or points.
- Compare total allocated numerator and denominator with source totals over the study area. Differences should be explainable by incomplete coverage, excluded records, or the chosen allocation model.
- Map allocated values and rates to look for implausible hotspots, stripes, edge effects, or empty regions.
- Spot-check a few polygons against a map and independent calculations.

### Interpretation checks

- Confirm that the aggregation answers the intended question and does not imply individual-level conclusions from area-level data.
- Ensure comparisons use consistent rate scale, numerator and denominator definitions, time period, strata, and geography.
- Report uncertainty or sensitivity where allocation assumptions could materially change results. Where feasible, compare area-weighted outputs with a population-weighted or alternative allocation.

---

## Expected output

A well-formed result should retain, at minimum:

- Target geographic ID and geometry, if spatial output is requested
- Aggregated or allocated numerator
- Aggregated or allocated denominator
- Calculated rate and rate scale
- Coverage or allocation diagnostics when boundaries were transferred
- Metadata describing definitions, geography, period, method, CRS, and assumptions

The rate should be reproducible from the retained numerator and denominator. The method should make clear whether the result is an exact aggregation of compatible units or a model-based spatial estimate.