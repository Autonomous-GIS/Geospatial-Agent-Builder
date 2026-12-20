---
name: healthcare-accessibility-gis
description: Reusable methods and implementation guidance for assessing geographic access to healthcare with Python GIS tools.
---

# Healthcare Accessibility Assessment with Python GIS

## Purpose

Use this skill to design, implement, validate, and explain spatial analyses of access to healthcare. It applies to questions such as:

- Which populations are far from a particular type of care?
- How many facilities, beds, clinicians, or services can people reach within a travel-time threshold?
- How does capacity compare with population need?
- Which areas or population groups experience lower relative accessibility?
- How would access change under a proposed facility, service, or transport scenario?

Accessibility is not the same as health outcome, utilization, quality, affordability, or clinical adequacy. State which dimensions are measured and which are not.

## Core principles

1. **Define the question before choosing the metric.** “Access” can mean proximity, reachable options, capacity relative to demand, or a broader combination.
2. **Use a defensible travel model.** Network travel time is usually preferable to straight-line distance when roads, paths, travel mode, or barriers matter.
3. **Represent healthcare supply meaningfully.** A facility point is not equivalent to a service, clinician, appointment, bed, or unit of capacity.
4. **Represent population and need explicitly.** Total population may be an inadequate demand measure for specialized or age-specific services.
5. **Report assumptions and uncertainty.** Thresholds, speeds, catchment rules, data coverage, and spatial aggregation can materially alter results.
6. **Validate the analysis independently.** Plausible-looking maps do not demonstrate correctness.

## 1. Scope the analysis

Before processing data, record:

- **Care type:** primary care, emergency, maternity, mental health, pharmacy, specialty care, or another defined service.
- **Study area:** boundary, date, and whether surrounding areas are needed to account for cross-boundary access.
- **Population groups:** total population, age bands, condition-specific need, insurance group, or other relevant demand measure.
- **Supply measure:** facility count, clinicians in full-time equivalents (FTE), beds, appointments, service capacity, or another measure.
- **Travel mode:** driving, walking, public transit, cycling, emergency transport, or a specified combination.
- **Time period:** data reference dates, network conditions, service hours, and any peak/off-peak assumption.
- **Accessibility concept:** nearest service, cumulative opportunities, gravity-based access, or supply-to-demand access.
- **Decision use:** screening, comparison, planning, or operational routing. Do not imply a level of precision the data cannot support.

For specialized care, distinguish the location of an organization from the location and availability of the particular service. A hospital may not offer every service every day.

## 2. Common accessibility measures

Let \(i\) denote a population origin, \(j\) a healthcare destination, \(t_{ij}\) travel cost from \(i\) to \(j\), and \(S_j\) the supply at \(j\).

### 2.1 Nearest-facility travel cost

\[
T_i = \min_j t_{ij}
\]

Use when the question is about proximity to at least one eligible service. Report unreachable origins separately; do not silently assign them an arbitrary large value.

**Limitations:** ignores capacity, competition, choice, and the availability of alternatives.

### 2.2 Cumulative opportunities

\[
A_i(T) = \sum_j S_j \mathbf{1}(t_{ij} \leq T)
\]

This counts facilities or sums their capacity within a specified threshold \(T\). It is intuitive for questions such as “How many clinics are reachable within 30 minutes?”

**Limitations:** treats a destination just inside the threshold as fully accessible and one just outside as inaccessible. It does not account for competing demand unless supply is adjusted.

### 2.3 Gravity or distance-decay access

\[
A_i = \sum_j S_j f(t_{ij})
\]

Here \(f(t)\) decreases with travel cost. Examples include an exponential decay \(f(t)=e^{-\beta t}\) and a power decay \(f(t)=t^{-\alpha}\), with suitable handling at zero.

Use when access is expected to decline gradually with travel cost rather than stop at a hard boundary. Choose and justify the decay function and parameters; do not select them solely because they produce a preferred map.

**Limitations:** a basic gravity score can ignore provider capacity and demand competition.

### 2.4 Two-Step Floating Catchment Area (2SFCA)

The standard 2SFCA method estimates a supply-to-demand ratio around each provider, then sums those ratios around each population origin.

**Step 1 — provider ratio**

\[
R_j =
\frac{S_j}
{\sum_k P_k \mathbf{1}(t_{kj} \leq T)}
\]

**Step 2 — access at origin**

\[
A_i =
\sum_j R_j \mathbf{1}(t_{ij} \leq T)
\]

Here \(P_k\) is demand at origin \(k\). Interpret \(A_i\) as a relative supply-to-demand access score under the chosen catchments—not as a probability of receiving care or a guaranteed number of appointments.

Use 2SFCA when provider capacity and competing population demand are important. It is useful for comparing relative spatial access across places or scenarios.

### 2.5 Enhanced 2SFCA and continuous variants

Enhanced 2SFCA (E2SFCA) applies weights to distance or time bands:

\[
R_j =
\frac{S_j}
{\sum_k P_k w(t_{kj})},
\qquad
A_i =
\sum_j R_j w(t_{ij})
\]

A continuous variant may use a smooth decay function in place of bands. Define the weighting function, band edges, and normalization explicitly. Different implementations may produce different score scales.

Use these variants when a single hard threshold is too coarse and there is evidence or a defensible rationale for graded catchment weights.

### Choosing a measure

| Question | Suitable starting measure |
|---|---|
| How long does it take to reach the closest service? | Nearest-facility travel cost |
| How many services or how much capacity is within a threshold? | Cumulative opportunities |
| How does access decline with travel impedance? | Gravity measure |
| How does supply compare with competing population demand? | 2SFCA or a justified variant |
| How do results change if a new facility opens? | Recompute the selected measure under baseline and scenario |

Do not combine or compare scores from different measures as if they shared the same interpretation or units.

## 3. Data requirements and preparation

### Demand data

Potential sources include census populations, population grids, administrative estimates, or purpose-specific demand estimates.

For each demand dataset, document:

- reference date and geography;
- population definition and units;
- age, condition, or other subgroup definitions;
- whether values are counts, rates, or modeled estimates;
- missing, suppressed, or imputed values.

Use population-weighted points or fine-resolution population grids when available. Geometric polygon centroids can fall outside their polygons and may misrepresent where people live. A point-on-surface is not a substitute for a population-weighted location.

For areal population data, consider the effect of aggregation and the modifiable areal unit problem (MAUP). Do not split totals across smaller areas without documenting the interpolation method. When using areal interpolation, preserve totals and validate the allocation.

### Healthcare supply data

Normalize facility records before analysis:

- verify that each record provides the service being assessed;
- resolve duplicate records and multiple names for one site;
- distinguish campuses, buildings, departments, and service locations;
- geocode addresses and inspect uncertain or unmatched records;
- retain source, date, and location confidence;
- separate facility counts from capacity measures.

Where available, use service-specific capacity such as clinician FTE, beds, appointment slots, or annual service volume. If only facility counts are available, describe the result as facility availability rather than capacity.

Do not infer that a facility is open, accepting patients, in-network, or clinically suitable from its point location alone.

### Spatial reference and geometry checks

Use a suitable projected coordinate reference system (CRS) for local distance, buffering, and network operations. Preserve the source CRS and record any transformation. For broad or multi-region studies, select an appropriate regional projection or use geodesic methods where needed; one local projection may not be suitable everywhere.

Check for:

- missing, invalid, or empty geometries;
- duplicate points and implausible coordinates;
- records outside the study region;
- geometry and CRS mismatches;
- inconsistent coordinate order or units.

Keep the analysis area separate from the data-download area. Include a buffer around the study area when building or downloading a network so that origins near the boundary can reach destinations just outside it.

## 4. Travel impedance and networks

### Network travel time

Use network travel time when mode, directionality, connectivity, or barriers matter. Travel time depends on the routing network, edge costs, turn restrictions, speed assumptions, and potentially time of day.

For road networks, consider:

- one-way roads and turn restrictions;
- road class and realistic speeds;
- access restrictions and private roads;
- traffic assumptions and road closures;
- ferry links where relevant.

For walking or cycling, use networks appropriate to that mode and account for pedestrian access, crossings, stairs, trails, and barriers where data allow. A car network is not a valid walking network merely because it is routable.

For public transit, travel time may require schedules, service calendars, transfer penalties, waiting time, walking access, and time-of-day assumptions. Straight-line buffers around transit stops are not a substitute for an origin-to-destination transit journey model.

For emergency care, ordinary driving time may not represent ambulance response time, dispatch processes, hospital capability, or transfer availability. Label such estimates accordingly.

### Straight-line distance

Euclidean or geodesic distance is faster to calculate and can be suitable for early screening, sparse network areas, or settings where a validated network is unavailable. It generally does not represent actual journey time. State its limitations and avoid presenting it as travel time.

## 5. Python implementation pattern

A typical stack is:

- `geopandas` and `shapely` for vector data;
- `pandas` and `numpy` for tabular processing;
- `osmnx` and `networkx` for network acquisition and routing;
- `scipy.sparse` for large origin-destination matrices;
- `rasterio` and `xarray` for raster demand or outputs;
- `matplotlib` or a suitable web-mapping library for visualization.

Confirm library versions and APIs in the execution environment. Do not assume that an example from another OSMnx release is directly compatible.

### 5.1 Prepare and check points

```python
import geopandas as gpd

origins = gpd.read_file("population_origins.gpkg")
facilities = gpd.read_file("healthcare_facilities.gpkg")

if origins.crs is None or facilities.crs is None:
    raise ValueError("Both datasets must have a defined CRS.")

origins = origins.to_crs("EPSG:4326")
facilities = facilities.to_crs("EPSG:4326")

origins = origins.loc[
    origins.geometry.notna() & ~origins.geometry.is_empty
].copy()
facilities = facilities.loc[
    facilities.geometry.notna() & ~facilities.geometry.is_empty
].copy()

if "population" not in origins:
    raise ValueError("Origins require a population/demand field.")
if (origins["population"] < 0).any():
    raise ValueError("Population/demand values must not be negative.")
```

Validate facility eligibility, service type, and capacity fields before routing. Do not silently turn missing capacity into zero unless that is the documented meaning.

### 5.2 Build or obtain a routable graph

For example, OSMnx can retrieve a mode-specific graph around a buffered study area. Choose the graph area and network type deliberately. Ensure the network extends beyond study boundaries enough to represent cross-boundary journeys.

Before routing, the graph needs a meaningful cost attribute. For driving, speed and travel-time estimates may be derived from road attributes, but default speeds are assumptions, not observed journey times. For walking, assign mode-appropriate costs rather than applying car-speed assumptions.

A schematic OSMnx workflow is:

```python
import osmnx as ox

# study_polygon must be in EPSG:4326 and include a suitable external buffer.
G = ox.graph_from_polygon(study_polygon, network_type="drive")
G = ox.project_graph(G)

# Configure speed assumptions explicitly for the selected mode and region.
# Use OSMnx speed and travel-time helpers only after reviewing their
# assumptions and confirming the relevant API for the installed version.
```

Do not use the schematic speed configuration blindly. Record the source and rationale for speeds, and consider multiple speed or congestion scenarios where they could affect decisions.

### 5.3 Snap origins and facilities to the graph

Project point data into the graph CRS before nearest-node snapping. Snapping can connect a point to the wrong road if the location is inaccurate, separated by a barrier, or far from a valid access point. Record snap distances and inspect outliers.

Conceptually:

```python
# Convert points to the graph's projected CRS, then use an appropriate
# nearest-network-node operation, such as ox.distance.nearest_nodes.
# Store the resulting node IDs and point-to-node snap distances.
```

Do not assume that the nearest graph node is an accessible entrance. For hospitals and large campuses, use appropriate entrances or access points when available.

### 5.4 Compute a bounded network travel-cost matrix

For moderate data sizes, run shortest-path searches from each distinct origin node, stopping at the largest relevant travel-time threshold. Costs must use consistent units—for example, seconds in the graph and seconds in the threshold.

```python
import networkx as nx
import pandas as pd

def bounded_cost_pairs(G, origin_nodes, destination_nodes,
                       weight="travel_time", cutoff=None):
    """
    Return reachable origin-destination pairs and their network costs.

    origin_nodes and destination_nodes are ordered sequences of graph node IDs.
    `cutoff` must use the same units as the selected edge weight.
    """
    # A destination node may represent multiple facility records.
    destinations_by_node = {}
    for j, node in enumerate(destination_nodes):
        destinations_by_node.setdefault(node, []).append(j)

    rows = []
    for i, source in enumerate(origin_nodes):
        if source not in G:
            continue

        costs = nx.single_source_dijkstra_path_length(
            G, source, cutoff=cutoff, weight=weight
        )
        for node, cost in costs.items():
            for j in destinations_by_node.get(node, []):
                rows.append((i, j, cost))

    return pd.DataFrame(rows, columns=["origin_idx", "facility_idx", "cost"])
```

This simple implementation is appropriate for modest problem sizes, not necessarily for millions of origins. For large jobs:

- use a sparse origin-destination representation;
- group origins that snap to the same node;
- restrict searches to the maximum needed catchment;
- consider routing engines or libraries designed for large-scale matrices;
- process in reproducible batches and preserve node-to-record mappings.

Do not construct a dense matrix if most origin-destination pairs are unreachable or outside the maximum threshold.

### 5.5 Calculate common measures

Assume `pairs` contains `origin_idx`, `facility_idx`, and `cost`; the origin and facility tables are in the same index order as those values.

```python
T = 30 * 60  # 30 minutes in seconds, if cost is travel_time in seconds

eligible = pairs.loc[pairs["cost"] <= T].copy()

# Cumulative facility count within threshold
facility_count = (
    eligible.groupby("origin_idx")["facility_idx"]
    .nunique()
)

# Cumulative capacity within threshold
capacity = facilities["capacity"]
eligible = eligible.assign(
    capacity=eligible["facility_idx"].map(capacity)
)
capacity_access = eligible.groupby("origin_idx")["capacity"].sum()

# Nearest reachable travel cost
nearest_cost = pairs.groupby("origin_idx")["cost"].min()
```

Reindex outputs to all origins, preserving missingness for unreachable origins:

```python
origin_ids = pd.RangeIndex(len(origins))

facility_count = facility_count.reindex(origin_ids, fill_value=0)
capacity_access = capacity_access.reindex(origin_ids, fill_value=0)
nearest_cost = nearest_cost.reindex(origin_ids)  # unreachable remains NaN
```

Check that capacity values are numeric, nonnegative when appropriate, and in documented units. Do not convert missing capacity to zero without confirming that it means no capacity rather than unknown capacity.

### 5.6 Calculate 2SFCA

For a single threshold, the following illustrates the standard two-step calculation. Demand values must be mapped to the pair table using the same origin index ordering.

```python
T = 30 * 60
catchment = pairs.loc[pairs["cost"] <= T].copy()

demand = origins["population"].to_numpy()
supply = facilities["capacity"].to_numpy()

# Step 1: sum demand within each facility's catchment.
demand_by_facility = (
    catchment.assign(demand=catchment["origin_idx"].map(
        lambda i: demand[i]
    ))
    .groupby("facility_idx")["demand"]
    .sum()
)

# Avoid division by zero and preserve facilities with no demand separately.
ratios = {}
for j, s in enumerate(supply):
    d = demand_by_facility.get(j, 0)
    ratios[j] = s / d if d > 0 else float("nan")

# Step 2: sum provider ratios within each origin's catchment.
catchment["ratio"] = catchment["facility_idx"].map(ratios)
access = catchment.groupby("origin_idx")["ratio"].sum()
access = access.reindex(pd.RangeIndex(len(origins)))
```

For large analyses, replace row-wise operations with vectorized joins or arrays. For weighted methods, apply the declared weights consistently in both catchment steps. Decide how to handle facilities with no demand in their catchment and report that decision. Confirm that supply, demand, and resulting ratio units are interpretable.

## 6. Interpretation and equity analysis

Report both the metric and its practical interpretation. For example:

- nearest estimated network travel time in minutes;
- number of eligible facilities within a defined travel time;
- total stated capacity reachable within that time;
- a relative supply-to-demand index under a specified 2SFCA method.

For group comparisons, calculate the same measure with consistent assumptions for every group. Useful summaries can include population-weighted means, medians, quantiles, and the share of a population below a stated access threshold. Explain how population weights and missing values are handled.

Do not infer that a low-access area has poor health outcomes or that high geographic accessibility guarantees care. Access also depends on affordability, insurance, availability, service quality, eligibility, cultural safety, opening hours, and personal circumstances.

Avoid interpreting area-level results as individual-level facts. Aggregated analysis can obscure within-area variation and can create ecological fallacies. Where feasible, compare results across reasonable spatial resolutions or use fine-grained population data with appropriate privacy protections.

## 7. Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Mixing CRS units or using longitude/latitude for planar distances | Distances and buffers can be wrong by orders of magnitude | Reproject appropriately; document units and transformations |
| Treating facility locations as service availability | Some sites do not provide the target service or capacity | Filter and verify service-specific records |
| Using facility count as capacity | A small clinic and a large center count equally | Use defensible service-specific capacity when available; label count-only results |
| Applying car speeds to walking or transit | Produces implausible mode-specific access | Build a mode-appropriate network and impedance model |
| Omitting facilities just outside the study boundary | Understates access near the boundary | Include an external network/data buffer and eligible destinations |
| Routing only within the study polygon | Can make valid cross-boundary trips impossible | Build a larger connected network |
| Using geometric centroids as residential locations without review | Origins may be unrepresentative or outside the area | Use population-weighted locations or fine-resolution population data |
| Assuming every origin and facility snaps correctly | Snaps may cross barriers or select the wrong road | Inspect snap distances and map outliers |
| Treating unreachable origins as zero travel time or dropping them | Biases summaries and maps | Preserve explicit unreachable status and report its population |
| Mixing seconds and minutes | Threshold comparisons become invalid | Standardize and name units explicitly |
| Treating a hard threshold as a natural boundary | Small threshold changes can produce discontinuities | Test alternative thresholds or use a justified decay function |
| Dividing by zero or silently replacing unknown capacity | Creates undefined or misleading supply ratios | Distinguish zero, missing, and unknown; document handling |
| Ignoring duplicate facilities or sites | Inflates counts and capacity | Deduplicate using identifiers, coordinates, service, and facility rules |
| Reporting 2SFCA scores as probability or guaranteed service | Misstates what the model measures | Describe the score as relative accessibility under model assumptions |
| Using network coverage with incomplete data | Missing roads or services can distort results | Check completeness, provenance, and plausibility against local knowledge |

## 8. Validation and verification

Perform checks at data, network, metric, and interpretation stages.

### Data checks

- Confirm CRS, geometry validity, units, and expected study-area coverage.
- Compare input and output record counts; explain exclusions and duplicates.
- Check population and capacity for missing, negative, zero, and extreme values.
- Inspect a map of origins, facilities, and boundaries.
- Review a sample of geocoded facilities against authoritative sources or imagery where appropriate.

### Network checks

- Confirm the graph is connected enough for the intended analysis and mode.
- Count origins and facilities that fail to snap; inspect snap-distance distributions.
- Check for isolated components, disconnected bridges, missing crossings, and unintended barriers.
- Test a few known origin-destination routes manually or against a trusted routing source.
- Inspect route costs and units, and confirm that cutoff values use matching units.
- Verify that one-way and mode restrictions behave as intended.

### Metric checks

- For nearest-facility results, verify that each reported minimum is the minimum of its reachable candidates.
- For cumulative opportunities, confirm that access is nondecreasing as the threshold increases.
- For facility counts, confirm that duplicates do not inflate the number of eligible sites.
- For 2SFCA, use a small hand-calculated example and verify both steps.
- Confirm that origins with no eligible destinations are represented explicitly.
- Check that larger supply or lower demand changes ratios in the expected direction, all else equal.
- Test sensitivity to thresholds, decay parameters, network speeds, facility definitions, and population resolution.

### Plausibility and robustness checks

- Compare network travel distances with straight-line distances as a diagnostic, remembering that travel time and distance are different quantities.
- Map extreme travel costs, unusually high or low access scores, and areas with unexpected zeros.
- Compare results with local planning knowledge and, when appropriate, independent routing or published estimates.
- Re-run a sample with a second reasonable set of assumptions and report whether key conclusions change.
- Keep intermediate tables, configuration, and logs sufficient to reproduce the run.

A result is not validated merely because the map looks reasonable.

## 9. Expected outputs

A well-documented assessment commonly produces:

1. **Analysis specification:** care type, population, supply, mode, impedance, thresholds, and assumptions.
2. **Prepared data:** cleaned origins and service-eligible facilities with provenance.
3. **Routing diagnostics:** network source, cost fields, snap results, and unreachable counts.
4. **Accessibility data:** origin-level measures with clear units and definitions.
5. **Summary tables:** population-weighted statistics, group comparisons, and threshold counts.
6. **Maps:** accessibility, population or need, facilities, and relevant diagnostics.
7. **Validation record:** tests, manual checks, sensitivity analysis, and known limitations.
8. **Reproducible implementation:** code, environment or package versions, parameters, and data references.

## 10. Reporting template

For each result, state:

- **Measure:** what was calculated and its units.
- **Population and supply:** definitions, sources, dates, and capacity meaning.
- **Travel model:** mode, network source, impedance, speed or schedule assumptions.
- **Catchment or decay:** threshold, weighting function, and rationale.
- **Spatial representation:** origin geography, aggregation, CRS, and boundary handling.
- **Validation:** key checks and sensitivity tests.
- **Limitations:** data gaps, excluded dimensions of access, and known model constraints.
- **Interpretation:** what the score supports—and what it does not support.

When material assumptions are uncertain, present scenario ranges rather than a single falsely precise estimate.