# Python GIS hospital proximity indicators

## Purpose and scope

Use this skill to design, compute, explain, and check geographic indicators relating a population to hospitals. It covers point proximity, travel impedance, threshold coverage, and catchment-based potential accessibility with Python geospatial tools. It does **not** prescribe a universal definition of hospital access. Before calculating, establish the decision question, facility/service definition, population, geography, mode, and reference date. No country, input schema, CRS, universal threshold, or routing provider is assumed.

A proximity indicator is a model of geographic opportunity or burden—not proof that care is available, affordable, acceptable, high quality, or used. Capacity, specialty, opening status, referral rules, insurance, and patient choice matter when the question concerns healthcare access; include these only when data support them.

## Geographic access theory determines the indicator

**Hospital proximity is meaningful only when the population, care type and movement process are specified.** Let geographic need and service organization select the metric, rather than starting with the simplest distance function.

1. **Define whose access matters:** Identify people, subgroups, settlement locations, observation periods, and how each demand origin represents residents. A geometric centroid of a large zone is not necessarily where its residents live.
2. **Identify real service opportunity:** Facility points may represent headquarters or building centers instead of usable entrances. Specify operating status, required specialty, eligibility and capacity; proximity to the wrong service is not successful access.
3. **Model geographically plausible movement:** Rivers, mountains, disconnected networks, road direction, border crossings, mode, time of day and transit schedules may alter feasible travel. Choose Euclidean distance only as a labeled geometric baseline where it fits the objective.
4. **Specify competition and exposure:** A nearest-facility metric ignores capacity and competing demand. When supply relative to population is the phenomenon, justify a floating catchment or related model based on reachable service markets and capacity—not merely because an algorithm is available.
5. **Choose thresholds and spatial units deliberately:** Catchment limits, decay, aggregation and network precision reflect behavioral or planning assumptions. Compare defensible alternatives and disclose sensitivity where they influence geographic disparities.
6. **Interpret conditional opportunity:** Distance and modeled potential access do not establish actual use, quality or clinical outcomes.

**Required geographic decision:** population and support, eligible service and period, travel process, relevant barriers and cross-border opportunities, choice of impedance and capacity/competition, parameters and what the result cannot establish.

## Choose what to measure

| Indicator | What it answers | Use when | Main caveat |
|---|---|---|---|
| Nearest Euclidean distance | Geometric closeness from each demand location to the nearest eligible hospital | A simple, reproducible baseline or screening measure | Ignores roads, barriers, mode, and travel conditions; not travel distance |
| Network distance or travel time | Least-cost route along a specified network from a demand location to a hospital | The question concerns movement by a named mode (drive, walk, transit, etc.) | Depends on graph coverage, snapping, directionality, edge costs, speeds, and time assumptions |
| Threshold coverage | Whether demand is within a stated distance/time of at least one eligible hospital; or share of population meeting the threshold | A policy/service standard is specified, or a clearly labeled scenario is needed | The threshold is normative/analytical, not inherent in the data; binary cutoffs hide variation |
| 2SFCA / enhanced FCA | A potential supply-to-demand opportunity measure accounting for competing demand and nearby facilities | Facility capacity and demand estimates exist and catchments/decay are defensible | Strongly assumption-dependent; not empirically validated merely because it yields a score |

Let demand location be `i`, facility be `j`, and chosen impedance be `c_ij` (meters, route distance, or travel time). Nearest impedance is `min_j c_ij`. At threshold `T`, a binary indicator is `1[min_j c_ij <= T]`; population coverage is `sum_i P_i * indicator_i / sum_i P_i` over the explicitly defined eligible denominator. Do not average unit-level indicators without deciding whether the target is a mean over places or a population-weighted result.

A common 2SFCA form is:

1. For each facility `j`, calculate `R_j = S_j / sum_{i: c_ij <= T} P_i` (or a declared distance-decay-weighted denominator), where `S_j` is a relevant capacity/supply measure and `P_i` is population/demand.
2. For each demand location `i`, calculate `A_i = sum_{j: c_ij <= T} R_j` (again applying any declared decay weights consistently).

State units and interpretation of supply (`beds`, service-specific staff, etc.). A count of hospitals as supply implicitly treats all hospitals as equivalent and should be labeled as such. Enhanced/catchment variants differ in decay functions and catchment definitions: choose based on rationale/evidence, not convention alone. Sensitivity analysis is essential because catchment size and distance decay influence results. A Victoria-specific evaluation found challenges with decay alone and recommended combinations including variable catchments in that setting; this is not a universal parameter prescription. The paper also notes limited validation against actual access behavior.

## Data and spatial units

- **Facilities:** Use stable IDs, valid point locations, current status, and explicit inclusion rules (e.g., general acute hospitals versus specialty/urgent-care sites). Deduplicate records representing the same campus without inadvertently collapsing separate service sites. Multiple entrances or campus buildings may affect network routing; document the chosen entrance/representative location.
- **Demand:** Preserve small-area IDs and population counts/vintages. Decide whether demand points represent centroids, population-weighted centroids, address/settlement points, grid cells, or raster cells. A polygon centroid is a proxy and may fall outside its polygon or away from residents. A representative point is inside but not necessarily population-weighted. Fine-scale population-weighted points/grids better expose within-area variation if data justify the added complexity.
- **Eligibility and missing data:** Filter facilities to the service the question actually targets, when possible. Distinguish no eligible hospital, unreachable/no route, missing location, excluded/outside area, and a true measured zero. Do not silently replace unknown population or missing facility records with zero.
- **Time compatibility:** Match facility and population/network reference dates. Record the vintage of every source and whether closures, openings, and service changes are represented.
- **CRS:** Inspect each layer's declared CRS and coordinate plausibility. CRS describes how coordinates relate to Earth locations. `set_crs(...)` assigns known CRS metadata; it does not move coordinates. `to_crs(...)` transforms coordinates. For planar distance operations, transform all involved data into a locally appropriate projected CRS with suitable linear units and distortion for the study extent. Do not calculate Euclidean distances in longitude/latitude degrees. A single local projection may be unsuitable for a large or global study area; use geodesic methods or defensible regional partitioning when needed.

## Python implementation patterns

### Nearest geometric distance

For GeoPandas point layers with a suitable projected CRS, preserve IDs and use `sjoin_nearest` rather than constructing a full all-pairs matrix for large data. Verify that both layers use compatible CRS/units first.

```python
import geopandas as gpd

# demand and hospitals are GeoDataFrames of points with stable IDs.
# Reproject only after verifying their source CRS is correct.
metric_crs = "<appropriate local projected CRS>"  # choose for the study area
origins = demand.to_crs(metric_crs)
facilities = hospitals.to_crs(metric_crs)

nearest = origins.sjoin_nearest(
    facilities[["hospital_id", "geometry"]],
    how="left",
    distance_col="nearest_m",
)
```

Use explicit column selection and stable IDs to avoid ambiguous suffixes. GeoPandas may return multiple records for equidistant nearest matches; decide whether to retain ties, report all tied hospitals, or select by a documented secondary rule. Do not arbitrarily drop duplicates. If `max_distance` is used to limit search, an unmatched result means “no feature within this search radius,” not zero distance or necessarily no hospital anywhere. Check the output row count and unmatched origins.

For all facilities within a threshold, use a spatial-index/range query or buffered spatial join in the metric CRS, then compute/filter exact distances. A nearest-only join cannot count all hospitals inside catchments. For repeated large point queries, spatial trees/indexes reduce unnecessary pairwise work; validate a small sample against direct distances.

### Network distance/time

Use a routable, mode-appropriate network and an explicit cost field. Snap each origin and facility to appropriate graph nodes/edges; inspect snap distances and connectivity. Compute shortest paths/least cost with route length or time as edge weight, not an unweighted hop count. Preserve directionality where one-way restrictions apply. Cache snapped nodes and repeated origin-destination results where feasible; avoid recomputing identical routes. Report unreachable pairs separately.

For OSMnx workflows, API details change by version; check the installed documentation. OSMnx's `add_edge_travel_times` calculates **free-flow** edge travel time from edge length and `speed_kph`, which must be present; those estimated times are not live traffic or observed travel times. Speed assumptions/imputation, network type, graph date/coverage, mode, turn penalties, transit schedules, congestion, and time of day may change route results. Euclidean snapping to a network is not itself a complete access model: connector distance/time may need to be included.

### Coverage and aggregation

For each demand unit, retain the nearest/least-cost value and `within_threshold` boolean using a caller-specified `T` and matching units. A population-weighted covered share is the population in covered units divided by the total population in valid, in-scope units—not the number of polygons. Document exclusions and denominator. A mean of local distances and a population-weighted mean answer different questions. Avoid area-weighted averages unless area, rather than people, is the intended unit.

For raster population, define cell-level origins or a defensible zonal aggregation. Do not treat every cell equally when cell populations vary. For polygon-level summaries, document allocation (centroid assignment, areal weighting, population-weighted sampling, etc.); boundaries and small polygons can create artifacts.

### FCA implementation logic

The accompanying `hospital_indicators.py` contains dependency-free `binary_2sfca` and `threshold_coverage` helpers for already-computed impedance matrices/lists. They do not calculate geometries or routes: supply distances in consistent units, and treat `None` as unreachable/outside the represented search scope. The helper uses a binary catchment only, rejects invalid negative/nonfinite inputs, and expects valid in-scope populations; adapt or independently verify it before using it for a different FCA variant or missing-data policy. See the hand-calculated checks in `cases.json`.

Build a demand-facility impedance table or neighborhood lists for pairs inside the stated catchment. Calculate facility supply/demand ratios first, then sum accessible ratios for each demand location. Include competing demand in overlapping catchments. Specify how zero-population catchments, zero/missing supply, facilities with no demand in catchment, and decay weights are handled; use `NaN`/an explicit status where the score is undefined rather than silently emitting infinity or zero. If supply is unknown, a 2SFCA score is not justified; use a proximity/coverage measure or clearly label an equal-facility proxy.

## Common errors and repairs

- **Distances in degrees or wrong units:** verify CRS metadata and projected units; transform, then inspect plausible scale. A numeric value alone does not prove meters.
- **Assigning CRS instead of transforming:** only assign CRS when the source coordinates' CRS is known; otherwise stop and investigate. `set_crs` does not reproject.
- **Treating nearest straight-line distance as travel time/access:** call it geometric distance; use routing when movement costs matter.
- **Bad facility universe:** wrong facility type, duplicates, closed sites, omitted hospitals, or all services presumed equivalent. Audit filters and compare facility counts/locations with source documentation.
- **Centroid bias and ecological averaging:** large or irregular areas can have residents far from centroid. Use finer demand representation or quantify the limitation and test alternatives.
- **Wrong denominator:** count of areas substituted for population, missing populations treated as zero, or out-of-scope areas included. Reconcile population totals and state denominator.
- **Nearest join loses ties / threshold query misses facilities:** preserve all ties or document tie-break; use range query when all within-threshold facilities matter.
- **Routing artifacts:** origins snapped across rivers/barriers, disconnected graph, wrong mode, arbitrary speeds, unaccounted connectors, or no route mistaken for long/zero travel. Inspect sample routes and snaps; report unreachable separately.
- **False precision:** rounded source coordinates and uncertain routes do not support excessive decimal places. Match output precision to input uncertainty.
- **Overclaiming equity/access:** a geographic indicator does not measure capacity, quality, affordability, or use unless explicitly included. Describe what was and was not modeled.

### Geographic counterexamples and diagnosis

Check a demand site near a hospital across an impassable river or disconnected route, an origin whose nearest eligible provider is outside the study boundary, an area with many residents but very few eligible providers, and a dispersed rural zone where a centroid misrepresents settlement when such cases exist. For surprising low access, inspect facility eligibility, geocoding, route connectivity, source-network extent and observation date before changing a distance cutoff. Verify that a change in mode, catchment or origin support can be explained geographically, and distinguish unreachable destinations from long but feasible trips.

## Verification and expected outcomes

A correct run should produce one interpretable result per intended demand unit (except documented ties), expected facility matches, documented units/statuses, and reproducible results from fixed data and assumptions. Verify:

1. Input CRS, geometry types/validity, coordinate bounds, IDs, missingness, facility inclusion, source dates, and population totals.
2. Output row/ID counts, duplicate/tied matches, unmatched origins, route failures, nulls, and unexpected zeros; reconcile population sums before and after joins.
3. A hand-computable synthetic case: e.g. origin `(0,0)` and facilities `(3,4)` and `(10,0)` in a Cartesian meter plane gives nearest distance `5 m`; a threshold of `5 m` includes the first. For a network case, check a tiny graph with known edge costs independently.
4. Invariants: nearest distance is nonnegative; increasing a threshold cannot reduce the set of covered demand; adding an eligible facility cannot increase nearest distance; a disconnected network is not encoded as zero cost. When thresholds are equal and output ties are retained, recognize multiple facility rows.
5. Sensitivity to plausible alternative CRS/demand locations, network mode/cost, cutoff, and FCA catchment/decay where these choices could change conclusions. Compare outliers or sample results with an independent map/source/manual calculation.
6. Map outputs for misplaced points, impossible routes, administrative-boundary artifacts, and spatially implausible patterns. Maps are a diagnostic, not a substitute for numerical checks.

Deliver the metric definition, units, study/population denominator, facility/service definition, data sources and vintages, CRS, route/network assumptions, threshold/decay, aggregation, missingness/unreachable handling, and limitations alongside the result. Do not invent defaults: where information is missing, either ask for it or proceed with a plainly labeled baseline and show how it limits interpretation.

## Evidence and software notes

The method guidance is supported by the cited FCA evaluation and current official GeoPandas and OSMnx documentation. GeoPandas API behavior (including nearest-join ties and CRS accuracy warnings) is version-specific; OSMnx examples must be checked against the installed major version. No empirical validation against a particular region or dataset has been performed here. The synthetic example above is an arithmetic correctness check, not evidence of real-world access validity.

## Decision rules and supporting evidence

### metric_match

When: The task asks for hospital proximity or access but does not specify how closeness should be represented.

Action: Determine the geographic service problem first: who lives where, what eligible care and capacity exists, which routes and barriers matter, and whether demand competes for providers. Then choose Euclidean nearest distance only for geometric screening, network impedance for feasible travel, threshold coverage for an explained policy or scenario, or FCA/2SFCA for defensible supply-demand opportunities.

Limits: These metrics are not interchangeable and none alone establishes realized healthcare access. Thresholds, decay functions, mode, and hospital eligibility must be supplied or explicitly marked as analytical assumptions.

Check: For a small known example, compute expected geometric nearest distance manually; check network routes and units on a sample; document what exactly the reported indicator measures and compare alternatives when rankings may matter.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50), [https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin_nearest.html](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin_nearest.html)

### data_crs_validation

When: A distance/proximity computation is about to be performed on healthcare and demand data.

Action: Verify geometry meanings, coordinate order, known CRS and units before transforming; use set_crs only to assign known metadata, and to_crs to transform coordinates. For planar distance, reproject all layers to an appropriate local projected CRS with suitable linear units; confirm hospital inclusion, service definition, demand population/year, duplicates, null geometries, and spatial coverage.

Limits: Do not infer an unknown CRS from appearance or silently treat missing hospitals/population as zero. A locally suitable projected CRS is not automatically suitable for continental/global extents; use geodesic methods or regional partitioning where required.

Check: Assert non-null CRS on inputs; check coordinate ranges/known control locations; after transformation inspect CRS axis units and plausible extent; check counts, duplicates, eligibility and population totals before/after joins.

Sources: [https://geopandas.org/en/stable/docs/user_guide/projections.html](https://geopandas.org/en/stable/docs/user_guide/projections.html), [https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin_nearest.html](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin_nearest.html)

### choose_compute

When: The chosen indicator and input scale are known and a Python implementation is being selected.

Action: For point-to-point nearest geometric distance use GeoPandas sjoin_nearest or a spatial-index/tree method in a suitable projected CRS; preserve stable IDs and handle ties/missing within-radius results. For network metrics snap origins/destinations to a mode-appropriate routable graph and minimize a defined edge cost; batch/cache repeated routing. Use explicit demand and supply catchments plus a declared decay function for 2SFCA. For area demand, choose centroid/representative point for coarse area-level metrics or finer population-weighted grid/settlement locations when within-area heterogeneity matters.

Limits: Nearest geometric joins may return multiple tied matches; a maximum search radius intentionally omits unmatched pairs. OSMnx-derived edge times based on speed/length are free-flow estimates, not traffic-aware observed times. Do not apply area centroids as population locations without disclosing the proxy.

Check: Compare a small sample against independent manual or brute-force results; verify route direction/connectivity, snapping and edge costs; check expected output IDs/counts and ties; test simple synthetic cases and ensure larger catchments cannot reduce nearest accessible supply.

Sources: [https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin_nearest.html](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin_nearest.html), [https://osmnx.readthedocs.io/en/stable/user-reference.html#routing](https://osmnx.readthedocs.io/en/stable/user-reference.html)

### interpret_indicator

When: Indicator results are being summarized, mapped, compared, or used to identify underserved populations.

Action: Interpret the value narrowly as a modeled geographic indicator. Report numerator/denominator or unit, dates/vintages, facility eligibility and service assumptions, mode, impedance, thresholds/decay, spatial unit and aggregation. Keep zero, no route/no match, missing data and out-of-study-area distinct; quantify people and population share below specified thresholds only with a valid denominator. Check sensitivity to reasonable alternative cutoffs, CRS/network/mode and demand representation; acknowledge facility capacity, affordability, quality, service availability and observed utilization are not captured unless explicitly modeled.

Limits: Do not label proximity as access equity or adequacy without defining the normative benchmark and relevant dimensions. Results from 2SFCA depend on catchment and distance-decay assumptions and are not automatically validated against actual utilization.

Check: Reconcile reported population totals with source totals; inspect maps and outliers; recompute selected cases by hand; compare sensitivity scenarios; ensure narrative does not exceed what the indicator and data support.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No region, dataset, CRS, routing mode, service definition, threshold, or software environment was supplied; the skill provides conditional guidance, not locally calibrated parameters.
- The included executable helper covers binary 2SFCA and population-weighted threshold coverage from precomputed impedance data only; it does not perform GIS geometry operations or routing.
- Checks are self-authored hand-calculated examples; no independently supplied reference suite, real-world dataset validation, or comparison showing improvement over a baseline was available.
- 2SFCA/proximity scores remain potential geographic indicators and do not establish realized or comprehensive healthcare access.
