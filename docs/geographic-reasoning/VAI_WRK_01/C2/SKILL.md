# Python GIS for healthcare accessibility assessment

## Purpose and scope

Use this skill to design and verify **spatial** assessments of potential access to healthcare. It applies to clinics, hospitals and other defined service types, using points, population areas or grids, and Euclidean or routed impedance. It is not a universal access definition, clinical recommendation, demand forecast, service-planning certification, or causal health-outcome analysis. No particular study area, input schema, travel mode, threshold, or data source is assumed. First establish those from the task; if unavailable, state bounded assumptions and produce only the descriptive result supported by evidence.

Spatial proximity and modeled service availability are not the same as actual access or use. Affordability, eligibility, quality, opening hours, appointment availability, language and personal mobility may not be represented. Describe an index as *potential spatial access* unless realized access has actually been measured.

## GIScience-driven workflow: reason before constructing the accessibility matrix

**Treat access as a geographic relationship among population need, service capacity, and feasible movement.** The workflow must explain *why* a person in one place may face different opportunities than a person in another; a numerically correct distance matrix alone does not answer that question.

Use the following order when carrying out an analysis:

1. **Frame the substantive decision.** Identify the population, relevant service, purpose (proximity, capacity, equity, hypothetical planning), timeframe and geography. Specify whether the goal is descriptive potential access or a stronger inference requiring additional evidence.
2. **Model people and providers realistically enough for the question.** Determine demand locations from defensible population support (use population-weighted origins when justified), define relevant capacity and eligibility, and evaluate whether facility coordinates represent usable entrances. Audit inactive/duplicate providers, missing subpopulations and off-boundary facilities.
3. **Identify geographic impedance.** Choose movement mode, network, transfer/wait time if pertinent, directionality, barriers, cutoff and/or distance decay according to the process—not the routing library's convenient defaults. A straight-line distance can be useful for initial screening but is not observed network access.
4. **Define how supply and demand interact.** Decide whether a nearest-service, cumulative-opportunity, basic 2SFCA, enhanced decay, variable catchment or other approach corresponds to the theory of service use. For 2SFCA, articulate the meaning of the provider supply-to-demand ratio and its aggregation to residents before vectorizing it.
5. **Plan geographic diagnostics.** Predict plausible effects of urban–rural differences, geographic borders, catchment edges, disconnected roads, travel modes and MAUP. Choose meaningful sensitivity alternatives and tiny hand-computable cases before running nationwide or citywide code.
6. **Run, verify and interpret.** Check numerical invariants and GIS geometry, then interpret actual low/high access patterns in the context of needs, barriers, capacity, and uncertainty. If model behavior conflicts with a known geographic mechanism, investigate input/model assumptions rather than optimizing computations to preserve the wrong score.

**Required decision log:** population and facility definitions, location support, impedance and geography, provider competition assumptions, threshold/decay rationale, boundary handling, model checks, and limits of conclusions. This is reusable across locations and service types.

## 1. Frame the decision, then select a measure

Specify the population, care type, period, travel mode(s), spatial unit, and intended interpretation. Define whether supply means facility presence, staffed capacity, visits, beds, or another service-specific resource. Define demand denominator and any relevant subgroup. This avoids answering “how close is the nearest facility?” when the real question concerns capacity, competition, or an equity gap.

Choose the least complex method that answers the question:

| Question | Suitable starting measure | What it does not establish |
|---|---|---|
| How far/long to the nearest eligible provider? | Minimum Euclidean distance for a rough screening, or network travel time/distance for route-based proximity | Capacity, choice, competition or actual use |
| How many opportunities are reachable by a stated limit? | Cumulative opportunities: count facilities, or sum capacity, within travel threshold | Relative competition for those resources unless explicitly added |
| How much service supply is potentially available relative to nearby demand? | 2SFCA or a justified gravity/accessibility model | Observed utilization, individual access, or realized service quality |
| How does modeled access vary by mode, time, urbanity or subgroup? | A multi-mode, time-dependent, variable-catchment, or subgroup-specific extension if corresponding evidence/data exist | That added complexity is automatically more accurate |

### Two-step floating catchment area (2SFCA)

For provider `j` with supply `S_j`, demand location `i` with population `P_i`, and travel impedance `d_ij`, a basic threshold version is:

1. Provider supply-to-demand ratio: `R_j = S_j / sum(P_k for k where d_kj <= d0)`.
2. Demand-location access score: `A_i = sum(R_j for j where d_ij <= d0)`.

`d0` is a justified travel cutoff. `A_i` is typically interpretable as modeled supply per population unit (subject to the precise definition/units of `S_j`). A distance-decay version weights contributions within the catchment, using the same explicitly defined impedance and weighting convention in the relevant steps. Record whether costs are directed/asymmetric and whether weights use time or distance. Do not mix population counts with a rate or capacity denominator unintentionally.

Basic 2SFCA is useful when facilities compete for a finite pool of nearby demand and origins can access a ratio of nearby supplies. It commonly assumes demand is fully counted within catchment, a sharp cutoff, and simplified allocation/choice. Select an enhanced variant only when it addresses a material contextual issue and its parameters can be justified. Catchment sizes and decay parameters are not universal constants. Compare plausible specifications; absolute score scale can be parameter-sensitive.

## 2. Validate data before spatial analysis

Build a small data dictionary and preserve original identifiers, dates, provenance, and units.

- **Facilities:** define qualifying service types; remove duplicates only with defensible identity rules; check closed/inactive sites, geocoding, entrance vs parcel coordinates, service attributes, opening hours, and capacity completeness. Missing capacity is not zero. If facility count substitutes for capacity, label it as a proxy and do not interpret results as capacity adequacy.
- **Demand:** use the population corresponding to service and date. Check nonnegative counts, missing values, suppressed values, subgroup denominators, boundary alignment, and whether all residents—not only a selected subgroup—are included in competition demand. Area centroids are convenient but may poorly represent where people live, especially in large/rural or irregular polygons; population-weighted points/grids or population-distributed surfaces may be preferable when valid data are available. Do not allocate totals by area without stating the uniform-density assumption.
- **CRS and geometries:** inspect declared CRS and coordinate ranges before measuring or overlaying. Transform geometries—not just CRS labels—to a suitable local projected CRS for planar distances/areas. Choose projection for the region and accuracy need; projected units alone do not guarantee low distortion. If the CRS metadata are missing, recover it from authoritative metadata before assigning one. Check invalid/empty geometries, duplicates, spatial coverage, and unit plausibility.
- **Time and scope:** align population, facility, network, service and travel-time datasets as closely as possible. Record the observation/reference year and service definitions. A missing edge/facility beyond the study boundary can distort edge-area accessibility; include an appropriate surrounding buffer or external supply/demand where possible, then summarize only the target area.

### Geographic validity before computational efficiency

Before constructing sparse matrices or batching route calculations, use a small map of demand sites, real service locations, and relevant travel constraints to confirm that the travel-cost definition reflects the studied population. Test a pair of points separated by a river or disconnected road network, one beyond a study border, and a rural/urban contrast when they are relevant to the setting. If an algorithm prunes candidate facilities by Euclidean distance, verify that no geographically reachable provider is wrongly removed by a heuristic or cutoff that does not have the required mathematical guarantee.

For catchment-based calculations, document whether the same demand population competes for more than one facility, how supply units relate to demand, how zero-demand facilities and missing/unreachable origin–destination pairs are treated, and whether the cutoff is inclusive. Optimization should preserve the method's spatial semantics exactly; do not silently replace routed travel times with planar distance or treat missing OD paths as zero.

## 3. Impedance and Python implementation

### Choose impedance deliberately

Use Euclidean distance only for screening or when straight-line proximity is the construct. It can overstate access across rivers, mountains, limited crossings, or disconnected street patterns. Use network travel time/distance when the mode and road/path/transit network fit the population question. Distinguish drive, walk, wheelchair-accessible, public transport, cycling, and multimodal routing; they are not interchangeable. Travel-time results require a departure period and cost model. A static network with imputed speeds is not observed congestion-aware door-to-door travel time.

### A reproducible Python pattern

Common components include `geopandas`/`shapely` for vector data and spatial operations, `pyproj` for CRS context, `networkx` or `osmnx` for graph routing, `numpy`/`pandas`/`scipy` for matrices and aggregation, and `access` from PySAL for selected floating-catchment measures. These are options, not mandatory dependencies. Pin and record installed versions; consult the matching package documentation before relying on signatures or defaults. Do not assume that an API shown for one release is stable across releases.

A robust workflow is:

1. Normalize inputs into explicit demand points/areas, facility points, stable IDs, population/supply fields and documented units.
2. Reproject for geometric operations; keep source geometry and CRS metadata.
3. Build the travel-cost matrix from every relevant demand location to eligible providers using a consistent mode/network/cost model. Retain unreachable pairs as unreachable, not as zero cost. For large OD problems, use sparse, batched or network service-area approaches; verify that batching/bounds do not omit valid pairs.
4. Calculate the selected measure with transparent inclusion/weight rules and explicit handling of zero demand, zero supply, missing values and unreachable locations.
5. Join results back by stable IDs (not row order), check row counts and unexpected nulls, and save data plus parameters, input dates, versions and provenance.

For OSMnx, confirm graph coverage, direction and mode. Snap points to valid network locations using suitable methods, inspect snap distances, and check connected components. If deriving edge times with `add_edge_travel_times`, the edge length and `speed_kph` attributes must be non-null; the documented value is free-flow time in seconds derived from those fields. Speed imputation is an assumption. For a different mode, supply an appropriate speed/cost model rather than borrowing driving assumptions. Check network access restrictions and one-way links. The OSMnx API cited in references is version 2.1.1; check current local documentation if using another release.

For PySAL `access`, its documented `Access.two_stage_fca` interface includes the cost field, maximum cost, supply values, weighting function and normalization options. Confirm the version-specific argument semantics, input table layout and output index before using it; manually verify its result on a tiny example. A library function does not decide whether the supplied demand, cost units, catchment, weights or capacity proxy are substantively valid.

A small, explicit threshold-only reference implementation is provided beside this skill as [`health_access.py`](health_access.py): `threshold_2sfca(costs, demand, supply, cutoff)` takes a rectangular origin-by-provider impedance matrix (`None` means unreachable), demand and supply vectors, and a cutoff (inclusive). It returns provider supply/demand ratios and origin access scores. It rejects malformed dimensions and nonfinite/negative costs, demand, supply or cutoff; a zero-demand provider catchment is assigned ratio zero by convention. This is a transparent baseline for small matrices and hand-checking—not a routing engine, distance-decay implementation, privacy-safe service, or substitute for validated production tooling. The adjacent `health_access_cases.json` contains self-authored example checks.

### Diagnose surprising geography before accepting an equity claim

If high-access areas appear in low-density regions, check for oversized provider capacities, small denominators, truncated competing demand or an overly wide rural catchment. If a nearby facility appears inaccessible, inspect actual routes, travel mode, barriers, hours, and eligibility. If sharp breaks align with county borders or arbitrary travel-time cutoffs, investigate edge omissions and parameter-driven discontinuities before inferring a true access divide.

Distinguish what results mean for **people** from what they mean for **polygon areas**. Aggregate origin-level scores with the population and subgroup denominator appropriate to the claim, and acknowledge ecological inference limitations. Compare meaningful alternatives for travel mode, cutoff/decay, origin representation and cross-boundary capacity; report unstable patterns. A geographically plausible interpretation explains the direction of the effect and the unmodeled parts of access, rather than simply announcing a high or low index.

## 4. Equity and interpretation

Map or summarize scores at their modeled spatial unit, retain population denominators, and report distributions (e.g. median, quantiles, population-weighted summaries and share below a justified benchmark where relevant). Low access should be described with its population and service definition. If comparing groups, use comparable units, denominators, definitions and time periods. Consider population-weighted rather than unweighted area averages when the question concerns people, while explaining the choice.

Assess sensitivity to plausible travel cutoffs/decay, travel modes and population representation. Uniform catchment assumptions have been reported to overestimate urban and underestimate rural access in particular settings, so do not assume one catchment design fits both; the appropriate context-specific alternative is itself uncertain and should be tested. If conclusions change across parameters, report that instability rather than selecting the favorable version. Boundary definitions and area aggregation can mask within-area differences (modifiable areal unit problem); an area-level measure cannot identify which individual can or cannot access care (ecological inference). Avoid causal language when results are descriptive. Accessibility scores alone do not show where a new facility would have the greatest benefit; allocation, capacity, service quality, behavior and system constraints require additional modeling/evidence.

## 5. Common failure modes

- Measuring in longitude/latitude as though coordinate units were metres, or relabeling a CRS instead of transforming coordinates.
- Treating straight-line buffers as true reachable areas, or assuming all population in an area lives at its centroid.
- Wrong facility types, duplicates, closed locations, capacity missingness silently coded as zero, or misaligned time periods.
- Using facility count as capacity without saying so; using the wrong demand denominator; forgetting demand at competing locations outside the study boundary.
- Treating edge speeds/imputed travel times as observed trip times; omitting access/egress, transfers, waiting, congestion or departure time without disclosing it.
- Ignoring network snapping distance, connectivity, direction, barriers, mode restrictions or unreachable OD pairs.
- Presenting an arbitrary cutoff or decay parameter as an objective healthcare standard; comparing scores with different units or definitions.
- Interpreting a potential access score as patient behavior, capacity utilization, care quality, or a causal effect on health.
- Joining by row order, allowing missing joins, or silently dropping areas with no route/provider.

### GIScience interpretation sign-off

Add a geographic counterexample or context check to the numerical test: an origin near a facility but separated by a barrier, a border area whose nearest service lies outside the reporting jurisdiction, a densely populated origin with strong competing demand, or a population centroid that poorly represents residence locations. Confirm the chosen model either handles these circumstances or labels the gap as a limitation.

For every major reported geographic disparity, inspect representative locations, relevant source/support data, and at least one competing explanation (data quality, mode, capacity, denominator, population support or catchment rule). State whether this is potential modeled access and refrain from claiming actual utilization or outcomes without independent evidence. A correctly computed `A_i` score is scientifically meaningful only under explicitly stated geographic assumptions.

## 6. Correctness checks and expected output

A defensible result is a reproducible, spatially keyed measure with understandable units and diagnostics—not merely a map. The expected pattern depends on the method; do not expect a specific hotspot or threshold without evidence.

Use these checks before interpreting:

1. **Input audit:** report record counts before/after cleaning, duplicate and missing fields, spatial coverage, dates, CRS, units, and unresolved exclusions. Check that population/supply totals reconcile to source totals within stated scope.
2. **Tiny-case test:** construct a handful of known demand sites/providers with hand-calculable distances and ratios. Verify nearest provider, cutoff inclusion exactly at/just beyond threshold, 2SFCA ratios, zero supply/demand and disconnected cases.
3. **Invariants:** costs are nonnegative and in expected units; each origin has at most the eligible providers; reachable pairs are consistent with network; no unintended negative/NaN/inf values; increasing a cutoff in a cumulative-opportunities measure cannot reduce counts; adding eligible supply cannot reduce standard 2SFCA scores if demand and costs otherwise stay fixed. Check these invariants only for a method whose formula guarantees them.
4. **Spatial sanity:** map input locations, network, demand and output together; inspect outliers, border effects, zero/unreachable clusters, snap distances, and suspicious holes. Compare several routes or distance values with an independent source or known cases when available.
5. **Independent comparison and sensitivity:** compare a sample to trusted local routing/GIS outputs; vary plausible parameters/modes and inspect changes in scores, rankings and population served. Lack of an independent source is a limitation, not a reason to claim independent validation.
6. **Output reconciliation:** ensure IDs and feature counts survive joins, distinguish zero from missing/unreachable, verify units/labels, and preserve parameters, code/version, data sources and timestamps for reproduction.

Report the measure and formula, population and facility definitions, mode/impedance model, catchment/decay choices, CRS/units, source dates, capacity proxies, cleaning/exclusions, checks performed, sensitivity results, and limitations. Clearly separate what the data show from assumptions and untested interpretation.

## Geographic interpretation and evidence limits

Before accepting an accessibility workflow, verify that demand points represent the relevant population, facility locations and capacities represent eligible services, and impedance reflects plausible geographic movement for the chosen mode and period. Check actual routes around barriers and across study boundaries, facility competition, origin representation and the influence of catchment cutoffs or distance decay. Examine high/low scores by urban-rural context, population denominators and missing or disconnected areas, rather than trusting the matrix output alone. A hand-checked 2SFCA calculation establishes arithmetic behavior but not the accuracy of its catchment, data or service-use assumptions. The result is modeled potential spatial access; claims about individual care, realized utilization or health outcomes require additional evidence.

## References and implementation notes

- Stacherl & Sauzet (2023), systematic methodological review of gravity models for potential spatial healthcare access: <https://doi.org/10.1186/s12942-023-00358-z>.
- PySAL `access` v1.1.10.post3 API, `Access.two_stage_fca`: <https://pysal.org/access/generated/access.Access.two_stage_fca.html>.
- OSMnx 2.1.1 User Reference (routing and edge travel times): <https://osmnx.readthedocs.io/en/stable/user-reference.html>.
- GeoPandas `GeoDataFrame.to_crs` API (documentation at acquisition was development version; check the installed release): <https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.to_crs.html>.

The reviewed evidence specifically supports: no single uniform definition of spatial access; a broad 2SFCA family of methods addressing different contexts; sensitivity to distance-impedance choices; OSMnx edge travel time semantics; and GeoPandas coordinate transformation behavior. It does not establish local thresholds, data quality for a particular study area, or superiority of one model for every planning purpose. No independent benchmark dataset or empirical case-specific evaluation was available for this general skill build.

## Decision rules and supporting evidence

### choose_construct_before_metric

When: At task framing, or when a request says only 'accessibility' without specifying service, population, mode, time, or intended use.

Action: Clarify or explicitly state the operational construct. Use nearest distance/time for proximity; travel-time thresholds for threshold coverage; a capacity-aware 2SFCA/gravity measure only when credible supply and demand data exist; describe outputs as potential spatial access, not realized utilization.

Limits: Do not claim one measure is a universal healthcare access definition. Geographic access captures only part of access to care; state important nonspatial dimensions outside the model.

Check: Ensure reported metric, unit, travel mode, service type and population match the decision question; reject interpretation drift (e.g. shortest distance presented as actual received care).

Sources: [Gravity models for potential spatial healthcare access measurement: a systematic methodological review](https://doi.org/10.1186/s12942-023-00358-z)

### select_access_method_conditionally

When: When choosing an accessibility metric and impedance model.

Action: Use least-cost nearest facility for proximity questions; cumulative opportunities for threshold coverage; 2SFCA or gravity method when both service supply and population demand are modeled and competition/distance decay matter. Use enhanced variants only where their extra assumptions (decay, variable catchments, multiple modes or time-specific conditions) fit the context and data.

Limits: A 2SFCA score is a potential, model-dependent index, not observed utilization or capacity utilization. Catchment and decay parameters require justification and sensitivity analysis; avoid complexity that inputs cannot support.

Check: Compare a transparent baseline and selected variant on a small example; state cutoff/decay and supply-demand denominator meaning, then check whether rankings and magnitude change under plausible parameter alternatives.

Sources: [Gravity models for potential spatial healthcare access measurement: a systematic methodological review](https://doi.org/10.1186/s12942-023-00358-z)

### crs_distance_safety

When: Before calculating Euclidean distances, buffers, or areas from geometries; particularly when input data are lon/lat or mixed CRS.

Action: Check every dataset's declared CRS and coordinate extents; transform to an appropriate local projected CRS with suitable linear units for metric geometry calculations. Keep a copy of source CRS and transform explicitly; use geodesic methods where projection distortion is unacceptable.

Limits: Do not assign CRS to transform coordinates: set CRS only when known metadata were missing. EPSG:3857 metre units do not imply suitability for accurate local distance/area; select projection for area of use and task.

Check: After conversion, verify CRS/unit metadata and inspect a known distance/area against an independent calculation or local reference; catch implausible magnitudes and axis swaps.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.to_crs.html)

### use_travel_time_with_caveats

When: When computing route impedance with OSMnx/NetworkX or a similar routable network.

Action: Snap origin/destination points to valid network locations, confirm network coverage/connectivity and travel mode, then calculate shortest paths using a clearly defined edge weight. If using OSMnx's edge travel times, calculate/validate speed_kph and edge length before travel_time, and call the result modeled free-flow time unless calibrated to actual conditions.

Limits: Speed imputation and OSM network completeness can be inaccurate; free-flow vehicle time omits congestion, parking/waiting, transfers and access/egress unless modeled. Do not silently treat off-network origins as connected.

Check: Check non-null, nonnegative edge costs and expected units; inspect several routes, verify snapped endpoints and direction/access restrictions; compare sampled routes against independent local route times and record unreachable pairs.

Sources: [User Reference - OSMnx 2.1.1 documentation](https://osmnx.readthedocs.io/en/stable/user-reference.html)

### parameter_sensitivity

When: When access scores depend on travel cutoffs, distance-decay functions, facility catchments, service capacity proxies or subgroup denominators.

Action: Report parameter choices and run a defensible sensitivity analysis across plausible values or compare alternate specifications. If absolute magnitude is unstable but relative ranking is more robust, state that distinction and consider reporting relative index alongside raw scale.

Limits: Do not choose thresholds because they create a desired map or present one parameterized output as uniquely objective. Relative rankings can also vary, so verify rather than assume robustness.

Check: Recompute key summaries under alternate justified parameters, quantify changed scores/rankings or threshold coverage, and identify locations/groups whose conclusions change.

Sources: [Gravity models for potential spatial healthcare access measurement: a systematic methodological review](https://doi.org/10.1186/s12942-023-00358-z)

### report_provenance_and_descriptive_limits

When: When presenting or exporting an accessibility assessment for decision use.

Action: Report the metric/formula, supply and demand definitions/units, travel mode and impedance, dates, CRS, catchment/decay and parameter choices, data provenance, cleaning/exclusions, software versions, sensitivity analysis and validations. Label estimates as descriptive potential spatial access unless actual use or an identified causal design supports stronger claims.

Limits: A polished map or repeatable calculation does not establish input validity, representativeness, independent validation, or causal effect. Clearly flag absent independent benchmarks and unmodeled access dimensions.

Check: Review result tables, map legends and narrative for units, numerator/denominator, period and interpretation; reproduce a sampled output from preserved inputs and parameters.

Sources: [Gravity models for potential spatial healthcare access measurement: a systematic methodological review](https://doi.org/10.1186/s12942-023-00358-z)

### interpret_area_scores_cautiously

When: When comparing accessibility scores across urban/rural locations, administrative areas, or population subgroups.

Action: Check whether catchment definitions and population representation are appropriate for each context; assess urban/rural or subgroup-specific travel/catchment assumptions, report people-weighted summaries when the question is about residents, and describe scores as area-level rather than individual outcomes.

Limits: Do not assume uniform catchments or centroids represent actual behavior equally across settings. Subgroup-specific methods require reliable subgroup population and travel evidence; avoid ecological or causal inference from area-level association.

Check: Compare standardized and context-justified catchments / population representations; examine subgroup rank changes and map within-area resolution limits before drawing disparity conclusions.

Sources: [Gravity models for potential spatial healthcare access measurement: a systematic methodological review](https://doi.org/10.1186/s12942-023-00358-z)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Validation includes six passing self-authored executable cases for the simple threshold 2SFCA helper only; expected values were derived by hand, not independently supplied or externally verified.
- No independently supplied reference suite, case-specific benchmark dataset, empirical local route comparison, external expert review, or unseen-task evaluation was available. Passing structural checks and these cases do not establish general semantic correctness or improvement over a baseline agent.
- The helper implements only standard sharp-cutoff 2SFCA for a supplied origin-by-provider cost matrix; it is not GIS preprocessing, a routing engine, distance-decay model, or production-scale implementation.
- Method choice, capacity and population data quality, local travel assumptions, thresholds, CRS suitability, package API compatibility, privacy, and licensing must be validated for each real assessment; no universal access threshold is endorsed.
