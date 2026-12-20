---
name: healthcare-service-area-analysis
description: Plan, implement, validate, and explain Python-based GIS analyses of healthcare facility service areas, travel-time accessibility, and population coverage.
---

# Healthcare Service-Area Analysis

## Purpose

Use this skill when analyzing where healthcare facilities can be reached from, which populations they serve, or how access varies across geography and population groups. It covers network-based service areas, facility catchments, population coverage, and spatial accessibility measures.

A “service area” is not a single standardized measure. Before analysis, establish whether the task concerns:

- **Reachability:** areas reachable from a facility within a distance or time threshold.
- **Coverage:** population or places within reach of one or more facilities.
- **Assignment:** the nearest, fastest, or otherwise preferred facility for each origin.
- **Accessibility:** the availability of suitable facilities relative to travel impedance, population need, and sometimes facility capacity.
- **Utilization or actual service patterns:** where patients actually go. This requires utilization data; modeled reachability alone does not establish where people receive care.

Clearly label the measure used. Do not describe modeled accessibility as observed utilization.

## Core concepts

### Service-area geometry

A service-area polygon represents locations reachable from a facility under a specified travel mode, network, and cost threshold. For example, “within 20 minutes by car” is incomplete unless the network, departure conditions, and routing assumptions are also stated.

A service area may be:

- A **network-based area**, derived from paths and travel costs on a transportation network.
- An **Euclidean buffer**, derived from straight-line distance.
- A **raster or grid-based reachability surface**, often used for multimodal or large-area accessibility.
- A **cumulative catchment**, formed by combining multiple facilities’ service areas.

Service-area polygons can be approximate representations of network reachability. The geometry-generation method matters: a polygon based on reachable nodes is not necessarily the exact boundary of the reachable street network.

### Catchment and facility assignment

A catchment assigns origins—such as census units, addresses, or population grid cells—to facilities under a rule. Common rules include:

- Nearest facility by straight-line distance.
- Lowest network travel time.
- Fastest route under a specified mode and departure time.
- Choice among facilities using a travel-decay function, capacity, or service suitability.

Catchments are model outputs, not necessarily actual patient markets. Patients may select facilities based on insurance, referrals, quality, language, specialty, capacity, or personal preferences.

### Accessibility measures

Choose a measure that matches the policy or operational question:

- **Within-threshold coverage:** number or share of people within a specified travel time of at least one eligible facility.
- **Nearest-facility travel time:** minimum travel cost from each origin to an eligible facility.
- **Facility counts within threshold:** number of eligible facilities reachable from each origin.
- **Travel-time-weighted access:** facilities contribute less as travel time increases.
- **Capacity-adjusted access:** accounts for supply, such as providers, beds, appointments, or service volume, relative to population demand.
- **Two-Step Floating Catchment Area (2SFCA):** estimates supply per population within facility catchments, then sums access at population origins.
- **Enhanced 2SFCA / gravity measures:** apply distance-decay weights and may use multiple travel modes or variable catchments.

A threshold measure is easy to communicate but changes abruptly at the cutoff. Gravity-based measures can represent gradual decay but depend on a defensible decay function. Capacity-adjusted methods require valid, comparable supply and demand data.

## Required inputs and assumptions

Record the following before analysis:

1. **Healthcare service definition**
   - Facility types and included services.
   - Whether facilities must be open, accepting patients, or eligible for a specific population.
   - Whether specialty, quality, language, insurance acceptance, or other suitability criteria matter.

2. **Facilities**
   - Stable facility ID, coordinates or geometry, type, status, and relevant capacity.
   - Source date and known completeness limitations.
   - Deduplication and geocoding rules.

3. **Population or demand**
   - Population count and geographic unit, such as census block, tract, or grid cell.
   - Population subgroup if the question concerns equity or a specific service population.
   - Population year and any suppression, interpolation, or allocation method.

4. **Travel model**
   - Mode: driving, walking, transit, cycling, or a specified combination.
   - Travel-cost metric: distance, time, fare, or generalized cost.
   - Road/path network source, date, coverage, and restrictions.
   - Departure time or time period for time-dependent travel.
   - Treatment of ferries, private roads, barriers, turn restrictions, and one-way streets.
   - Thresholds and their justification.

5. **Spatial framework**
   - Analysis extent, coordinate reference system, geographic units, and aggregation rules.
   - Whether origins are points, polygons, or grid cells.
   - How polygon populations are represented, such as centroid, population-weighted point, or raster allocation.

Make assumptions visible in metadata and reporting. If inputs do not support the requested interpretation, say so and offer a narrower, defensible analysis.

## Choosing a method

| Question | Suitable method | Important caveat |
|---|---|---|
| What land is within a simple radius? | Euclidean buffer | Ignores barriers and travel networks; use only when appropriate to the question or as a screening approximation. |
| What places can a facility reach by road within a time threshold? | Network service area / isochrone | Depends on network quality, travel speeds, and polygon construction. |
| How many people are within a travel-time threshold? | Network travel costs plus population overlay or origin-to-facility travel matrix | Avoid counting entire large polygons as uniformly accessible when population is unevenly distributed. |
| Which facility is closest by travel time? | Network shortest-path assignment | “Closest” does not imply suitable, available, or chosen. |
| How does access vary with supply and demand? | 2SFCA, enhanced 2SFCA, or gravity model | Requires carefully defined capacity, catchments, demand, and decay. |
| Where do patients actually receive care? | Patient utilization analysis, with appropriate privacy protections | A service-area model cannot substitute for utilization data. |
| How does access differ across population groups? | Stratified accessibility or coverage analysis | Compare like-for-like denominators, geography, and service eligibility; report uncertainty and data limitations. |

## Recommended workflow

### 1. Translate the question into an estimand

Write a one-sentence definition of the quantity to estimate. For example:

> “Estimate the share of residents in each census tract whose population-weighted origin is within 30 minutes’ weekday driving time of at least one open primary-care clinic.”

Specify the population, facility eligibility, mode, threshold, period, origin representation, and aggregation level. Avoid vague requests such as “map access” without defining access.

### 2. Inspect and prepare data

Use Python tools appropriate to the data size and environment:

- **GeoPandas / Shapely:** vector data processing.
- **pyproj:** coordinate transformations.
- **OSMnx / NetworkX:** OpenStreetMap network retrieval and graph analysis.
- **rasterio / xarray:** raster and grid workflows.
- **scipy / scikit-learn:** spatial indexing and nearest-neighbor operations.
- **pandas / NumPy:** tabular processing and summaries.
- **Parquet / GeoParquet:** efficient intermediate storage.

Check coordinate systems, geometry validity, duplicate facilities, missing coordinates, population totals, facility status, and coverage of the network. Use a projected CRS with suitable units for distance and area calculations. Do not measure planar distances or areas in a geographic CRS.

Example input checks:

```python
import geopandas as gpd

facilities = gpd.read_file("facilities.gpkg")
origins = gpd.read_file("origins.gpkg")

assert facilities.crs is not None
assert origins.crs is not None

facilities = facilities.to_crs(origins.crs)
facilities = facilities[facilities.geometry.notna() & ~facilities.geometry.is_empty]
origins = origins[origins.geometry.notna() & ~origins.geometry.is_empty]

if not facilities.geometry.is_valid.all():
    facilities["geometry"] = facilities.geometry.make_valid()

if not origins.geometry.is_valid.all():
    origins["geometry"] = origins.geometry.make_valid()
```

Choose a local projected CRS for regional work. For multi-region or national analysis, use suitable regional projections or geodesic/routing methods instead of assuming one projection is appropriate everywhere.

### 3. Build or select the travel network

Use a network source that represents the intended mode and geography. Check that:

- The graph covers all origins and facilities plus a reasonable margin.
- Edges have usable costs, such as length, travel time, or generalized cost.
- Directionality and access restrictions are respected.
- Walking and driving networks are not treated as interchangeable.
- Transit analysis uses schedules, service calendars, transfer rules, and time of day where relevant.
- Network versions and retrieval dates are recorded.

OpenStreetMap is useful but may have local completeness and access-tag limitations. A routing API or commercial network may be more appropriate when turn restrictions, time-dependent traffic, or validated travel-time estimates are required. Follow data-source terms and rate limits.

For a basic road graph, OSMnx can retrieve a drivable network and calculate approximate edge travel times when speeds are estimated. These speeds are assumptions, not observed travel times:

```python
import osmnx as ox

# Example only: define a study boundary and an appropriate network type.
G = ox.graph_from_polygon(study_boundary, network_type="drive", simplify=True)

# Estimate speeds using an explicit, documented speed assumption or a
# justified regional speed table. Do not treat defaults as ground truth.
G = ox.add_edge_speeds(G, hwy_speeds=regional_speed_kph, fallback=30)
G = ox.add_edge_travel_times(G)
```

Use compatible distance units. Confirm that edge lengths and travel times are present, positive where expected, and plausible. Where travel time is the cost, ensure the routing algorithm minimizes `travel_time`, not `length`.

### 4. Snap origins and facilities to the network

Convert point locations to suitable network nodes or edges using a spatially appropriate nearest-network operation. Inspect snap distances and flag implausible values. A facility located far from the snapped road may be misgeocoded, outside the network, or connected by a missing access road.

Snapping to the nearest node can distort access near divided highways, rivers, or grade-separated roads. Prefer edge-based routing or network tools that respect topology when available. Do not connect a point across a barrier solely because it is geographically close.

### 5. Calculate travel costs or service areas

Common approaches:

- **Routing engine:** calculate point-to-point travel times or isochrones using a routing service with the desired mode and time assumptions.
- **Network shortest paths:** use Dijkstra or another appropriate algorithm on a graph with nonnegative edge costs.
- **Reachable subgraph:** identify nodes reachable within a threshold, then construct an explicitly approximate polygon.
- **Origin–destination matrix:** calculate costs between origins and facilities, often in batches for large datasets.

Example shortest-path cost using NetworkX:

```python
import networkx as nx

# G is a NetworkX graph with a nonnegative "travel_time" edge attribute.
# source_node and target_node must be valid graph node IDs.
minutes = nx.shortest_path_length(
    G,
    source=source_node,
    target=target_node,
    weight="travel_time",
) / 60
```

For directed graphs, preserve directionality. If no route exists, represent the result as unreachable rather than substituting a straight-line distance without labeling the change.

#### Constructing isochrone polygons

A polygon generated from reachable network nodes and their surrounding edges is an approximation. Better options include:

1. Use a routing engine with documented isochrone support.
2. Interpolate reachable edge segments at the threshold, then construct and validate a polygon according to a documented method.
3. Use reachable-node hulls or buffers only for exploratory visualization, label them approximate, and avoid using them for precise coverage claims.

A convex hull around reachable nodes often fills inaccessible gaps and can cross barriers. A union of buffers around nodes may overstate reach. When estimating population coverage, prefer direct origin-to-network travel-time calculations over relying on a coarse isochrone polygon whenever feasible.

### 6. Estimate population coverage and accessibility

For population represented by points or grid cells, calculate each origin’s travel cost to eligible facilities, then aggregate the relevant population. This avoids treating every location inside a large administrative polygon as equally accessible.

If polygon centroids are used, document that they are proxies. For large or irregular polygons, use population-weighted centroids, address-level or grid origins, or allocate population to smaller cells. Do not use geometric centroids without checking whether they fall outside the polygon or in an uninhabited area.

For a threshold coverage measure:

\[
\text{coverage share} =
\frac{\sum_i P_i \mathbf{1}(t_i \leq T)}
{\sum_i P_i}
\]

where \(P_i\) is population at origin \(i\), \(t_i\) is its travel time to the nearest eligible facility, and \(T\) is the threshold. State whether unreachable origins remain in the denominator; generally they should, unless the population universe is explicitly restricted.

For facility counts within threshold, count distinct eligible facilities reachable from each origin. Avoid double-counting duplicate records or counting multiple entrances as separate facilities unless they represent distinct services.

#### 2SFCA outline

A basic 2SFCA calculation proceeds in two steps:

1. For each facility \(j\), calculate its supply-to-demand ratio:
   \[
   R_j = \frac{S_j}{\sum_{k: t_{kj} \leq T} P_k}
   \]
2. For each origin \(i\), sum ratios of reachable facilities:
   \[
   A_i = \sum_{j: t_{ij} \leq T} R_j
   \]

Here, \(S_j\) is a comparable supply measure, \(P_k\) is population or demand, and \(t\) is travel impedance. Enhanced versions may weight supply and demand by a decay function \(w(t)\), use multiple thresholds, or account for facility-specific capacity.

Do not interpret \(A_i\) as a direct probability of receiving care. It is a modeled relative-access index under the chosen assumptions. Document units, catchment rules, decay weights, facility eligibility, and whether capacity values are comparable.

### 7. Summarize, map, and report

Produce outputs suited to the question:

- A validated service-area layer, with threshold, mode, and facility ID.
- An origin-level table with population, travel cost, eligibility, and accessibility metric.
- Aggregated summaries by requested geography or demographic group.
- A map with a clear legend, units, time period, and data caveats.
- A methods note listing data sources, network assumptions, thresholds, CRS, and software versions.

For multi-facility areas, distinguish overlapping service areas from assigned catchments. If a summary counts people covered by “at least one” facility, dissolve or otherwise deduplicate population before summation. If the goal is a count of facility catchments served, overlaps may be relevant and should remain explicit.

## Implementation guidance

### Efficiency and reproducibility

- Process large origin–facility matrices in batches or use sparse representations.
- Use spatial indexes for candidate selection, but do not use straight-line pruning in a way that can exclude valid routes without a proven bound.
- Cache network data and routing results with documented versioning.
- Separate configuration from logic: thresholds, modes, facility filters, and cost fields should be parameters.
- Use stable facility and origin IDs; never rely on row order.
- Preserve raw inputs and write derived data to separate outputs.
- Record package versions, data dates, network settings, and assumptions.

### Suggested output fields

For origin-level results, consider:

- `origin_id`
- `population` or subgroup count
- `nearest_facility_id`
- `travel_time_min`
- `reachable_within_threshold`
- `facility_count_within_threshold`
- accessibility index and its definition
- `network_status` or routing failure reason
- population geography and data year

For service-area features, consider:

- `facility_id`
- facility type and eligibility status
- `mode`
- `threshold_min`
- network source and version/date
- polygon method and approximation flag

## Assumptions and limitations to disclose

- Modeled travel times are not necessarily observed travel times.
- Road speed assumptions may not represent congestion, weather, parking, ambulance response, or time of day.
- A facility’s presence does not establish that it offers the relevant service, has capacity, accepts a patient, or is accessible to that patient.
- Straight-line buffers ignore network barriers and should not be called travel-time areas.
- Administrative population counts may obscure within-unit variation.
- Facility and population data may be incomplete, delayed, or spatially misclassified.
- A single threshold can create arbitrary boundary effects.
- Catchments based on nearest travel time ignore patient choice and service suitability unless these are modeled.
- Aggregate analyses can hide disparities within areas; small-area or subgroup analyses may be needed.
- Results are sensitive to network, threshold, facility eligibility, and population-allocation choices. Consider sensitivity analysis.

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Measuring distance or area in longitude/latitude | Units are angular; measurements are distorted | Reproject to a suitable CRS or use geodesic methods. |
| Using Euclidean buffers as road travel areas | Can cross barriers and misstate access | Use network travel costs or label buffers as straight-line approximations. |
| Routing to a facility’s raw point without checking network access | Can create false routes or implausible snaps | Inspect snap distance, access roads, and network topology. |
| Using the wrong edge weight | Produces distance routes when time routes were intended | Explicitly set and validate the travel-cost field. |
| Treating unreachable routes as zero or omitting them silently | Inflates accessibility or changes the denominator | Preserve unreachable status and report denominator handling. |
| Summing population in overlapping service areas | Double-counts people | Deduplicate origins for “covered by at least one”; retain overlap only when the question requires it. |
| Using polygon area as a proxy for population coverage | Assumes uniform population distribution | Use population counts, grids, or population-weighted origins. |
| Using geometric centroids for large census polygons | May misrepresent where people live | Use population-weighted points or finer-grained population data. |
| Counting facility records without deduplication | Overstates supply and facility counts | Deduplicate by stable ID and inspect duplicate locations/names. |
| Applying one speed assumption everywhere | Hides local variation and may bias results | Use validated or regionally appropriate speeds and test alternatives. |
| Treating approximate isochrone polygons as exact | Overstates geometric precision | Document polygon construction; prefer origin-level routing for coverage. |
| Comparing accessibility scores with different model settings | Differences may reflect methods rather than access | Hold definitions constant or clearly explain the change. |
| Treating 2SFCA scores as observed utilization or probability | Misinterprets a modeled index | Describe them as relative modeled accessibility and state assumptions. |

## Verification and quality assurance

Verification should test both the data and the analytical logic. At minimum:

### Data checks

- Confirm CRS and coordinate units for every layer.
- Check geometry validity, empty geometries, coordinate ranges, and study-area coverage.
- Compare facility and population counts with source totals.
- Review duplicates, missing values, and records excluded by eligibility rules.
- Plot facilities, origins, network edges, and study boundaries together.

### Network checks

- Confirm every facility and origin has a plausible network snap.
- Review a sample of routes on a map and compare them with known roads or an independent routing service.
- Check that costs are nonnegative, finite where expected, and in the correct units.
- Confirm directionality and barriers with test cases, such as a one-way street or river crossing.
- Count unreachable origins and investigate geographic clusters of failures.

### Logic checks

- Every reachable origin must satisfy the selected threshold under the stated cost.
- Nearest-facility time must be less than or equal to the time to any other eligible facility for the same origin.
- Increasing a threshold must not reduce the set of origins considered reachable, all else equal.
- Adding an eligible facility should not worsen nearest-facility travel times, all else equal.
- A facility’s reachable network set should not shrink when its threshold increases.
- Coverage counts should not exceed the population denominator; shares should be between 0 and 1.
- Facility counts should be nonnegative integers and should not include ineligible or duplicate facilities.
- 2SFCA demand denominators and supply values should be positive or have explicitly handled zero cases.

### Sensitivity checks

Recalculate key outputs under plausible alternatives, such as:

- Several travel-time thresholds.
- Alternative speed assumptions or network sources.
- Different origin representations, such as tract centroid versus population-weighted grid.
- Alternative facility eligibility or capacity definitions.
- Alternative decay functions for gravity-based methods.

Report whether conclusions change materially. If they do, describe the analysis as assumption-sensitive rather than presenting one result as definitive.

### Reproducibility checks

- Rerun from raw inputs or documented intermediate data.
- Confirm output row counts, IDs, and aggregate totals.
- Save configuration, code version, data dates, CRS, and package versions.
- Ensure output geometries and units are documented and that no temporary filters remain.

## Privacy and responsible use

Healthcare location analysis may involve sensitive patient, service-use, or small-area data. Use the minimum necessary detail, follow applicable data-use agreements and privacy rules, and avoid publishing identifiable routes or small-cell results. Aggregate or suppress results where needed. Do not infer individual health status from aggregate accessibility measures. Clearly distinguish descriptive model outputs from clinical, operational, or causal conclusions.

## Expected outcome

A sound analysis should produce a reproducible, interpretable estimate of healthcare reachability or accessibility, with:

- A clearly defined population, facility set, mode, travel-cost model, and threshold.
- Spatial outputs and summary tables at appropriate scales.
- Explicit assumptions, data limitations, and treatment of unreachable origins.
- Validation checks and sensitivity results proportionate to the decision being supported.
- Careful wording that does not imply actual patient choice, capacity, or utilization unless those data were modeled.