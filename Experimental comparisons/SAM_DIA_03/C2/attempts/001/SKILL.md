# Python GIS hospital proximity indicators

## Purpose and scope

Use this skill to turn a hospital proximity question into a clearly defined, reproducible spatial indicator and to check whether the results mean what their labels claim. It covers common vector workflows with GeoPandas/Shapely and optional network routing (e.g., OSMnx/NetworkX or a documented routing engine). The task may be a simple nearest-facility distance, population coverage under a threshold, or a supply/demand accessibility score; these are different estimands, not interchangeable recipes.

No geography, hospital definition, population source, mode, threshold, or network is assumed. If an input question is underspecified, state assumptions and ask only for details that change the answer; otherwise report alternatives and limits. Treat results as conditional physical proximity/potential accessibility, not proof of realized healthcare access, service quality, capacity, affordability, or use.

## Geographic access problem drives the hospital workflow

**Hospital proximity must begin with the geography of care-seeking, not a nearest-facility function.** Establish who needs what care, where people actually live, which facilities are genuinely eligible and operating, and what travel modes and barriers govern the journey.

1. **Specify demand and observation support:** A geometric tract centroid may be far from most residents. Use population-weighted origins or finer settlement data when justified, and report uncertainty from large heterogeneous areas.
2. **Define service eligibility:** The nearest hospital building may not offer the needed emergency, maternity or specialty service. Record opening hours, eligibility, capacity and usable entrances when relevant. A facility location is not proof of accessible service.
3. **Select the actual movement model:** Straight-line distance is separation only. Travel burden needs mode-specific transport connectivity, speed, direction and restrictions, barriers and the relevant time period. Include reachable facilities outside artificial administrative boundaries.
4. **Account for supply-demand competition if needed:** An access model with capacity is a different construct from nearest distance. Choose catchment size, threshold and distance decay based on policy, behavior or declared sensitivity cases, not software defaults.
5. **Diagnose surprising results geographically:** Apparent isolation may arise from omitted cross-border providers, incomplete network, incorrect geocodes, unrealistic origins or genuine travel hardship. Test these explanations before reporting a service gap.
6. **Limit the claim:** Geographical proximity and modeled opportunity do not independently prove care utilization, quality, affordability or health effects.

**Required decision note:** population and origin support, eligible care, period, travel mode and network, boundary reach, chosen access metric and parameters, source limitations and what the metric can establish.

## First decide what is being measured

- **Nearest straight-line distance:** minimum planar or geodesic distance from each origin to an eligible hospital. Appropriate for broad relative remoteness or when no defensible route data exist. It ignores roads, barriers, terrain, and travel mode.
- **Network distance or travel time:** least-cost route along a specified transport network. Use when the question concerns practical movement and the network/mode/impedance are supportable. Route length and travel time are not the same; a time surface or edge speeds are assumptions, not observations unless sourced as such.
- **Threshold coverage:** proportion/count of residents whose origin-to-nearest-hospital cost is at or below a declared distance/time threshold. This is a population-weighted indicator, not a count of origins and not an intrinsic universal standard. Choose the threshold from the user, applicable policy/service context, or a justified sensitivity analysis; do not promote a published threshold from one setting as universal.
- **Potential supply-sensitive accessibility:** when hospitals differ in relevant capacity or demand competition matters, consider a floating-catchment method such as 2SFCA or an explicitly specified variant. In basic 2SFCA, each facility's supply-to-demand ratio is estimated from demand origins within its catchment, then each origin sums ratios of facilities within its catchment. Catchment costs, capacity variable, demand population, modes, and any distance-decay function determine the score. This is more assumption-heavy; do not present it as a simple nearest distance.

A two-hour travel-time threshold has appeared in particular hospital-service policy discussions, but it is context-specific; no threshold is prescribed here. Applied comparisons show that metrics can have similar rankings yet materially different absolute distances and threshold coverage. Select by purpose, not by whichever calculation is easiest.

## Inputs and assumptions to inspect

1. **Facility inventory:** define the qualifying facility type/service, operational status/reference date, source, and geographic coverage. Check IDs, duplicates, missing/invalid locations, implausible coordinates, type/status fields, and whether separate records at one campus represent distinct destinations. Do not silently discard duplicates or assume every hospital supplies every service. If modelling supply-sensitive access, select a service-relevant capacity measure; bed counts, clinicians, and binary facility counts answer different questions.
2. **Population/origins:** use point-level origins where appropriate, or population-weighted points/grids if available. Census/admin polygons require a representative location and a population weight. A polygon centroid can lie outside its polygon and, even when inside, need not represent population distribution. Representative points stay in the polygon but are not automatically population-representative. A single point per large/irregular zone is an approximation; inspect and, if consequential, compare against finer or population-weighted locations. Keep stable origin IDs and population totals throughout.
3. **Boundary/coverage:** decide whether destinations beyond the study boundary are eligible. Clipping hospitals to the reporting boundary can falsely make edge origins appear isolated. Include a defensible external buffer / wider destination search or state the truncation. Keep full origin denominators unless the requested estimand explicitly excludes some population; document any exclusions.
4. **Time and travel assumptions:** record data vintage, travel mode, one-way/round-trip, impedance, speed assumptions, barriers/ferries/turn restrictions, elevation or off-road assumptions, and routing time context. Network paths can be disconnected; no route is not zero and should not be replaced by a straight-line value without explicit fallback labeling.

## Python workflow

### 1. Read, normalize, and audit

Use GeoPandas `read_file` for supported vector sources; inspect schema, row counts, geometry types, null/empty/invalid geometries, IDs, and CRS immediately. Set CRS only when the source CRS is known; `set_crs` assigns metadata, while `to_crs` transforms coordinates. Never guess a CRS because coordinates look plausible. Reconcile duplicate IDs before joins and avoid merging on row order.

```python
import geopandas as gpd

origins = gpd.read_file("origins.gpkg")
hospitals = gpd.read_file("hospitals.gpkg")
assert origins.crs is not None and hospitals.crs is not None
hospitals = hospitals[hospitals["eligible"]].copy()  # eligibility must be defined
```

Inspect records dropped at every filter. Verify hospital points overlay plausible settlement/road locations and are inside the intended geographic region. Preserve a source ID and exclusion reason for auditability.

### 2. Choose an origin point and a metric CRS deliberately

Transform both point layers into a suitable local projected CRS with linear units before planar distance/buffer operations. Select the CRS for the study extent and accuracy requirement; do not assume EPSG:3857 is suitable for precise measurements or use degrees as distances. For large or cross-zone extents, use geodesic methods or a defensible regional strategy. Track units explicitly and convert (e.g., meters to kilometers) only after checking CRS axis units.

If origins are polygons, the following are alternatives, not equivalent fixes:

- `origins.geometry.centroid`: geometric centroid; may lie outside the zone.
- `origins.geometry.representative_point()`: point guaranteed within zone, but not weighted by residents.
- population-weighted points/grid cells or geocoded residential origins: preferable when supported by data and privacy constraints.

Do not convert population polygons into points and then forget their population weights.

### 3. Straight-line nearest distance

GeoPandas `sjoin_nearest` is useful for planar nearest geometry joins after projection. It returns distances in CRS units; equidistant nearest features can yield multiple rows. Choose a tie policy (retain all ties, report tied IDs, or deterministic ID tie-break) and deduplicate back to one record per origin only after deciding. A left join preserves origins with no destination only when geometries/data permit; inspect null matches and empty inputs.

```python
# All geometries must use the same suitable projected CRS.
origin_m = origins.to_crs(metric_crs)
hospital_m = hospitals.to_crs(metric_crs)
nearest = origin_m.sjoin_nearest(
    hospital_m[["hospital_id", "geometry"]],
    how="left", distance_col="distance_m",
)
# Audit ties: more than one row for an origin can be a genuine equidistant tie.
nearest["distance_km"] = nearest["distance_m"] / 1000
```

`metric_crs` is a deliberate, locally appropriate CRS identifier, not a universal constant. This is straight-line separation between geometries, not drive/walk/ambulance distance. If hospitals are polygons, decide whether distance to facility footprint or a validated entrance/access point is the intended destination; footprint proximity may not model a usable entrance.

### 4. Network distance/time

Build or load a network appropriate to the mode and area. Confirm directionality, connected components, one-way restrictions, and edge impedance. Snap origins and hospitals to plausible network nodes/access points; measure snap distance and flag distant/off-network points instead of blindly snapping across rivers or barriers. Compute a shortest path using edge `length` for network distance, or a validated time cost (e.g., seconds) for travel time; don't call length-weighted routing time. Preserve unreachable origins as missing/unserved and quantify them. If using OSMnx, check package version/API and graph configuration; OSM-based driving roads are not automatically pedestrian, transit, ambulance, or time-of-day models. Validate route examples on a map and against known barriers; note network date/completeness and whether speeds/turn delays are modelled.

### 5. Population coverage

For each origin `i`, let `c_i` be its minimum cost to any eligible hospital and `P_i` its population. At threshold `T`, covered population is `sum(P_i for c_i <= T)` and coverage fraction is that value divided by the declared population denominator `sum(P_i)`. Define whether equality at the threshold counts (normally use `<=`) and what missing/unreachable costs mean. Never calculate coverage as the unweighted share of zones unless that is exactly the requested statistic.

A tested pure-Python helper is supplied as [`coverage.py`](coverage.py). `weighted_coverage(distances, population, threshold)` treats missing/NaN distance as unreachable but includes its population in the denominator; it rejects negative/nonfinite population, invalid distances, unequal lengths, and invalid thresholds. Distances and threshold must use the same unit. If the analysis intentionally excludes missing population, resolve and document it before using the helper; do not silently drop nulls.

For multiple thresholds, calculate each from the same origin-level costs and denominator; coverage should be non-decreasing as thresholds increase. For map summaries, aggregate covered population and denominator separately, then divide—do not average local percentages without appropriate weights. If overlapping administrative reporting units are used, avoid double-counting residents.

### 6. Capacity-sensitive access (when justified)

A simple 2SFCA formulation can be written as:

`R_j = S_j / sum(P_k * W(c_kj))` over origins `k` within facility `j`'s catchment; then `A_i = sum(R_j * W(c_ij))` over facilities `j` within origin `i`'s catchment.

Here `S_j` is service-relevant supply, `P_k` is demand, `c` is the chosen travel cost, and `W` is an explicitly stated catchment/decay weight (binary in basic 2SFCA). Validate the units/meaning of the resulting ratio; it is not a distance. Enhanced methods (e.g., variable catchments, distance decay, hierarchical service levels or multiple modes) alter the question and should be selected only with a defensible rationale. Check capacity/demand units, catchment boundary behavior, zero-demand catchments, and whether cross-boundary competition is included. A library implementation should be independently checked against a tiny hand-calculated example before use.

### Geographic falsification of apparently low or high access

When such locations exist, inspect a city with many nearby but ineligible providers, a rural area whose centroid misses settlements, a border origin served across the line, and a provider separated by an actual barrier or disconnected road. Verify each result against eligibility, route and population support. Distinguish no facility in the inventory, none reachable by the modeled mode and a long but valid trip. If rankings or access gaps change materially under plausible origin choice, travel mode or service definitions, report this as scientific sensitivity instead of claiming a definitive regional disparity.

## Verification: check the result, not just that code ran

- **CRS and units:** assert defined/matching CRS, projected units for planar distances, and plausible distance ranges. Recompute a few known pairs independently (or geodesically) and verify conversion factors.
- **Geometry and identity:** compare counts/IDs before and after joins; audit nulls and duplicated origins. Manually inspect equidistant ties, duplicate hospital points, invalid geometries, and hospitals/origins that fail to snap.
- **Network:** inspect connectivity and a sample of shortest routes; check barriers, direction, mode and impedance. Ensure route costs are nonnegative, a node-to-itself path is zero, and unreachable paths stay missing rather than silently receiving an invented cost.
- **Population arithmetic:** reconcile population totals before/after filtering and spatial assignment. Assert `0 <= covered_population <= denominator`, fraction is between zero and one when denominator is positive, and threshold coverage cannot decrease as threshold increases. A zero denominator should yield undefined/null coverage, not 0% or 100%.
- **Sensitivity:** where a decision could change, compare straight-line versus network costs, plausible origin representations, travel modes/network alternatives, and relevant threshold choices. Similar rankings do not establish equal coverage or accurate absolute travel times.
- **Visual sanity:** map facilities, origins, study boundary, network, and high/low/unreachable results. Check edge effects and outliers. Maps are diagnostics, not independent validation of input truth.
- **Reproducibility:** record source/version/date, filters, CRS, method, route settings, thresholds, formulas, missing-data handling, denominator, and software versions. Save intermediate origin-level results and counts so summaries can be rebuilt.

## Common errors and their consequences

- Measuring in longitude/latitude degrees, mismatched CRSs, or assigning CRS metadata instead of transforming coordinates → invalid distance values.
- Treating Euclidean distance as travel time, using road length as a time cost, or routing on the wrong mode → misleading access claims.
- Taking an arbitrary centroid or an unweighted zone average for population → ecological/aggregation error, especially in large or irregular zones.
- Clipping all destinations at a reporting boundary → artificial edge deprivation.
- Counting origins rather than population, dropping null routes/population silently, or averaging percentages → wrong coverage denominator.
- Ignoring ties from nearest spatial join → duplicated origin rows can inflate counts/coverage.
- Arbitrary hospital categories, duplicates, stale/poor geocodes, or treating all hospitals/services as interchangeable → destination error.
- Publishing a single threshold as universal or labeling proximity as healthcare access → overclaiming what the indicator supports.

## Expected deliverables

At minimum, provide a clean origin-level output with stable origin ID, selected nearest hospital ID if relevant, cost and units, reachability/missing status, population if available, plus a summary whose numerator and denominator are explicit. Include method metadata and limitations alongside maps/tables. The exact output schema depends on the caller's inputs and requested use; do not invent one if unspecified.

## Evidence and limits

The GeoPandas API documents that nearest-join distances use CRS units, ties may create multiple matches, and results are inaccurate in a geographic CRS. Its centroid API warns that centroids need not fall on or within their source geometries. Applied health-geography research comparing Euclidean, network, and raster approaches finds materially different absolute measures and coverage despite correlated rankings. A methodological healthcare accessibility study describes 2SFCA extensions incorporating varying catchments, distance decay, transport modes, and facility hierarchy. These sources support the decision logic, not local data quality or a universal threshold. No routing helper or complete end-to-end hospital workflow is supplied; network code must be adapted and tested with the actual data/software versions.

## Decision rules and supporting evidence

### use_distance_method_according_to_question

When: The user asks for a proximity or physical-access indicator but does not specify the estimator.

Action: Begin with the scientific question about residents and care, eligible facility services and dates, transport barriers and real service geography. Determine whether that question concerns geometric separation, feasible journey cost, population coverage or capacity competition; only then choose nearest, routed, threshold or 2SFCA measures and justify their parameters. Do not substitute another measure because its tool is simpler. Treat a threshold as supplied or justified for the service and context, never as universal.

Limits: Even travel time/distance is only a physical-access proxy. A 2SFCA score requires explicit supply, demand, catchment, travel impedance, and often distance-decay assumptions; do not claim utilization or clinical adequacy.

Check: Write the formula/definition in plain language and manually test a tiny known example, including one origin with no reachable facility and a threshold boundary; check that output semantics and units match the question.

Sources: [Comparing absolute and relative distance and time travel measures of geographic access to healthcare facilities in rural Haiti](https://pubmed.ncbi.nlm.nih.gov/35613799), [Hierarchical two-step floating catchment area (2SFCA) method: measuring the spatial accessibility to hierarchical healthcare facilities in Shenzhen, China](https://doi.org/10.1186/s12939-020-01280-7)

### use_projected_crs_for_planar_distance

When: Computing straight-line distances, buffers, or nearest geometries with GeoPandas/Shapely.

Action: Confirm both datasets have defined, compatible CRS; project both into a suitable local projected CRS with linear units appropriate to the study area before planar distance or buffers. Use sjoin_nearest(..., distance_col=...) for nearest geometry and explicitly handle equidistant ties and unreachable/empty geometries. For route-based metrics, use a mode-appropriate network and impedance instead of treating Euclidean distance as travel distance.

Limits: No single projected CRS is correct globally; projection choice and distortion depend on extent. Projected straight-line measurements still are not network travel costs. GeoPandas nearest join is planar and does not calculate routes.

Check: Assert matching projected CRS and expected unit; check a known pair's distance by independent calculation, check tie handling, and visually inspect points/network and several routes.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### choose_representative_population_location

When: Population is supplied as polygons or administrative areas rather than individual/address locations.

Action: Choose the origin representation that matches the estimand: population-weighted points or disaggregated population grids when available; otherwise document a centroid, representative point, or other proxy and consider sensitivity to that choice. Do not assume an unweighted area centroid represents where residents live. Keep population weights linked to origin units and check boundary clipping/aggregation does not silently change denominators.

Limits: A single point per zone is an approximation and may misstate access in large, sparse, coastal, or irregular zones; representative_point only assures location in the geometry, not population representativeness. Area-weighted interpolation assumes uniform population unless ancillary data improve it.

Check: Check every origin has a valid location, quantify and reconcile population before/after processing, inspect large/irregular zones, and compare proxy location choices or finer population data where feasible.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.centroid.html)

### define_and_audit_hospital_inventory

When: Selecting or joining hospital destinations for proximity computation.

Action: Specify qualifying facility types/services, operational status/reference date, and eligible destinations; preserve a stable facility ID and source fields. Deduplicate records using identifiers and location/type checks, investigate identical or near-identical geocodes rather than automatically dropping them, verify coordinates fall in the intended study region/network, and retain exclusions with reasons. For capacity-sensitive models, use service-relevant supply measures rather than treating each facility as equal by default.

Limits: A public or volunteered facility layer may omit or misclassify sites; duplicate coordinates can reflect separate facilities or one facility with multiple records. Facility proximity does not imply the needed service is available.

Check: Report counts before/after filtering and deduplication; inspect suspected duplicates and random mapped facilities against source metadata; assert each selected facility has valid geometry and required attributes.

Sources: [Hierarchical two-step floating catchment area (2SFCA) method: measuring the spatial accessibility to hierarchical healthcare facilities in Shenzhen, China](https://doi.org/10.1186/s12939-020-01280-7)

### communicate_indicator_as_conditional_proxy

When: Presenting or mapping computed hospital proximity/accessibility results.

Action: Label outputs precisely (e.g., straight-line nearest distance in km, modeled one-way driving time in minutes, residents within a stated threshold, or potential 2SFCA score). Report geography, representative origin, facility definition/source/date, travel mode/network or surface, units, threshold/decay/capacity assumptions, denominator and excluded/unreachable population, and uncertainty/data limitations. Call these physical proximity or modeled potential accessibility measures, not realized healthcare access or quality.

Limits: Ranking agreement across metrics does not guarantee agreement in absolute distances or threshold coverage; estimates are conditional on inventory, impedance and boundary assumptions, not causal or clinical conclusions.

Check: Review tables/maps against a reproducibility manifest; ensure reported numerator, denominator, units and labels trace to code, and compare a few results with independent calculations or known locations.

Sources: [Comparing absolute and relative distance and time travel measures of geographic access to healthcare facilities in rural Haiti](https://pubmed.ncbi.nlm.nih.gov/35613799), [Comparing absolute and relative distance and time travel measures of geographic access to healthcare facilities in rural Haiti](https://pubmed.ncbi.nlm.nih.gov/35613799)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Validation consists of self-authored checks for the supplied weighted-coverage helper only; no independently supplied test suite was available.
- The end-to-end GeoPandas/network workflow is guidance, not a fully executable pipeline tested against real hospital/population data or a specific software version.
- No independent expert review or unseen-task evaluation establishes semantic correctness or improvement over a baseline.
- Study-specific facility definitions, thresholds, network quality, CRS choice, representative origins, and capacity assumptions must be established for each application.
