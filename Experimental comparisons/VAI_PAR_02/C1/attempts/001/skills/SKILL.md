---
name: hospital-proximity-indicators
description: Create, interpret, and validate Python-based GIS indicators of proximity and access to hospitals.
---

# Hospital Proximity Indicators

## Purpose

Use this skill to define, calculate, explain, and validate geographic indicators describing how close people or places are to hospitals. Choose the method to match the question: straight-line proximity, road-network distance, travel time, service-area coverage, facility counts, or capacity-adjusted accessibility.

Do not treat “proximity” and “accessibility” as interchangeable. Proximity measures geographic closeness; accessibility also depends on transport networks, travel mode, capacity, service availability, and sometimes population need.

## Start by clarifying the analysis

Before calculating anything, identify:

1. **Origin units:** addresses, population points, census centroids, grids, or polygons.
2. **Facility representation:** hospital points, entrances, campuses, or polygon boundaries.
3. **Measure:** nearest distance, nearest travel time, facility count, threshold coverage, or a capacity-adjusted measure.
4. **Distance or time basis:** Euclidean, network distance, or route-based travel time.
5. **Thresholds:** for example, within 5 km or 30 minutes. Use thresholds justified by policy, literature, or the study context—not convenient defaults.
6. **Population weighting:** whether each origin counts equally or represents a known population.
7. **Scope and exclusions:** geographic boundary, facility types, operating status, services, transport modes, and reference date.
8. **Intended interpretation:** descriptive proximity, potential access, or realized use. Geographic proximity alone does not measure utilization or quality of care.

If these choices are unspecified, state assumptions explicitly and, where useful, report alternative scenarios.

## Core concepts and measures

### Nearest-facility distance

For each origin \(i\), calculate the distance to the nearest eligible hospital \(j\):

\[
d_i = \min_j d(i,j)
\]

Use a projected coordinate system for Euclidean distance. State whether distance is measured to a facility point, entrance, centroid, or polygon boundary.

**Use when:** comparing geographic closeness or producing a baseline measure where a suitable transport network is unavailable.

**Do not interpret as:** route distance, travel time, or proof that the facility provides the needed service.

### Facility count within a threshold

For origin \(i\) and threshold \(r\):

\[
C_i(r) = \sum_j I(d(i,j) \le r)
\]

This counts eligible facilities within a defined radius or travel-time catchment. Deduplicate origin–facility pairs before counting.

**Use when:** the question concerns the number of options available within a stated distance or time.

**Watch for:** overlapping facilities with multiple records, campuses represented by several points, and counts that ignore facility capacity.

### Coverage within a threshold

For population-weighted origins with population \(P_i\), the share covered is:

\[
\text{Coverage}(r) =
\frac{\sum_i P_i I(d_i \le r)}{\sum_i P_i}
\]

Report the threshold, population denominator, handling of missing population, and whether population is allocated to points or areas.

**Use when:** summarizing the share of a population within a specified distance or travel time.

### Network distance and travel time

Network measures use routes along a transport network rather than straight lines. Travel time additionally requires speeds or travel-time costs. Results depend on network completeness, routing profile, directionality, access restrictions, barriers, and the assumed transport mode.

**Use when:** the question is about plausible travel by road, walking, cycling, transit, or another specified mode.

**Do not assume:** road distance is equivalent to travel time, or that car routing describes access for people without cars.

### Capacity-adjusted accessibility: two-step floating catchment area

A common 2SFCA formulation combines facility supply with nearby population demand:

1. For each facility \(j\), calculate a supply-to-demand ratio:

\[
R_j = \frac{S_j}{\sum_{i: d_{ij} \le t} P_i}
\]

2. For each origin \(i\), sum ratios of facilities within the catchment:

\[
A_i = \sum_{j: d_{ij} \le t} R_j
\]

Here, \(S_j\) is a capacity measure, \(P_i\) is population or demand, and \(t\) is a distance or time threshold. Variants use multiple catchment bands or distance-decay weights.

**Use when:** facility capacity and competing demand matter, and credible supply and population data are available.

**State clearly:** the definition of capacity, catchment, demand population, decay function, and treatment of facilities or populations outside the study boundary. A 2SFCA score is a modeled relative-accessibility indicator, not a direct measure of care received.

## Recommended workflow

### 1. Inspect and document inputs

For each dataset, check:

- Coordinate reference system (CRS), geometry type, extent, and coordinate units.
- Unique and stable origin and facility identifiers.
- Missing, duplicated, or implausible records.
- Facility type, status, service eligibility, and reference date.
- Population, capacity, or other weighting fields.
- Whether locations represent entrances, campuses, centroids, or approximate positions.

Filter hospitals using a documented rule. Do not infer eligibility solely from a facility’s name.

### 2. Establish spatial representation

- Reproject before measuring planar distances or creating buffers.
- Choose a suitable **projected CRS in metres** for the study area. For local or regional work, `estimate_utm_crs()` can be a starting point; confirm that the chosen CRS is appropriate for the area and accuracy required.
- Do not measure distances in longitude/latitude degrees.
- Use a facility entrance or access point when the question concerns travel to the site. A campus centroid or polygon boundary can give a materially different result.
- For polygon origins, decide whether to use a centroid, population-weighted point, grid, or areal calculation. A geometric centroid may fall outside an irregular polygon and can poorly represent where people live.

### 3. Choose a method appropriate to the question

| Question | Suitable measure |
|---|---|
| How close is each origin to a hospital geographically? | Nearest Euclidean distance |
| How many hospitals lie within a radius? | Threshold count |
| What share of residents is within a limit? | Population-weighted threshold coverage |
| How far or how long is a plausible trip? | Network distance or travel time |
| How does capacity compare with surrounding demand? | 2SFCA or a documented variant |

When feasible, compare Euclidean and network results to show the effect of routing assumptions. Do not present a straight-line result as a network result.

### 4. Calculate and summarize

Retain one result per intended analysis unit unless the measure explicitly returns multiple ties or routes. Summarize results using appropriate statistics, such as median and percentiles, and report population-weighted summaries when the question concerns people rather than places.

### 5. Save reproducible outputs

Keep stable IDs and useful provenance fields in outputs, including:

- Indicator name, units, and threshold.
- Distance method, CRS, and travel mode if relevant.
- Facility eligibility rule and data date.
- Population or capacity fields used.
- Analysis date, source datasets, and relevant software or routing settings.

## Python implementation patterns

Typical libraries include `geopandas`, `shapely`, `pandas`, and `numpy`. Network analysis may use `networkx`, `osmnx`, or a routing service. Check installed versions: available GeoPandas operations and parameters vary.

### Load, check, and project data

```python
import geopandas as gpd

origins = gpd.read_file("origins.gpkg")
hospitals = gpd.read_file("hospitals.gpkg")

if origins.crs is None or hospitals.crs is None:
    raise ValueError("Both layers must have a defined CRS.")

if origins["origin_id"].isna().any():
    raise ValueError("origin_id contains missing values.")
if hospitals["hospital_id"].isna().any():
    raise ValueError("hospital_id contains missing values.")

# Replace with an explicitly selected local metric CRS when appropriate.
metric_crs = origins.estimate_utm_crs()
if metric_crs is None:
    raise ValueError("Could not estimate a suitable projected CRS.")

origins_m = origins.to_crs(metric_crs)
hospitals_m = hospitals.to_crs(metric_crs)

if not origins_m.geometry.geom_type.isin(["Point"]).all():
    raise ValueError("This example expects point origins.")
if not hospitals_m.geometry.geom_type.isin(["Point"]).all():
    raise ValueError(
        "This example expects point hospitals; choose and document "
        "an entrance, representative point, or polygon-distance method."
    )
```

`estimate_utm_crs()` is not a universal solution. For large or multi-zone study areas, select a projection appropriate to the geography, or divide the analysis into suitable regions.

### Nearest Euclidean hospital

```python
left = origins_m[["origin_id", "geometry"]].copy()
right = hospitals_m[["hospital_id", "geometry"]].copy()

nearest = gpd.sjoin_nearest(
    left,
    right,
    how="left",
    distance_col="distance_m",
)
```

`sjoin_nearest` can return multiple rows for exact ties. Preserve all ties if they matter. If exactly one hospital per origin is required, apply a documented deterministic tie-breaker, such as the smallest stable `hospital_id`, after confirming that the distances are equal within a stated tolerance. Do not silently treat arbitrary row order as a meaningful tie-break rule.

Check for `NaN` distances or missing hospital IDs; these can indicate no eligible facilities or a spatial/data problem. The resulting distances are in the units of the projected CRS and should be labeled as metres only when that CRS uses metres.

### Count hospitals within a Euclidean radius

```python
radius_m = 10_000  # Example only; choose and justify the threshold.

catchments = origins_m[["origin_id", "geometry"]].copy()
catchments["geometry"] = catchments.geometry.buffer(radius_m)

pairs = gpd.sjoin(
    catchments,
    hospitals_m[["hospital_id", "geometry"]],
    how="left",
    predicate="intersects",
)

counts = (
    pairs.dropna(subset=["hospital_id"])
         .drop_duplicates(["origin_id", "hospital_id"])
         .groupby("origin_id")["hospital_id"]
         .nunique()
         .rename("hospitals_within_radius")
)

result = origins_m[["origin_id"]].merge(
    counts, on="origin_id", how="left"
)
result["hospitals_within_radius"] = (
    result["hospitals_within_radius"].fillna(0).astype(int)
)
```

Buffers approximate circular straight-line catchments. For large radii or analyses requiring geodesic precision, assess projection distortion and use an appropriate geodesic method. For network thresholds, use routed distances or travel times instead of buffers.

### Population-weighted coverage

Assuming `nearest` has one row per origin and includes `distance_m`, and the origin population is in `population`:

```python
import numpy as np

threshold_m = 10_000  # Example only; justify for the study.

coverage_data = nearest.merge(
    origins_m[["origin_id", "population"]],
    on="origin_id",
    how="left",
)

valid = (
    coverage_data["population"].notna()
    & coverage_data["population"].ge(0)
)

denominator = coverage_data.loc[valid, "population"].sum()
if denominator <= 0:
    raise ValueError("Population denominator must be positive.")

covered = (
    coverage_data.loc[valid, "distance_m"].le(threshold_m)
    & coverage_data.loc[valid, "distance_m"].notna()
)

coverage_share = (
    coverage_data.loc[valid, "population"].where(covered, 0).sum()
    / denominator
)
```

If an origin has no eligible hospital, it is not covered. Report how much population was excluded because of missing or invalid population values.

### Network distance or travel time

A robust network workflow typically requires:

1. Obtain or build a network for the intended mode and area.
2. Confirm connectivity, directionality, access restrictions, and edge costs.
3. Snap origins and hospital access points to valid network nodes or edges.
4. Compute shortest paths using distance or a defensible travel-time cost.
5. Preserve unmatched locations and unreachable routes as explicit missing or unreachable results.
6. Record network source, date, routing profile, speed assumptions, and snapping rules.

For moderate datasets, a routing engine or service can produce an origin–destination matrix. For large datasets, avoid routing every origin to every facility unnecessarily; use network search, catchment methods, batching, and caching. Check service limits, licensing, and whether external routing sends sensitive locations to a third party.

### 2SFCA implementation guidance

A practical implementation generally requires an origin–facility matrix containing origin ID, facility ID, modeled distance or time, and any decay weight.

- Define whether `S_j` is staffed beds, physicians, emergency capacity, or another relevant supply measure.
- Use consistent units and a defensible denominator.
- For each facility, sum demand within its catchment, apply any distance-decay weights, and calculate its supply-to-demand ratio.
- For each origin, sum the ratios of facilities it can reach, applying the same documented catchment or decay scheme.
- Prevent duplicate origin–facility pairs.
- Consider edge effects: demand or facilities beyond the study boundary can bias ratios. Use an appropriate buffer or a larger analysis extent, then report results for the target area.

## Assumptions to state

Every result depends on assumptions. Document at least:

- What qualifies as a hospital and whether facilities must be open or provide a specific service.
- What location represents a facility and an origin.
- Whether distance is Euclidean, network distance, or travel time.
- The CRS and units used for planar calculations.
- Threshold selection and the reason for it.
- Population or capacity definition and data date.
- Treatment of missing, duplicated, unreachable, or out-of-area records.
- Whether travel barriers, mode availability, congestion, opening hours, and service quality are represented.

A simple proximity measure typically assumes the selected locations represent access points and that all included hospitals are equivalent. If this is not reasonable, use a more suitable model or qualify interpretation.

## Common errors and how to avoid them

- **Measuring in geographic degrees:** Reproject to an appropriate metric CRS before planar distance or buffering.
- **Using an unsuitable projection:** Check study extent and distortion; large or multi-zone areas may need a different projection or regional processing.
- **Confusing centroid distance with entrance distance:** Use access points where possible; describe the representation used.
- **Treating straight-line distance as travel distance:** Label the metric accurately and use a network for route-based questions.
- **Counting records instead of facilities:** Deduplicate by stable facility ID; decide how to handle multiple campuses or entrances.
- **Ignoring exact nearest-neighbor ties:** Preserve ties or use a stated deterministic rule.
- **Dropping origins with no match:** Retain them and represent the result as unreachable or unavailable, not as zero distance.
- **Misreading zero facility counts:** Zero is valid for a count, but should not be used for missing or unreachable distances.
- **Using a geometric centroid as a population location:** Consider population-weighted points, grids, or finer-resolution population data.
- **Ignoring facility eligibility:** Filter by documented type, service, status, and date.
- **Overlooking network gaps or access restrictions:** Inspect connectivity and routing assumptions; unreachable results may reflect the data, not reality.
- **Using population and facility capacity from incompatible dates or definitions:** Align reference periods and document limitations.
- **Interpreting coverage as actual care:** Coverage measures modeled geographic opportunity, not affordability, availability, quality, or utilization.
- **Using a threshold without justification:** Treat thresholds as analytic choices and test sensitivity to plausible alternatives.

## Expected outcomes

A well-documented analysis should produce:

- A geospatial output with stable origin IDs and the selected indicator.
- Clear units and method labels, such as `nearest_euclidean_distance_m`, `hospitals_within_30min`, or `population_covered_share`.
- A summary suitable for the question, with an explicit denominator and treatment of missing data.
- Reproducible assumptions, source dates, and parameter settings.
- A short interpretation that distinguishes modeled proximity or accessibility from actual healthcare use.

## Quality assurance and verification

Verify results before reporting them:

1. **CRS and units:** Confirm input CRS definitions, projected output CRS, and expected units.
2. **Geometry validity:** Check for empty, invalid, or unexpected geometries; investigate rather than silently discarding them.
3. **IDs and duplicates:** Confirm expected uniqueness and check for duplicate facility and origin records.
4. **Counts and coverage:** Confirm counts are nonnegative integers and population-weighted coverage is between 0 and 1. Inspect the denominator and missing-population total.
5. **Nearest results:** Confirm matched origins have finite, nonnegative distances. Inspect the nearest facility assignments and ties.
6. **Spot checks:** Select several origins and independently calculate or map their nearest facility, buffer matches, or route.
7. **Map review:** Plot origins, hospitals, study boundaries, and sampled catchments or routes. Look for coordinate shifts, unexpected clusters, or misplaced facilities.
8. **Sensitivity checks:** Compare plausible thresholds, facility definitions, origin representations, and—where relevant—Euclidean versus network results.
9. **Network checks:** Test known routes, inspect disconnected components and snapping distances, and distinguish data failures from genuinely unreachable locations.
10. **Reproducibility:** Re-run the workflow from source data and recorded settings; confirm that output row counts and key summaries are stable.

When results are surprising, investigate data, CRS, facility eligibility, and method assumptions before concluding that access is unusually high or low.