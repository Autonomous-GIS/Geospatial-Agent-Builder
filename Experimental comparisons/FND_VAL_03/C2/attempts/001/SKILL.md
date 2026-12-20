# Python GIS for healthcare service-area analysis

## Purpose and scope

Use this skill to estimate **potential geographic access** to specified healthcare services: network catchments, travel-time/distance coverage, nearest reachable facility, and supply–demand accessibility indices. The objective is to answer the user's planning question—not to force every task into one GIS workflow. Confirm or explicitly bound the service type, eligible facilities, population, travel mode, time period, impedance, threshold, and geography. No universal healthcare travel threshold exists.

A modeled catchment is not evidence of actual utilization, clinical quality, affordability, appointment availability, capacity, acceptability, or comprehensive access. Treat results as one spatial component of access. This is not clinical or policy advice. Protect patient-level data; prefer appropriately aggregated demand.

## Geography of healthcare service defines the service-area model

**A healthcare service area is a model of possible journeys and service eligibility for a particular population, not a circle or polygon automatically generated around hospital points.** Start with who needs the service, which operating facilities provide it, where people live, and how they can travel at the relevant time.

1. **Define the opportunity:** Emergency, specialist and primary-care services have different eligibility, operating hours, capacities, appropriate destinations and demand populations. A nearby building may not be an eligible provider.
2. **Specify actual movement geography:** Travel may be constrained by water, terrain, roads, one-way restrictions, transit schedules, network completeness and border crossings. Direction, snapping to usable entrances and connection to the populated origin matter. A Euclidean buffer is only a geometric screening baseline unless the process justifies it.
3. **Choose the access construct:** Network catchment describes reachable locations; resident-weighted coverage measures the proportion of a specified population within cost threshold; nearest reachable facility measures remoteness; supply-demand access incorporates competition and resource capacity. One cannot be substituted for another just because it is easier to calculate.
4. **Choose thresholds from context:** Service standard, travel behavior, policy objective or explicitly declared sensitivity scenario should govern travel-time cutoff and distance decay. A convex hull around reached nodes may include physically unreachable terrain and should not be presented as exact service territory.
5. **Diagnose observed gaps:** Low coverage may indicate real access problems or missing cross-border hospitals, wrong patient origins, ineligible facilities, outdated network and unrealistic speed/transfer assumptions. Review those before a policy conclusion.
6. **Limit inference:** Geographic reachability and potential service access are not confirmed utilization, appointment availability or health outcomes.

**Required service-area record:** target population and care, date, facility service and entrance, mode/network direction and impedance, catchment rationale, population support, uncertainty and supported claims.

## Choose a measure that matches the question

- **Straight-line buffer:** quick screening or proximity where the question explicitly accepts an approximation. It ignores barriers, street layout, and travel mode; label it accordingly. Do not present it as road/travel-time access.
- **Network service area / isochrone:** which locations are reachable from a facility (or facilities) within a network distance/time limit. Choose when routes, barriers, one-way streets, or travel mode matter. NetworkX weighted shortest paths or OSMnx routing can provide reachable nodes/costs; converting those to polygons is a separate approximation (e.g., reachable edges with partial-edge costs, then a documented polygonization method). A convex hull of reached nodes fills inaccessible gaps and is not a precise isochrone.
- **Demand coverage / nearest facility:** compute origin-to-facility network costs, apply the agreed threshold, and report unique population with at least one eligible facility, or nearest eligible facility and its cost. These are different outputs. Count each demand unit once for unique coverage; a facility-by-facility sum can double-count overlaps.
- **FCA/2SFCA potential accessibility:** use when both facility supply and competing demand matter. In basic 2SFCA, for each facility calculate supply divided by demand within its catchment; then, for each demand location, sum the ratios of reachable facilities. A distance-decay FCA variant weights contributions by travel cost. State the exact variant, catchment and decay function, capacity/supply measure, and units. Basic 2SFCA has fixed catchments, no decay within them, and can omit competition across catchments; extensions are assumptions, not automatic improvements. Do not call an index a probability or actual access.
- **Time-dependent transit / multimodal access:** use a timetable- and transfer-aware routing engine and appropriate service-day/departure scenarios when waiting, transfers, and schedules matter. Static road routing or a generic transit buffer cannot represent these reliably.

Ask a focused clarification if a missing definition changes the estimand materially. Otherwise proceed with a visible scenario assumption and, when useful, show alternatives instead of silently selecting a policy threshold.

## Data and model preparation

1. **Define records and eligibility.** Use current facility locations, type, services offered, operational status, and capacity/supply measure appropriate to the question. Resolve duplicates and closed/ineligible sites; distinguish a hospital, clinic, emergency department, and specialty provider. Facility presence alone does not show that the requested service is available.
2. **Demand:** use population counts at an appropriate spatial resolution, preferably locations or small-area points with population weights. Record reference year and groups/denominators. Area centroids can lie in parks, water, or outside inhabited land; population-weighted centroids or finer demand points are often preferable. Polygon-to-polygon overlap is not population allocation: use a defensible areal-weighting or dasymetric method if fine geography is unavailable, and state its assumptions.
3. **CRS:** inspect source CRS and coordinate ranges. `set_crs` assigns metadata; `to_crs` transforms coordinates. Use a suitable local projected CRS for planar snapping, distance, area, and buffers; use geodesic methods or an appropriate projection for large/multi-zone regions. CRS describes how coordinates relate to Earth; a wrong CRS can still produce plausible-looking maps.
4. **Network:** use a mode-appropriate graph with correct directionality and connectivity. OSMnx models directed multigraphs, so one-way streets and parallel edges can be represented. Check the extraction boundary: a network clipped exactly to the reporting boundary can truncate routes entering from outside. Include an adequate surrounding network, then summarize to the study area. Check graph components, bridges/tunnels, access restrictions, and pedestrian links relevant to the mode.
5. **Impedance:** specify seconds/minutes/metres consistently and ensure edge weights are finite and nonnegative (normally positive). Road length is not travel time. OSMnx can estimate speeds and free-flow times, but imputation may be imprecise; prefer locally justified speeds or validated travel-time data when needed. Static edge costs do not capture congestion, time-of-day, turn penalties, parking, waiting, transfers, or service hours unless modeled explicitly.
6. **Snapping:** locate each facility and demand point on the appropriate network. Log snap distances and inspect outliers on a map. A nearest node may be across a river, motorway, fence, or divided highway, or on the wrong side of a network; use appropriate network access points or edge snapping/connector costs where important. A node snap also omits the cost from the point to the snapped node.

## Python implementation patterns

Pin and record software versions; check current API docs because geospatial APIs evolve. Typical stack: GeoPandas/Shapely for vector data, PyProj for CRS, OSMnx for OSM network acquisition/projection and routing utilities, and NetworkX for graph algorithms. For large or production-scale multimodal analysis, consider a routing engine/database rather than repeated in-memory all-pairs routing.

**Cutoff shortest paths (pattern; assumes points have already been correctly snapped, graph and data CRS match, and edge costs/units are validated):**

```python
import networkx as nx

# G is a directed graph; edge attribute "travel_time" is in seconds.
# Run per facility; result maps reached node -> minimum network seconds.
reachable = nx.single_source_dijkstra_path_length(
    G, source=facility_node, cutoff=20 * 60, weight="travel_time"
)
reached_nodes = set(reachable)
```

NetworkX Dijkstra sums weighted edge costs and can stop at a cutoff; a missing/wrong weight attribute or unit makes the answer wrong even if the call succeeds. For a demand point snapped to node `n`, its node-based cost from this source is `reachable.get(n)`. This omits point-to-network connector cost and partial-edge cost; account for them or describe this approximation. For many facilities, compute only necessary origin–destination costs or use a scalable routing engine. For nearest facility, compare valid costs to all eligible facilities (or use suitable multi-source routing where its semantics fit). Preserve unreachable as missing/infinite—not zero.

**Service-area geometry:** retain reached node costs and graph edges. An edge is fully reachable only when its accumulated route cost is within threshold; where appropriate, clip a partially reachable edge using its remaining impedance and documented assumptions. Polygonize reachable network geometry or use a validated isochrone method; dissolve overlaps only for a union footprint. Do not infer population coverage from polygon area alone.

**Population coverage:** spatially join demand locations to the union catchment or, preferably, classify each location using network costs; sum the population weight once per location. For polygon populations intersecting boundaries, allocate population only with an explicit allocation method. Keep facility-specific accessibility and unique-any-facility coverage as separate fields/metrics.

**Basic 2SFCA pseudocode:**

```text
for facility j:
    D_j = sum(population_i for i where cost(i,j) <= threshold)
    ratio_j = supply_j / D_j if D_j > 0 else 0 or undefined by declared policy
for origin i:
    access_i = sum(ratio_j for j where cost(i,j) <= threshold)
```

The choice for a zero-demand facility catchment must be explicit. For a weighted variant, consistently use `w(cost)` in both supply/demand aggregation and origin accessibility, and document whether `w` is hard-cutoff, stepwise, or continuous. Confirm denominator, units, zero handling, and boundary inclusion with a hand-worked example. Summing provider ratios is not the same as allocating each person to their nearest site or enforcing capacity. The accompanying `fca.py` provides a small dense-matrix reference implementation (`two_sfca`) for this basic weighted calculation; it does not compute network costs or replace an actual routing workflow. Its zero-demand convention is ratio 0. The self-authored examples in `cases.json` check hand-calculated ordinary, cutoff/unreachable, and zero-demand cases; they are implementation checks, not independent scientific validation.

### Geographic falsification and recovery

Examine at least one origin whose nearest eligible hospital is outside the administrative boundary, a facility across an impassable barrier, an isolated road component, and a large census polygon whose centroid misrepresents residents when present. Check real provider eligibility and route entrances before accepting reachability. Do not count people in a convex hull as reachable without testing the underlying edge or travel-cost model; distinguish unreachable, unsnapped, no provider in inventory and merely outside a threshold. If changed travel modes or catchment assumptions reorder underserved locations, report the geographic mechanisms and sensitivity rather than claiming that an algorithm proved the service deficit.

## Verification before interpretation

Use multiple checks; a successful run or attractive map is not validation.

- **Input audits:** report counts and exclusions; confirm CRS, valid geometries, population totals and facility eligibility; inspect weight units, nulls, negatives, extreme values, graph connectivity and network extent.
- **Snapping and route checks:** summarize snap-distance distribution; map outliers; spot-check routes and costs between known pairs against local knowledge or an independent routing source. Confirm directionality and mode restrictions.
- **Algorithm tests:** build a tiny graph with known path costs, a disconnected node, a one-way edge, and a route exactly at/just beyond the cutoff. Check reachability and edge cases by hand. Compare a few outputs with a second implementation if stakes justify it.
- **Conservation/logic:** population-weight totals before and after joins/aggregation reconcile; unique covered population cannot exceed eligible population; overlaps do not inflate unique coverage; no facility is counted twice; unreachable demand is not coded as zero travel time. Coverage proportions use the correct denominator.
- **Geometry and map:** check geometry validity, CRS, extents, alignment and expected boundary patterns. Compare reachable network edges/nodes with polygonized boundaries; inspect water, barriers, holes and disconnected regions. Polygon shape is approximate, not the core truth.
- **Sensitivity:** vary consequential assumptions (mode, threshold, speeds, demand geography, facility set, access points, decay/capacity). Report whether conclusions or priority locations change; do not invent a universal threshold or sensitivity cutoff.
- **External validation:** where available, compare modeled travel times to observed/validated times, actual access or known barriers. Internal tests establish implementation consistency, not real-world accuracy.

## Common failure modes and outputs

Common errors include buffering in longitude/latitude degrees; assigning rather than transforming CRS; mixing seconds and minutes; treating length as time; accepting imputed speeds without review; snapping across barriers; truncating roads at the study boundary; ignoring one-way/access restrictions; confusing unreachable with zero; using facility points with the wrong service type; counting overlapping catchments repeatedly; treating area centroids as residents; applying areal weighting as if population were uniform; and presenting potential access as actual use or quality.

Expected deliverables are a reproducible table of origin/facility costs or scores, a clearly named measure and denominator, a map appropriate to the result, concise methods/assumptions/data-date/software notes, and limitations. Map network catchments as modeled reachability; map unique coverage or FCA score on demand geography. Avoid choropleths that imply fine precision unsupported by coarse demand data. Protect small-cell or patient-sensitive outputs.

## Evidence and version notes

- GeoPandas, [Projections guide](https://geopandas.org/en/stable/docs/user_guide/projections.html): CRS meaning and coordinate handling.
- OSMnx 2.1.1, [Getting Started](https://osmnx.readthedocs.io/en/stable/getting-started.html): directed graph topology, routing weights, isochrones, and caveat that speed imputation can be imprecise.
- NetworkX 3.4.1, [`single_source_dijkstra_path_length`](https://networkx.org/documentation/networkx-3.4.1/reference/algorithms/generated/networkx.algorithms.shortest_paths.weighted.single_source_dijkstra_path_length.html): weighted shortest-path lengths and cutoff.
- Bauer & Groneberg (2016), [PLOS ONE 11(7): e0159148](https://doi.org/10.1371/journal.pone.0159148): FCA/2SFCA and potential spatial accessibility; a methodological paper, not a universal policy standard.

The cited sources and API material were inspected during this build. The code fragments are illustrative patterns, not a complete tested pipeline. Local data quality, APIs, current package versions, and external model validity remain to be checked for each task.

## Decision rules and supporting evidence

### define-access-before-buffer

When: The task asks who can reach healthcare or service coverage under real transport conditions, rather than only proximity as-the-crow-flies.

Action: Define the real care-seeking geography first: which residents, which operating and eligible services, true entrances and travel mode/time, barrier and cross-jurisdiction network connections. Derive a substantively justified impedance and threshold; then use a directed, mode-appropriate network when those travel relationships matter, or explicitly label a geometric buffer as a screening proxy. Use a Euclidean buffer only as an explicitly labeled screening proxy or when the network data/question justify it.

Limits: A shortest-path/isoline is potential geographic reachability, not realized use or comprehensive access; do not set thresholds or travel modes without policy/task basis. A polygon built from reachable network nodes/edges is an approximation and boundary precision depends on graph representation.

Check: Write the estimand in one sentence including origins, destinations, mode, impedance and cutoff; inspect representative routes and compare selected outcomes against straight-line buffers only as a diagnostic, not as equivalent results.

Sources: [Measuring Spatial Accessibility of Health Care Providers – Introduction of a Variable Distance Decay Function within the Floating Catchment Area (FCA) Method](https://doi.org/10.1371/journal.pone.0159148), [Getting Started - OSMnx 2.1.1 documentation](https://osmnx.readthedocs.io/en/stable/getting-started.html)

### audit-crs-and-graph-costs

When: Facility/demand points or a transport network are used for snapping, routing, distances, areas, or spatial joins.

Action: Confirm actual CRS before transformation; reproject geographic coordinates into a suitable local projected CRS for planar distances/areas, retaining a geographic copy for interchange when needed. Check facility type/status and duplicate locations; check graph directionality/connectivity, missing or nonpositive impedance, cost units, network extent, and point-to-network snap distances. Distinguish assigning a CRS from reprojecting coordinates.

Limits: Choosing a projected CRS does not correct bad source coordinates or make every projection accurate everywhere; nearest-node snapping can attach points across barriers or to the wrong carriageway. OpenStreetMap completeness and travel-time estimates vary by place and date; document provenance and limitations.

Check: Assert CRS and impedance units, log snap-distance quantiles and outliers, inspect disconnected components and sampled network routes on a map, check that all edge costs are finite and positive, and spot-check against known locations.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Getting Started - OSMnx 2.1.1 documentation](https://osmnx.readthedocs.io/en/stable/getting-started.html)

### separate-catchment-from-access-score

When: The user asks for population served or potential access to facilities, especially when facilities compete for demand or have differing capacities.

Action: For simple threshold coverage, count each demand unit once as uniquely covered by at least one eligible facility; retain facility-specific reach separately. For a supply-demand access score, use a clearly specified FCA/2SFCA variant: calculate each facility's supply divided by demand within its catchment, then sum reachable facility ratios at each demand location; use capacities and distance-decay weights only when defensible and documented. Never treat overlapping catchment sums as unique population served.

Limits: Basic 2SFCA uses fixed catchments without within-catchment decay and may omit competition across catchments. Capacity may be unavailable or noncomparable. Accessibility index is potential spatial access, not a probability of receiving care or clinical adequacy rating.

Check: On a tiny hand-worked origin/facility matrix, check each facility ratio and origin score, confirm units, verify unique coverage never exceeds eligible demand, check overlaps do not duplicate unique counts, and compare threshold/decay scenarios.

Sources: [Measuring Spatial Accessibility of Health Care Providers – Introduction of a Variable Distance Decay Function within the Floating Catchment Area (FCA) Method](https://doi.org/10.1371/journal.pone.0159148)

### validate-and-report-assumptions

When: A service-area, coverage percentage, or access index is ready to map, interpret, or deliver for planning.

Action: Validate both the implementation and model assumptions: test tiny known graphs and boundary cutoffs, reconcile population totals, inspect geometry and map patterns, route-spot-check against known geography, and vary influential assumptions (mode, cutoff, speed/cost, facility definition, demand allocation). Document dates, sources, software, method, missingness, uncertainty and denominator. Phrase findings as modeled potential geographic access, not actual utilization or quality.

Limits: Internal consistency checks do not establish external accuracy. If travel speeds, public transport schedules, facility capacity or population locations are missing, state their effects rather than implying precise real-world access. Do not publish person-level sensitive data or overinterpret small-area estimates.

Check: A reviewer should be able to reproduce the measure from metadata and rerun small-case tests; report scenario comparisons and numeric coverage denominators, and confirm mapped outputs are aligned, valid, and privacy-safe.

Sources: [single_source_dijkstra_path_length — NetworkX 3.4.1 documentation](https://networkx.org/documentation/networkx-3.4.1/reference/algorithms/generated/networkx.algorithms.shortest_paths.weighted.single_source_dijkstra_path_length.html), [Measuring Spatial Accessibility of Health Care Providers – Introduction of a Variable Distance Decay Function within the Floating Catchment Area (FCA) Method](https://doi.org/10.1371/journal.pone.0159148)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The 2SFCA helper has only self-authored small-case tests; no independently supplied reference suite or external review was available.
- The NetworkX and OSMnx snippets are illustrative and were not packaged as an end-to-end network routing pipeline; the tiny directed weighted-graph behavior was manually smoke-tested only.
- No jurisdiction-specific facility, demographic, travel-time, transit, policy-threshold, or external validation data were provided.
- Publication does not establish semantic correctness, universal applicability, or improvement over a baseline agent.
