# Python GIS for Hospital Proximity Indicators

## Purpose and scope

Use this skill to design, compute, and validate indicators of how near population locations are to eligible hospitals. It covers point-to-facility proximity, threshold indicators, route-based distance/time, and cautious population summaries. It does **not** define adequate clinical access: proximity alone says nothing about hospital capacity, service quality, appointment availability, affordability, eligibility, or actual use. No jurisdiction, threshold, mode, dataset schema, or projection is assumed; ask only if the choice materially changes the requested result, otherwise state the assumption and expose it as metadata.

## Geographic care opportunity before hospital distance

**An origin's nearest hospital is not necessarily its nearest *eligible and reachable* provider.** To select a defensible hospital proximity indicator, define the real healthcare need, patient population and geography before selecting Euclidean, network or catchment calculations.

Specify which care is required (e.g., emergency versus specialty), facility operation/status and entrance geography, and the reference date. Confirm where patients are actually represented: a tract centroid, grid cell or address may have different distance bias. Include potentially reachable facilities outside the administrative reporting area. Determine which travel process applies: walking, driving, ambulance, transit, time-of-day restrictions, one-way streets, bridges and barriers.

Only then decide the **scientific construct**: straight-line distance for geometric remoteness screening; shortest-path impedance for modeled viable travel; population share below a policy/declared time threshold for coverage; and supply-demand competition for capacity-sensitive potential accessibility. A lack of routing data does not magically make Euclidean distance a valid observed travel time. Thresholds and capacity/decay models need evidence or clearly labeled scenarios.

Diagnose apparent access gaps as competing geographic explanations: real provider shortage, missing eligibility records, cross-border exclusions, disconnected graph, imprecise origin location, biased reporting or a real travel obstacle. Report missing/unreachable origins explicitly. **Decision record:** population/support, service eligibility, movement model, source coverage and period, indicators/parameter rationale, alternative causes of gaps and inference limits.

## Choose the indicator that matches the question

- **Nearest straight-line distance** answers “how close is this origin geometrically to the nearest eligible hospital?” It is fast and useful for exploratory screening or when only coordinates are available. It ignores road layout, barriers, directionality, and travel mode. Call it *straight-line* or *Euclidean* distance, not travel distance.
- **Threshold proximity** answers “what share/count of origins or residents are within the specified distance/time?” Define whether the threshold is inclusive (`<=`) and whether the measure is nearest-facility or number of facilities within reach. A threshold is a policy/study assumption, not a universal clinical standard. Report the continuous distance too where possible to avoid hiding gradations around the cutoff.
- **Network distance** is appropriate when actual route length matters and an adequate routable network exists. Use directed edges and the appropriate travel mode/access rules; nearest Euclidean facility need not be the nearest by network cost.
- **Modeled travel time** is appropriate when travel burden in time is the objective and credible mode-specific speed/cost data are available. Shortest-time paths minimize the supplied edge cost, not necessarily distance. Free-flow times derived from length and assumed speeds are modeled values, not observed journey times. Include access/egress or first/last-mile costs if consequential.
- **Supply-demand accessibility** (e.g. 2SFCA or a declared variant) is needed to represent competition for limited capacity: it combines facility supply, demand, catchments and often distance decay. It requires defensible facility capacity/service data and explicit parameter choices. It is not interchangeable with nearest distance. Variants can behave differently in rural versus metropolitan settings; test assumptions rather than importing a formula/threshold uncritically.

For any method, state: facility universe and eligibility/service definition; origin representation; distance/time metric and units; threshold and boundary convention; date/source of facilities, population and network; CRS; mode/cost assumptions; and exclusions/coverage. A defensible simple result is preferable to a falsely precise composite access score.

## Prepare spatial inputs before calculating

1. Inspect schemas and metadata, coordinate bounds, geometry types, nulls, duplicates and dates. Preserve stable origin and facility IDs. Confirm that “hospital” records represent the service being asked about; filter/merge campuses deliberately and document how multiple entrances or campuses are treated.
2. Check CRS is known and correct. `set_crs` assigns metadata; it does not transform coordinates. Use `to_crs` to transform. For planar GeoPandas/Shapely distance, use an appropriate projected CRS with suitable linear units for the study extent; do not calculate planar distances in longitude/latitude degrees. For broad/extreme extents, consider geodesic calculations, regional projections or partitioning rather than one unsuitable projection.
3. Audit missing, empty and invalid geometries and duplicate facility locations. Do not silently discard rows or replace missing coordinates with zero. Inspect points over a basemap/boundary and check plausible coordinate ranges. Report any cleaning and eligibility exclusions.
4. For routing, verify network coverage, graph directionality and permitted modes; snap origins and facilities to the network in compatible coordinates, record snap distances, and ensure valid connectors to entrances. A nearest-node snap can land on a disconnected, inaccessible, or wrong-side-of-barrier segment. Distinguish a disconnected/unreachable pair from an actual zero-cost path.

## Implementation patterns

### Straight-line nearest hospital (GeoPandas)

```python
import geopandas as gpd

# origins and hospitals have correctly assigned source CRS and stable IDs.
# Pick/verify a suitable local projected CRS; do not blindly use this example.
metric_crs = "EPSG:XXXX"  # replace with an appropriate CRS for the study area
orig_m = origins.to_crs(metric_crs)
hosp_m = hospitals.to_crs(metric_crs)

# Pre-filter hospitals to the eligible facility universe.
nearest = gpd.sjoin_nearest(
    orig_m,
    hosp_m[["hospital_id", "geometry"]],
    how="left",
    distance_col="distance_m",
)
```

`distance_m` is in the projected CRS units; call it meters only if the CRS unit is meters (otherwise convert). A nearest spatial join can return multiple rows for equidistant ties; retain ties, apply a documented deterministic tie-break, or aggregate deliberately. Ensure the final indicator has the intended one-row-per-origin grain. For simple point origins and facility points, nearest joins are appropriate; polygon-to-point geometry distance means distance to the polygon boundary, not necessarily its population or centroid. Choose representative demand points explicitly.

For threshold flag: `within = distance <= threshold` after converting both to the same unit. For nearest hospital count, there is only one nearest facility; if the question is count of all hospitals within a threshold, use a distance join/radius query and count distinct eligible `hospital_id`s, not a nearest join.

### Network shortest paths (pattern, not a turnkey pipeline)

With OSMnx/NetworkX, obtain or build an appropriate directed graph and ensure all origin/facility snaps are on that graph. OSMnx provides nearest-node helpers; its edge travel-time helper requires `length` and `speed_kph` attributes and computes free-flow edge time in seconds. A schematic operation is `nx.shortest_path_length(G, source, target, weight="length")` for edge length or `weight="travel_time"` for the corresponding time-cost graph. API details vary by library version; check installed documentation. For many origins/facilities, use a multi-source or origin-destination strategy that avoids running a full single-pair search for every pair. A routing library should expose unreachable cases (often no path/error/infinity); normalize them to missing plus an explicit status, never zero.

Straight-line candidate pruning can speed routing, but do not assume the nearest-by-straight-line hospital is the nearest by network time. Ensure the search region/network includes sufficient surrounding area; clipping exactly to an administrative border can remove routes that leave and re-enter it. For travel-time thresholds, retain the edge cost units (seconds/minutes) and model assumptions.

### Area/population summaries

Prefer residential population points or gridded population as origins when available. A polygon centroid is only a proxy: it can lie outside its polygon and can misrepresent dispersed settlements or large rural areas. Consider representative points, population-weighted locations, or a grid when meaningful. For area totals, weight by the actual population represented, not area. Summarize both residents within the threshold and their proportion of total population; handle zero-population areas explicitly. Retain the underlying origin-level result for audits.

For weighted summaries, use only valid nonnegative population weights and preserve missing distances as missing. Do not impute unreachable as zero. State the denominator rule: e.g., whether population with unknown/unmatched distance remains in the denominator and is separately reported. Validate that population totals reconcile to the source control total.

A dependency-free helper is supplied as [`proximity.py`](proximity.py). `summarize_threshold(distances, population, threshold)` computes an inclusive threshold count/share and weighted population share, reports unknown-distance population separately, and does not convert missing or infinite distances to zero. Inputs must be aligned; units must already match. It is a summary helper, not a GIS distance calculator; its validation does not establish that source geometries, weights, or CRS are scientifically valid.

## Common errors and how to catch them

- **Degrees mistaken for meters:** inspect CRS and unit; assert projected CRS before planar distance; test a known pair.
- **Assigning instead of transforming CRS:** compare bounds before/after and overlay layers; use `to_crs` for conversion.
- **Wrong projection for extent:** distance distortions may grow across large regions; document the projection and compare representative distances with an independent geodesic/reference.
- **Incorrect facility universe:** duplicate branches, closed facilities, irrelevant hospital types, campuses, or missing facilities alter nearest results. Show filters and counts; inspect edge cases.
- **Silent tie expansion or row loss:** compare input origin IDs with unique output IDs; ties can multiply records, while inner joins omit unmatched origins. Use a left join and deliberate tie policy.
- **Unreachable treated as zero or omitted:** track `status`/missing values and report count and location; check network connected components and snap distances.
- **Centroids/area means presented as population access:** use population weighting and describe spatial proxy; examine within-area variation and population totals.
- **Threshold interpreted as universal adequacy:** identify source/rationale and boundary rule; perform sensitivity analysis near plausible alternatives.
- **Travel time overclaimed:** assumed speeds/free-flow edges omit traffic, waiting, mode restrictions, transfers, and first/last-mile effects unless modeled. Label outputs modeled, not observed.
- **Proximity called access:** state explicitly that this is spatial proximity, not realized healthcare access or service sufficiency.

### Geographic counterexample and recovery

Check, where present, a hospital across a river or inaccessible bridge, an urban site lacking the requested service, a rural tract whose centroid is away from settlements and a border region served by providers outside the jurisdiction. Verify route mode, feasible entrance, provider eligibility, source coverage and demand origins before reporting underserved populations. Distinguish zero distance, no listed provider, unreachable on the modeled network and unassigned locations. If defensible origins, modes or eligibility rules change an access ranking, report that geographic sensitivity rather than presenting the original numerical result as definitive care access.

## Verification and expected outputs

A sound result should have an explicit metric and unit, stable origin identifiers, a stated facility set, and clear handling of ties, missing, and unreachable locations. Distances/costs should be finite and nonnegative when reachable; each origin should be accounted for exactly once in a one-row-per-origin output. Zero distance is plausible for coincident/overlapping locations but merits review. A nearest-distance surface should usually vary smoothly except at facility boundaries; investigate abrupt anomalies, long-distance outliers, and isolated high-access/low-access map artifacts.

Use independent checks appropriate to the method:

- Assert CRS, units, geometry validity/nonemptiness, ID uniqueness, output row counts, and expected null/status counts.
- Spot-check selected origins against manually measured geometry or an independent geodesic calculation; for routing, inspect several paths and compare distance/time totals to route edges and known locations.
- Map origins, facilities, boundary, network and outliers; check facilities outside the study area when they should be candidates and network coverage beyond the boundary.
- Check distance/time quantiles, min/max and threshold counts. Recompute a small synthetic case by hand, including exact threshold equality, a tie, an unmatched origin and an unreachable route.
- For weighted summaries, reconcile population totals and recompute the numerator/denominator independently. Report unknown population/access coverage separately.
- Compare alternative plausible CRS/network/snap choices and threshold or population representations. Present material sensitivity rather than hiding it.

Expected product is a reproducible origin-level table (distance/time, nearest facility ID where defined, status and relevant inputs) plus optional population/area summaries and map. Store the method assumptions and data dates alongside outputs. Do not produce a clinical adequacy label unless an authoritative, context-specific standard and required data are supplied.

## Evidence and limitations

GeoPandas documents that `sjoin_nearest` distance is in CRS units and equidistant nearest geometries can create multiple records; this supports the projected-CRS and tie cautions. OSMnx documentation describes free-flow travel time computed from edge length and `speed_kph`, hence it is a model. McGrail (2012) reviews 2SFCA improvements and cautions that distance-decay approaches alone can behave poorly, particularly in metropolitan populations, motivating context-sensitive assumptions. These sources inform method semantics, not universal hospital standards. Local CRS choice, dataset fitness, thresholds and facility definitions require case-specific validation.

References: [GeoPandas `sjoin_nearest` API](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html); [OSMnx user reference](https://osmnx.readthedocs.io/en/stable/user-reference.html); McGrail, M.R. (2012), [Spatial accessibility of primary health care utilising the two step floating catchment area method](https://doi.org/10.1186/1476-072x-11-50).

## Decision rules and supporting evidence

### metric-choice

When: The objective is explicitly geometric closeness and the analysis extent is suitable for an appropriate local projected CRS; there is no requirement to model road routes or travel time.

Action: First determine the clinical service, eligible operational facility sites, population origin support and whether geometric separation is the true geographic question or only a screening baseline. Use planar nearest distance with suitable GeoPandas tools only for a clearly labeled geometric construct and stated CRS/units; do not silently substitute it for accessible travel or capacity-sensitive care. If route access is the objective and a fit-for-purpose directed network and mode-specific costs exist, use shortest paths on that network instead; do not substitute length for travel time or describe Euclidean distance as travel distance.

Limits: GeoPandas nearest geometry distance is planar and in CRS units. Nearest ties can produce multiple records, which must be handled intentionally. A network result is conditional on network completeness, snapping, access links, directionality, and cost assumptions; modeled free-flow time is not observed travel time.

Check: Record metric, units, mode and model assumptions. Check sample pairs against an independent geodesic or route calculation; confirm tie handling, plausible ranges, and no unreachable pairs mistakenly encoded as zero.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [https://osmnx.readthedocs.io/en/stable/user-reference.html#osmnx.routing.shortest_path](https://osmnx.readthedocs.io/en/stable/user-reference.html)

### spatial-data-readiness

When: Before any distance or routing calculation, or when an output looks implausible or has missing nearest facilities.

Action: Confirm CRS is defined correctly (set_crs only when metadata support it; to_crs transforms coordinates); reproject both datasets to a suitable local projected CRS for planar distances, preserve stable facility/origin IDs, filter or audit missing/empty/invalid geometries and facility eligibility, and verify coordinate bounds. For network routing, separately validate graph CRS, network coverage, facility/origin snapping and connector distance.

Limits: Do not treat assigning a CRS as reprojection, do not use longitude/latitude degrees for planar distances, and do not assume all records called hospital offer equivalent services. If the study area crosses projection zones or spans a large region, use an appropriate regional/geodesic strategy rather than one unsuitable local projection.

Check: Assert non-null compatible CRS and projected units; check geometries and unique IDs before/after cleaning; inspect bounds and map overlay; report dropped/duplicated facilities and unmatched origins; test known coordinate pairs.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [https://osmnx.readthedocs.io/en/stable/user-reference.html#osmnx.routing.shortest_path](https://osmnx.readthedocs.io/en/stable/user-reference.html)

### demand-representation

When: The requested output is population-based/area-level or an accessibility indicator that incorporates supply and competing demand, rather than only nearest facility per origin.

Action: Prefer residential population points or population grid cells when available; otherwise disclose the point/centroid proxy. For area summaries, use population weights and report population served/within threshold and the weighted distribution, not only an unweighted mean of area values. For resource-sensitive access, consider a declared 2SFCA-family method with supply, demand, catchments, travel-cost metric and decay assumptions; do not relabel nearest distance as a capacity/accessibility measure.

Limits: Centroids may fall outside polygons and do not represent within-area settlement patterns. Area-weighted estimates depend on population allocation assumptions; do not use area-weighting as population weighting. 2SFCA results depend on facility supply/capacity, demand definition, catchment sizes, impedance/decay, and competition; no universal variant or parameter values are implied.

Check: Check population totals against the source control total, retain zero-population/uninhabited units appropriately, compare weighted and unweighted summaries, inspect centroid placement, and conduct sensitivity analysis on population representation and any catchment/decay parameters.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50)

### interpretation-reporting

When: Interpreting, mapping, comparing, or publishing hospital proximity results, particularly when network, population, service, or threshold data are incomplete.

Action: Describe the product narrowly as a proximity indicator; disclose facility definition/filtering and date, origin/demand representation, metric and units, threshold and boundary rule, CRS/network/mode assumptions, coverage gaps, exclusions, and whether travel time is modeled. Present unmatched/unreachable locations distinctly from zero distance and describe sensitivity to plausible choices.

Limits: A proximity indicator does not measure affordability, appointment availability, capacity, quality, eligibility, actual utilization, or all dimensions of healthcare access. Do not infer clinically adequate access or policy causation from proximity alone. No universal threshold or completeness guarantee exists.

Check: Check every origin is represented once in final outputs unless intentional tie expansion; reconcile unmatched counts; inspect maps and quantiles; compare a sample to external known routes/distances; run sensitivity checks for thresholds and defensible data/method alternatives; include metadata with outputs.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independently supplied reference tests were available; the helper passed only builder-authored functional cases.
- The tested Python helper summarizes supplied distances and weights; no end-to-end GIS ingestion, CRS selection, routing graph, or 2SFCA implementation is included.
- Method evidence is limited to GeoPandas nearest-join semantics, OSMnx free-flow edge travel-time semantics, and a methodological evaluation of 2SFCA; no jurisdiction-specific hospital standards or thresholds are established.
- The skill cannot establish actual healthcare access, clinical adequacy, facility completeness, or correct local projection/network assumptions without study-specific data and review.
