# Hospital proximity indicators with Python GIS

## Purpose and scope

Use this guidance to turn a hospital proximity/access question into a reproducible spatial indicator, choose a method that matches the question, and check the result. It covers vector points and polygons using GeoPandas, Shapely and pyproj; network/raster methods are included as decision branches, not turnkey implementations. No jurisdiction, hospital definition, population layer, travel mode, threshold, CRS, or input schema is assumed. Ask for them when they materially affect the answer; otherwise make assumptions explicit and keep the result descriptive.

A proximity indicator is not itself a measure of quality of care, affordability, capacity adequacy, utilization, or health outcome. Even spatial accessibility is only one dimension of broader healthcare access; barriers can separate potential from realized access. [Bauer & Groneberg, 2016]

## Geographic care-seeking determines the proximity model

**The geographical opportunity to obtain care depends on where patients are, which service they need, and how they can reach an eligible provider—not merely the nearest point in a facility layer.** Define care-seeking geography and observation support before selecting a metric, projection or library.

1. **Identify the patient population:** Are origins homes, population-weighted points or tract centroids? Large heterogeneous zones may hide remote settlements, and origin accuracy/population vintage matters.
2. **Define service rather than building:** Facility type, actual care site, specialty/eligibility, hours and operating date, entrance and capacity govern destinations. An administrative headquarters need not be a service site.
3. **Choose travel as a geographic relationship:** Water, mountains, road connectivity, restrictions, transit schedules and cross-boundary providers alter reachable opportunity. Straight-line distance is geometric screening, never an unqualified substitute for experienced travel.
4. **Select the construct:** Closest distance measures separation; network cost models movement; threshold population coverage measures a declared standard; supply-demand scores model potential availability under competition. These cannot be substituted for convenience.
5. **Derive parameters from place and practice:** Travel mode, catchment size, cost, threshold and demand weights need physical, policy or behavioral rationale and sensitivity where uncertain.
6. **Investigate extreme patterns:** Apparent underserved places may reflect missing providers, omitted cross-border facilities, inappropriate origin location or network gaps as well as actual disadvantage.

**Decision record:** population/service definition, eligible site and date, origin support, mode/barriers, boundary extent, justified metric/parameters and limits of the output.

## First choose what is being measured

Define the origin (person, population point, address, or area), destination universe (which operating hospitals, campuses, services, and date), impedance (straight-line distance, network distance/time), denominator (if any), and output unit before coding.

- **Nearest straight-line distance**: answer to “how far is the nearest included hospital geometrically?” It does not model roads, travel mode, capacity or competing demand. Keep unmatched origins as missing/undefined, not zero.
- **Network travel time/distance**: use when the question concerns journeys. Requires a suitable, dated routable network, mode, direction, speed/cost, barriers, access points and snapping policy. Report unreachable origins and routing assumptions. A Euclidean buffer is not a travel-time catchment.
- **Threshold coverage/count**: answer to a specified question such as the number of hospitals reachable within a chosen cost, or population within the threshold. The threshold and inclusive/exclusive boundary rule must be justified, not invented. A coverage proportion needs an explicit eligible population denominator.
- **Potential spatial accessibility (FCA/2SFCA family)**: use when supply, demand/competition, and distance impedance jointly matter. In basic 2SFCA, for facility j calculate `R_j = S_j / sum_i(P_i)` for origins within the chosen facility catchment; then for origin i calculate `A_i = sum_j(R_j)` over facilities within its catchment. A distance-decay variant weights demand and facility contributions by a stated `w_ij`: `R_j = S_j / sum_i(P_i*w_ij)`; `A_i = sum_j(R_j*w_ij)`. `S` may be beds or another justified capacity; `P` is demand/population. The paper describes the basic two-step method and notes fixed catchments, no decay within a catchment, and omission of competition as shortcomings. Enhanced FCA methods make additional assumptions; do not treat an arbitrary variant as canonical. [Bauer & Groneberg, 2016]

FCA values are model-dependent potential access, not realized access. Supply units, population, catchment, impedance, competing providers and distance-decay weights determine interpretation and scale. Define zero-demand/zero-supply behavior explicitly. For ordinary nearest distance, no population denominator is necessary; do not add one just because it is available.

## Prepare and audit inputs

1. Inspect file/layer, schema, identifiers, geometry type, row counts, dates and source documentation. Confirm facility eligibility and deduplicate by stable facility/campus ID; multiple records can describe the same hospital, while distinct campuses may legitimately be separate destinations. Check population and capacity fields for nulls, negative values, duplicates and units.
2. Check each layer's CRS, coordinate bounds, geographic plausibility, geometry validity/empties and spatial extent. Preserve source data and document exclusions/repairs. Validate hospital status and categories against an authoritative source where feasible. Keep facility and population dates compatible.
3. Never use `set_crs` as a coordinate transformation: it labels existing coordinate values. Establish the true source CRS, then transform with `to_crs`. For planar distance, use an appropriate projected CRS with known linear units and suitable distortion for the study area. A single UTM zone may be unsuitable for broad or multi-zone studies; consider a region-appropriate projection or geodesic method. GeoPandas nearest distances are in CRS units and are inaccurate in a geographic CRS. [GeoPandas `sjoin_nearest`; GeoPandas `to_crs`]
4. Choose an origin representation that matches the question. A polygon centroid can fall outside a concave polygon or in water; a representative point is inside, but neither is a person's address. For area populations, prefer population-weighted points, a grid, or suitable dasymetric allocation if available. Area-to-area overlays/centroid distances introduce the modifiable areal unit problem and within-area uncertainty; state the representation.
5. Do not silently repair, drop, or allocate data. Record counts before/after each filter, repair, join and aggregation; distinguish genuinely zero access from missing/uncovered data.

## Python implementation patterns

Assume `origins` and `hospitals` are GeoDataFrames with stable `origin_id` / `hospital_id` fields and valid geometries; inspect installed GeoPandas API/dependencies and choose `metric_crs` deliberately. The example returns all equidistant nearest hospitals where the API does so; explicitly retain ties or apply a documented deterministic rule. A left join preserves origins without a match.

```python
import geopandas as gpd

# Source CRS must be known; do not guess or merely relabel coordinates.
origins_m = origins.to_crs(metric_crs)
hospitals_m = hospitals.to_crs(metric_crs)

nearest = gpd.sjoin_nearest(
    origins_m[["origin_id", "geometry"]],
    hospitals_m[["hospital_id", "geometry"]],
    how="left",
    distance_col="distance_crs_units",
)
# Confirm metric_crs units, then convert/rename the distance field as needed.
# Ties can create multiple rows for an origin: inspect before joining back.
```

GeoPandas documents that nearest joins may return multiple rows for equidistant neighbors, and that returned distances use CRS units; `max_distance` limits searching and may improve performance but can leave origins unmatched. Do not interpret a maximum-distance-limited result as global nearest distance. Verify behavior against the installed version. [GeoPandas `sjoin_nearest`]

For threshold counts, construct origin-destination cost pairs using the actual chosen metric; count unique `hospital_id` per `origin_id` after deduplication. For network time use a routing engine/cost matrix, not `geometry.distance`. For larger work, use spatial indexes or sparse origin-destination pairs and chunking rather than a dense all-pairs matrix. If using `sjoin`/intersections for polygons, boundary-touching facilities can match multiple polygons; choose and document a point-in-polygon, nearest-area, or allocation rule.

For 2SFCA, compute and retain an explicit cost table with one row per eligible origin-facility pair and its travel cost/weight. Apply the same catchment and cost semantics in both steps. Calculate facility denominators from demand origins in its catchment, then sum facility ratios for each origin. Check duplicate IDs before aggregation; handle empty catchments and zero denominators intentionally (often undefined/missing, not infinity). Use a mature, study-appropriate routing and accessibility workflow for large network analyses; this guide does not implement routing or settle the choice of FCA variant.

A small tested pure-Python calculator is provided as `accessibility.py` beside this skill. `two_sfca(origin_population, facility_supply, costs, catchment, weights=None)` accepts mappings of ID to nonnegative population/supply, precomputed `(origin_id, facility_id, cost)` rows, and optionally `(origin_id, facility_id, weight)` rows. It uses the inclusive rule `cost <= catchment`; absent weights mean 1. It returns `(origin_access, facility_supply_demand_ratio)`, using `None` for an undefined ratio where the catchment has zero weighted demand, and zero access for origins with no contributing facilities. This helper does no CRS handling, routing, OD generation, capacity validation or spatial indexing: generate and audit the cost pairs first. It rejects duplicate pairs and invalid values. Its self-authored tests cover basic competition, weighting, inclusive boundary, no reachable facility and zero supply; they do not independently establish suitability for a given study.

## Common consequential errors

- Measuring degrees as meters, forgetting CRS units, or using a projection badly distorted for the study area.
- Confusing CRS assignment (`set_crs`) with reprojection (`to_crs`), or transforming coordinates whose source CRS is unknown.
- Calling geometric nearest “nearest by travel time”; omitting road barriers, mode, network coverage or the hospital's actual entrance.
- Counting duplicate facility rows, treating multiple campuses inconsistently, or quietly excluding hospitals outside an administrative boundary even when nearby facilities matter.
- Using polygon centroids or area joins as if they represented resident locations; losing or double-counting residents in polygon boundary/overlap joins.
- Dropping origins with no result, replacing null with zero, misreading a `max_distance`-truncated join, or aggregating nearest-join tie rows without a rule.
- Choosing a threshold, population proxy, hospital type, decay function, or capacity measure without stating the assumption; reporting 2SFCA as absolute access or as care quality.
- Treating mapped area averages as individual access or interpreting a choropleth as proof of causal inequity.

### Geographic interpretation and counterexample checks

Inspect one origin whose closest facility lacks the required service, one near a provider across a district border, one separated by a transport barrier, and a large census zone whose centroid poorly represents residents when relevant. Check operational status, entrances, network coverage and observation periods before declaring a regional access disparity. If an access ranking changes under a defensible origin, mode or threshold, report the geographic explanation. Distinguish unreachable locations from unsnappable origins, missing facility inventory and long but valid travel paths.

## Verification and expected outputs

A defensible result includes stable origin ID, indicator value and unit, method and CRS/cost semantics, hospital eligibility/date, origin representation and denominator, threshold/decay/capacity choices if applicable, unmatched/undefined status, exclusions, and data/method provenance. Deliver a map or table only with a legend and language consistent with the metric.

Before trusting it:

- Run a toy case with hand-calculated distances (including same-point zero), two equally-near hospitals, one origin beyond a threshold, an origin with no reachable hospital, and a known CRS/unit conversion. Check tie cardinality and threshold boundary behavior.
- For 2SFCA, hand-check one facility/one origin, then add a second origin competing for capacity: the facility ratio should change as specified; verify zero-demand, zero-supply and empty-catchment behavior.
- Check output uniqueness/cardinality against the intended grain, nulls, impossible/negative values, spatial extent, distance ranges, min/max and quantiles. Reconcile counts across filtering and joins. Independently inspect selected records/routes on a map or authoritative reference.
- Inspect maps for coordinate shifts, spatial artifacts, edge effects and implausible hot/cold spots. Compare plausible alternatives (e.g., straight-line vs network, centroid vs representative/population-weighted points, catchment or decay choices) when conclusions may change. Report sensitivity, not false precision.

GeoPandas documentation establishes API behavior, not substantive correctness. The cited FCA paper describes methods and limitations, not a universal choice of hospital definition, threshold, or travel model. Verify actual package versions, input metadata, and study specifications for each task.

## Decision rules and supporting evidence

### choose_indicator_by_question

When: The intended metric is ambiguous or could refer to geometric closeness, catchment coverage, or potential spatial accessibility.

Action: Define care geography first: patient population and residential support, actual service eligibility/sites, realistic mode and barriers, and cross-border opportunity. Determine whether the substantive question requires geometric proximity, viable network travel, population coverage or supply-demand competition; only then select nearest, threshold or FCA/2SFCA methods with justified dates, denominators, catchments and decay. Never default to Euclidean as an unqualified access estimate.

Limits: These answer different questions. Do not invent thresholds or hospital universe. Nearest distance ignores capacity and competition; coverage depends on denominator/catchment. Proximity alone does not establish realized access.

Check: Specify metric mathematically or unambiguously, verify denominator, mode, units, threshold/decay and dates against task specification; hand-check a tiny example.

Sources: [Measuring Spatial Accessibility of Health Care Providers – Introduction of a Variable Distance Decay Function within the Floating Catchment Area (FCA) Method](https://doi.org/10.1371/journal.pone.0159148)

### validate_data_and_crs

When: Inputs have unknown or mixed CRS, unexplained extents, invalid/missing geometries, multiple records per facility, or conflicting date/definition metadata.

Action: Audit CRS, bounds, geometry type/validity, nulls, duplicate IDs, coordinate plausibility, timestamps, facility inclusion, population schema and denominator completeness; resolve source CRS metadata before transformation. Transform both layers to a suitable local projected CRS for planar distances, retaining originals and recording exclusions.

Limits: Never assign a CRS merely to silence errors: set_crs labels existing coordinates, while to_crs transforms them. A projected CRS does not make bad coordinates correct; for very large/multi-zone areas choose a suitable method or geodesic calculation. Validate hospital categories and dates against authoritative data where possible.

Check: Log source/target CRS and units; compare extents before/after reprojection; inspect map/sample points and invalid/null/duplicate counts; ensure retained and excluded records reconcile.

Sources: [GeoPandas 0.10.1+0.gf9e1681.dirty documentation](https://geopandas.org/en/v0.10.1/docs/reference/api/geopandas.GeoDataFrame.to_crs.html)

### select_distance_method

When: The task asks for closeness or catchment access and the travel-cost semantics, spatial extent, and barriers can be established.

Action: Choose straight-line point-to-point distance only for geometric proximity; use point-on-surface/interior-representative origins for polygons when justified and disclose representation. For actual travel use routable network travel time/distance with specified mode, direction, speeds, barriers and access points. For threshold counts test inclusive/exclusive boundary policy. Use one consistent cost matrix for both FCA steps.

Limits: Planar nearest distance is not network travel; network results depend on graph coverage and impedance assumptions. Do not calculate distance in geographic degrees. sjoin_nearest may return multiple equidistant ties, and geometric nearest is nearest geometry not necessarily clinically appropriate destination. Do not use arbitrary thresholds or claim network travel from buffers.

Check: Check CRS units and known-distance toy points; verify route mode, disconnected origins, snap/access rules and sample routes; test exact-on-threshold and equidistant facility cases.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### implement_and_check

When: A repeatable Python workflow must compute facility proximity or capacity/demand-weighted indicators over multiple origins.

Action: Keep stable origin and facility IDs; project to suitable CRS; for nearest distance use GeoPandas sjoin_nearest with distance_col, preserve unmatched origins with how='left', and explicitly resolve/retain ties. For threshold indicators count eligible unique facilities per origin. For 2SFCA construct origin-facility cost pairs within catchment: facility ratio Rj = supply_j / sum(pop_i * weight_ij); origin score Ai = sum(Rj * weight_ij). Retain zero-supply/zero-demand cases as defined missing/zero, not accidental divide-by-zero. Use spatial indexes or sparse OD pairs, not dense all-pairs where scale is large.

Limits: GeoPandas API/version and spatial-index dependencies matter. A nearest join can duplicate origins for ties; aggregate only after choosing tie semantics. Do not silently sum capacity values for duplicate facility records or count duplicated facilities twice. 2SFCA score is potential access and its scale depends on supply and population definitions, weights and catchments; these must be specified.

Check: Hand-check toy setup with one origin and one facility then two competing origins; assert origin coverage/cardinality, distances and units; confirm ties, no-hospital, zero denominator and exact catchment cases; reconcile output counts.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### report_interpretation_uncertainty

When: Presenting maps, rankings, access scores, or policy conclusions derived from hospital proximity.

Action: Describe output as geometric proximity, modeled travel impedance, catchment coverage, or potential spatial accessibility as actually computed. Report origins, facility definition/date, population/capacity, CRS/method, mode, thresholds/decay, missingness, exclusions, and known uncertainty. Show distributions and map diagnostics; perform reasonable sensitivity comparisons for consequential assumptions.

Limits: Do not equate proximity with realized access, affordability, quality, capacity adequacy, utilization, or health outcomes. Scores are relative to modeled population, providers, competition and impedance; area aggregation conceals within-area variation. Avoid false precision and unsourced equity claims.

Check: Reproduce a selected row from inputs; review maps/extremes/unmatched records and summary quantiles; compare alternatives (e.g., projected Euclidean vs network, threshold/decay) when decisions may change; ensure narrative matches computed indicator.

Sources: [Measuring Spatial Accessibility of Health Care Providers – Introduction of a Variable Distance Decay Function within the Floating Catchment Area (FCA) Method](https://doi.org/10.1371/journal.pone.0159148)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Self-authored executable checks cover the pure-Python 2SFCA calculator only; they do not independently verify GeoPandas behavior against a live installation or any real-world hospital dataset.
- No independently supplied reference suite or external domain review was available; passing checks establish only the tested examples, not general correctness or improved performance.
- Network routing, raster accessibility, facility-data completeness and jurisdiction-specific hospital/population definitions are intentionally not implemented; users must select and validate appropriate data, cost models and methods.
- The cited GeoPandas API pages span documentation versions and current installed APIs must be checked. The cited FCA article is methodological context, not a universal prescription.
