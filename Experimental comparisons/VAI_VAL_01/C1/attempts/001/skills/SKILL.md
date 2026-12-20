---
name: python-environmental-socioeconomic-gis
description: Reusable guidance for Python GIS workflows that combine environmental and socioeconomic data, including data preparation, spatial analysis, uncertainty, implementation, and verification.
---

# Python GIS for Environmental and Socioeconomic Analysis

## Purpose

Use this skill to plan, implement, review, and explain reproducible Python GIS analyses involving data such as:

- Census, population, income, health, housing, and service-access indicators
- Land cover, elevation, climate, vegetation, water, hazards, and pollution
- Administrative boundaries, parcels, infrastructure, and transport networks
- Raster, vector, tabular, and gridded scientific datasets

The goal is not merely to produce a map. A sound workflow establishes that inputs are appropriate, spatial operations match the question, assumptions are explicit, outputs are reproducible, and results have been checked.

---

## 1. Start by defining the analysis

Before loading data, clarify:

1. **Question and decision:** What is being measured, for whom, and at what spatial and temporal scale?
2. **Unit of analysis:** A point, raster cell, census area, watershed, facility, route, or other feature?
3. **Measure:** Count, rate, area, mean, exposure, distance, accessibility, change, or model estimate?
4. **Geographic scope:** Study boundary, buffer, network catchment, or full data extent?
5. **Time period:** Do inputs refer to compatible dates, seasons, and reference periods?
6. **Required resolution:** What is the finest scale justified by the input data and decision?
7. **Interpretation:** Is the result descriptive, predictive, or intended to support a causal claim?

Write down these choices. They determine the appropriate data, operations, and validation tests.

### Analysis design checklist

- Distinguish **measurement** from **interpretation**.
- Do not imply causality from a spatial correlation or overlay alone.
- Identify the population, environmental process, or assets represented by each layer.
- Decide how missing values, boundary overlaps, and partial coverage will be handled.
- Document the analysis scale and any aggregation, resampling, or interpolation.
- Consider whether sensitive locations or small-population statistics require privacy protection.

---

## 2. Core spatial concepts

### Coordinate reference systems

A coordinate reference system (CRS) defines how coordinates relate to locations on Earth.

- Geographic CRSs, commonly longitude and latitude, use angular units. They are generally unsuitable for planar distance, buffer, or area calculations.
- Projected CRSs use linear units. Choose a suitable projection for the study area and operation.
- For area comparisons across large or distant regions, use an appropriate equal-area CRS.
- For local distance work, use a projection with low distortion over the study area. Do not assume that a familiar CRS is appropriate everywhere.
- A CRS transformation changes coordinate values. Assigning or setting a CRS only declares what existing coordinates mean.

### Spatial scale and resolution

- **Spatial resolution** is the cell size or positional detail represented by data.
- **Scale of analysis** is the level at which results are summarized or interpreted.
- A fine-resolution output does not make coarse or uncertain source data more precise.
- Results can change when boundaries, grid sizes, or aggregation units change. This is the **modifiable areal unit problem (MAUP)**.
- Do not interpret area-level statistics as properties of every person or location within the area. This is the **ecological fallacy**.

### Vector and raster data

- **Vector:** Points, lines, and polygons with attributes. Common formats include GeoPackage, GeoJSON, and Parquet/GeoParquet.
- **Raster:** A regular grid whose cells store values. Common formats include GeoTIFF, Cloud Optimized GeoTIFF, NetCDF, and Zarr.
- **Tabular data:** Join to spatial features using stable identifiers, not row order or display names.
- **Gridded data:** Check grid alignment, resolution, transform, CRS, time coordinates, units, and nodata semantics before combining layers.

---

## 3. Recommended Python environment

Use a managed environment and record versions. Common libraries include:

- `geopandas`, `shapely`, `pyproj`: vector operations and CRS handling
- `rasterio`, `rioxarray`, `xarray`: raster and multidimensional data
- `numpy`, `pandas`, `scipy`: arrays, tables, and numerical methods
- `rasterstats` or explicit raster masks: zonal summaries
- `networkx`, `osmnx`: graph and transport-network analysis
- `scikit-learn`: modeling and validation
- `libpysal`, `esda`, `spreg`: spatial weights, spatial statistics, and regression
- `matplotlib`, `seaborn`, `contextily`: visualization
- `pytest`: automated tests

Install compatible geospatial dependencies through a tested environment manager, such as conda-forge, or use a verified container. Geospatial packages depend on compiled libraries; avoid mixing incompatible binary sources.

```python
import geopandas as gpd
import pandas as pd
import numpy as np
import rasterio
import pyproj

print("GeoPandas:", gpd.__version__)
print("Pandas:", pd.__version__)
print("Rasterio:", rasterio.__version__)
print("PROJ:", pyproj.proj_version_str)
```

---

## 4. A reliable end-to-end workflow

### Step 1: Inventory and inspect inputs

For every input, record:

- Source, download date, license, and contact or citation
- Geographic coverage and intended use
- CRS, units, spatial resolution, and temporal coverage
- Attribute definitions, denominators, and missing-value codes
- Accuracy, scale, collection method, and known limitations
- Whether values are observed, modeled, interpolated, or estimated

Inspect the data before analysis:

```python
gdf = gpd.read_file("input.gpkg")

print(gdf.shape)
print(gdf.crs)
print(gdf.dtypes)
print(gdf.is_valid.value_counts(dropna=False))
print(gdf.head())
```

For rasters, inspect metadata before reading the full array:

```python
with rasterio.open("input.tif") as src:
    print(src.crs, src.bounds, src.res, src.nodata, src.count, src.dtypes)
```

### Step 2: Clean and standardize

- Use stable, unique identifiers.
- Standardize field names, types, units, and missing values.
- Validate geometries and investigate repairs.
- Check for duplicate features, overlapping areas, gaps, and unexpected multipart geometries.
- Preserve original identifiers and source fields.
- Do not silently replace missing values with zero. Zero means a measured absence; missing means unknown or unavailable.

### Step 3: Define the spatial frame and CRS

- Establish the study area and any required buffer or contextual extent.
- Choose an analysis CRS appropriate to the intended operation.
- Reproject vectors using `.to_crs(...)`.
- For raster workflows, use a consistent target grid when cell-by-cell comparison is required. Match CRS, transform, resolution, dimensions, and alignment.
- Keep the original source data unchanged.

### Step 4: Perform the operation that matches the question

Choose a method based on what the result is intended to mean. See Section 5.

### Step 5: Inspect outputs and uncertainty

- Check counts, ranges, units, coverage, and geometry validity.
- Compare selected results to source data or an independent calculation.
- Assess sensitivity to boundary rules, resolution, thresholds, weights, and missing data.
- Identify uncertainty and limitations in the output metadata and interpretation.

### Step 6: Export reproducibly

- Prefer GeoPackage for general vector delivery and GeoTIFF for single-band raster output.
- Include a CSV or metadata document when attribute definitions need more space.
- Avoid destructive overwrites of source data.
- Record processing parameters, software versions, and source references.

---

## 5. Common analysis methods and when to use them

### 5.1 Spatial joins and point-in-polygon assignment

**Use when:** Assigning points to administrative areas, finding facilities within zones, or attaching polygon attributes to locations.

**Choose the predicate deliberately:**

- `within`: point lies strictly inside polygon; boundary points may not match.
- `intersects`: includes boundary contact; a point on a shared boundary may match multiple polygons.
- For ambiguous boundary points, define and document a deterministic tie-break rule.

```python
# Ensure both layers use the same CRS first.
points = points.to_crs(polygons.crs)

joined = gpd.sjoin(
    points,
    polygons[["area_id", "geometry"]],
    how="left",
    predicate="within",
)
```

**Check:** Count unmatched points, points matching multiple polygons, and boundary cases. Confirm the join did not duplicate records unexpectedly.

---

### 5.2 Area and population summaries

**Use when:** Calculating land-cover composition, population affected, or other totals by zone.

- Calculate area in an appropriate projected CRS, preferably equal-area when comparison accuracy matters.
- For extensive quantities such as counts, use a defensible allocation method when source zones do not align with target zones.
- For rates, do not average rates without considering denominators. Aggregate numerator and denominator separately, then calculate the rate.
- Do not assume population is uniformly distributed within polygons unless that is an explicit, justified approximation.
- For areal interpolation, consider dasymetric weighting using ancillary data such as residential land or building footprints. Document assumptions and uncertainty.

Formula for an aggregated rate:

\[
R = \frac{\sum_i N_i}{\sum_i D_i}
\]

where \(N_i\) is the numerator and \(D_i\) is the relevant denominator. This is generally preferable to an unweighted mean of area-level rates.

**Check:** Compare totals before and after aggregation. Explain any difference caused by partial overlaps, exclusions, or allocation.

---

### 5.3 Raster zonal statistics

**Use when:** Summarizing raster values within polygons, such as mean temperature, vegetation, elevation, or hazard intensity.

Possible statistics include mean, median, sum, minimum, maximum, standard deviation, and valid-cell count. Select a statistic that matches the variable:

- Mean or median for continuous measures
- Sum only when cells represent additive quantities and the cell-area interpretation is correct
- Categorical proportions or class counts for land-cover classes
- Quantiles for skewed distributions or exposure thresholds

Important decisions:

- Whether to include cells by cell center, any overlap, or fractional area
- Whether to weight cells by area, population, or another exposure measure
- How to treat nodata and partially covered cells
- Whether the raster is an intensive measure (e.g., temperature) or extensive measure (e.g., total count)

Do not apply a simple sum to cell density unless it is converted to cell totals consistently. For geographic grids, cell area varies with latitude; use an appropriate equal-area grid or cell-area weighting where needed.

**Check:** Report valid-cell counts or covered area for each zone. A zonal mean based on a few valid pixels should not be treated as equivalent to one with complete coverage.

---

### 5.4 Raster resampling and alignment

**Use when:** Combining rasters, extracting pixelwise differences, or aggregating to a common grid.

- Use nearest-neighbor resampling for class labels and categorical codes.
- Use bilinear or cubic resampling cautiously for continuous variables when a smoothed estimate is acceptable.
- For counts, totals, or conservation-sensitive measures, use methods that preserve totals or aggregate cells appropriately.
- Reprojection and resampling can alter values. Preserve source data and record the target grid and resampling method.
- A matching CRS alone does not ensure two rasters are aligned.

**Check:** Compare source and output extents, transforms, dimensions, nodata, and summary statistics. Confirm whether the resampling method is valid for the variable.

---

### 5.5 Proximity, buffers, and accessibility

**Use when:** Measuring distance to hazards, services, facilities, or infrastructure.

- Use a suitable projected CRS for planar distances and buffers.
- Distinguish straight-line distance from network distance and travel time.
- A circular buffer represents geometric proximity, not necessarily practical access.
- Network accessibility may require routing, barriers, service capacity, travel mode, speed assumptions, and opening hours.
- Distance to the nearest facility does not account for demand, capacity, quality, or competing users.

**Check:** Inspect units and representative routes or distances. Test disconnected network components, snapped locations, one-way restrictions, and barriers.

---

### 5.6 Environmental exposure and overlay

**Use when:** Estimating people, buildings, or assets exposed to hazards or environmental conditions.

A sound exposure workflow typically:

1. Defines the hazard threshold and its source.
2. Identifies exposed receptors, such as population, homes, or infrastructure.
3. Uses compatible time periods and spatial resolution where possible.
4. Defines how partial overlap and population allocation are handled.
5. Reports both exposed totals and the relevant denominator.

Overlay area is not necessarily exposure. Exposure depends on where people or assets are located and may require population or building data. Do not equate hazard presence with risk: risk also depends on exposure, vulnerability, and capacity to respond.

**Check:** Compare exposed totals with the study-area totals. Test alternative thresholds and allocation assumptions.

---

### 5.7 Environmental or socioeconomic indices

**Use when:** Combining multiple indicators into a composite score, such as vulnerability, deprivation, or suitability.

Before combining indicators:

- Define the construct the index is intended to represent.
- Confirm directionality: whether larger values are better or worse.
- Standardize variables using a documented method (for example, z-scores, ranks, or bounded scaling).
- Handle skew, outliers, zero values, and missingness explicitly.
- Choose weights transparently. Equal weights are still a substantive choice.
- Avoid double-counting highly correlated indicators without a reason.
- Test whether rankings are robust to plausible alternative weights and normalization choices.

A weighted sum may be written as:

\[
I_j = \sum_{k=1}^{K} w_k z_{jk}
\]

where \(z_{jk}\) is the standardized indicator for area \(j\), and \(w_k\) is a documented weight. Ensure weights and indicator direction are consistent.

**Check:** Inspect indicator distributions, correlations, missingness, and component contributions. Compare rankings under alternative reasonable specifications. Avoid implying that an index is an objective measurement of a complex social condition.

---

### 5.8 Spatial statistics and regression

**Use when:** Testing patterns or relationships in spatial data.

- Examine distributions, outliers, missingness, and scale before selecting a model.
- Spatial autocorrelation can violate independence assumptions in conventional statistical models.
- Use spatially appropriate diagnostics and methods when justified; examples include global or local Moran’s I and spatial regression.
- Choose a spatial weights matrix based on the phenomenon and document contiguity, distance thresholds, or nearest-neighbor rules.
- Correct for multiple comparisons when interpreting many local statistics.
- Use appropriate validation, including spatial cross-validation where nearby observations could otherwise leak information between training and test data.
- Distinguish statistical association from causal inference. Confounding, selection, temporal ordering, and measurement error require explicit treatment.

**Check:** Review model diagnostics, residual spatial structure, sensitivity to weights and scale, and out-of-sample performance where relevant. Report uncertainty, not only point estimates or p-values.

---

### 5.9 Interpolation

**Use when:** Estimating a continuous surface from sampled locations.

Methods include nearest neighbor, inverse-distance weighting, splines, and kriging. Select based on the sampling design, variable, spatial process, and intended use.

- Interpolation estimates values between observations; it does not create new measurements.
- Account for barriers, terrain, directional effects, and sampling bias where relevant.
- Avoid extrapolating far beyond sampled areas without explicit justification.
- Use spatially held-out observations or cross-validation for performance assessment.
- Report prediction uncertainty when the method supports it.

**Check:** Map prediction errors and uncertainty; test for spatially patterned residuals and poor coverage near edges.

---

## 6. Implementation patterns

### Safe CRS transformation and geometry checks

```python
import geopandas as gpd

zones = gpd.read_file("zones.gpkg")

if zones.crs is None:
    raise ValueError("Input zones have no CRS. Determine it from authoritative metadata.")

# Select an appropriate projected CRS for the study area and operation.
analysis_crs = "EPSG:XXXX"  # Replace only after checking suitability.

zones = zones.to_crs(analysis_crs)

invalid = ~zones.geometry.is_valid
print("Invalid geometries:", int(invalid.sum()))

# Repair only after inspecting the issue and recording the repair method.
if invalid.any():
    zones.loc[invalid, "geometry"] = zones.loc[invalid, "geometry"].make_valid()
```

Do not guess the missing CRS. If a CRS is absent or incorrect, establish the coordinate reference from source documentation or authoritative control data before transforming.

### Attribute join with explicit checks

```python
key = "area_id"

if polygons[key].isna().any() or table[key].isna().any():
    raise ValueError("Join key contains missing values.")

if table[key].duplicated().any():
    raise ValueError("Expected one table record per area_id.")

result = polygons.merge(table, on=key, how="left", validate="one_to_one")

unmatched = result["indicator"].isna().sum()
print("Areas without a matched indicator:", unmatched)
```

For legitimate one-to-many or many-to-one joins, set `validate` to the expected relationship and inspect resulting row counts.

### Reproducible project layout

A useful layout is:

```text
project/
  README.md
  environment.yml or requirements.txt
  config/
  data/
    raw/
    processed/
  notebooks/
  src/
  outputs/
    tables/
    vectors/
    rasters/
    figures/
  metadata/
```

Keep raw data immutable. Separate input, intermediate, and final products. Store parameters in configuration files when a workflow must be rerun for different areas or dates.

---

## 7. Common errors and how to prevent them

### CRS and measurement errors

- **Calculating degrees as meters:** Reproject to a suitable projected CRS before planar distance or area calculations.
- **Using the wrong CRS label:** Setting a CRS is not a reprojection. Verify the coordinates and source metadata.
- **Using one projection for an unsuitable extent:** Select a projection based on geography and the measurement.
- **Comparing incompatible grids:** Align rasters by CRS, transform, resolution, extent, and pixel origin.

### Data and join errors

- **Joining by row order or names:** Join using stable identifiers and validate cardinality.
- **Unintended duplicated records:** Check row counts, key uniqueness, and spatial join match multiplicity.
- **Treating missing as zero:** Preserve and explain missingness.
- **Mixing time periods:** Verify dates, reference periods, and seasonal definitions.
- **Ignoring units or denominators:** Record units and calculate rates from compatible numerators and denominators.

### Spatial interpretation errors

- **Assuming polygon averages describe every resident:** State the aggregation scale and ecological limitations.
- **Treating straight-line proximity as access:** Use network-based travel measures when the question is about practical access.
- **Interpreting overlay as exposure or risk:** Incorporate receptors and vulnerability as appropriate.
- **Making causal claims from correlation:** Use a defensible causal design and assumptions.
- **Overstating precision:** Match the precision of results to input quality and resolution.

### Raster errors

- **Summing a density surface as if it were counts:** Convert to cell totals with correct units and cell area.
- **Using bilinear interpolation on category codes:** Use nearest-neighbor for categorical values.
- **Ignoring nodata:** Distinguish nodata from zero and report coverage.
- **Ignoring partial cells at zone edges:** Document the inclusion rule or use fractional weighting when needed.
- **Averaging geographic-grid cells equally:** Account for varying cell areas when relevant.

### Reporting errors

- **Showing a map without a method or source:** Include units, time period, source, CRS or scale as relevant, and processing notes.
- **Using misleading class breaks:** Document classification and inspect how breaks affect the story.
- **Reporting only rankings or significance:** Include magnitudes, uncertainty, denominators, and limitations.

---

## 8. Verification and quality assurance

A result should pass checks at multiple levels.

### Input checks

- CRS is present and plausible.
- Geometry types, extents, and feature counts are expected.
- Raster dimensions, resolution, transform, bands, nodata, and units are understood.
- Join keys and temporal coverage are compatible.
- Values fall within plausible ranges.

### Operation checks

- CRS transformations are applied rather than merely declared.
- Spatial predicates match the intended boundary rule.
- Joins preserve expected record counts.
- Aggregation totals are reconciled.
- Resampling preserves the intended meaning of the variable.
- Nodata handling is explicit.
- Each operation is reproducible from recorded parameters.

### Output checks

- Output schema, CRS, geometry validity, and units are correct.
- Totals and rates are plausible and traceable to inputs.
- Coverage and unmatched-feature counts are reported.
- Maps are checked against known locations and boundaries.
- Results are compared with an independent source, manual sample, or alternative implementation when feasible.
- Sensitivity analysis shows whether conclusions change under reasonable alternative choices.

### Useful automated assertions

```python
assert result.crs is not None
assert result["area_id"].is_unique
assert result.geometry.notna().all()
assert result.geometry.is_valid.all()

# Example: verify a rate is within a known valid range.
assert result["rate"].dropna().between(0, 100).all()
```

Assertions should reflect the data’s actual domain. Do not use arbitrary range checks without understanding units and definitions.

### Manual spot checks

Select a small set of representative locations or zones, including:

- Study-area edges
- Areas with nodata or unusual values
- Boundary cases
- High and low results
- Locations with known source values

Trace each result back to its source data and independently confirm the spatial assignment or calculation.

---

## 9. Documentation and communication

For every deliverable, document:

- Question and unit of analysis
- Input sources, dates, licenses, and versions
- CRS and analysis extent
- Methods, predicates, thresholds, weights, and resampling rules
- Treatment of missing values, boundaries, and partial coverage
- Validation checks and their outcomes
- Known limitations and uncertainty
- Output format, schema, units, and intended interpretation

Use precise language. Prefer “estimated population within the mapped hazard extent, using the stated allocation method” over “people at risk” unless the analysis actually measures risk. Describe a composite score as an index with specified components and weights, not as a direct measurement of a complex social concept.

---

## 10. Decision guide

| Analysis question | Typical approach | Key cautions |
|---|---|---|
| Which area contains each point? | Spatial join | Boundary points and multiple matches |
| How much land cover occurs in each zone? | Raster or vector area summary | CRS, class definitions, partial coverage |
| How many people are in a hazard area? | Population overlay or areal allocation | Population distribution, time period, partial cells |
| How close are residents to services? | Network accessibility | Mode, barriers, capacity, network quality |
| Where are values spatially clustered? | Spatial statistics | Weight matrix, multiple testing, scale |
| What is the value between samples? | Interpolation | Sampling bias, extrapolation, uncertainty |
| How do several indicators combine? | Transparent composite index | Normalization, direction, weights, double-counting |
| Are environmental conditions associated with outcomes? | Statistical model with spatial diagnostics | Confounding, spatial dependence, ecological inference |

When the method is unclear, first determine what the output should represent. Choose the simplest method that answers that question without violating the data’s measurement scale or assumptions.