# Python GIS hospital proximity indicators

## Purpose and scope

Use this skill to define, calculate, validate, and explain spatial indicators describing how near populations are to hospitals. It covers vector point/polygon inputs, straight-line distance, routed distance/time, threshold coverage, and a short introduction to supply–demand accessibility measures such as 2SFCA. Typical tools are GeoPandas/Shapely, PyProj, and (for graph routing) OSMnx/NetworkX. Check installed package versions and APIs before adapting examples.

“Proximity” is not synonymous with healthcare access. Distance alone does not measure hospital capacity, service availability, quality, affordability, patient choice, utilization, or health outcome. No universal hospital inclusion rule, travel mode, catchment threshold, or speed model is assumed. If the task lacks a definition, report a clearly named descriptive measure (usually nearest-facility distance) and state its assumptions; request clarification when it would materially change the answer.

## Geographic assumptions govern proximity parameters

**Start with the geographic circumstances of people and services, not the nearest-neighbor function.** A nearby hospital may be unreachable across a barrier, ineligible for the relevant service, closed at the studied time, or located outside an arbitrary reporting boundary.

First establish (1) the actual population and how residential origins represent it, including large heterogenous census zones; (2) eligible facilities, their operating status, services and usable entrances; (3) the travel process—mode, time, network restrictions, water, terrain, directions, schedule and connectivity; (4) whether the substantive goal is straight-line separation, realistic travel burden, share of residents within a defensible threshold, or supply-demand competition; and (5) how origins, people and subgroups should be weighted in summaries.

Derive route/impedance, cutoff and decay assumptions from geographic process, context and the decision being made; where no external rule fixes them, compare sensible scenarios rather than adopting a convenient default. Include potentially reachable facilities beyond the reporting area and distinguish unsnappable/unreachable locations from those with long but valid routes.

**Scientific decision record:** people and spatial support; relevant care; geography and period; mode/network and boundaries; parameter rationale; likely observation errors; and claims the resulting indicator cannot support. A successful distance calculation alone does not establish actual care access.

## 1. Define the estimand before calculating

Record these choices in plain language and output metadata:

- **Origin:** where people are represented (residential points, population grid cells, population-weighted centroids, or polygon centroid/representative point). A polygon-level result is an approximation, not a claim that all residents live at its chosen point.
- **Population/weights:** whether each origin counts equally or has a population weight; identify the population vintage and total.
- **Facility universe:** which sites count (e.g., acute-care hospitals, facilities with emergency departments, public facilities, all licensed hospitals), whether campuses/branches are distinct, and the data date. A provider directory or OSM layer may omit facilities or carry duplicates.
- **Impedance:** straight-line distance, geodesic distance, routed length, or travel time; units, mode, network vintage, and assumptions.
- **Indicator and denominator:** nearest distance/time per origin; proportion of origins covered; resident-weighted coverage; population-weighted mean; or a supply–demand accessibility score. These answer different questions.
- **Geographic scope:** study boundary plus an appropriate fringe/buffer or network extent. A nearest hospital just outside the administrative boundary may be a valid nearest facility. Do not clip away relevant cross-border hospitals.

Do not use “average distance” without saying whether it is the mean of origins or the mean distance experienced by a resident. A weighted mean is `sum(pop_i * distance_i) / sum(pop_i)` over the explicitly defined included population; do not silently drop populations without a reachable match. Report no-match/unreachable counts and, where possible, population share.

## 2. Select a method that fits the question

### Straight-line (Euclidean) nearest distance

Use when the question is geographic proximity/screening, or a route network is unavailable. It is reproducible and often a useful baseline, but typically understates actual route distance and ignores barriers. Use an appropriate projected CRS with known linear units for local/regional planar distance. GeoPandas distance operations are planar; geographic longitude/latitude coordinates are not appropriate for direct planar distance calculations. For broad/global areas, multiple UTM zones, or high accuracy needs, use geodesic calculations or a projection/method suited to the extent and accuracy requirement. `estimate_utm_crs()` is a local-area convenience, not an automatic global solution.

### Routed distance or time

Use only if a mode-appropriate network and defensible impedance are available and the question concerns travel. Select walk/drive/transit/etc. deliberately. Consider one-way restrictions, access restrictions, turn penalties, ferries, barriers, network completeness, time of day, congestion, and the dates of population, facilities, and network. Snapping origins/facilities to a graph can add error: inspect snap offsets, components, and unreachable pairs. Estimated speeds yield modeled travel times, not observed door-to-door times. State whether travel time includes access/egress or waiting. OSMnx can model mode-specific networks, find nearby nodes/edges, and solve shortest paths using chosen edge weights; check current OSMnx API/version.

### Threshold coverage

Use when a policy or analytical question supplies a defensible cutoff. For each origin, calculate whether its nearest impedance is within threshold `T`; resident-weighted coverage is `sum(pop_i where d_i <= T) / sum(pop_i in target population)`. State boundary convention (`<=` versus `<`) and denominator. Without an authoritative cutoff, report a sensitivity curve or clearly labeled illustrative scenarios, not a purported universal standard. Coverage of origins is not the same as coverage of residents.

### Supply–demand accessibility (e.g., 2SFCA)

Choose this only when the question needs competition between population demand and service supply, and suitable measures of both exist. A basic two-step floating catchment area model, with origin population `P_i`, facility supply `S_j`, and impedance weight `w_ij`, is:

1. For each facility `j`, calculate `R_j = S_j / sum_i(P_i * w_ij)` over origins in its catchment.
2. For each origin `i`, calculate `A_i = sum_j(R_j * w_ij)` over facilities in its catchment.

In basic binary-cutoff 2SFCA, `w_ij=1` within catchment and `0` outside: this treats all locations inside as equally accessible, then excludes locations outside. Enhanced forms use distance decay and/or variable catchments. State supply units (beds, staffed beds, clinicians, capacity proxy), population definition, travel impedance, cutoff and decay function, and whether demand/supply is service-specific. Do not transfer a published cutoff or decay function without justification. 2SFCA is a modeled spatial-accessibility proxy, not measured access or actual service use. Sensitivity to catchments and decay can change scores and rankings.

## 3. Practical Python pattern: nearest hospital with GeoPandas

This sketch assumes valid point geometries, known source CRS, unique non-null IDs, and a suitable projected analysis CRS supplied for the study extent. It deliberately leaves hospital filtering and CRS selection to the analyst; do not set a CRS to “fix” data without knowing its coordinate reference system.

```python
import geopandas as gpd

# origins: origin_id, population, geometry
# hospitals: hospital_id, geometry (plus selected attributes)
# Input CRS values must be known; to_crs transforms coordinates.
analysis_crs = "<appropriate projected CRS for study extent>"  # configure; not a universal EPSG
orig = origins.to_crs(analysis_crs).copy()
hosp = hospitals.to_crs(analysis_crs).copy()

assert orig["origin_id"].notna().all() and orig["origin_id"].is_unique
assert hosp["hospital_id"].notna().all() and hosp["hospital_id"].is_unique
assert orig.geometry.notna().all() and hosp.geometry.notna().all()

# Distances are in analysis_crs units. Confirm those units before naming them metres.
nearest = gpd.sjoin_nearest(
    orig,
    hosp[["hospital_id", "geometry"]],
    how="left",
    distance_col="nearest_distance_crs_units",
)
# Equidistant ties can produce multiple records per origin. Preserve ties or apply
# a documented stable tie rule; never assume one output row per origin automatically.
```

For a maximum-radius search, `max_distance` can limit candidates in supported GeoPandas versions; retain null matches to represent out-of-range origins rather than converting them to zero. `sjoin_nearest` reports distance in CRS units and may return multiple equidistant nearest matches. Filter facilities before matching, preserve source IDs, and prevent duplicate facility records from inflating results. Use spatial indexes/nearest joins rather than building a full origin-by-hospital distance matrix for large data.

For a tested, dependency-free weighted threshold summary, see [`hospital_metrics.py`](hospital_metrics.py). It requires an explicit `missing_policy`: `uncovered` retains missing-distance population in the denominator, while `exclude` removes it and reports its weight. This helper does not determine why a distance is missing, validate GIS geometry, or replace the analyst’s choice of denominator; interpret it only after auditing match completeness.

Convert units only after checking CRS axis units, e.g. divide by 1,000 only when the source distances are confirmed metres and the desired output is km. Keep the raw distance and a clearly named converted field. For network tasks, a sketch of the analytical stages is: build/download and document a mode-appropriate graph; assign/validate edge impedance; snap each origin/facility; route by shortest path using the correct weight; retain unreachable values as missing with an explicit status. Do not treat missing routes as zero or as the maximum observed travel time.

## 4. Input audit and common failures

Before calculation, summarize and examine:

- Source, date, geographic extent, license/lineage, CRS, coordinate ranges, and row counts.
- Null/empty/invalid geometries and unexpected geometry types; stable unique IDs; duplicate facility IDs and coincident duplicate locations.
- Hospital type, service scope, closures, campuses, and inclusion/exclusion rules; reconcile facility counts against a credible source if possible.
- Origin population missingness, nonnegative weights, plausible totals, population date, and whether polygon points represent population distribution.
- CRS compatibility and transformation; coordinate units and distortion; geographic CRS distance warnings.
- Coverage edges and border hospitals, network extent/completeness, graph components, snap offsets, and unreachable trips.

Frequent errors include measuring degrees as metres; confusing `set_crs` (assign CRS metadata) with `to_crs` (transform coordinates); selecting Web Mercator solely because it is familiar; measuring from a polygon centroid without disclosing that approximation; averaging origin values without population weights when resident-level average was intended; counting facility listings rather than distinct sites; clipping cross-border facilities; dropping unmatched origins; counting origin coverage as population coverage; ignoring equidistant ties; and presenting straight-line distance or imputed free-flow time as actual travel experience.

### Geography-driven falsification and recovery

Test relevant counterexamples: a close facility across a river or disconnected route, residents represented by a centroid in an uninhabited part of a large polygon, a border origin served by a hospital outside its jurisdiction, and nearby hospitals without the needed service. Check source completeness, actual entrances, route snapping, network connectivity, facility eligibility and origin representation **before** interpreting a surprising access gap. Compare at least one defensible mode, cutoff or origin model when it changes the geographic conclusion; state how that assumption affects the result.

## 5. Verification, expected outputs, and communication

A useful result generally includes an origin-level table with stable origin ID, selected facility ID(s), distance/time and units, method, match/reachability status, population weight, and data vintage. A summary table/map can report the chosen statistic, denominator, included/missing population, and any justified threshold. Preserve parameters and source metadata so the analysis can be rerun.

Verify correctness rather than relying on a plausible map:

1. **Input checks:** summarize CRS, extent, counts, nulls, invalid geometries, duplicate IDs/sites, weights, and sources/dates. Map a sample and study borders.
2. **Hand calculation:** make a tiny synthetic example (one origin, two hospitals at known distances; then an exact tie and a no-match/out-of-range origin). Independently compute expected nearest distance, selected facility/ties, coverage, and weighted summary.
3. **Invariants:** distances are nonnegative; every matched nearest value is the minimum eligible distance; adding a facility cannot increase nearest distance; increasing a threshold cannot decrease coverage; weighted proportions lie in `[0,1]`; aggregation denominators reconcile to the included population. Explain exceptions such as filtered facility eligibility.
4. **Independent spot checks:** compare selected pairs against a second method, hand calculation, known route, or trusted GIS; inspect extreme values and unmatched locations. For network analysis check mode, snap location, edge weight, connectivity, and route geometry/length.
5. **Sensitivity:** where assumptions are not fixed by the task, compare reasonable alternative CRS/methods, point representations, cutoffs, network/speed assumptions, or distance-decay specifications. Show how conclusions change; do not choose a favorite solely because it creates a desired pattern.
6. **Output integrity:** verify unique origin-level results after declared tie resolution, correct join keys, output CRS, units, denominators, and saved-file round-trip. Never silently equate missing values to zero.

Report the indicator as a spatially modeled description: for example, “population-weighted share of the included population within X minutes by [mode] on [network/date], using [routing and population representation],” not simply “hospital access.” State uncertainty and limits from incomplete facility/network data and spatial aggregation. Avoid unsupported causal, clinical, or equity claims; a disparity map describes modeled spatial differences, not their cause.

## Evidence and validation status

Guidance is based on official GeoPandas API documentation (distance units, geographic-CRS limitations, planar operations, ties), official OSMnx documentation (network routing/weights and potential imprecision of imputed speeds), and a peer-reviewed 2SFCA review/application (catchments, supply-demand calculation, and sensitivity to decay/catchment design). The paper concerns primary-care accessibility in a particular context and does not establish universal hospital parameters. These sources support methods and cautions, not the completeness or accuracy of any future input dataset. No task-specific dataset or independently supplied evaluation cases were available in this build. The helper has self-authored hand-calculated cases for inclusive threshold behavior, missing-data denominator policies, and zero denominators; these are code checks, not independent scientific validation or proof of a completed hospital analysis.

## Decision rules and supporting evidence

### definition-before-calculation

When: When a request says only 'hospital proximity', 'access', or similar without specifying an operational measure.

Action: Translate the request into an explicit measure (e.g., nearest-facility distance/time, share/population within stated cutoff, or capacity-and-demand accessibility). State origins, qualifying hospitals, distance impedance, units, denominator, and whether the output is descriptive proximity or a broader access proxy. If ambiguous but deliverable, provide a clearly labeled default descriptive measure and ask for context only if it would materially change the result.

Limits: Never treat proximity as quality, affordability, capacity, utilization, or clinical access. Do not choose a universal threshold or hospital category. Every measure is sensitive to data coverage and spatial representation.

Check: Create a tiny hand-checkable example with multiple origins and hospitals; verify nearest results, cutoff inclusivity, denominator, and label. Confirm that a threshold was supplied, cited, or reported only as a scenario.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://pmc.ncbi.nlm.nih.gov/articles/PMC3520708)

### distance-model-selection

When: When selecting a proximity method for known point origins and hospital locations.

Action: First decide whether the geographic question concerns geometric separation, feasible travel, reachable service opportunity or competing provider supply. Use straight-line distance only as an explicitly labeled screening proxy if realistic impedance cannot be supported or the task specifically requests geometric proximity—not as an unqualified estimate of access. Reproject both datasets to an appropriate local projected CRS with known linear units before planar distance operations; use geodesic methods for broad/global geographic distances. Use a mode-appropriate routed distance/time only when the network, travel mode, impedance weights, barriers, and date are supportable, and report snapping/connectivity and missing/unreachable cases.

Limits: A local UTM estimate is not suitable as an unquestioned projection for extensive/multizone/global study regions. GeoPandas geometries are planar 2D; road travel time from imputed speeds is modeled/free-flow, not observed door-to-door time. Straight-line distance is not route distance.

Check: Check CRS of both inputs, projected-unit metadata and transformation, compare a known coordinate pair against an independent geodesic/known route, test network connectivity and snap offsets, and inspect implausible distance/time outliers.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [Getting Started - OSMnx 2.1.1 documentation](https://osmnx.readthedocs.io/en/latest/getting-started.html)

### input-audit-and-represent

When: Before measuring hospital proximity or network accessibility from supplied data.

Action: Audit source date, spatial coverage, coordinate reference systems, stable unique IDs, duplicate records, geometry validity/type, null or empty geometries, plausible coordinate ranges, hospital inclusion criteria, and origin population/weight totals. Use population-weighted centroids or disaggregated population points when available; if aggregating to polygon centroids or representative points, disclose that within-area variation is hidden. Keep unmatched/missing/unreachable origins explicit rather than silently dropping them.

Limits: A clean geometry does not prove a complete or current hospital inventory. Avoid treating duplicated facility listings as separate supply. Do not use polygon centroid as if it were residents' actual location. Network and facility vintages should be aligned as far as available.

Check: Produce an audit summary with input counts before/after each filter, duplicate and invalid-geometry counts, CRS and source dates; map facilities and origins at boundary edges; reconcile population totals and ensure every output origin has an explicit status.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://pmc.ncbi.nlm.nih.gov/articles/PMC3520708)

### aggregation-and-accessibility

When: When summarizing origin-level distance/time or estimating population coverage/accessibility across a study region.

Action: Choose the summary that matches the question: report nearest distance/time by origin; population-weighted share of population within an externally justified threshold; or an explicitly specified supply-demand accessibility model. For 2SFCA, calculate facility supply divided by the population demand in its catchment, then sum those facility ratios for each population origin; document supply unit, demand population, impedance, catchments, and decay. Consider alternative thresholds/decay as sensitivity scenarios rather than silently asserting them as facts.

Limits: Unweighted means describe an average origin, not an average resident. Percent origins covered differs from percent residents covered. Basic 2SFCA has a hard cutoff and equal weighting within it; capacities, facility service scope, competition, and observed utilization are not automatically modeled. Threshold choice can materially change rankings.

Check: Recompute weighted numerators and denominators from origin-level records; verify each facility's eligible demand, that each origin sums ratios from eligible facilities only, cutoff behavior, weights, units, and population conservation. Compare results under plausible, disclosed alternative catchments/decay assumptions.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://pmc.ncbi.nlm.nih.gov/articles/PMC3520708), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://pmc.ncbi.nlm.nih.gov/articles/PMC3520708)

### implementation-validation

When: Implementing nearest facility, network route, or coverage queries in Python.

Action: For planar nearest-geometry calculations, use GeoPandas sjoin_nearest/SpatialIndex only after confirming a suitable projected CRS; preserve stable origin/facility IDs and explicitly handle ties (sjoin_nearest can return multiple equidistant matches). Use spatial indexes rather than constructing an all-pairs distance matrix. For network routing, model an appropriate travel mode and edge weight, snap origins/facilities to the network, retain unsnappable/disconnected status, and batch/multi-source computations for scale. Record package versions, CRS, input vintages, filter rules, weights, and parameters in outputs.

Limits: GeoPandas sjoin_nearest distance is in CRS units; do not assume metres unless CRS units establish metres. API details vary across package versions. Network shortest path models do not inherently include door-to-door access, real-time congestion, closures, or transport availability. Do not resolve tied hospitals arbitrarily unless a reproducible tie policy is explicit.

Check: Run synthetic cases with one hospital, two equidistant hospitals, one origin outside a max_distance, mismatched/geographic CRS, disconnected graph, duplicate facility, and zero-population origins. Independently calculate a small-case answer and verify output row counts/statuses and monotonicity when facilities are added.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [Getting Started - OSMnx 2.1.1 documentation](https://osmnx.readthedocs.io/en/latest/getting-started.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Validation used only three self-authored hand-calculated cases for the dependency-free threshold-coverage helper; no independently supplied reference cases were available.
- No real hospital, population, road-network dataset or end-to-end GeoPandas/OSMnx route calculation was tested.
- Documentation and peer-reviewed method evidence establish selected API/method concepts, not the completeness of future input data or universal hospital thresholds.
- Users must choose and substantiate jurisdiction-specific facility eligibility, CRS, mode, population representation, travel thresholds, and accessibility assumptions.
