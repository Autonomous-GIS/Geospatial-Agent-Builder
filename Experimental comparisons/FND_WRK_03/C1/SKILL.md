# Python GIS Skill: Spatial Aggregation and Reconciliation

## Purpose

Use this skill to aggregate spatial data, transfer measurements between geographic units, and reconcile results across datasets or boundary systems. The goal is to produce results that are:

- **Geographically defensible:** the method matches the spatial meaning of the data.
- **Statistically appropriate:** extensive and intensive variables are treated correctly.
- **Reproducible:** inputs, transformations, assumptions, and parameters are recorded.
- **Verifiable:** geometry, totals, and allocations are checked with explicit tests.

This skill applies to vector and raster data using Python tools such as GeoPandas, Shapely, pyproj, pandas, Rasterio, and xarray.

---

## 1. Core concepts

### Spatial aggregation

Spatial aggregation assigns observations or measurements to larger, different, or otherwise defined spatial units, then summarizes them. Examples include:

- Counting points within polygons.
- Summing population from small areas into larger areas.
- Calculating average values for administrative regions.
- Summarizing raster cells by polygon.

### Spatial reconciliation

Spatial reconciliation aligns data that use different geographies, vintages, scales, or spatial supports. It may involve:

- Reallocating values from source polygons to target polygons.
- Aligning a time series when boundaries change.
- Comparing results produced using different boundary definitions.
- Reconciling spatial allocations to preserve a known total.

Reconciliation is not merely a geometry operation. It requires deciding what a measurement represents and which allocation assumptions are acceptable.

### Spatial support

The **spatial support** is the geographic unit to which a measurement refers. A value attached to a polygon may represent:

- A count of people or events located inside it.
- An average measured across it.
- A rate with a defined numerator and denominator.
- A measurement assigned to the polygon despite being observed at a point or over a surface.

Do not assume that a polygon-attached value is uniformly distributed across the polygon.

### Extensive and intensive variables

| Variable type | Examples | Appropriate treatment |
|---|---|---|
| Extensive | population, households, incidents, total emissions | Can be allocated in parts; parts should sum to the original total |
| Intensive | density, mean income, average temperature, rate | Generally must be recomputed from the underlying numerator and denominator, or combined using valid weights |
| Categorical | land-use class, dominant type | Use a documented rule such as majority area, point location, or priority |
| Proportion or rate | unemployment rate, percentage of land cover | Aggregate numerator and denominator separately, then recompute |

Never sum rates, percentages, averages, or densities unless that operation is meaningful for the specific measure.

---

## 2. Select a method based on the data

Choose the method that represents how the observation was generated or where the measured quantity is located. Prefer direct observations or fine-grained source data over coarse polygon interpolation.

### Common methods

#### Point-in-polygon assignment

Assign each point to a polygon, then count or summarize assigned points.

**Use when:** observations have point coordinates and polygon membership is the desired definition.

**Watch for:** points on boundaries, overlapping polygons, coordinate errors, and points outside the coverage area. Define a tie-breaking rule for boundary points.

#### Area-weighted interpolation

Allocate a source polygon’s extensive value to target polygons in proportion to the area of overlap.

For source polygon \(i\) and target polygon \(j\):

\[
w_{ij} = \frac{\operatorname{area}(S_i \cap T_j)}
                 {\operatorname{area}(S_i)}
\]

\[
\hat{x}_j = \sum_i x_i w_{ij}
\]

where \(x_i\) is the extensive source value and \(\hat{x}_j\) is its allocation to target \(j\).

**Use when:** the quantity is plausibly distributed uniformly across each source polygon, or no better distribution data exists.

**Avoid or qualify when:** population, activity, or land use is strongly concentrated within polygons. Area weighting can allocate values to uninhabited water, parks, or industrial land.

#### Dasymetric or ancillary-weighted interpolation

Use an auxiliary surface or finer-grained data, such as residential land, building floor area, address points, or population grid cells, to estimate where values are distributed.

A generalized allocation is:

\[
w_{ij} = \frac{a_{ij}}{\sum_k a_{ik}}
\]

where \(a_{ij}\) is the ancillary weight within the source-target overlap.

**Use when:** the auxiliary data better reflects the spatial distribution of the variable.

**Assume:** the auxiliary weight is a reasonable proxy for the variable within each source polygon. Record the auxiliary dataset, date, resolution, and weighting rule.

#### Raster zonal aggregation

Summarize raster cells covered by each polygon, using a statistic such as sum, mean, minimum, or maximum.

**Use when:** the measurements are represented by a raster surface.

**Watch for:** cell alignment, NoData, pixel-area variation, boundary-cell rules, and whether the raster stores counts, densities, or per-cell values. The correct statistic depends on the raster’s units.

#### Nearest feature or nearest polygon

Assign each observation to the nearest eligible feature.

**Use when:** the domain defines assignment by proximity, such as matching service locations to facilities.

**Do not use as a silent fallback** for missing point-in-polygon matches. A nearest assignment changes the meaning of the data. Define a maximum distance and report unmatched observations.

#### Network-based assignment

Assign observations using network distance or travel time rather than straight-line distance.

**Use when:** access, service areas, or movement follows a road, transit, or other network.

**Assume:** the network is correctly connected, directed where necessary, and suitable for the travel mode. A planar distance operation is not a substitute for network routing.

---

## 3. Recommended workflow

### Step 1: Clarify the analytical question

Before processing, identify:

- What each row represents.
- Which variable is being aggregated.
- Whether it is extensive, intensive, categorical, or a rate.
- The source and target spatial units.
- Whether output totals must be conserved.
- The intended treatment of boundary cases, missing data, and uncovered areas.
- The required output geometry, CRS, precision, and reporting units.

If these are unclear, state assumptions and ask for clarification when the choice could materially change the result.

### Step 2: Inspect and validate inputs

For each dataset, inspect:

- CRS and coordinate units.
- Geometry type and geometry validity.
- Feature count, null geometries, duplicate identifiers, and duplicate geometries.
- Attribute types, null values, and duplicate records.
- Spatial extent and expected coverage.
- Whether identifiers are stable and unique.

Keep source identifiers intact. Create new output identifiers rather than overwriting them.

### Step 3: Use an appropriate CRS

- Do not measure areas or distances in longitude/latitude degrees.
- For area-based allocation, reproject to an equal-area CRS suitable for the study region.
- For distance operations, use a CRS with appropriate distance properties or use geodesic methods.
- For large or multi-zone regions, assess distortion and consider regional projections or geodesic area calculations.
- Reproject both datasets to the same CRS before overlay or spatial join.

Always record the CRS used for measurement. A CRS that is convenient for display is not necessarily suitable for area or distance calculations.

### Step 4: Prepare geometries and keys

- Remove or explicitly handle null and empty geometries.
- Check invalid polygons and repair only when necessary.
- Preserve original geometry or retain an audit copy if repair may change boundaries.
- Confirm identifiers are unique at the intended analytical level.
- Decide how to handle multipart features and duplicate overlaps.

Geometry repair can change topology or area. Record the repair method and compare feature counts, areas, and bounds before and after.

### Step 5: Apply the chosen allocation

Use the simplest defensible method. Keep the allocation weights or assignment table where possible so that the result can be audited and rerun.

### Step 6: Aggregate and reconcile

- Aggregate only the intended numeric fields.
- For rates and averages, aggregate numerators and denominators separately, then recompute.
- Compare allocated totals with source totals.
- Distinguish true uncovered area from gaps caused by mismatched boundaries or invalid data.
- Do not force totals to match by arbitrary scaling unless the scaling is justified and documented.

### Step 7: Verify and document

Run geometric, statistical, and semantic checks. Save or report:

- Input dataset identifiers and versions.
- CRS and any transformations.
- Allocation method and parameters.
- Geometry repair and boundary rules.
- Treatment of nulls, unmatched features, overlaps, and uncovered areas.
- Totals before and after allocation.
- Known limitations.

---

## 4. Python implementation patterns

### 4.1 Point-in-polygon counts

```python
import geopandas as gpd

points = gpd.read_file("observations.gpkg")
zones = gpd.read_file("zones.gpkg")

if points.crs is None or zones.crs is None:
    raise ValueError("Both datasets must have a known CRS.")

points = points.to_crs(zones.crs)

# 'within' excludes points exactly on polygon boundaries.
joined = gpd.sjoin(
    points,
    zones[["zone_id", "geometry"]],
    how="left",
    predicate="within",
)

# Check unmatched points before accepting the result.
unmatched = joined["zone_id"].isna()
print("Unmatched points:", int(unmatched.sum()))

counts = (
    joined.dropna(subset=["zone_id"])
          .groupby("zone_id")
          .size()
          .rename("point_count")
          .reset_index()
)

result = zones.merge(counts, on="zone_id", how="left")
result["point_count"] = result["point_count"].fillna(0).astype("int64")
```

A point exactly on a boundary may match no polygon under `within`, or may match more than one polygon under other predicates. Choose and document a boundary rule; do not assume that a spatial join resolves ambiguity correctly. If each point must have exactly one assignment, detect multiple matches and apply a defined rule, such as a priority field, authoritative containing polygon, or deterministic nearest-feature rule.

### 4.2 Area-weighted allocation

This example allocates an extensive value from source polygons to target polygons. Use an equal-area CRS appropriate to the study area.

```python
import geopandas as gpd
import pandas as pd

value_col = "population"
source_id = "source_id"
target_id = "target_id"

source = gpd.read_file("source.gpkg")
target = gpd.read_file("target.gpkg")

if source.crs is None or target.crs is None:
    raise ValueError("Both datasets must have a known CRS.")

# Replace with a suitable equal-area CRS for the study region.
analysis_crs = "EPSG:6933"

source = source.to_crs(analysis_crs)
target = target.to_crs(analysis_crs)

if source[source_id].duplicated().any():
    raise ValueError("Source IDs are not unique.")
if target[target_id].duplicated().any():
    raise ValueError("Target IDs are not unique.")

# For production work, check validity and repair if required.
source = source.loc[source.geometry.notna() & ~source.geometry.is_empty].copy()
target = target.loc[target.geometry.notna() & ~target.geometry.is_empty].copy()

source["source_area"] = source.geometry.area
if (source["source_area"] <= 0).any():
    raise ValueError("Source contains zero- or negative-area geometries.")

# Intersect source and target polygons.
pieces = gpd.overlay(
    source[[source_id, value_col, "source_area", "geometry"]],
    target[[target_id, "geometry"]],
    how="intersection",
    keep_geom_type=True,
)

pieces["overlap_area"] = pieces.geometry.area
pieces["weight"] = pieces["overlap_area"] / pieces["source_area"]
pieces["allocated_value"] = pieces[value_col] * pieces["weight"]

allocated = (
    pieces.groupby(target_id, as_index=False)["allocated_value"]
          .sum()
          .rename(columns={"allocated_value": "allocated_population"})
)

result = target.merge(allocated, on=target_id, how="left")
result["allocated_population"] = result["allocated_population"].fillna(0)
```

This basic method assumes that each source value is uniformly distributed across its source polygon and that source and target coverage do not create unintended duplicate allocations. Inspect overlap coverage and source allocation weights before using the output.

### 4.3 Reconciliation diagnostics for area weighting

```python
# Total weight assigned from each source polygon.
weight_check = pieces.groupby(source_id)["weight"].sum()

# A source total near 1 means its area was fully covered by target polygons.
# Below 1 may indicate gaps, mismatched extents, or intentional exclusions.
# Above 1 may indicate overlapping target polygons or double counting.
print(weight_check.describe())

source_values = source.set_index(source_id)[value_col]
allocated_by_source = (
    pieces.groupby(source_id)["allocated_value"].sum()
    .reindex(source_values.index, fill_value=0)
)

diagnostics = pd.DataFrame({
    "source_value": source_values,
    "allocated_value": allocated_by_source,
})
diagnostics["difference"] = (
    diagnostics["allocated_value"] - diagnostics["source_value"]
)
```

Interpret weight sums in light of the intended coverage. Do not automatically normalize weights to one: normalization reallocates values from uncovered portions and can conceal boundary gaps.

---

## 5. Reconciliation rules and formulas

### Extensive totals

For an extensive source value \(x_i\), allocations to target units should satisfy:

\[
\sum_j \hat{x}_{ij} = x_i
\]

when the target geography fully covers the source and the allocation method is intended to preserve totals.

For incomplete coverage, report the unallocated share:

\[
u_i = 1 - \sum_j w_{ij}
\]

Do not treat missing coverage as zero unless zero is substantively correct.

### Rates and ratios

For a rate defined as \(r = n/d\), aggregate the numerator and denominator first:

\[
r_j = \frac{\sum_i n_{ij}}{\sum_i d_{ij}}
\]

Do not average rates unless the weighting scheme is justified. A population-weighted unemployment rate, for example, may require different weights than an unweighted mean of area-level rates.

### Means

A mean should be recomputed from its underlying observations or sufficient statistics. If only group means and group counts are available, a weighted mean can be calculated as:

\[
\bar{x} = \frac{\sum_i n_i \bar{x}_i}{\sum_i n_i}
\]

This is valid only when \(n_i\) is the correct count of observations represented by each mean.

### Multiple geographies or vintages

When boundaries change over time:

1. Identify a common geography or construct a crosswalk.
2. Select a method suited to the variable and available auxiliary data.
3. Allocate each vintage independently using the same documented assumptions where possible.
4. Compare coverage and allocation weights across vintages.
5. Preserve original values and report converted values separately.

A crosswalk is an estimate, not a recovery of unknown subarea values. Quantify or describe the uncertainty where feasible.

---

## 6. Common errors and how to prevent them

### Using geographic degrees for area or distance

**Problem:** Areas and distances are distorted or expressed in unsuitable units.

**Prevention:** Reproject to a suitable projected CRS before planar measurement; use equal-area projections for area-based allocation.

### Summing an intensive value

**Problem:** Sums of densities, percentages, or rates are usually meaningless.

**Prevention:** Aggregate the underlying quantities and recompute the statistic.

### Assuming every join is one-to-one

**Problem:** One point may match multiple overlapping polygons; polygons may overlap; duplicates can inflate totals.

**Prevention:** Inspect match counts, validate polygon coverage, and define tie-breaking rules.

### Treating geometric overlap as evidence of uniform population

**Problem:** Area weighting may place people or activity in areas where none exist.

**Prevention:** Use finer-resolution observations or dasymetric weights when available, and clearly label area-weighted results as estimates.

### Normalizing allocation weights without explanation

**Problem:** Artificially forces totals to match and can hide uncovered areas or overlaps.

**Prevention:** First diagnose gaps and overlaps. Normalize only if the method explicitly requires conditional redistribution within a defined coverage, and report the effect.

### Repairing geometry without auditing the change

**Problem:** Geometry repair can alter area, boundaries, or multipart structure.

**Prevention:** Record the repair operation and compare geometry counts, types, areas, and total coverage before and after.

### Ignoring NoData and null values

**Problem:** Missing values may be mistaken for zero, or omitted values may change denominators.

**Prevention:** Define the meaning of missingness and report how it is handled. Distinguish “no observation” from “observed zero.”

### Using overlays on unaligned or overly detailed data without planning

**Problem:** Large intersections can be slow, memory-intensive, or produce many sliver features.

**Prevention:** Reproject once, restrict inputs to the study extent, use spatial indexes, select only necessary columns, process in chunks when appropriate, and use the appropriate precision strategy. Avoid premature geometry simplification that changes area or topology.

### Confusing cell values with cell densities in raster summaries

**Problem:** Summed raster values may be invalid if cells store densities, rates, or normalized indices.

**Prevention:** Check units and cell interpretation. Convert densities to cell totals using cell area when appropriate and account for variable cell area in geographic grids.

---

## 7. Verification and quality assurance

A result should not be considered complete until it passes checks appropriate to the method.

### Geometry and CRS checks

- Both inputs have known CRS values.
- Inputs were transformed to a shared CRS before spatial operations.
- Area and distance calculations use appropriate units and projections.
- Output geometries are non-null, non-empty, and valid to the required level.
- Output bounds and feature counts are plausible.
- Geometry changes caused by repair or precision operations are documented.

### Join and coverage checks

- Count observations with no match and multiple matches.
- Confirm that target polygons cover the expected study area.
- Check whether target polygons overlap when they are expected to form a partition.
- Identify source and target features with no intersection.
- Inspect boundary cases and sliver intersections.

### Numeric checks

- Compare totals before and after allocation.
- Check per-source allocation weight sums.
- Confirm that extensive values are not unintentionally duplicated or lost.
- Check that rates are recomputed from numerators and denominators.
- Inspect minimums, maximums, nulls, negative values, and outliers.
- Compare area totals where partitioning is expected.

### Semantic checks

Ask whether the result makes sense for the phenomenon:

- Are allocated values located in plausible places?
- Are unusually high or low target values explainable?
- Does the allocation method match how the source measurement was produced?
- Are apparent changes caused by the data or only by boundary changes?

### Independent spot checks

- Select several source features and manually verify their allocation.
- Compare a sample against a trusted dataset or known totals.
- Map the source, target, and allocated results to detect spatial artifacts.
- Test a simple known case, such as a polygon completely inside one target zone, where the expected allocation is unambiguous.

---

## 8. Expected outcomes

A successful aggregation or reconciliation should produce:

1. A target-level dataset with documented geometry and CRS.
2. Aggregated or allocated attributes with defined units and interpretation.
3. A clear accounting of unmatched, uncovered, or multiply matched features.
4. Conservation results or documented reasons totals do not conserve.
5. Reproducible processing steps and explicit assumptions.
6. Quality checks that reveal whether the method behaved as intended.

When allocation depends on assumptions—especially uniform area distribution—describe outputs as estimates rather than exact observations.

---

## 9. Operational guidance for the GIS agent

For each spatial aggregation or reconciliation task:

1. **Classify the variable** as extensive, intensive, categorical, or a rate.
2. **Identify the spatial support** and whether the data describe points, polygons, or a continuous surface.
3. **Choose the least assumptive method** supported by the data.
4. **State critical assumptions** before implementation when they could affect interpretation.
5. **Validate CRS, geometry, keys, and coverage** before joining or overlaying.
6. **Preserve an audit trail** of assignments, weights, and unmatched records.
7. **Run conservation and coverage checks** instead of relying on successful execution as proof of correctness.
8. **Report limitations and uncertainty** whenever values are estimated from coarse spatial units.

Do not silently convert missing observations to zero, assign unmatched observations to the nearest zone, normalize weights, or reinterpret an intensive measure as an extensive one. These decisions must be justified, parameterized, and reported.