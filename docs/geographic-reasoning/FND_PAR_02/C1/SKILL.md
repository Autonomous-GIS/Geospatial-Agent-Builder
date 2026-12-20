---
name: hospital-capacity-gis
description: Reusable guidance for calculating, mapping, and validating hospital capacity and spatial accessibility indicators with Python GIS tools.
---

# Hospital Capacity Indicators with Python GIS

## Purpose

Use this skill to design, calculate, map, and validate indicators describing the availability of hospital resources relative to population and geography.

Hospital capacity is not a single measure. A defensible analysis distinguishes:

1. **Supply:** resources reported at hospitals, such as staffed beds, ICU beds, or clinicians.
2. **Population-adjusted supply:** resources relative to a defined population.
3. **Geographic accessibility:** supply that residents can reach, considering distance or travel time and competition from other populations.
4. **Operational capacity:** resources actually available during a specified period, which may differ from licensed or nominal capacity.

Choose an indicator that matches the question. Do not treat a simple beds-per-capita rate as a measure of travel access, or a geographic accessibility score as a direct measure of clinical outcomes.

## Core concepts

### Capacity measures

Possible supply variables include:

- General acute-care beds
- Staffed or operational beds
- Intensive care unit (ICU) beds
- Emergency department treatment spaces
- Physicians or other clinical staff
- Operating rooms or other specialized resources

Record exactly what each variable means. Licensed beds, staffed beds, occupied beds, and beds temporarily unavailable are not interchangeable.

### Population denominators

Choose a denominator appropriate to the indicator and reference period:

- Total resident population
- Age-specific population
- Population eligible for a service
- Daytime or seasonal population, when relevant and supported by data

A mismatch between the capacity year and population year can distort comparisons. Document any temporal mismatch.

### Common indicator families

**Facility count or capacity**

\[
S_j = \text{capacity at hospital } j
\]

Useful for describing the distribution of facilities or resources, but does not account for population demand or access.

**Administrative-area rate**

\[
R_i = \frac{\sum_{j \in i} S_j}{P_i} \times k
\]

where \(P_i\) is the population in area \(i\), and \(k\) is a scale factor such as 1,000. For example, beds per 1,000 residents.

This is suitable for area-level comparisons when hospital capacity and population can reasonably be assigned to the same administrative areas. It may be misleading where residents commonly use hospitals across boundaries.

**Utilization or occupancy**

\[
O = \frac{\text{occupied beds}}{\text{available beds}}
\]

Use only when numerator and denominator have consistent definitions and reference periods. Occupancy above 100% can occur under some reporting definitions; investigate rather than automatically clipping it.

**Spatial accessibility**

Accessibility measures combine capacity, demand, and a distance or travel-time relationship. These are preferable when the question concerns how much hospital capacity residents can reach.

## Choosing a method

| Question | Suitable approach | Key limitation |
|---|---|---|
| How many beds are in each district? | Aggregate facility supply to districts | Does not show where district residents go |
| How many beds per 1,000 residents are in each district? | Administrative-area rate | Boundary assignment may not reflect service use |
| Which population areas have nearby hospitals? | Distance or travel-time catchments | A simple nearest-hospital measure ignores capacity and competition |
| How much hospital capacity is accessible to each population area? | Two-Step Floating Catchment Area (2SFCA) or variant | Depends on catchment, weights, and population assumptions |
| Are beds currently under pressure? | Occupancy or demand-to-capacity measures | Requires comparable, timely operational data |

Do not present these measures as interchangeable. State the question each indicator answers.

## Recommended workflow

1. **Define the decision question and indicator.** Specify the resource, population, geography, time period, and intended interpretation.
2. **Inspect and document inputs.** Check schema, units, dates, duplicates, missing values, and geographic coverage.
3. **Choose a spatial model.** Use administrative rates for administrative comparisons; use travel-time or distance methods for accessibility questions.
4. **Prepare geometries and coordinate systems.** Validate geometries and use appropriate measurement methods.
5. **Calculate indicators.** Preserve raw supply and population fields alongside derived measures.
6. **Check results.** Run structural, arithmetic, spatial, and plausibility checks.
7. **Communicate assumptions.** Include definitions, units, reference year, methods, and limitations in outputs and maps.

## Data requirements and preparation

Typical inputs:

- Hospital point locations with a stable facility identifier
- Capacity by facility and resource type
- Population polygons or population points, with counts
- Administrative boundaries, if producing area-level rates
- Road-network travel times or another documented impedance source, if modeling accessibility

Before analysis:

- Ensure facility records represent the intended facility type and reporting period.
- Resolve duplicate facilities and multiple records for the same hospital. Do not sum duplicates without confirming they represent separate resources.
- Confirm whether capacity fields are counts, rates, or textual categories.
- Check that population values are nonnegative and have a known geographic and temporal basis.
- Inspect nulls, zeros, outliers, and unmatched records. Do not silently turn missing capacity into zero.
- Record data source, download date, field definitions, geographic coverage, and any transformations.

### Coordinate reference systems

- Longitude/latitude coordinates are suitable for storage and many web maps, but not for planar distance calculations in degrees.
- Reproject to an appropriate local projected CRS for area and straight-line distance calculations.
- For large or multi-region studies, use geodesic distance methods or region-appropriate projections.
- For road travel time, use a network or travel-time matrix with documented routing assumptions; a projected straight-line buffer is not a substitute.

## Administrative-area rates in Python

Example assumes:

- `hospitals` is a GeoDataFrame of hospital points with `beds`.
- `areas` is a GeoDataFrame of polygons with `area_id` and `population`.
- `beds` and `population` refer to compatible time periods.

```python
import geopandas as gpd
import numpy as np

# Use a suitable local projected CRS for spatial operations.
# Replace with a CRS appropriate for the study region.
target_crs = "EPSG:XXXX"

hospitals_m = hospitals.to_crs(target_crs).copy()
areas_m = areas.to_crs(target_crs).copy()

# Basic input checks
if hospitals_m["beds"].isna().any():
    raise ValueError("Missing bed counts require review before aggregation.")
if (hospitals_m["beds"] < 0).any():
    raise ValueError("Bed counts must not be negative.")
if (areas_m["population"] < 0).any():
    raise ValueError("Population must not be negative.")

# Check and repair invalid geometries only when appropriate.
areas_m["geometry"] = areas_m.geometry.make_valid()
hospitals_m["geometry"] = hospitals_m.geometry.make_valid()

# Assign each hospital to a polygon.
# Review points on boundaries and unmatched points explicitly.
assigned = gpd.sjoin(
    hospitals_m,
    areas_m[["area_id", "geometry"]],
    how="left",
    predicate="within",
)

unmatched = assigned["area_id"].isna()
if unmatched.any():
    print(f"Review {unmatched.sum()} hospitals not assigned to an area.")

# Aggregate capacity by area.
supply = (
    assigned.dropna(subset=["area_id"])
    .groupby("area_id", as_index=False)["beds"]
    .sum()
    .rename(columns={"beds": "total_beds"})
)

result = areas_m.merge(supply, on="area_id", how="left")
result["total_beds"] = result["total_beds"].fillna(0)

# A zero population makes a per-capita rate undefined, not zero.
result["beds_per_1000"] = np.where(
    result["population"] > 0,
    result["total_beds"] / result["population"] * 1000,
    np.nan,
)
```

### Administrative assignment choices

A point on a polygon boundary may not satisfy `within`. Decide in advance whether to use:

- `covers`/`intersects` with a rule to resolve multiple matches,
- a nearest-area assignment for unmatched points, or
- manual review using authoritative facility addresses.

Do not duplicate a hospital’s capacity across multiple polygons because its point intersects a boundary. Document the assignment rule.

### Rate calculation cautions

- Calculate pooled rates as total supply divided by total population for a region. Do not average area-specific rates unless the intended statistic is explicitly the unweighted mean.
- Rates for very small populations can be unstable. Show denominators or suppress rates under an appropriate, documented policy.
- Administrative assignment measures capacity located in an area, not necessarily capacity available only to its residents.

## Spatial accessibility: Two-Step Floating Catchment Area

The 2SFCA method relates hospital supply to population demand within a defined travel-time or distance threshold.

Let:

- \(S_j\) = capacity at hospital \(j\)
- \(P_i\) = population at demand location \(i\)
- \(t_{ij}\) = travel time or distance from demand location \(i\) to hospital \(j\)
- \(w_{ij}\) = catchment or distance-decay weight

**Step 1: calculate a supply-to-demand ratio at each hospital**

\[
R_j = \frac{S_j}{\sum_{i: t_{ij} \leq T} P_i w_{ij}}
\]

**Step 2: sum reachable hospital ratios at each population location**

\[
A_i = \sum_{j: t_{ij} \leq T} R_j w_{ij}
\]

With no decay, \(w_{ij}=1\) within the catchment and 0 outside it. With distance decay, nearer demand or supply can receive greater weight. The resulting unit depends on the inputs: for example, beds per person, or beds per 1,000 people after scaling.

### When to use 2SFCA

Use it when the goal is to estimate relative access to capacity while accounting for:

- More than one hospital being reachable
- Competition from populations near each hospital
- A specified travel-time or distance threshold

Use enhanced variants, such as distance-decay or variable-catchment models, when the research question and data justify them. Report the variant and parameters; there is no universally correct threshold or decay function.

### 2SFCA implementation from a travel-time matrix

The following function expects a travel-time table with one row per origin–hospital pair and columns `origin_id`, `hospital_id`, and `minutes`. It assumes each origin has one population record and each hospital has one supply record.

```python
import numpy as np
import pandas as pd

def two_sfca(
    origins: pd.DataFrame,
    hospitals: pd.DataFrame,
    travel_times: pd.DataFrame,
    threshold_minutes: float,
    population_col: str = "population",
    supply_col: str = "beds",
    decay=None,
) -> pd.DataFrame:
    """
    Return an accessibility score for each origin.

    decay, if supplied, is a function of travel time returning weights.
    It should return nonnegative values and be documented.
    """
    required_origins = {"origin_id", population_col}
    required_hospitals = {"hospital_id", supply_col}
    required_times = {"origin_id", "hospital_id", "minutes"}

    if not required_origins.issubset(origins.columns):
        raise ValueError(f"origins must include {required_origins}")
    if not required_hospitals.issubset(hospitals.columns):
        raise ValueError(f"hospitals must include {required_hospitals}")
    if not required_times.issubset(travel_times.columns):
        raise ValueError(f"travel_times must include {required_times}")

    if origins["origin_id"].duplicated().any():
        raise ValueError("Each origin_id must occur once.")
    if hospitals["hospital_id"].duplicated().any():
        raise ValueError("Each hospital_id must occur once.")
    if (origins[population_col] < 0).any() or (hospitals[supply_col] < 0).any():
        raise ValueError("Population and supply must not be negative.")

    pairs = travel_times.dropna(subset=["minutes"]).copy()
    pairs = pairs[pairs["minutes"] <= threshold_minutes]

    if decay is None:
        pairs["weight"] = 1.0
    else:
        pairs["weight"] = decay(pairs["minutes"])
        if (pairs["weight"] < 0).any():
            raise ValueError("Decay weights must be nonnegative.")

    pairs = pairs.merge(
        origins[["origin_id", population_col]], on="origin_id", how="inner"
    )
    pairs = pairs.merge(
        hospitals[["hospital_id", supply_col]], on="hospital_id", how="inner"
    )

    # Step 1: demand within each hospital catchment.
    pairs["weighted_population"] = pairs[population_col] * pairs["weight"]
    denominator = pairs.groupby("hospital_id")["weighted_population"].sum()

    supply_lookup = hospitals.set_index("hospital_id")[supply_col]
    ratios = supply_lookup.div(denominator).replace([np.inf, -np.inf], np.nan)

    # Hospitals with no catchment demand have no defined ratio.
    pairs["hospital_ratio"] = pairs["hospital_id"].map(ratios)

    # Step 2: sum weighted hospital ratios for each origin.
    pairs["weighted_ratio"] = pairs["hospital_ratio"] * pairs["weight"]
    scores = pairs.groupby("origin_id")["weighted_ratio"].sum(min_count=1)

    out = origins[["origin_id"]].copy()
    out["accessibility"] = out["origin_id"].map(scores)
    return out
```

Use only travel-time pairs that reflect the intended mode and conditions, such as driving, public transit, or walking. State whether travel times represent typical, peak, or another period. If a decay function is used, ensure the same weights are applied consistently in both steps.

## Mapping and output guidance

For each output, retain:

- Stable area or facility identifiers
- Original supply and population values
- Derived indicator and units
- Reference period
- Method and parameters
- Null/undefined status, where relevant

For choropleths:

- Use a sequential color scale for nonnegative rates or scores.
- Use a diverging scale only when there is a meaningful center or reference value.
- Consider quantile, natural-break, or policy-defined classes, and state the classification method.
- Show or separately report population denominators; a rate based on a few residents can look deceptively extreme.
- Avoid implying that polygon area represents population distribution.
- Map no-data areas distinctly from zero-capacity areas.

## Assumptions and limitations to report

Common assumptions include:

- Reported capacity is accurate and comparable across facilities.
- Population is a reasonable proxy for demand.
- All residents within an origin area are represented by the selected origin point or population distribution.
- A facility is available to all modeled residents, subject to the modeled catchment.
- Travel times and thresholds adequately represent access.
- Facility capacity is not already committed to populations outside the study area.

Important limitations:

- Beds do not measure staffing, specialties, quality, or actual availability unless those are explicitly included.
- A bed count can be a poor proxy for capacity across hospitals with different service mixes.
- Administrative boundaries rarely capture all patient flows.
- A centroid-based travel time may misrepresent large or irregular zones. Use population-weighted origins or finer-resolution population data when possible.
- 2SFCA scores are relative to model choices and study coverage; they are not patient-level predictions or guarantees of admission.
- Cross-boundary demand and facilities outside the study area can create edge effects. Include a buffer or external facilities where possible.
- Population counts may omit visitors, commuters, or seasonal residents.
- Accessibility does not directly measure health outcomes or clinical need.

## Common errors and remedies

- **Using geographic degrees as meters:** Reproject for planar distance, or use an appropriate geodesic/network method.
- **Mixing data years:** Align periods where possible; otherwise disclose the mismatch and assess sensitivity.
- **Treating missing capacity as zero:** Distinguish unknown, unreported, and true zero.
- **Summing duplicate facility records:** Deduplicate or aggregate only after confirming record meaning.
- **Averaging rates when a pooled rate is intended:** Divide total supply by total population for the combined area.
- **Confusing location-based supply with resident access:** Use catchment-based methods when cross-boundary access matters.
- **Using straight-line buffers as driving access:** Use network travel times for questions about road travel.
- **Ignoring population distribution within large zones:** Use finer population data or a justified population-weighted representation.
- **Ignoring unmatched or boundary facilities:** Report unmatched counts and apply an explicit resolution rule.
- **Reporting a 2SFCA score without parameters or units:** Document threshold, travel mode, weights, supply definition, population, and scaling.
- **Treating an undefined rate as zero:** Preserve it as null and explain why it is undefined.

## Verification checklist

### Input and geometry checks

- Confirm expected feature counts and unique identifiers.
- Check for null, negative, and implausible capacity or population values.
- Confirm CRS units and study-area coverage.
- Check geometries for invalidity and inspect repairs.
- Count and inspect unmatched facilities and boundary cases.

### Arithmetic checks

- Independently verify several area rates by hand.
- Confirm aggregate supply before and after spatial assignment. Investigate any loss or duplication.
- Confirm that rates have the intended scale factor and units.
- Check that zero-population areas have undefined per-capita rates, not misleading zeros.
- For occupancy, confirm numerator and denominator definitions and verify ratios manually.

### Accessibility checks

- Confirm travel-time matrix coverage, units, mode, and directionality.
- Check for duplicate origin–hospital pairs, missing travel times, and impossible values.
- Test a small synthetic example where the expected 2SFCA scores can be calculated by hand.
- Verify that hospitals with no reachable demand do not receive an infinite or otherwise misleading ratio.
- Compare results under reasonable alternative thresholds or decay assumptions.
- Assess edge effects and the influence of facilities or populations outside the study area.

### Plausibility and reproducibility checks

- Compare total counts with source reports or a trusted benchmark.
- Map raw supply, population, and final indicators separately to detect data or spatial artifacts.
- Review extreme rates and scores against underlying counts and denominators.
- Save parameters, input versions, software versions, and processing steps.
- Ensure repeated runs with the same inputs and parameters produce the same outputs.

## Expected outcome

A completed analysis should produce a documented table or spatial layer containing the indicator, its units, relevant denominators, reference period, and method parameters. The result should distinguish zero supply from missing data, support reproducibility, and make clear whether it describes facility distribution, population-adjusted capacity, operational pressure, or geographic accessibility.