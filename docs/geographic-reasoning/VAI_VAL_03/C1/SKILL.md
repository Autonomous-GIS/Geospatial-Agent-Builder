# Hospital Proximity Indicators in Python GIS

## Purpose

Use this skill to design, calculate, interpret, and validate spatial indicators describing how close people or places are to hospitals. It applies to regional planning, health-equity analysis, service coverage studies, and comparisons across places or time.

A proximity indicator is only as meaningful as its definition, data, and assumptions. Make those explicit before calculating results.

## Core distinction: proximity is not access

- **Proximity** describes spatial closeness, commonly as straight-line distance.
- **Network accessibility** describes closeness along a transport network, often using travel distance or travel time.
- **Healthcare accessibility** may also depend on capacity, service type, affordability, opening hours, referral rules, and demand.

Do not label a straight-line distance as travel time, or present a proximity measure as a complete measure of healthcare access.

## Define the indicator before choosing a method

Record these choices:

1. **Who or what is the origin?** Examples: population-weighted grid cells, residential addresses, census areas, or settlements.
2. **What counts as a hospital?** Define facility types, service levels, operating status, and any exclusions.
3. **What is the travel mode and cost?** Examples: walking distance, driving time, public-transport time, or straight-line distance.
4. **What is the indicator?** Examples: nearest-hospital distance, share of population within a threshold, or a capacity-weighted accessibility score.
5. **What is the reporting unit and denominator?** Examples: grid cell, district, or population group.
6. **What geography and period do the inputs represent?** Check boundary versions, facility status dates, population year, and network dates.

Store these decisions alongside the results. Thresholds and facility definitions should be justified for the intended use, not selected solely because they produce convenient-looking maps.

## Common indicators and when to use them

| Indicator | What it measures | Appropriate use | Key limitation |
|---|---|---|---|
| Nearest straight-line distance | Minimum Euclidean distance from each origin to a hospital | Screening, broad comparisons, or when no network is available | Ignores barriers, roads, and travel mode |
| Nearest network distance or time | Least-cost route from each origin to a hospital | More realistic transport-access analysis when a suitable network is available | Depends on network coverage, routing assumptions, and facility access points |
| Within-threshold coverage | Population or origins within a specified distance/time of any hospital | Coverage targets and equity summaries | A threshold is a policy assumption; hospitals are treated as interchangeable |
| Facility count within threshold | Number of hospitals reachable from each origin | Choice or local service-density summaries | Counts do not represent capacity or quality |
| Two-step floating catchment area (2SFCA) | Nearby service capacity relative to nearby population | Capacity-aware accessibility analysis | Results depend on catchments, capacity units, and population estimates |
| Enhanced 2SFCA | Capacity-aware access with distance-decay weights | When nearby options should count more than distant options | Adds parameters that require justification and sensitivity analysis |

## Data and geometry requirements

Typical inputs:

- Hospital locations, preferably entrances or service access points where routing is used.
- Population origins, such as residential points or population grid cells.
- Optional population counts, hospital capacity, road or transport networks, administrative boundaries, and demographic attributes.

Check that:

- Each feature has a stable unique ID.
- Hospital records represent the intended service and are not duplicate site records.
- Coordinates fall in the intended study area and are not swapped.
- Empty, invalid, or null geometries are identified and handled deliberately.
- Population values are nonnegative and use consistent units.
- Facility locations are accessible to the chosen network. A hospital point inside a campus may not be connected to a road graph.

A facility point in the wrong place can produce a technically correct but substantively misleading indicator.

## Coordinate reference systems

- Use a **projected CRS with linear units** for planar distances and buffers. Choose a suitable local projection for the study area.
- Do not calculate metre-based distances or buffers directly in longitude/latitude coordinates.
- For very large areas, multiple projection zones, or global analysis, use geodesic methods or an appropriate geospatial strategy rather than assuming one local projection is accurate everywhere.
- Keep an untouched copy of source data and record the CRS used for calculations.

A common Python stack is GeoPandas, Shapely, pandas, PyProj, and NetworkX. OSMnx can help acquire and prepare OpenStreetMap networks, but a network’s completeness and suitability must still be assessed.

## Recommended workflow

1. **Specify the question and indicator.** Distinguish proximity, network access, coverage, and capacity-aware access.
2. **Inspect the data.** Check schemas, IDs, CRS, geometry types, nulls, duplicates, coordinate ranges, and dates.
3. **Define origins.** Prefer population-disaggregated origins when calculating population experience. Area centroids can misrepresent where people live, especially in large or irregular areas.
4. **Prepare facilities.** Filter to relevant hospitals, resolve duplicates, and confirm operating status and access locations.
5. **Choose the method.** Use projected Euclidean distance for a proximity screen; use a fit-for-purpose network for travel distance/time; use 2SFCA when service capacity and competing population are relevant.
6. **Calculate at the finest defensible origin level.** Aggregate to districts or other reporting areas afterward.
7. **Summarize with an explicit denominator.** Distinguish population-weighted results from unweighted averages across places.
8. **Validate outputs and sensitivity.** Compare against known locations, inspect maps, test edge cases, and vary consequential assumptions.
9. **Document and export.** Save the indicator definition, source versions, CRS, parameters, exclusions, and validation results.

## Straight-line nearest-hospital distance

For point origins and hospital points in a suitable projected CRS, GeoPandas can calculate nearest-feature distances:

```python
import geopandas as gpd

# Reproject both layers to the same suitable projected CRS.
origins_m = origins.to_crs("EPSG:YOUR_LOCAL_PROJECTED_CRS")
hospitals_m = hospitals.to_crs(origins_m.crs)

# Exclude unusable geometries explicitly; do not silently lose records.
origins_m = origins_m.loc[
    origins_m.geometry.notna() & ~origins_m.geometry.is_empty
].copy()
hospitals_m = hospitals_m.loc[
    hospitals_m.geometry.notna() & ~hospitals_m.geometry.is_empty
].copy()

if hospitals_m.empty:
    raise ValueError("No valid hospital geometries remain.")

# Use a stable, unique ID in the origin layer.
if origins_m["origin_id"].duplicated().any():
    raise ValueError("origin_id must be unique.")

nearest = gpd.sjoin_nearest(
    origins_m[["origin_id", "geometry"]],
    hospitals_m[["hospital_id", "geometry"]],
    how="left",
    distance_col="nearest_distance_m",
)
```

Important details:

- `nearest_distance_m` is in the units of the projected CRS; it is metres only if the CRS units are metres.
- Equidistant hospitals can yield multiple rows for one origin. If the indicator is only the minimum distance, reduce to one minimum distance per origin. If assigning a hospital, define a deterministic tie rule or preserve all tied facilities.
- Check that all origins received a match. A missing match may indicate invalid geometry, a CRS problem, or no usable facilities.
- Point-to-point distance does not account for barriers or the actual entrance to a hospital.

For polygon origins, decide what “distance from an area” means. Distance from the polygon boundary, centroid, representative point, or population-weighted residential locations are different indicators. Do not substitute a geometric centroid for population location without stating and evaluating that assumption.

## Threshold coverage and population-weighted summaries

A threshold indicator can be calculated from per-origin distances. For a population-weighted share within threshold \(T\):

\[
\text{Share within } T =
\frac{\sum_i P_i\,\mathbf{1}(d_i \leq T)}
{\sum_i P_i}
\]

where \(P_i\) is the population represented by origin \(i\), and \(d_i\) is its distance or travel time.

```python
import numpy as np

threshold_m = 10_000

# Assume one row per origin after resolving any nearest-feature ties.
covered = nearest.drop_duplicates("origin_id").copy()
covered["within_threshold"] = (
    covered["nearest_distance_m"] <= threshold_m
)

# Join population by stable origin ID and verify the join.
covered = covered.merge(
    population[["origin_id", "population"]],
    on="origin_id",
    how="left",
    validate="one_to_one",
)

if covered["population"].isna().any():
    raise ValueError("Some origins are missing population values.")
if (covered["population"] < 0).any():
    raise ValueError("Population must be nonnegative.")

denominator = covered["population"].sum()
if denominator <= 0:
    raise ValueError("Population denominator must be positive.")

population_share = (
    covered.loc[covered["within_threshold"], "population"].sum()
    / denominator
)
```

Use the same origin universe and denominator when comparing regions or periods, or explain differences. Do not treat missing distances as uncovered unless that interpretation is justified; investigate why they are missing first.

## Network distance and travel time

Use a routable network when the question concerns travel along roads, paths, or transit. The network must reflect the intended mode and restrictions, such as one-way streets, access rules, or pedestrian links.

A typical routing workflow is:

1. Build or obtain a network covering origins and facility access points, with suitable connections to both.
2. Select edge weights:
   - **Length** for network distance.
   - **Travel time** for time-based access, with explicit speed and delay assumptions.
3. Snap origins and hospital entrances to appropriate network nodes or edges.
4. Compute least-cost routes or nearest-facility costs.
5. Review unreachable origins and inspect routes, network gaps, and snapping distances.

For a directed network, calculating each origin’s cost *to* the nearest hospital can be done as a multi-source shortest-path problem on the reversed graph: start from hospital access nodes on the reversed graph, then read costs at origin nodes. This preserves one-way travel direction. With undirected networks, ordinary multi-source routing may be appropriate. For large datasets, use efficient routing tools or graph algorithms rather than routing every origin to every hospital independently.

Illustrative NetworkX pattern, assuming a graph with valid numeric edge weights and already-snapped nodes:

```python
import networkx as nx

# For a directed graph, reverse edges so paths run from each origin
# toward the hospital in the original direction of travel.
search_graph = G.reverse(copy=False) if G.is_directed() else G

cost_to_nearest = nx.multi_source_dijkstra_path_length(
    search_graph,
    sources=set(hospital_access_nodes),
    weight="travel_time_seconds",
)

origin_costs = {
    origin_id: cost_to_nearest.get(node_id)
    for origin_id, node_id in origin_node_by_id.items()
}
```

Validate the graph and edge weights before routing. In particular:

- Confirm that time weights have the intended units and are positive and finite.
- Avoid assigning arbitrary speeds without documenting them.
- Confirm that origins and hospital entrances snap to plausible nodes and that the snap distance is reasonable.
- Treat missing routes as a diagnostic result, not automatically as infinite travel time.
- For public transport, a street network alone is not a transit travel-time model; schedules, transfers, waiting times, and service hours may matter.
- Consider congestion, seasonal conditions, and time of day where relevant.

## Capacity-aware accessibility: 2SFCA

The two-step floating catchment area method is useful when nearby capacity and competing population matter.

For each hospital \(j\), calculate a supply-to-demand ratio:

\[
R_j = \frac{S_j}{\sum_{k: c_{kj} \leq T} P_k}
\]

Then for each origin \(i\), sum ratios for reachable hospitals:

\[
A_i = \sum_{j: c_{ij} \leq T} R_j
\]

where \(S_j\) is a capacity measure, \(P_k\) is population, \(c\) is travel cost, and \(T\) is a catchment threshold.

Use capacity that matches the question, such as staffed beds, clinicians, or service-specific capacity. Facility counts are not a substitute for capacity unless equal facility size is an explicit assumption. Check for zero-demand catchments, missing capacity, overlapping catchments, and duplicate facilities.

Enhanced 2SFCA methods apply distance-decay weights within catchments. State the decay function and parameters, and test how results change when those parameters change. An accessibility score is not automatically a probability or a standardized measure; its units depend on the supply measure and method.

## Aggregation and interpretation

- Compute origin-level indicators first, then aggregate to reporting areas.
- Use population weights for population-experience summaries. An unweighted mean across grid cells answers a different question.
- For an area-level threshold share, use the area’s covered population divided by the area’s relevant total population—not the percentage of area centroids covered unless that is the stated indicator.
- Report distributions as well as averages where possible, such as median and upper-percentile travel time.
- Avoid interpreting a regional average as evidence that all residents have similar access.
- Compare results only when definitions, modes, thresholds, population bases, and input vintages are compatible.

## Common errors and remedies

| Error | Consequence | Remedy |
|---|---|---|
| Measuring in geographic coordinates | Invalid or misleading planar distances | Reproject to an appropriate CRS or use geodesic calculations |
| Mixing CRSs or CRS units | Displaced features or incorrect distances | Check and harmonize CRS before spatial operations |
| Using centroids as population locations without review | Misrepresents access in large or sparsely populated areas | Use population-weighted origins or test alternative origin definitions |
| Treating every facility as equivalent | Overstates access where services or capacity differ | Filter by service and use capacity-aware methods when needed |
| Using straight-line distance as travel time | Overstates realism | Use a validated, mode-specific network model |
| Snapping to a distant or disconnected network node | Implausible routes or false inaccessibility | Inspect snap distances, network connectivity, and access points |
| Ignoring duplicate facilities or records | Inflated facility counts or duplicated supply | Deduplicate using documented facility identifiers and rules |
| Aggregating by unweighted area averages | Gives low-population areas equal influence | Weight by the relevant population or clearly label the statistic |
| Choosing a threshold without rationale | Results may be arbitrary and difficult to compare | Justify the threshold and run sensitivity analysis |
| Silently dropping nulls or unreachable origins | Biased coverage and denominators | Report exclusions and investigate missing values |
| Treating 2SFCA scores as probabilities | Unsupported interpretation | Explain score units, inputs, and relative meaning |

## Verification and quality assurance

At minimum, test the following:

### Input checks

- Expected CRS is present and geometries are valid and nonempty.
- Coordinates and features fall within a plausible study extent.
- Facility and origin IDs are unique where required.
- Facility counts before and after filtering are reported.
- Population and capacity values have plausible ranges, units, and missing-value rates.

### Calculation checks

- Distances are nonnegative, finite when a match exists, and expressed in documented units.
- A hospital placed at an origin produces zero distance.
- A simple synthetic test with known coordinates produces the expected distance.
- Network routes use the intended direction and cost field; a one-way test case can reveal reversed-routing errors.
- The number of origin results matches the expected number of valid origins, unless exclusions are documented.
- Population-weighted shares lie between 0 and 1, and their denominators match the stated population universe.
- For threshold coverage, increasing the threshold should not reduce the covered population, provided the same valid origins and costs are used.

### Spatial and substantive checks

- Map origins, hospitals, and results together. Look for misplaced facilities, edge artifacts, unexplained gaps, and suspiciously uniform results.
- Inspect a sample of routes and nearest-facility assignments, including rural, urban, boundary, and outlier locations.
- Compare straight-line and network results; large differences may be real but should be explainable.
- Compare totals and facility counts against trusted source summaries.
- Run sensitivity tests for plausible alternative thresholds, origin representations, facility definitions, network assumptions, and capacity measures.

## Expected outputs

A useful analysis commonly produces:

1. An origin-level table or layer with stable IDs, indicator value, matched facility where applicable, population, and status or quality flags.
2. Aggregated summaries with explicit denominators and weighting rules.
3. A map suitable for inspection and communication.
4. A metadata record describing source versions, dates, CRS, method, thresholds, units, exclusions, and parameters.
5. Validation notes and sensitivity results.

The result should allow another analyst to reproduce the calculation and understand what the indicator does—and does not—claim to measure.