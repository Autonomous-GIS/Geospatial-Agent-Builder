# Python GIS for Healthcare Accessibility Indicators

## Purpose

Use this skill to design, calculate, validate, and communicate spatial indicators of access to healthcare. It covers facility proximity, travel-time access, capacity-aware measures, and equity summaries using Python geospatial tools.

The goal is to produce indicators that are **reproducible, interpretable, geographically appropriate, and explicit about their assumptions**. An accessibility score is a model of access under stated conditions—not a direct measure of whether a person received care.

## When to use this skill

Apply it when an analysis needs to answer questions such as:

- How far or how long do residents travel to reach healthcare?
- Which population groups or places have poor geographic access?
- Does healthcare capacity appear adequate relative to nearby demand?
- How would access change under a proposed facility, closure, transport change, or population scenario?
- Are there geographic disparities in access?

First establish the decision the analysis will support. A clinic siting study, an emergency-response assessment, and an equity audit may require different facilities, travel modes, time thresholds, and indicators.

## Core concepts

### Access is not the same as availability or use

- **Availability**: whether a service or facility exists.
- **Geographic accessibility**: how difficult it is to reach a service, given distance, travel time, transport mode, and possibly capacity.
- **Utilization**: whether people actually use a service.
- **Quality and acceptability**: whether the service is appropriate, affordable, culturally safe, open, and capable of meeting need.

A spatial accessibility indicator usually measures only some of these dimensions. State what it does and does not represent.

### Supply, demand, and impedance

Most indicators combine:

- **Supply**: facilities, services, provider counts, beds, appointment capacity, or another capacity measure.
- **Demand**: population, age-specific population, disease burden, or another measure of need.
- **Impedance**: the cost of reaching supply, commonly distance or travel time.

Do not use facility counts as a substitute for capacity unless that assumption is justified. Do not use total population as a substitute for healthcare need without explaining the limitation.

### Units and interpretation

Document the unit and direction of every indicator. For example:

- Travel time: minutes; lower is better.
- Nearest-facility distance: kilometres; lower is better.
- Provider-to-population ratio: providers per 1,000 residents; higher is better.
- Gravity accessibility: weighted capacity; higher is generally better, conditional on the model definition.
- Unmet population: people beyond a defined threshold; higher is worse.

Avoid calling an index “access” without specifying the underlying measure.

## Recommended workflow

1. **Define the question and population**
   - Identify the care type, target population, geography, time period, and intended decision.
   - Decide whether the analysis concerns potential access, capacity, equity, or a change between scenarios.
   - Set a defensible threshold or impedance function before inspecting results where feasible.

2. **Acquire and document data**
   - Demand locations and population counts or rates.
   - Facility locations, service types, operational status, and relevant capacity.
   - Transport network or travel-time surfaces appropriate to the mode.
   - Boundary data for reporting and aggregation.
   - Record source, date, license, resolution, and known limitations.

3. **Clean and reconcile**
   - Standardize identifiers and facility types.
   - Remove closed, duplicated, or out-of-scope facilities using documented rules.
   - Check for missing, invalid, or implausible coordinates and capacity values.
   - Align population and facility reference dates where possible.

4. **Choose an indicator**
   - Use nearest distance or travel time for simple proximity.
   - Use cumulative opportunities for threshold-based access.
   - Use gravity models for distance-decayed access.
   - Use 2SFCA-family methods when both facility capacity and competing demand matter.
   - Use network or raster travel-time methods when straight-line distance is not an adequate proxy.

5. **Calculate at an appropriate spatial resolution**
   - Prefer population-weighted points, address points, small areas, or a population raster over large-area centroids when feasible.
   - For large areas, consider within-area population distribution rather than assuming everyone lives at the centroid.

6. **Aggregate and assess equity**
   - Summarize distributions, not just means.
   - Compare relevant populations or areas using consistent definitions and denominators.
   - Preserve small-area results internally while applying disclosure controls to published outputs.

7. **Validate, test sensitivity, and communicate**
   - Run data, geometry, routing, and numerical checks.
   - Test plausible alternatives to key assumptions.
   - Publish the method, assumptions, date, and interpretation alongside the results.

## Data preparation and spatial handling

### Python ecosystem

Common tools include:

- `geopandas`, `shapely`, `pyproj`: vector data and coordinate reference systems.
- `pandas`, `numpy`: tabular processing and numerical calculations.
- `networkx`, `osmnx`: network analysis and OpenStreetMap network access.
- `rasterio`, `rioxarray`, `xarray`: raster and gridded population or travel-time data.
- `scipy`: spatial indexing and numerical operations.
- `matplotlib`, `contextily`, `folium`: mapping and visual inspection.
- `pandera` or custom assertions: data validation.

Pin library versions for reproducible production workflows. Check the installed package documentation because APIs can change.

### Coordinate reference systems

- Inspect source CRS before doing any distance, buffering, or area calculations.
- Use a suitable local projected CRS for planar distance and area calculations.
- Use a geodesic method or an appropriate projection for large regions or cross-zone work.
- Do not calculate metres from longitude and latitude coordinates.
- Keep a copy of source geometries and document any reprojection.

```python
import geopandas as gpd

demand = gpd.read_file("demand.gpkg")
facilities = gpd.read_file("facilities.gpkg")

if demand.crs is None or facilities.crs is None:
    raise ValueError("All spatial inputs must have a defined CRS.")

# Choose a suitable projected CRS for the study area; do not blindly
# use this example for every region.
analysis_crs = "EPSG:XXXX"
demand = demand.to_crs(analysis_crs)
facilities = facilities.to_crs(analysis_crs)
```

Replace `EPSG:XXXX` with a suitable CRS for the study area.

### Geometry and attribute checks

Check for:

- Null or empty geometries.
- Invalid geometries.
- Duplicate facility records or coordinates.
- Points outside the study area or its plausible catchment.
- Missing population, service type, or capacity.
- Zero or negative capacity where positive capacity is required.
- Inconsistent units, such as population counts mixed with rates.
- Unmatched identifiers after joins.

Do not silently discard records. Record exclusion counts and reasons.

## Indicator methods and when to use them

### 1. Nearest-facility distance or travel time

For each demand location \(i\), calculate the minimum distance or travel cost to any eligible facility \(j\):

\[
A_i = \min_j c_{ij}
\]

where \(c_{ij}\) is distance or travel time from demand location \(i\) to facility \(j\).

**Use when:** the question concerns proximity to the nearest service, such as basic geographic coverage or identifying isolated communities.

**Assumptions and limits:**

- The nearest facility is eligible and able to serve the population.
- It ignores capacity, crowding, preferences, referral patterns, and service quality.
- A nearest-facility measure can be misleading if the closest provider does not offer the relevant service.

Report both the method and the eligible facility definition.

### 2. Cumulative opportunities

Count facilities or capacity reachable within a threshold \(t\):

\[
A_i(t) = \sum_j S_j \, I(c_{ij} \leq t)
\]

where \(S_j\) is a facility count or capacity measure and \(I\) is 1 if the facility is within the threshold, otherwise 0.

**Use when:** stakeholders need a clear threshold interpretation, such as “number of primary-care clinics reachable within 30 minutes.”

**Assumptions and limits:**

- Access changes abruptly at the threshold.
- A facility just beyond the threshold contributes nothing.
- The result depends strongly on the chosen threshold.

Test more than one plausible threshold if no policy standard exists.

### 3. Gravity or potential-accessibility measures

Weight supply by an impedance-decay function:

\[
A_i = \sum_j S_j f(c_{ij})
\]

Possible functions include:

- Exponential decay: \(f(c)=e^{-\beta c}\)
- Power decay: \(f(c)=c^{-\alpha}\), with care at zero
- Gaussian decay: \(f(c)=e^{-c^2/(2\sigma^2)}\)
- Stepwise bands: a specified weight per travel-time band

**Use when:** access is expected to decline gradually with travel burden rather than stop at a single threshold.

**Assumptions and limits:**

- The decay function and its parameters represent plausible travel or choice behaviour.
- Results may be difficult to interpret without calibration.
- Gravity scores may not be directly comparable across parameter choices or study areas.

Explain the decay function and parameter units. Fit or validate parameters against observed travel or utilization data when available; otherwise present them as scenarios.

### 4. Two-Step Floating Catchment Area (2SFCA)

A common capacity-aware method:

**Step 1: supply-to-demand ratio at facility \(j\)**

\[
R_j =
\frac{S_j}
{\sum_{k: c_{kj} \leq d_0} P_k}
\]

**Step 2: accessibility at demand location \(i\)**

\[
A_i =
\sum_{j: c_{ij} \leq d_0} R_j
\]

where:

- \(S_j\): facility capacity.
- \(P_k\): population or demand at location \(k\).
- \(c_{ij}\): travel cost between \(i\) and \(j\).
- \(d_0\): catchment threshold.

**Use when:** the analysis needs to represent both the amount of facility capacity and the population competing for that capacity.

**Assumptions and limits:**

- Demand is allocated according to catchment rules, not observed care-seeking.
- Basic 2SFCA uses uniform access within the catchment and none outside it.
- Capacity and demand must be meaningfully comparable.
- Overlapping catchments, facility eligibility, and the selected travel mode affect results.

### 5. Enhanced 2SFCA variants

Use a variant when its additional assumptions match the question:

- **E2SFCA**: applies weights to travel-time bands within the catchment.
- **Gaussian 2SFCA**: uses continuous distance decay within or beyond a defined range.
- **Variable catchment 2SFCA**: varies catchment size or decay by service, geography, or facility type.
- **Three-step or competition-adjusted variants**: may address additional demand or selection assumptions.

Do not choose a variant solely because it is more complex. Explain its parameters and compare results with a simpler baseline.

### 6. Network travel time

Use network travel time rather than straight-line distance when roads, barriers, one-way streets, bridges, terrain, or transport mode materially affect access.

Network costs may include:

- Road distance or estimated driving time.
- Walking or cycling time.
- Public-transport time, including access, waiting, transfers, and service schedules.
- Multimodal travel costs.
- Mode-specific restrictions or speeds.

For a road network, shortest-path algorithms can calculate origin-to-facility costs. Ensure edge weights represent the intended cost and that the network is connected and directed appropriately.

**Important:** travel on an OpenStreetMap road network is not automatically a validated travel-time model. Network completeness, access restrictions, speeds, traffic, and service availability need consideration. Public-transport analysis generally requires schedule-aware data such as GTFS and a suitable routing method.

### 7. Raster travel-time or population surfaces

Raster methods are useful when population or impedance is naturally represented as a grid, or when travel cost varies continuously across space. Cost-distance methods require a defensible friction surface and account for grid resolution and movement constraints.

Check:

- Raster CRS, alignment, resolution, nodata treatment, and units.
- Whether diagonal movement and barriers are handled appropriately.
- Whether each cell represents population, area, or a travel cost.
- How travel time is estimated and validated.

## Implementation guidance

### Build an auditable origin-destination cost table

For scalable work, calculate a sparse table of feasible origin-facility pairs with fields such as:

- `origin_id`
- `facility_id`
- `cost` and `cost_unit`
- `mode`
- `scenario`
- `method_version`

Avoid creating a full dense origin-by-facility matrix if most pairs are outside the relevant catchment. Use spatial or network cutoffs where appropriate. Preserve identifiers so results can be traced to input records.

### Example: nearest facility by straight-line distance

This is a simple baseline, not a substitute for network travel time.

```python
import numpy as np
import geopandas as gpd

# Inputs must be points and must already use a suitable projected CRS.
if demand.crs != facilities.crs:
    raise ValueError("Demand and facility CRS must match.")

if not demand.geom_type.eq("Point").all():
    raise ValueError("Demand geometries must be points.")
if not facilities.geom_type.eq("Point").all():
    raise ValueError("Facility geometries must be points.")

fac = facilities.loc[facilities.geometry.notna() & ~facilities.geometry.is_empty].copy()
dem = demand.loc[demand.geometry.notna() & ~demand.geometry.is_empty].copy()

if fac.empty:
    raise ValueError("No usable facilities.")

# GeoPandas sjoin_nearest returns the closest geometry and distance
# in the units of the projected CRS.
nearest = gpd.sjoin_nearest(
    dem,
    fac[["facility_id", "geometry"]],
    how="left",
    distance_col="nearest_distance_m",
)

if nearest["facility_id"].isna().any():
    raise ValueError("Some demand locations did not match a facility.")

# Confirm that the projected CRS uses metres before naming the output
# field in metres. Otherwise convert from the CRS units.
```

Check GeoPandas version-specific behavior for ties: a location equidistant from multiple facilities may return multiple records. Resolve ties according to an explicit rule if one result per origin is required.

### Example: cumulative opportunities from an origin-destination table

```python
import pandas as pd

# pairs: one row per feasible origin-facility pair
# Required columns: origin_id, facility_id, cost_minutes, capacity
threshold_minutes = 30

reachable = pairs.loc[pairs["cost_minutes"] <= threshold_minutes].copy()

if (reachable["capacity"] < 0).any():
    raise ValueError("Capacity cannot be negative.")

access = (
    reachable.groupby("origin_id", as_index=False)["capacity"]
    .sum()
    .rename(columns={"capacity": "capacity_within_30min"})
)

# Join back to all origins so that places with no reachable supply get zero.
result = demand[["origin_id", "geometry"]].merge(
    access, on="origin_id", how="left"
)
result["capacity_within_30min"] = (
    result["capacity_within_30min"].fillna(0)
)
```

### Example: basic 2SFCA from a cost table

```python
import pandas as pd

# pairs: feasible origin-facility pairs, with cost_minutes
# origins: origin_id, population
# facilities: facility_id, capacity
# All capacities and population values should be nonnegative and
# expressed in definitions appropriate to the service being studied.

threshold = 30

pairs = pairs.loc[pairs["cost_minutes"] <= threshold].copy()

if origins["origin_id"].duplicated().any():
    raise ValueError("Origins must have one population row per origin.")
if facilities["facility_id"].duplicated().any():
    raise ValueError("Facilities must have one capacity row per facility.")
if (origins["population"] < 0).any():
    raise ValueError("Population cannot be negative.")
if (facilities["capacity"] < 0).any():
    raise ValueError("Facility capacity cannot be negative.")

# Step 1: sum demand reachable by each facility.
facility_demand = (
    pairs.merge(origins[["origin_id", "population"]], on="origin_id")
    .groupby("facility_id", as_index=False)["population"]
    .sum()
)

ratios = facilities[["facility_id", "capacity"]].merge(
    facility_demand, on="facility_id", how="left"
)
ratios["population"] = ratios["population"].fillna(0)

# Facilities with zero reachable demand need an explicit policy.
# Keep their ratio undefined rather than silently dividing by zero.
ratios["supply_demand_ratio"] = ratios["capacity"] / ratios["population"]
ratios.loc[ratios["population"] == 0, "supply_demand_ratio"] = pd.NA

# Step 2: sum ratios for facilities reachable from each origin.
access_by_origin = (
    pairs.merge(
        ratios[["facility_id", "supply_demand_ratio"]],
        on="facility_id",
        how="left",
    )
    .groupby("origin_id", as_index=False)["supply_demand_ratio"]
    .sum(min_count=1)
    .rename(columns={"supply_demand_ratio": "access_2sfca"})
)

result = origins.merge(access_by_origin, on="origin_id", how="left")
```

The example uses a binary threshold and assumes a facility serves every origin within the threshold equally. For a weighted variant, multiply each demand contribution in Step 1 and each facility ratio contribution in Step 2 by a declared impedance weight. Verify the exact formula and units before implementation.

### Scaling and performance

- Use spatial indexes to limit candidate pairs for distance-based calculations.
- For networks, route only plausible origin-facility pairs and reuse shortest-path results where possible.
- Use chunking or database-backed workflows for large datasets.
- Avoid unnecessary conversion between GeoDataFrames and plain DataFrames.
- Keep intermediate data versioned or reproducible from documented scripts.
- Store large pair tables in Parquet or a spatial database, not only in memory.

## Assumptions to record

At minimum, document:

1. **Population definition**: resident, daytime, age-specific, disease-specific, or another measure.
2. **Facility definition**: which facilities and services are eligible; treatment of closures and partial services.
3. **Supply measure**: facilities, clinicians, beds, visits, appointments, or another capacity measure; source and date.
4. **Location representation**: addresses, facility entrances, area centroids, population-weighted points, or grid cells.
5. **Travel mode and time**: walking, driving, transit, cycling, or another mode; time of day and schedule assumptions.
6. **Impedance**: network or Euclidean distance, decay function, parameters, thresholds, and units.
7. **Catchment treatment**: binary, weighted, fixed, variable, or otherwise.
8. **Demand allocation**: whether residents can use any facility and how competition is represented.
9. **Study boundary**: treatment of cross-boundary facilities and population.
10. **Time period**: reference date of input data and scenarios.

## Common errors and how to avoid them

- **Using longitude/latitude for planar distances.** Reproject or use an appropriate geodesic method.
- **Treating a centroid as the location of every resident in a large area.** Use finer population geography, weighted points, or population grids; test sensitivity to the location representation.
- **Ignoring facilities just outside the study boundary.** Include a buffer or regional provider data sufficient to represent realistic travel options.
- **Using an inappropriate network or mode.** Match the network to the travel mode and target population; document restrictions and gaps.
- **Using straight-line distance as travel time without justification.** Account for barriers, street layout, and mode when material.
- **Treating all facilities as interchangeable.** Filter by service type, eligibility, capacity, operating status, and population served.
- **Mixing incompatible supply and demand units.** Define what a capacity-to-population ratio means and keep denominators consistent.
- **Silently dropping nulls or invalid geometries.** Report exclusions and assess whether they are spatially clustered.
- **Using network costs that represent distance while labeling them minutes.** Validate edge weights, units, and routing outputs.
- **Assuming a zero value means no access.** Distinguish a true zero from missing data, no eligible facilities, a routing failure, or an undefined ratio.
- **Summing overlapping service categories incorrectly.** Check for duplicated facilities or capacity counted in multiple categories.
- **Comparing scores from different model specifications.** Hold definitions constant or clearly describe changes before making comparisons.
- **Publishing precise-looking scores without uncertainty.** Report sensitivity, limitations, and appropriate precision.

## Expected outputs

A reproducible analysis should usually produce:

- A point, polygon, or raster layer with one or more accessibility indicators.
- A table of indicator values keyed to stable geographic or origin identifiers.
- A data dictionary with units, direction, method, and interpretation.
- A method record containing input sources, dates, CRS, parameters, thresholds, and software versions.
- A quality-control report covering excluded records, missing values, routing failures, and validation results.
- Maps and summary statistics appropriate to the question.
- Sensitivity results for important assumptions where those assumptions are uncertain.

The result should make it possible for another analyst to recreate the indicator from the same data and configuration.

## Validation and verification

### Input validation

Check:

- Expected row counts and identifier uniqueness.
- Valid CRS definitions and consistent units.
- Geometry validity and spatial plausibility.
- Population and capacity ranges.
- Facility eligibility and duplicate handling.
- Dates and coverage compatibility.

Produce a data-quality summary before calculating indicators.

### Calculation checks

Use explicit assertions or tests:

- Nearest distance is nonnegative.
- Travel times are nonnegative and expressed in the documented unit.
- Threshold-based counts are zero or greater.
- Ratios are finite where their denominators are positive.
- All expected origins appear in the final output, including zero-access origins.
- A simple hand-calculated example agrees with the code.
- Increasing a threshold does not reduce a cumulative-opportunity count.
- Adding an eligible facility with positive capacity should not reduce a basic noncompetitive cumulative-access score; for capacity-competition methods, interpretation can be more complex, so test expected behavior for the implemented formula.
- A facility’s calculated catchment population matches a direct calculation on a small test dataset.

### Spatial and network checks

- Map demand points, facilities, study boundaries, and a sample of routes.
- Confirm that routes do not cross prohibited barriers or use inappropriate edges.
- Compare network distances with straight-line distances; investigate cases where the network cost is unexpectedly smaller or disproportionately large.
- Identify disconnected origins and report whether they are real or routing/data failures.
- Check facilities and demand near the study boundary to identify truncation effects.

### External and face-validity checks

Where possible:

- Compare estimates with observed patient flows, appointment data, travel surveys, service areas, or established local benchmarks.
- Ask domain experts whether rankings and mapped patterns are plausible.
- Compare with a simpler baseline such as nearest-facility distance.
- Investigate outliers and unexpected geographic patterns rather than assuming they are errors or truths.

### Sensitivity analysis

Vary assumptions that could materially affect conclusions, such as:

- Travel mode and time of day.
- Thresholds or decay parameters.
- Facility inclusion rules and capacity measures.
- Population geography or location representation.
- Catchment size and treatment of cross-boundary facilities.
- Network source or speed assumptions.

Report whether the main conclusions, rankings, or priority areas persist. If conclusions change substantially, present the result as assumption-sensitive rather than definitive.

## Equity analysis and reporting

For equity comparisons:

- Use consistent indicator definitions, dates, and denominators across groups.
- Distinguish individual-level characteristics from area-level proxies.
- Avoid ecological inference: an area-level score does not establish an individual’s access.
- Report distributions and lower-tail access, not only averages.
- Consider population-weighted summaries where the policy question concerns people rather than land area.
- Compare results by relevant demographic, socioeconomic, rurality, or service-need groups only when data quality and privacy rules permit.
- Do not interpret geographic differences as causal effects without an appropriate design.
- Apply small-number suppression or aggregation rules before releasing sensitive health or population data.

## Communication checklist

Before publishing, confirm that the report states:

- What “accessibility” means in this analysis.
- Which services, people, facilities, and travel modes are included.
- The indicator’s units and whether higher or lower values indicate better access.
- The travel-time or distance method and its limitations.
- The reference dates and spatial resolution of the inputs.
- Key assumptions, sensitivity results, and known data gaps.
- Whether values represent potential geographic access, not actual use or quality of care.

A clear map should not replace a clear method. Include enough metadata for readers to understand what the scores represent and where they may be misleading.