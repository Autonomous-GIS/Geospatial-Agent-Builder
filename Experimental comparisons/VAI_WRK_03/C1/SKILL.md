---
name: hospital-capacity-gis
description: Methods and implementation guidance for building, mapping, and validating hospital capacity indicators with Python GIS tools.
---

# Hospital Capacity Indicators in Python GIS

## Purpose

Use this skill to design, calculate, map, and quality-check indicators of hospital capacity and geographic access. It covers facility-level measures, area-level supply rates, utilization indicators, and spatial accessibility methods.

Hospital capacity is not a single quantity. Choose an indicator that matches the question and document exactly what “capacity,” “population,” and “access” mean.

## When to use this skill

Apply it when asked to:

- Calculate hospital beds, staffed beds, or other capacity per population.
- Compare hospital supply across administrative areas.
- Estimate geographic access to hospital capacity.
- Identify underserved areas or potential capacity gaps.
- Calculate occupancy or other utilization indicators.
- Produce reproducible spatial analysis in Python.

Before calculating, establish the study period, geographic extent, population of interest, capacity definition, and intended interpretation.

## Core concepts

### Capacity measures

Distinguish among measures that may be reported simply as “beds”:

- **Licensed beds:** authorized maximum, which may not be operational.
- **Staffed beds:** beds that can be operated with available staff.
- **Available beds:** beds available at a defined time; highly time-sensitive.
- **Occupied beds:** beds in use at a defined time or over a stated period.
- **Other capacity:** for example, ICU beds, emergency department treatment spaces, or operating rooms.

Do not combine these measures without an explicit, defensible harmonization rule. Capacity also does not directly measure quality, service availability, staffing adequacy, or clinical suitability.

### Common indicators

1. **Capacity per population**

   \[
   \text{Capacity rate}_a =
   \frac{\text{capacity assigned to area }a}
        {\text{population of area }a}
   \times K
   \]

   where \(K\) is a scale factor, commonly 1,000 or 10,000. Report the measure and scale factor, such as “staffed beds per 10,000 residents.”

   This is useful for descriptive comparisons but does not indicate where residents actually receive care.

2. **Occupancy or utilization**

   \[
   \text{Occupancy} =
   \frac{\text{occupied beds}}
        {\text{available or staffed beds}}
   \times 100
   \]

   Use numerator and denominator from compatible time periods and definitions. An average over a year is not directly comparable to a single-day snapshot.

3. **Nearest-facility distance or travel time**

   Measures the distance or time from a population location to the nearest qualifying facility. It describes proximity, not the capacity available to that population.

4. **Cumulative-opportunity access**

   Counts or sums capacity within a specified distance or travel-time threshold. It is easy to interpret but sensitive to the chosen threshold and does not account for competition among populations.

5. **Floating catchment area methods**

   These account for both capacity and demand within catchments. They are useful when residents may use multiple facilities and facilities serve populations from multiple areas.

## Choose the method to match the question

| Question | Suitable starting method | Key limitation |
|---|---|---|
| How many beds are located in each district? | Sum facility capacity by facility location | Does not represent residents’ access |
| How much capacity is available relative to each district’s population? | Capacity per population | Administrative boundaries may not reflect service areas |
| How far or how long is it to the nearest hospital? | Nearest-facility distance or network travel time | Ignores facility size and competition |
| How much capacity is reachable within a threshold? | Cumulative capacity within catchment | Threshold is a modeling choice |
| How does capacity compare with potential demand across overlapping service areas? | 2SFCA or enhanced 2SFCA | Depends on catchments, decay function, and demand assumptions |
| Are facilities operating near their reported capacity? | Occupancy/utilization | Sensitive to time period and bed definition |

Use more than one indicator when a single metric could be misleading. For example, pair beds per population with travel-time access.

## Data requirements and assumptions

Typical inputs include:

- Facility locations, preferably point coordinates or geocoded addresses.
- Facility identifiers and a rule for identifying duplicate records.
- A consistent capacity measure, such as staffed general beds.
- Population counts for a matching year and population definition.
- Administrative boundaries or population centroids/grid cells.
- A road network or travel-time surface if modeling travel access.
- Optional barriers, ferry routes, border restrictions, or service eligibility rules.

Document:

- Reference year or date for every input.
- Whether population is resident, daytime, age-specific, or otherwise defined.
- Whether facilities are public, private, inpatient, specialized, or all included.
- The geographic assignment rule for facilities.
- Distance metric, travel mode, catchment size, and decay function.
- Treatment of missing, closed, or zero-capacity facilities.

### Important assumptions

- A facility point represents the location of the service being measured.
- Capacity records are correctly attributed to facilities and are not duplicated.
- Population counts and capacity refer to compatible periods and populations.
- A facility’s reported capacity is potentially usable by the population included in the analysis.
- Travel distances or times are reasonable proxies for access under the selected model.

These assumptions may not hold. State limitations prominently, especially where referral patterns, insurance, service eligibility, staffing, or cross-border use are not modeled.

## Python implementation workflow

### 1. Inspect and prepare inputs

Common packages:

```python
import geopandas as gpd
import pandas as pd
import numpy as np
```

Read spatial data and inspect the important fields:

```python
facilities = gpd.read_file("hospitals.gpkg")
areas = gpd.read_file("admin_areas.gpkg")

print(facilities.columns)
print(areas.columns)
print(facilities.crs, areas.crs)
print(facilities.head())
```

Check for missing identifiers, coordinates, capacity, population, and geometry. Investigate duplicate facility records before summing capacity. A repeated facility identifier may represent duplicate records, separate departments, or legitimate sub-facilities; do not assume which without checking.

### 2. Validate and align coordinate systems

- Keep an appropriate geographic CRS, often EPSG:4326, for exchange and web display.
- Use a suitable **projected CRS with linear units in meters** for distance, buffering, and area calculations.
- Choose a projection appropriate to the study region. Do not use longitude/latitude coordinates as if their units were meters.
- For area calculations, choose a suitable equal-area projection or use a method appropriate to the region.

```python
# Replace with a suitable local projected CRS for the study area.
metric_crs = "EPSG:XXXX"

facilities_m = facilities.to_crs(metric_crs)
areas_m = areas.to_crs(metric_crs)
```

`EPSG:XXXX` is a placeholder, not a valid universal choice. Determine the correct CRS for the study location.

Check and repair invalid geometries only with an explicit, logged step. Geometry repair can change shapes:

```python
print("Invalid area geometries:", (~areas_m.geometry.is_valid).sum())
areas_m["geometry"] = areas_m.geometry.make_valid()
```

Check that geometries are non-empty after repair and that points fall in or near the expected study region.

### 3. Assign facilities to administrative areas

For a facility-location supply measure, assign each facility to the area containing its point. Resolve boundary points deliberately; a point on a boundary may match more than one polygon or none, depending on the predicate and geometry.

```python
joined = gpd.sjoin(
    facilities_m,
    areas_m[["area_id", "geometry"]],
    how="left",
    predicate="within"
)

# Inspect unmatched facilities before proceeding.
unmatched = joined["area_id"].isna()
print("Unmatched facilities:", unmatched.sum())
```

Possible remedies for unmatched points include checking coordinate order, CRS, geometry validity, or location accuracy. Do not silently drop unmatched facilities. For boundary cases, use a documented rule such as `intersects`, nearest polygon within a small tolerance, or manual review.

### 4. Aggregate capacity and calculate rates

Assume `capacity` is a validated numeric field and `population` is available in the area table:

```python
capacity_by_area = (
    joined.groupby("area_id", dropna=False)["capacity"]
    .sum(min_count=1)
    .rename("capacity")
    .reset_index()
)

result = areas_m.merge(
    capacity_by_area,
    on="area_id",
    how="left",
    validate="one_to_one"
)

# A missing facility sum may mean no facility or incomplete facility data.
# Set it to zero only when the source coverage justifies that interpretation.
result["capacity"] = result["capacity"].fillna(0)

result["capacity_per_10000"] = np.where(
    result["population"] > 0,
    result["capacity"] / result["population"] * 10_000,
    np.nan
)
```

Do not use `fillna(0)` for missing population or unknown capacity values. A zero is a substantive claim; missing data is not zero.

For an area with population zero or missing, the rate is undefined. Preserve it as missing and report how such areas were handled.

### 5. Calculate occupancy when suitable data exist

```python
result["occupancy_pct"] = np.where(
    result["available_beds"] > 0,
    result["occupied_beds"] / result["available_beds"] * 100,
    np.nan
)
```

Confirm that occupied beds and available beds use the same bed type and reference period. Values above 100% may be possible under some reporting definitions, but should be investigated rather than automatically clipped.

## Spatial accessibility methods

### Distance or travel-time to nearest hospital

Use straight-line distance only when it is a reasonable proxy. In dense, barrier-free areas it may be a useful screening measure; in places with rivers, mountains, limited roads, or ferry dependence, use network or modeled travel times when possible.

For point-to-point distances, use projected coordinates. A spatial index or nearest-neighbor routine is preferable to computing all pairwise distances for large datasets. Report units and whether the result is straight-line, road distance, or travel time.

For network travel time, a typical workflow is:

1. Obtain a routable network appropriate to the travel mode and date.
2. Validate connectivity and include relevant access restrictions.
3. Snap origins and facilities to the network using a documented tolerance.
4. Compute shortest travel-time paths.
5. Report unreachable locations separately; do not convert them silently to zero or an arbitrary maximum.

Network-derived times remain modeled estimates, not observed journeys. Document speed assumptions, traffic treatment, and network source.

### Cumulative capacity within a catchment

For each population location \(i\), sum capacity at facilities \(j\) reachable within a threshold \(d_0\):

\[
C_i = \sum_{j: d_{ij} \leq d_0} S_j
\]

where \(S_j\) is facility capacity. This answers “how much capacity is nearby?” but does not account for other populations competing for that capacity.

Use a threshold appropriate to the service and setting. Consider sensitivity analysis with multiple thresholds rather than presenting one cutoff as universal.

### Two-step floating catchment area (2SFCA)

A basic 2SFCA method accounts for supply-demand balance and overlapping catchments.

**Step 1: Facility supply-to-demand ratio**

\[
R_j =
\frac{S_j}
{\sum_{k: d_{kj} \leq d_0} P_k}
\]

**Step 2: Accessibility at population location**

\[
A_i =
\sum_{j: d_{ij} \leq d_0} R_j
\]

where:

- \(S_j\) is capacity at facility \(j\).
- \(P_k\) is population at location \(k\).
- \(d_{ij}\) is distance or travel time between locations.
- \(d_0\) is the catchment threshold.

A weighted or enhanced 2SFCA applies a distance-decay weight \(w(d)\) in both steps:

\[
R_j =
\frac{S_j}
{\sum_k P_k w(d_{kj})},
\qquad
A_i =
\sum_j R_j w(d_{ij})
\]

Possible weights include travel-time bands or a continuous decay function. Define the function and parameters explicitly. If \(S\) is beds and \(P\) is people, \(A_i\) has a supply-per-population interpretation, but it is a modeled relative-access measure, not a guarantee of individual access or available beds.

For implementation:

- Use population grid cells, census centroids, or another defensible set of demand locations.
- Use the same travel metric and compatible thresholds for both steps.
- Avoid dense all-pairs matrices for large datasets; use spatial indexes, network isochrones, sparse tables, or chunked computation.
- Check that every facility’s catchment has demand and every population location’s catchment has facilities.
- Retain zero-access locations as zero or explicitly flagged, not as missing.
- Consider edge effects: populations or facilities outside the study boundary may affect access within it. Include a buffer or wider analysis extent when data allow.

## Common errors and how to avoid them

- **Mixing capacity definitions:** separate licensed, staffed, available, and occupied beds.
- **Mismatched time periods:** align facility, population, and utilization dates, or disclose the mismatch.
- **Incorrect CRS or units:** project before distance and area calculations; confirm units.
- **Coordinate order or geocoding errors:** validate coordinates against known locations and study boundaries.
- **Duplicate facilities:** deduplicate or aggregate according to source meaning, not by guesswork.
- **Treating missing as zero:** preserve unknown values unless data coverage supports a true zero.
- **Using facility location as resident access:** label area-based supply rates as facility-location measures.
- **Ignoring cross-boundary care:** use catchment/accessibility methods when relevant and include an adequate external buffer.
- **Arbitrary thresholds:** justify catchments and test sensitivity.
- **Overinterpreting ratios:** a high beds-per-capita rate in a small area may serve many people from outside that area.
- **Unexamined spatial joins:** inspect unmatched and multiply matched features.
- **Unstable rates for small populations:** flag small denominators; consider aggregation, uncertainty reporting, or population-weighted interpretation.
- **Inappropriate area weighting:** do not allocate population by polygon area unless that is an explicitly accepted approximation. Prefer gridded or ancillary population data when available.

## Expected outputs

A typical analysis should produce:

- A documented indicator definition and parameter set.
- A facility-level table with cleaned identifiers, location, capacity, and assignment status.
- An area-level or population-location table with capacity, population, and calculated indicators.
- A map with units, reference period, classification method, and missing-data treatment.
- A concise limitations statement covering capacity meaning, population assumptions, and access modeling.
- Reproducible code and a record of input sources, CRS, software versions, and processing decisions.

Use descriptive map titles and legends, such as “Staffed general hospital beds per 10,000 residents, 2023,” rather than the ambiguous “Hospital capacity.”

## Verification and quality assurance

Perform these checks before interpreting or publishing results.

### Input and facility checks

- Confirm expected CRS, coordinate ranges, geometry types, and geographic coverage.
- Count missing, invalid, duplicated, and unmatched facility records.
- Compare facility totals and capacity sums against source documentation or a known benchmark.
- Check for negative, nonnumeric, implausibly large, or inconsistent capacity values.
- Confirm whether closed facilities and zero-capacity facilities are intentionally included or excluded.

### Population and aggregation checks

- Verify unique area identifiers and a one-to-one area-table join.
- Compare population totals with the source totals for the same geography and period.
- Check that capacity aggregation conserves the included facility total:

  \[
  \sum_a S_a \approx \sum_j S_j
  \]

  Explain any difference, such as facilities excluded or unmatched.

- Inspect rates for missing values, zeros, extreme values, and zero denominators.
- Review a sample of areas manually against facility and population records.

### Spatial-access checks

- Test known origin-destination pairs for plausible distances or times.
- Confirm travel-time units and routing assumptions.
- Check catchment counts, facilities with no demand, and population locations with no reachable facilities.
- Evaluate boundary sensitivity and rerun with a larger study extent when possible.
- Compare results across plausible catchment sizes or decay assumptions. Large changes indicate model sensitivity that should be reported.

### Interpretation checks

- Confirm the map and text use the exact measure and units calculated.
- Avoid interpreting a supply ratio as occupancy, quality, or guaranteed individual access.
- State whether the indicator represents facility location, modeled potential access, or observed utilization.

## Reporting template

For each indicator, record:

- **Name and formula**
- **Capacity definition and unit**
- **Population definition and reference year**
- **Geographic unit or demand-location method**
- **Facility assignment or catchment method**
- **Distance/travel-time metric and parameters**
- **Treatment of missing, unmatched, and zero values**
- **Input sources and processing date**
- **Validation checks performed**
- **Known limitations and sensitivity results**

This documentation makes the indicator interpretable, reproducible, and suitable for comparison.