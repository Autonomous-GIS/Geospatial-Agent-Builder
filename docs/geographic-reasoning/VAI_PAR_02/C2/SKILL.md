# Python GIS: hospital proximity and spatial accessibility

## Purpose and boundaries

Reusable guidance for defining, computing, checking, and reporting indicators of geographic proximity to hospitals using Python GIS. It supports points, population-weighted origins, grids or administrative areas, and optional routable street networks. It is not clinical guidance and does not itself establish a policy threshold or certify access to care.

**Core distinction:** “nearest hospital,” “population within a distance/time,” and “capacity relative to competing population” are different indicators. A map or score describes only the facility definition, population representation, travel impedance, and assumptions actually used. Geographic proximity alone does not establish that a hospital provides the required service, accepts the person, has capacity, is affordable, or is clinically appropriate.

## Clinical service geography selects the accessibility model

**Hospital accessibility is a claim about the relationship between eligible patients, appropriate clinical services and physically feasible journeys; it is not merely the output of a nearest-point query.** Determine the real care-seeking process before selecting proximity or catchment algorithms.

1. **Define the clinical opportunity:** Does the question concern emergency stabilization, maternity care, specialist treatment or general hospital inventory? Check which facilities provide the service, operating dates, staffed capability, usable entrances, referral restrictions and availability where known.
2. **Identify the actual population:** People represented by residential grid cells, large census zones, population-weighted points and individual addresses can have different travel patterns. An areal centroid may lie in water or distant from a town.
3. **Model realistic mobility:** Bridges, mountains, water crossings, road networks, travel mode, directionality, speed, time of day and cross-border facilities define feasible journeys. A Euclidean straight line can cross a barrier and still be mathematically shortest.
4. **Select indicator according to the construct:** Nearest Euclidean distance screens for geometric remoteness; network travel time/distance models feasible movement; threshold coverage estimates a defined population under an explicit standard; FCA/2SFCA-like measures address supply shared among competing reachable populations.
5. **Derive parameters from care and geography:** Catchment distance, decay, speed assumptions and population/service definitions must be defended with evidence, policy context or clearly labeled sensitivity scenarios rather than library defaults.
6. **Diagnose apparent shortages:** An underserved region may result from incomplete inventory, excluded providers beyond an administrative border, unsuitable origin locations, wrong care type, disconnected road data or actual geographic hardship.

**Scientific decision record:** care purpose, eligible facilities and dates, population origin and support, mode/impedance, border and competing demand, algorithm/threshold rationale, uncertainty and limited interpretation.

## Start with the question, not the tool

Before coding, make an explicit short specification:

- **Facility set:** hospital type and included services (e.g. all hospitals versus emergency-capable or maternity hospitals), operating status/date, facility identifiers, treatment of campuses/branches, and geographic extent. Check duplicates and distinguish facilities from buildings or departments.
- **Origin and population:** residences, individual address points, population-weighted grid/census blocks, or administrative polygons; population group and denominator; reference year. An unweighted average of tract results is not a population-weighted result.
- **Impedance:** straight-line distance, road/walk/transit network distance, or modeled travel time; travel mode and relevant network/time conditions.
- **Indicator:** nearest distance/time; count of eligible hospitals within a cutoff; people/population share within a cutoff; or capacity-sensitive spatial-accessibility score. Give units and establish the cutoff/decay from the policy or study question, not convention alone.
- **Interpretation:** descriptive geographic potential versus policy coverage or a proxy for service availability. Include what the measure excludes.

Where the request is underspecified, state a bounded default as an assumption and, if that choice could materially affect findings, compare plausible variants rather than silently presenting one as definitive.

## Choose an indicator that matches the decision

| Question | Suitable measure | Key caution |
|---|---|---|
| How far is each origin from its closest eligible hospital? | Minimum straight-line distance or minimum network cost/time | Nearest distance does not account for facility capacity or care type beyond eligibility rules. |
| How much population lies within a specified cost? | Threshold-based population coverage, optionally by subgroup | Report the cutoff, denominator, and whether coverage is by straight-line or network cost. Never treat an arbitrary radius as universal. |
| How many destinations are nearby? | Count facilities within a stated threshold | Counts weight a small clinic and a large referral hospital equally unless explicitly adjusted. |
| How does potential supply compare with demand and travel cost? | 2SFCA/E2SFCA or gravity measure | Requires a defensible supply/capacity measure, population demand, travel-cost matrix, and model specification. It is a model-based potential-access score, not observed utilization. |

**Basic 2SFCA concept:** for each facility *j*, sum population demand within its catchment (optionally weighted by a distance-decay function), and calculate facility supply divided by that weighted demand. For each population origin *i*, sum those facility supply-demand ratios across reachable facilities (again optionally applying distance-decay weights). State the capacity unit (e.g. staffed beds, physicians, service slots), competition/catchment rule, decay form, cost threshold, and any variable catchments. If capacity is unavailable, do not imply a simple nearest-distance or hospital-count measure is capacity-sensitive. Fixed catchments treat all locations inside equally and exclude those outside; decay and variable-catchment alternatives change results and are not automatically superior in every setting.

## Spatial preparation and GIS implementation

Use GeoPandas for vector IO and spatial operations; pandas/numpy for tabular calculations; pyproj for CRS awareness; Shapely for geometry; OSMnx/NetworkX or an appropriately documented routing engine for network costs. Record package versions and data lineage because APIs and network data change.

```python
import geopandas as gpd

origins = gpd.read_file("population_units.gpkg")
hospitals = gpd.read_file("hospitals.gpkg")
assert origins.crs is not None and hospitals.crs is not None
print(origins.crs, hospitals.crs)
print(origins.geometry.geom_type.value_counts(dropna=False))
print(hospitals.geometry.geom_type.value_counts(dropna=False))

# Choose a suitable projected CRS for the study extent and distance units.
# estimate_utm_crs is only a candidate for a suitably local area; inspect its
# area of use and select an authoritative/local CRS for larger or unusual areas.
metric_crs = origins.estimate_utm_crs()
origins_m = origins.to_crs(metric_crs)
hospitals_m = hospitals.to_crs(metric_crs)
```

Before analysis, verify stable IDs, null/empty/invalid geometries, duplicates, coordinate order, extents, plausible locations, hospital eligibility, unmatched geocodes, and temporal alignment. Preserve raw inputs and log records dropped or corrected. `set_crs` assigns CRS metadata; it does not transform coordinates. Use `to_crs` to transform. A projected CRS may use feet rather than metres, so check units. Do not calculate planar distances directly in longitude/latitude degrees. For large/multi-zone study areas, select an appropriate projection or use geodesic methods appropriate to the question.

For polygons, `representative_point()` lies inside a polygon, unlike a centroid which may lie outside, but neither is necessarily where residents live. Prefer address points, population-weighted grid/block origins, or estimates from smaller units when available. If origins are population cells, retain weights and compute population-weighted coverage and summaries. Avoid ecological overclaim: an area-level estimate does not reveal each resident's travel cost.

### Nearest straight-line distance

`GeoDataFrame.sjoin_nearest` is convenient for projected geometries:

```python
nearest = gpd.sjoin_nearest(
    origins_m[["origin_id", "population", "geometry"]],
    hospitals_m[["hospital_id", "geometry"]],
    how="left", distance_col="distance_m",
)
```

Check installed GeoPandas documentation/version and CRS units. Equidistant hospitals can yield more than one row per origin; if the output must have one row per origin, apply a documented deterministic tie policy (e.g. retain all ties in a separate table or select by stable hospital ID), and verify no duplicated origin IDs remain. A `max_distance` search limit can improve performance but makes unmatched results “no eligible facility within the search limit,” not necessarily “no nearest facility exists.” Confirm all eligible hospitals are included, including facilities outside the administrative boundary when cross-border access is relevant.

### Threshold coverage

For population point/grid origins with population weights `population`, and a per-origin nearest cost `cost`, a threshold coverage estimate is:

```python
known_cost = origins["cost"].notna()
covered_population = origins.loc[known_cost & (origins["cost"] <= cutoff), "population"].sum()
unresolved_population = origins.loc[~known_cost, "population"].sum()
total_population = origins["population"].sum()
coverage_lower_bound = covered_population / total_population if total_population else float("nan")
coverage_among_resolved = (
    covered_population / origins.loc[known_cost, "population"].sum()
    if origins.loc[known_cost, "population"].sum() else float("nan")
)
```

This reports unknown/unroutable population separately. The full-denominator ratio is a conservative lower bound only when the total population denominator is complete; the resolved-only ratio has a different denominator and must be labelled. For multiple facilities, nearest cost is the minimum across eligible destinations. For a facility count, count distinct hospital IDs reachable per origin—not joined rows if geometries or ties may duplicate. Report the population denominator and missing/unroutable population separately; do not silently count missing as uncovered or drop it. A zero-population denominator is undefined, not zero percent. For census polygons, calculate origin-level outcomes at an appropriate point/cell resolution and aggregate using population, or state clearly that a centroid proxy was used.

### Network distance or time

Use network routing when actual paths, barriers, directionality, or travel burden are material and a suitable network is available. The graph, mode, date, impedance, origin/destination snapping method, and speed/time assumptions are part of the method, not implementation trivia. For drive-time, for example, a directed road graph with edge travel-time weights may be suitable; walking/transit requires a walk/transit graph and appropriate costs. A road graph plus driving speeds is not a walking-time model.

Illustrative OSMnx 2.x pattern (verify API for installed version):

```python
import osmnx as ox
import networkx as nx

G = ox.graph_from_place("Study area", network_type="drive")
G = ox.add_edge_speeds(G)       # imputes modeled speeds where needed
G = ox.add_edge_travel_times(G) # needs edge length and speed_kph
# orig_node and dest_node are graph node IDs snapped from coordinates.
route = nx.shortest_path(G, orig_node, dest_node, weight="travel_time")
time_seconds = nx.shortest_path_length(G, orig_node, dest_node,
                                      weight="travel_time")
```

This is an estimated edge-weighted shortest path, not a live traffic forecast or observed door-to-door journey. Default speed imputations, if used, are modeled free-flow speeds. Include access/egress, waiting, transfers, congestion, turn costs, ferry/bridge constraints, or elevation only if data and model support them. Check network coverage, connected components, one-way rules, prohibited edges, graph boundaries, candidate facilities, and snap offsets. Route-to-nearest can differ depending on whether “nearest” means network distance or travel time; minimize the stated cost across all eligible facilities, not Euclidean distance followed by one route unless that approximation is intentional and tested. Routing many origins to many destinations may require a service area/isochrone or multi-source shortest-path method for tractability; verify its direction and cost semantics.

For a reproducible travel-cost table, retain origin ID, destination ID, impedance and units, unreachable status, graph/source date, and any imputation or snapping information. Do not encode unreachable as zero. A routing failure or missing network edge is not evidence of zero travel burden.

## Expected outputs and communication

A dependency-free tested helper for threshold population coverage and explicit missing-cost accounting is available as `hospital_indicators.py` beside this skill; its self-authored cases are in `coverage_cases.json`. A useful deliverable usually includes an analysis-ready origin layer/table with stable IDs and clear fields, the eligible facility list, a methods/assumptions note, and QA summaries. Typical fields might include `nearest_hospital_id`, `distance_m` or `travel_time_min`, `facility_count_within_cutoff`, `population`, `covered_population`, and a clearly named access score. Use units and descriptive field names. Keep raw versus transformed data separate and export a portable GeoPackage/Parquet/CSV as appropriate.

Report: facility definition and data date; origin population source/year and spatial resolution; CRS/units; straight-line or network mode; routing graph/source date and speed/cost assumptions; cutoff/decay and rationale; numerator and denominator; treatment of missing/unroutable records and border facilities; validation performed; important limitations and sensitivity. Maps should distinguish missing/unroutable from very high values, show the study boundary and relevant facilities, and use a legend with units. Avoid claiming that a low score proves a community lacks care or that a high score means care is available.

## High-impact failure modes

- **Degrees treated as metres/kilometres:** results have nonsensical scale. Reproject and verify units.
- **CRS metadata assigned rather than coordinates transformed:** features shift or distances are invalid. Check against known locations and use `to_crs`.
- **Facility set incomplete, duplicated, outdated, or clinically mismatched:** all downstream outputs may be precise but answer the wrong question. Validate sources, status, service capability and facility IDs.
- **Polygon centroid treated as the population:** remote/large/rural or irregular areas can be badly represented. Use finer/population-weighted origins and test sensitivity.
- **Buffers interpreted as actual travel access:** Euclidean circles ignore roads, rivers, terrain, bridges, borders, and mode. Label the result as straight-line coverage or route it.
- **Wrong network or impedance:** driving speeds applied to walking, undirected edges used where one-way restrictions matter, or straight-line-nearest facility selected before routing. Align graph and cost to question.
- **Silent population loss:** null costs, no-route origins, or joins disappear from denominator. Reconcile population totals and report unmatched population explicitly.
- **Join multiplicity mistaken for population/facility counts:** ties, overlaps, duplicates, and multiple facility records inflate rows. Count unique identifiers and inspect rows per origin.
- **One threshold or model called universal:** thresholds, decay, supply measures, and facility eligibility are contextual. Justify, sensitivity-test, and state the scope.
- **Overstated inference:** geographic proximity is not utilization, care quality, affordability, appointment availability, emergency response, or overall healthcare access.

### Geographic access falsification

Inspect a nearby hospital without the needed service, a facility across a roadless river or mountain barrier, a remote settlement whose tract centroid is misplaced, and a hospital just beyond a county boundary when these situations exist. Verify that the chosen destination, travel graph and origins represent the service relationship. Distinguish *no hospital in the input*, *no route found*, *no eligible provider within threshold* and *actual lack of care*. If rankings change under plausible catchment, road network or facility eligibility choices, report the mechanism and uncertainty; a verified shortest path does not establish adequacy of healthcare.

## Verification strategy

Treat QA as part of the analysis. Before running at scale:

1. **Structural checks:** IDs unique where intended; CRS known and suitable; geometries valid/nonempty; units and value ranges plausible; all inputs and output record counts accounted for.
2. **Hand checks:** construct a tiny example with known coordinates/population and manually compute minimum distances, cutoff inclusion, weighted coverage, and (if used) supply-demand ratios.
3. **Invariants:** adding an eligible facility cannot increase a nearest-cost minimum; increasing a threshold cannot reduce covered population; a facility outside the declared eligibility set cannot affect results; no-route/missing origins remain flagged. A 2SFCA result should respond coherently to capacity and demand changes under its stated equations.
4. **Spatial checks:** map origins, eligible hospitals, routes, outliers, failed snaps, and unmatched cases; inspect a stratified sample (urban/rural, near/far, across boundaries) against source records and independent route estimates when available.
5. **Sensitivity:** compare justified alternatives in mode, origin representation, threshold, facility definition, or model settings. Focus on whether substantively important group comparisons/rankings change; avoid presenting a single arbitrary cutoff as robust.
6. **Reconciliation:** population shares sum against the stated denominator; counts are distinct facility counts; missing, excluded, outside-network, and unreachable cases are separately accounted for; key output min/max and distribution are plausible.

Record the code/environment, input versions, parameters, and key outputs so another analyst can reproduce the result. The checks above verify computational and data consistency; they cannot prove that source data are complete or that modeled costs represent real residents' journeys.

## Evidence and scope notes

The linked decision rules record exact source passages for the consequential choices. Official GeoPandas API documentation informs nearest-join/CRS semantics; official OSMnx 2.1.1 documentation informs edge speed/travel-time calculations; peer-reviewed studies inform 2SFCA assumptions and spatial aggregation sensitivity. One cited 2SFCA evaluation is a Victoria, Australia case study, not a universal prescription. The hospital data, local standard, package versions, accuracy, and any live routing reference are unspecified here, so none are asserted as checked. This skill is methodological guidance; local authoritative standards and installed software documentation take precedence.

## Decision rules and supporting evidence

### define_measure_not_label_as_access

When: Before calculating a hospital proximity indicator, especially when the request says only 'access' or 'proximity'.

Action: Define the care-seeking geography—eligible service and operational status, actual patient population and residences, cross-border referrals and feasible travel—before selecting a proximity or capacity measure. Then state operational definitions for hospital eligibility/service, population origin and denominator, mode, impedance, spatial unit, threshold/decay, and interpretation. Use nearest distance for nearest-facility proximity; threshold coverage for population served within a policy/context-justified cost; use capacity-sensitive 2SFCA/gravity only when capacity/supply and demand data support it.

Limits: A 2SFCA measure is potential spatial accessibility under assumptions, not observed utilization, clinical quality, affordability, eligibility, or complete healthcare access. No universal threshold/catchment is implied; assess alternate plausible settings where consequential.

Check: Check that the output variable, units, and denominator match the stated question. With a tiny hand-made example, verify nearest facility, threshold counts/weighted share, and (if used) supply-demand ratios. Label potential access explicitly.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/article/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/article/10.1186/1476-072x-11-50)

### project_and_quality_check_geometries

When: Before any metric distance/buffer or spatial join using supplied GIS layers.

Action: Choose a projection and source-location representation only after identifying what geographic movement or separation the chosen metric actually represents; a centroid or hospital marker is not necessarily an accessible entrance. Then inspect CRS, geometry, IDs, extents, duplicates, missingness and locations. Reproject (do not merely assign) both layers to an appropriate local metric projected CRS for planar distance; retain source CRS and state units. Confirm coordinates are correctly interpreted and transform across area-wide datasets if one projection is unsuitable.

Limits: GeoPandas distance operations are planar and do not account for Z. UTM estimates may be inappropriate across zones, polar regions, or very large regions. `set_crs` assigns metadata; `to_crs` transforms coordinates. Invalid, missing, or mislocated features need explicit repair/exclusion and audit.

Check: Assert both layers have known CRS and matching projected CRS before distance operations; check units and area of use, sample known coordinates/distances, inspect mapped extents and count records through each cleaning/reprojection step.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### select_straightline_vs_routing

When: Choose a distance method for a particular output and audience.

Action: Use Euclidean nearest distance when the target is geometric proximity and the result is clearly labelled straight-line; use travel-network distance or time when barriers, road/walk access, or realistic travel burden matter and network, mode, origin/destination snapping, directionality, and cost data are adequate. With OSMnx, construct a mode-appropriate graph, validate connectivity and snaps, assign documented edge costs, and solve shortest paths with the corresponding weight. For population access, evaluate finer population points/grid/census units or population-weighted summaries instead of relying uncritically on one polygon centroid.

Limits: Straight-line buffers do not encode actual travel paths. A routable graph may omit private roads, transit schedules, closures, congestion, terrain, or local restrictions. OSMnx speed imputation produces modeled free-flow estimates; report speeds, graph date/source, mode, and travel-time components. Do not call a centroid-to-facility route individual door-to-door time.

Check: Compare a sample of network routes and times to mapped routes or independent routing references when available; examine disconnected/unroutable origins, snap distances, one-way restrictions and candidate destinations. Verify result units and check selected cases against a simple expected path; report sensitivity to origin representation.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [https://osmnx.readthedocs.io/en/stable/user-reference.html#routing-module](https://osmnx.readthedocs.io/en/stable/user-reference.html), [Comparing alternative approaches to measuring the geographical accessibility of urban health services: Distance types and aggregation-error issues](https://ij-healthgeographics.biomedcentral.com/articles/10.1186/1476-072X-7-7)

### validate_and_bound_interpretation

When: Before publishing, mapping, ranking, or comparing hospital proximity indicators across communities or time.

Action: Verify output row counts, units, denominators and missing/unreachable cases; inspect maps and distributions; test hand-calculable edge cases; reconcile population totals; document facility definitions/date, source provenance, mode/network assumptions, spatial aggregation, and threshold/decay. Examine sensitivity to meaningful alternate thresholds/modes/origins and disclose where rankings change. Describe only potential spatial proximity/access represented by the model.

Limits: No single metric validates real-world access or service availability. Data completeness, temporal mismatch, hospital capability/capacity, border flows, congestion, and nonspatial barriers may remain unresolved. Centroids are approximations; 2SFCA outputs depend on travel cost, capacity and catchment/decay assumptions.

Check: Produce explicit QA summary including valid and excluded records, unmatched facilities, no-route cases, bounds/min/max and a stratified map/sample check. Verify expected monotonicity: adding an eligible hospital cannot increase nearest distance; raising a threshold cannot reduce covered population; unreachable origins stay flagged, not silently assigned zero distance. Compare variants and report sensitivity.

Sources: [Comparing alternative approaches to measuring the geographical accessibility of urban health services: Distance types and aggregation-error issues](https://ij-healthgeographics.biomedcentral.com/articles/10.1186/1476-072X-7-7), [Comparing alternative approaches to measuring the geographical accessibility of urban health services: Distance types and aggregation-error issues](https://ij-healthgeographics.biomedcentral.com/articles/10.1186/1476-072X-7-7), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/article/10.1186/1476-072x-11-50)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The executable helper has only three self-authored cases; no independently supplied reference suite or external correctness evaluation was available. Passing these cases checks population-threshold arithmetic, not all conceptual guidance or GIS tool integrations.
- No local jurisdiction, hospital definitions, datasets, policy thresholds, CRS, or target analytical use were supplied. Select these conditionally and verify current authoritative requirements and installed GeoPandas/OSMnx APIs before operational use.
- Straight-line, network, and 2SFCA results remain dependent on input completeness, population representation, facility capability/capacity, modeled travel costs, and stated assumptions; this package does not establish real-world or clinical access.
