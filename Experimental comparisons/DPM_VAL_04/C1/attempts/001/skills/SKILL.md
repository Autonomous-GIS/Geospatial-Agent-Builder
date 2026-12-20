---
name: python-gis-missing-data-assessment
description: Assess, summarize, map, and validate missing or unusable data in vector, raster, and spatiotemporal GIS datasets using Python. Use when determining what is missing, where it is missing, how much is missing, or whether a dataset is fit for a spatial analysis.
---

# Python GIS Missing-Data Assessment

## Purpose

Provide a reproducible approach to identifying and assessing missing, invalid, or unusable GIS data. The goal is to distinguish different kinds of absence, quantify them using clear denominators, examine their spatial and temporal patterns, and report limitations without silently changing the source data.

**Assessment is not imputation.** Do not fill, interpolate, or discard data unless the user explicitly asks for that additional step. Preserve the original data and document any derived assessment outputs.

## When to use this skill

Use this skill when asked to:

- Determine whether GIS data contains missing or unusable values.
- Calculate attribute completeness or raster coverage.
- Identify which locations, features, bands, or time periods are affected.
- Compare missingness between regions, groups, layers, or dates.
- Check whether a dataset is sufficiently complete for a downstream analysis.
- Prepare a missing-data report, map, or quality-control table.

## Core concepts

### “Missing” has multiple meanings

Do not treat every unusual value as the same kind of missingness. Identify and, where possible, report these separately:

1. **Explicit nulls:** `None`, `NaN`, `NaT`, SQL `NULL`.
2. **Sentinel values:** values such as `-9999`, `9999`, `"N/A"`, or `"unknown"` that encode absence by convention.
3. **Raster NoData:** a value or mask defined by raster metadata or a per-band validity mask.
4. **Absent records or coverage:** a location, feature, date, or expected observation is not present at all.
5. **Invalid values:** present but unusable values, such as an impossible date, a negative population count, or an out-of-range measurement.
6. **Invalid geometry:** null, empty, or topologically invalid geometry. This is not the same as a missing attribute or missing observation.
7. **Masked or excluded values:** values deliberately excluded by a quality mask or analysis rule.

Keep these categories separate in results. For example, a zero measurement is valid unless the data specification says it represents missingness.

### Completeness requires a denominator

State what could have been observed. “10% missing” is ambiguous without the denominator and eligibility rules.

Examples:

- Missing values among all rows.
- Missing values among rows eligible for measurement.
- Missing cells among cells inside a study-area mask.
- Missing observations among expected site–date combinations.
- Missing polygons among an independently specified expected set.

Record exclusions and the source of the expected observation set.

### Spatial missingness can be structured

Missingness may cluster geographically, vary by region or sensor, or coincide with terrain, land cover, accessibility, or survey effort. A global percentage does not reveal these patterns. Conversely, a map of missingness does not establish why it occurred.

Statistical labels such as **MCAR**, **MAR**, and **MNAR** are assumptions about the missing-data mechanism, not conclusions that can generally be established from a completeness map alone. Avoid asserting a mechanism without a defensible study design and evidence.

## Recommended workflow

1. **Clarify scope.** Determine the dataset, fields or bands, period, study area, expected observations, and the meaning of each sentinel or mask.
2. **Inspect metadata.** Check CRS, extent, resolution, schema, dtypes, NoData definitions, units, scale/offset, time coordinates, and data provenance.
3. **Define valid observations.** Write explicit rules for nulls, sentinels, valid ranges, quality masks, and eligible features or cells.
4. **Calculate completeness.** Report counts and rates with denominators, using the appropriate unit: feature, cell, band, site, date, or expected combination.
5. **Assess spatial and temporal patterns.** Map missingness, summarize it by meaningful zones or periods, and check for clustering or systematic gaps.
6. **Check data quality separately.** Report invalid geometries, invalid values, duplicates, and absent expected records separately from nulls.
7. **Validate results.** Cross-check counts, masks, totals, and spatial alignment. Confirm that the source data was not modified.
8. **Report limitations and deliverables.** Explain definitions, exclusions, assumptions, and what the results do and do not establish.

## Implementation guidance

### Inspect a vector dataset

Use GeoPandas for common vector formats. Read only what is needed for large datasets, and check the source schema and CRS before analysis.

```python
import geopandas as gpd

gdf = gpd.read_file("observations.gpkg", layer="samples")

print("Rows:", len(gdf))
print("CRS:", gdf.crs)
print("Geometry type:", gdf.geom_type.value_counts(dropna=False))
print(gdf.dtypes)
print(gdf.isna().sum().sort_values(ascending=False))
```

`DataFrame.isna()` detects standard null-like values; it does not identify arbitrary sentinel values or absent expected records.

### Assess vector attribute completeness

Use a field-specific denominator when not every row is eligible for a measurement. Treat sentinels only according to documented metadata or a clearly stated rule.

```python
import pandas as pd

field = "temperature"
eligible = gdf["eligible_for_temperature"].fillna(False).astype(bool)

values = gdf.loc[eligible, field]
sentinels = {-9999, -999}

is_sentinel = values.isin(sentinels)
is_null = values.isna()
is_missing = is_null | is_sentinel

denominator = int(eligible.sum())
missing_count = int(is_missing.sum())

result = {
    "field": field,
    "eligible_rows": denominator,
    "null_count": int(is_null.sum()),
    "sentinel_count": int(is_sentinel.sum()),
    "missing_count": missing_count,
    "missing_rate": missing_count / denominator if denominator else None,
}
```

If a sentinel is stored as text, normalize and test text representations explicitly. Avoid broad string substitutions that could accidentally classify legitimate values as missing.

For fields with a valid range, report out-of-range values separately before deciding whether they should count as unusable:

```python
numeric = pd.to_numeric(values, errors="coerce")
valid_range = numeric.between(-50, 60)  # Example only; use domain-specific limits.
```

`errors="coerce"` converts unparsable values to null-like values. Preserve a count of those conversion failures so that malformed values are not mistaken for originally missing values.

### Assess geometry separately

```python
geom = gdf.geometry

geometry_summary = {
    "null_geometry_count": int(geom.isna().sum()),
    "empty_geometry_count": int(geom.is_empty.fillna(False).sum()),
    "invalid_geometry_count": int((~geom.is_valid & geom.notna()).sum()),
}
```

Do not silently repair geometries during a missing-data assessment. If geometry repair is requested, preserve the original geometry, record the repair method, and report features that remain invalid. Some geometry operations require a projected CRS; choose one suitable for the study area and measurement.

### Assess raster completeness with masks

For rasters, prefer the dataset mask or band mask over comparing values to a presumed NoData number. A NoData number can be absent, vary by band, or overlap valid data. Rasterio masks use nonzero values for valid pixels.

```python
import rasterio
import numpy as np

with rasterio.open("surface.tif") as src:
    print("CRS:", src.crs)
    print("Shape:", src.height, src.width)
    print("Bands:", src.count)
    print("NoData metadata:", src.nodata)
    print("Transform:", src.transform)

    band = 1
    data = src.read(band, masked=True)
    valid = ~np.ma.getmaskarray(data)

    # Define an eligible area separately if a study-area mask is available.
    eligible = np.ones(valid.shape, dtype=bool)

    denominator = int(eligible.sum())
    missing_count = int((eligible & ~valid).sum())
    rate = missing_count / denominator if denominator else None
```

For rasters with an explicit study-area mask, set `eligible` to true only for cells in that area. Do not count cells outside the study area as missing. If the raster has an alpha band, per-band masks, or a quality mask, inspect those semantics and state which mask defines validity.

For multiband products, calculate completeness per band unless the intended analysis requires a joint-valid mask. A pixel may be valid in one band and missing in another.

### Assess expected observations and coverage gaps

A missing row cannot be detected by checking nulls in existing rows. If observations are expected at known sites and times, build the expected site–time set from an authoritative schedule or sampling design, then compare it with observed records.

```python
expected = pd.MultiIndex.from_product(
    [site_ids, dates],
    names=["site_id", "date"],
).to_frame(index=False)

observed_keys = observations[["site_id", "date"]].drop_duplicates()

coverage = expected.merge(
    observed_keys.assign(observed=True),
    on=["site_id", "date"],
    how="left",
)

coverage["observed"] = coverage["observed"].fillna(False)
```

Use the actual expected combinations when not every site is scheduled on every date; a Cartesian product may incorrectly label unscheduled observations as missing. Check duplicate observed keys before comparing coverage.

For spatial coverage, compare the dataset against an independently defined study area, grid, sampling frame, or expected feature set. Do not infer that a location is missing merely because it has no feature unless that location was expected to be represented.

### Summarize by region or time

For vectors, use a spatial join or an existing region identifier, then calculate counts and rates per group. Confirm that the join CRS is consistent and that boundary rules do not duplicate observations unexpectedly.

```python
# Assumes `region_id` is already assigned or created by a spatial join.
summary = (
    gdf.assign(
        field_missing=gdf["temperature"].isna()
    )
    .groupby("region_id", dropna=False)
    .agg(
        records=("temperature", "size"),
        missing=("field_missing", "sum"),
    )
)

summary["missing_rate"] = summary["missing"] / summary["records"]
```

For raster zones, use the same eligibility and validity rules as the overall calculation. Common tools include `rasterstats`, `xarray` group operations, or NumPy aggregation by a rasterized zone label. Confirm that the zone raster and data raster have matching CRS, transform, resolution, and alignment before combining them.

### Examine spatial patterns

Useful diagnostics include:

- Maps of missing features, missing raster cells, and missingness rate by region.
- Counts and rates by administrative area, sensor, source, date, elevation band, or other relevant covariates.
- Nearest-neighbor distance or coverage summaries when observations are spatial samples.
- Spatial autocorrelation tests on a missingness indicator when assumptions, spatial weights, and sample size are appropriate.

A spatial test should complement, not replace, descriptive maps and group summaries. Report the spatial weights, statistic, and significance procedure if testing. A significant pattern indicates spatial structure, not its cause.

## Choosing methods

| Question | Appropriate approach | Key caution |
|---|---|---|
| How complete is a vector field? | Null/sentinel count and rate among eligible rows | State the field-specific denominator |
| How many raster cells are valid? | Dataset mask or masked read within an eligibility mask | Do not count outside-study-area cells |
| Are observations absent entirely? | Compare observed keys or features to an expected set | Expected set must be authoritative |
| Does missingness differ by region or time? | Grouped counts and rates, with maps | Group sizes and eligibility may differ |
| Is missingness spatially clustered? | Map and, if suitable, spatial autocorrelation diagnostics | Do not infer causation or mechanism |
| Can values be imputed? | Separate modeling step based on purpose and assumptions | Do not impute during assessment |

## Imputation and remediation boundaries

If remediation is requested, first deliver or preserve the missingness assessment. Choose a method appropriate to the data-generating process and analysis goal:

- **No fill / retain missingness:** often best for quality reporting and when missingness itself is informative.
- **Domain-informed replacement:** suitable only when a documented rule justifies a value.
- **Temporal interpolation:** potentially appropriate for continuous time series with plausible temporal continuity; report gaps and limits.
- **Spatial interpolation:** requires an appropriate spatial process, sufficient observations, and diagnostics; it is not justified solely by geographic proximity.
- **Model-based imputation:** document predictors, training data, assumptions, uncertainty, and validation strategy.

Do not use zero as a universal replacement. Do not fill categorical data with a numeric interpolation method. Do not interpolate across barriers, long time gaps, or distinct populations without justification. Preserve original values and create a separate imputed field or product with provenance and, where possible, an imputation flag.

## Common errors to avoid

- Treating `0`, an empty string, or a plausible value as missing without documentation.
- Counting every raster cell in the rectangular extent, including cells outside the study area.
- Using `data == src.nodata` as the only raster validity test.
- Treating missing records as equivalent to null attributes in present records.
- Comparing datasets with different CRS, resolutions, transforms, time conventions, or eligibility rules.
- Calculating rates from inconsistent denominators across fields or regions.
- Treating invalid geometry, invalid measurements, and missing values as one category.
- Silently converting parse failures, sentinels, or out-of-range values into nulls.
- Reporting a global rate without mapping or checking group-level patterns.
- Claiming MCAR, MAR, or MNAR from descriptive summaries alone.
- Modifying, repairing, filling, or dropping source data without an explicit request.
- Interpreting correlation between missingness and a covariate as proof of a missingness mechanism.

## Verification and quality checks

Before accepting results, verify the following:

1. **Definitions:** Missing values, sentinels, valid ranges, exclusions, and eligibility rules are explicit.
2. **Denominator:** The denominator matches the question and excludes only justified ineligible units.
3. **Counts:** `missing_count <= denominator`; rates are between 0 and 1 when defined.
4. **Reconciliation:** Valid plus missing (and any separately classified invalid or excluded units) reconciles to the eligible total.
5. **Raster masks:** Inspect NoData metadata, band masks, and sample pixels; confirm mask polarity and study-area alignment.
6. **Vector counts:** Compare row counts before and after joins, filters, and duplicate handling.
7. **Spatial alignment:** Confirm CRS, bounds, resolution, transform, and zone/grid alignment before spatial summaries.
8. **Independent spot checks:** Inspect representative missing and valid records or pixels, including edges and known problem areas.
9. **Reproducibility:** Record input paths or identifiers, software versions where relevant, parameters, and processing rules.
10. **Non-destructive behavior:** Confirm the source files and original columns or bands were not changed by assessment code.

## Expected outputs

A useful assessment typically includes:

- A concise definition of missingness and eligibility.
- Counts and rates by field, band, region, period, or expected observation unit.
- Separate counts for nulls, sentinels, invalid values, invalid geometries, and absent expected observations where applicable.
- A map or spatial summary showing where gaps occur.
- A table or machine-readable report with denominators and exclusions.
- A statement of assumptions, limitations, and whether the data is suitable for the intended analysis.
- Any suggested remediation as a separate, explicitly labeled next step.

## Reporting template

> **Scope:** [dataset, layer/band, field, time period, study area]  
> **Definition:** [nulls, sentinels, masks, invalid-value rules]  
> **Eligible units:** [denominator and exclusions]  
> **Results:** [missing count and rate; separate invalid or absent-observation counts]  
> **Pattern:** [regional, spatial, temporal, or source-related findings]  
> **Validation:** [reconciliation, alignment, and spot checks performed]  
> **Limitations:** [expected-coverage uncertainty, mask semantics, unresolved assumptions]  
> **Next step:** [none, additional investigation, or separately requested remediation]