# Python GIS for transportation–land-use associations

## Purpose and scope

Use this skill to answer observational questions such as whether areas with better access to transit, jobs, or road networks also have different land-use intensity, mix, or composition. The user’s objective—not a preferred method—determines the geography, measures, and model. Inputs and software versions are task-specific; typical tools include GeoPandas/Shapely/PyProj, Rasterio, OSMnx/NetworkX, pandas, and PySAL or standard statistical packages. Check installed APIs and data licenses/provenance before relying on a workflow.

Default stance: describe patterns and estimate associations, not causal effects. A map, correlation, or spatial regression does not by itself show that transport caused land-use change. If an unstated choice (unit, mode, time period, threshold, classification) changes the question materially, ask; otherwise state a defensible bounded assumption and expose sensitivity. Missing metadata can limit inference without making all descriptive summaries useless.

## Transportation and land-use processes determine the association

**Transport access and land use are mutually related geographic processes, not interchangeable numeric predictors drawn from two GIS layers.** State the direction and mechanism being investigated before choosing road buffers, network metrics or regression. A transit station may attract development, but existing density also influences where service is built; both may respond to zoning, prices, income, terrain and earlier infrastructure.

Define the real transport mode and opportunity: proximity to an unmanned stop does not establish convenient transit, a highway passing a neighborhood does not confer local road access, and a current network may not represent historical service. Distinguish road supply, feasible journeys, transit frequency/reliability, jobs reachable at a specified time, and genuine transport availability to a residential population. On the land-use side, distinguish developed/impervious land, parcel zoning, residential population density, built intensity and categorical mix. Their observation support, denominator and date determine which pairwise comparison can legitimately be made.

Decide the units from the geographic process: parcels for development decisions, residential locations for commuting opportunities, station catchments for transit influence, and properly supported units for regional summaries. Consider neighboring markets, cross-border travel and barriers; administrative polygons do not stop commuter trips. Test scale, zoning and historical timing rather than accepting a convenient census join. Land-use shares are compositional, spatial autocorrelation may reflect broader urban structure, and association alone cannot infer direction of causality.

**Required decision record:** mechanism/hypothesis, transport network and eligible users, real land-use construct, compatible times/geographic support, confounding and reverse causation, chosen access/land-use measures, model/weights and limits of interpretation.

## 1. Frame the question before GIS operations

Write down:

- **Observation and support:** parcel, grid cell, census area, station/catchment, origin, or another unit; clarify whether the unit is where people live, where opportunities occur, or both.
- **Time:** dates/periods for transport and land-use data, season/time of day, and whether networks/service were contemporaneous. A current network paired with historical land use is not a contemporaneous association.
- **Constructs:** e.g. transit stop proximity, route frequency, network travel time, jobs reachable, residential density, land-use composition, mix, or development intensity. Do not use the word “accessibility” for simple straight-line proximity without qualification.
- **Claim level:** descriptive comparison, association conditional on specified covariates, or causal effect. For a causal request, identify the design/identification assumptions; otherwise present association only.

Geographic aggregation is a substantive choice. The modifiable areal unit problem (MAUP) has scale and zoning dimensions: statistical results can change with unit size and boundary arrangement. Avoid presenting one scale as invariant. When feasible, rerun with meaningful alternate scales/zones or grids/catchments and describe changes in sign, magnitude, ranking, and uncertainty. Ecological associations do not establish individual behavior.

## 2. Build an auditable data foundation

1. **Inventory inputs.** Record source, date, extent, license, CRS, units, resolution, classification/codebook, join key, and known completeness/positional uncertainty. Inspect schemas, nulls, duplicate IDs, geometry types, temporal fields, and plausible value ranges. Keep raw inputs immutable.
2. **CRS and geometry.** Check CRS rather than guessing. `set_crs` declares what coordinates already mean; `to_crs` transforms coordinates. Use a suitable local projected CRS with known linear units for planar buffers, area, and distance; avoid treating longitude/latitude degrees as meters. GeoPandas operations are planar and ignore Z. Check invalid/empty geometries and record repairs or exclusions.
3. **Join carefully.** Use attribute joins for actual stable identifiers and spatial joins only for geometric relationships. Choose `within`, `intersects`, `covers`, nearest, or overlay according to the question; boundary points and overlapping polygons can yield zero or multiple matches. Audit unmatched observations, duplicates, row-count changes, and join cardinality; never assume a spatial join preserves one row per feature.
4. **Coverage and denominator.** Check whether land use, population/employment, transit stops/routes/schedules, and networks cover the same study area and period. Distinguish zero from missing/unobserved. For rates, densities, or per-capita opportunity counts, validate numerator/denominator definitions; do not divide by zero or substitute area as population.
5. **Raster and polygon aggregation.** For categorical land cover, use area-weighted class proportions rather than averaging class codes. For population/jobs rasters, use appropriate cell totals/area weights and account for partial-cell overlap and NoData. Validate totals before/after aggregation and report boundary/edge truncation.

A spatial join is an attribute transfer under a chosen geometric predicate, not a claim that features are behaviorally connected. GeoPandas API semantics are version-sensitive; consult the installed version’s documentation.

## 3. Choose measures that match the mechanism

### Transportation and accessibility

Different measures answer different questions; do not treat them as interchangeable:

- **Euclidean distance/buffer:** useful for simple proximity or an explicitly straight-line catchment. It ignores barriers, crossings, direction, network connectivity, service frequency, and transfers. Describe as proximity, not travel time.
- **Network distance/time:** route over an appropriate mode-specific graph. Specify directedness, permitted links, walk access, edge impedance, speed source/imputation, turns, transfers, and time of day. Snap origins/destinations to the graph with a documented tolerance and inspect disconnected/unmatched locations. OSM-derived networks may be incomplete; imputed speeds are assumptions, not observed travel times. For transit, use schedule/GTFS-aware routing if the claim is about scheduled transit service; a street graph or stop count does not provide service frequency or reliability.
- **Cumulative opportunity:** count the relevant destinations reachable under a justified travel-time/cost threshold. Use when a threshold is meaningful and an interpretable count is wanted.
- **Decay-weighted/gravity accessibility:** sum destination opportunities weighted by a documented impedance/decay function when destinations should contribute less as travel cost rises. Specify the function, calibration, destination weights, and whether opportunities are jobs, services, or something else. A threshold or decay curve is not universal.
- **Network supply indicators:** route-km, intersection density, stops, service frequency, or connectivity can describe infrastructure/service supply; they are not measures of realized access unless linked to destinations and impedance.

For accessibility, keep origins, opportunities, and impedance conceptually distinct. Verify whether opportunities are counted at destinations or allocated by population, whether the origin represents residents or parcels, and whether cross-boundary opportunities are included.

### Land use

Select an outcome that maps to the question:

- **Intensity:** population/jobs/building floor area per appropriate denominator, with the denominator and scale explicit.
- **Composition:** class-specific area or activity shares; shares sum to one and are compositional (a rise in one share mechanically lowers others). Model/interpret accordingly; do not treat all proportions as independent.
- **Mix:** entropy is one possible measure, e.g. `H = -sum(p_j * log(p_j)) / log(k)` for `k > 1` classes and class shares `p_j`, giving 0 for one class and 1 for equal shares (for positive shares, with `0 log 0` treated as 0). State included classes, denominator (area, floor area, jobs, etc.), classification, and normalization. Entropy describes evenness, not whether the mix is desirable or whether uses are accessible. A one-class domain has undefined normalized entropy; do not silently return a misleading value. A small dependency-free implementation of this specific normalized entropy, including validation, is in [`metrics.py`](metrics.py); its input must include the complete declared class-share vector (including zero-share classes).
- **Distance/proximity to use:** appropriate where closeness to one use is the substantive exposure; retain the distance metric and threshold assumptions.

Land-use codes are nominal classes, not continuous quantities. Never average their numeric code values. Classification versions, parcel zoning versus observed use, and vacant/unknown categories can change the construct.

## 4. Select the association method and state its meaning

Start with exploratory summaries and maps; inspect distributions, outliers, missingness, coverage, and bivariate plots before modeling. A Pearson correlation describes linear association between continuous variables; rank correlation is useful for monotonic relationships/outlier sensitivity. Neither controls confounding or spatial dependence.

For an adjusted association, choose a response-appropriate model: linear for a suitable continuous response, count model for counts (with exposure/offset where justified), binary model for binary outcome, or compositional treatment for shares. Consider nonlinearity and interactions only when substantively motivated and supported by data. Covariates should represent plausible confounders or precision variables; avoid automatically controlling for mediators or variables mechanically derived from the response. Report effect sizes in interpretable units with uncertainty, sample size, missing/excluded cases, and diagnostics—not only p-values. Spatial aggregation means inference is about those units, not individuals.

### Spatial dependence

Spatial autocorrelation is dependence of similar/dissimilar values across a specified spatial-neighbor structure. If inference is important, inspect outcome and model-residual patterns. Moran’s I is a global diagnostic whose interpretation depends on the spatial weights matrix; it is not a test that transport caused land-use outcomes. Define contiguity/distance/k-nearest weights based on geography and mechanism, check islands and neighbor structure, and align weights IDs exactly with data order. Local indicators answer a where-question and create multiple-testing concerns; use them only when needed and apply appropriate multiplicity interpretation.

If residual spatial dependence remains, consider a model/inference method suited to the process and weights (or a defensible robust design). A spatial-lag/error model is not an automatic correction and does not solve omitted confounding. Permutation inference can be preferable to asymptotic inference in small or irregular settings, but it still depends on the null/exchangeability scheme and chosen weights. Compare plausible weights as sensitivity analysis where conclusions matter.

## 5. Python implementation patterns

Use explicit stable keys and preserve provenance. A typical vector workflow is `read_file -> validate -> to_crs -> derive measures -> aggregate by stable ID -> merge with validate=... -> audit`. Keep geometry columns/active geometry intentional, and inspect GeoPandas/ Shapely versions where APIs differ. Use Rasterio for raster metadata/masking/zonal summaries; ensure raster/vector CRS, affine transform, NoData, resolution, and pixel-area semantics are accounted for. For network routing, use a mode-specific graph and explicit edge weights; routing on length minimizes distance, while routing on a validated travel-time field minimizes modeled time. Pin package versions and seed stochastic permutations/sampling for reproducibility.

Illustrative pseudocode (adapt signatures to installed versions; not a turnkey pipeline):

```python
# Check, do not assume, the input CRS and geometry semantics.
assert areas.crs is not None and network.crs is not None
network = network.to_crs(areas.crs)  # choose a suitable analysis CRS first
joined = geopandas.sjoin(points, areas, how="left", predicate="within")
# Audit unmatched points and multi-matches before aggregating.
```

This snippet illustrates CRS alignment and a predicate only. It does not establish that the chosen CRS, predicate, or one-to-one assignment is correct for a particular study.

## 6. Common failure modes and remedies

- **Degrees treated as meters; CRS merely assigned instead of transformed:** stop and verify coordinate provenance, projection and units; recompute distances/areas.
- **Straight-line buffers called transit access; stops counted without service:** rename the construct or calculate mode- and schedule-appropriate impedance and opportunities.
- **Network edges assumed complete; speeds treated as observed:** document coverage/imputation, test alternative speeds or use observed/scheduled data when the claim requires them.
- **Many-to-many join silently inflates counts:** use stable IDs, audit match multiplicity, aggregate at a declared stage, and reconcile totals.
- **Zero conflated with missing or outside coverage:** retain missingness/coverage flags and report denominator; do not interpret absence of mapped feature as zero service without evidence.
- **Class codes averaged; proportions interpreted independently:** use area-weighted shares/appropriate compositional analysis and define classes.
- **One geography/model presented as universal; ecological results given individual meaning:** test reasonable scales and qualify inference to the analysis unit.
- **Naive significance from spatially dependent observations:** inspect spatial residuals, specify weights, and use suitable inference/model; do not equate a significant statistic with causal evidence.
- **Map treated as proof:** maps reveal spatial patterns and data defects; quantify associations and validate assumptions separately.

### Geographic alternative-explanation tests

Inspect a transit stop with poor service frequency, a highway separated from residents by inaccessible ramps, a fast-growing zone whose accessibility changed only later, and a region with mixed land-use classes when relevant. Trace high correlations to actual routes, opportunity distributions, spatial support and measurement dates. Compare defensible neighborhood/transport models and evaluate whether the pattern could reflect pre-existing urban density, zoning or sorting. If source timing or spatial mismatch prevents distinguishing these mechanisms, report a spatial association rather than transport-induced development.

## 7. Verification and expected deliverables

Expected outputs are a reproducible analysis table keyed to the declared unit, documented measure definitions, concise maps/tables, association estimates or descriptive comparisons, diagnostics, and a limitations statement. They should make it possible to reconstruct the meaning of every number.

Verify at multiple levels:

1. **Input invariants:** expected CRS, units, extent, valid geometries, unique IDs, dates, and realistic ranges; map raw layers and inspect representative features.
2. **Calculation checks:** independently calculate small cases by hand (distance, reachable opportunity count, entropy, area share); assert entropy bounds and that nonmissing class shares sum to one; verify network path costs and unreachable nodes.
3. **Join/aggregation checks:** row counts, unique IDs, match multiplicity, unmatched counts, area/population/job totals before and after aggregation, and explicit edge/NoData accounting.
4. **Statistical checks:** response/model compatibility, residual and leverage diagnostics, uncertainty, weight alignment/islands, spatial autocorrelation diagnostics where relevant, and multiplicity for local tests.
5. **Sensitivity:** vary defensible spatial unit, threshold/decay, network impedance assumptions, land-use classification/denominator, and spatial weights as appropriate. Report whether direction, magnitude, ranking, or conclusion changes; do not suppress instability.
6. **Reproducibility:** record source dates, package versions, CRS and units, parameters, random seed, exclusions, and output-generation steps. Reopen saved outputs and confirm identifiers, CRS, expected records, and map legibility.

Conclude with what the evidence supports, what depends on assumptions, and what remains unknown. If only descriptive evidence is available, deliver it transparently rather than overstating or abandoning it.

## Decision rules and supporting evidence

### assoc_define_unit_time

When: Before computing any transport–land-use association, if the unit, temporal frame, construct, or claim level is unspecified or ambiguous.

Action: Make explicit the spatial unit (e.g. parcel, grid, block group, station catchment), time alignment, land-use classes/opportunity definitions, transport construct, and whether output is descriptive or associational. Ask for clarification if the choice changes the substantive question; otherwise state a bounded assumption and show sensitivity where feasible. Do not imply causal effect.

Limits: An observational association cannot by itself establish direction, mechanism, or causation. Aggregate-area results do not describe individual behavior. No default unit, time window, or class scheme is universally valid.

Check: Check that all variables and units in the output match the declared unit/time/construct; verify temporal overlap of inputs and describe what an area-level association can and cannot mean.

Sources: [S-maup: Statistical test to measure the sensitivity to the modifiable areal unit problem](https://doi.org/10.1371/journal.pone.0207377), [Untitled](https://ssti.us/wp-content/uploads/sites/1303/2020/05/Accessibility_Guide_Final.pdf)

### crs_geometry_join

When: Before measuring areas/distances, buffering, overlaying layers, or spatially joining transportation and land-use features.

Action: Inspect CRS metadata; reproject (to_crs) into an appropriate local projected CRS with linear units for planar distances/areas, preserving source CRS and documenting the choice. Confirm predicates and join cardinality, handle boundaries/multiple matches explicitly, audit unmatched features, validity, duplicate IDs, coverage, and units. Use geodesic methods or suitable regional CRS where necessary.

Limits: Never repair a missing/incorrect CRS by assigning one unless the coordinates' real CRS is known. Planar GIS operations ignore Z; projected coordinates are not automatically accurate globally. A spatial join transfers attributes based on a chosen geometric predicate and may duplicate rows when many matches exist.

Check: Assert known CRS and units before and after transformations; compare plausible point/polygon overlays visually; check row counts, unique IDs, unmatched counts, geometries, and hand-compute a small distance/area test.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### accessibility_metric

When: When transportation is operationalized as access to destinations or services rather than merely infrastructure proximity.

Action: Identify the actual movement behavior and land-use mechanism before constructing a transport indicator: which residents or firms use which network, at which time, to reach which destinations, and whether the relevant relationship crosses study borders. Construct an origin-to-opportunity measure matching the user's mode, time of day, network impedance, and destination meaning. Use cumulative opportunities for a transparent threshold-based question; use a justified decay-weighted/gravity measure when gradual travel-cost penalties are appropriate; consider frequency/reliability/capacity only when data support them. Keep network distance/time distinct from Euclidean proximity and describe how speeds, transfers, walking access, schedules and missing links were handled.

Limits: Thresholds, decay functions and destination weights are substantive assumptions, not natural constants. OSM road/path network plus imputed speeds does not equal observed transit/generalized travel time. No route/service coverage or quality should be inferred beyond input provenance.

Check: Test a tiny known network by hand (reachable destinations, cumulative count, or specified decay sum); verify units and impedance; inspect impossible/unreachable origins and compare Euclidean and network estimates only as distinct constructs; perturb threshold/decay and report material rank or estimate changes.

Sources: [Untitled](https://ssti.us/wp-content/uploads/sites/1303/2020/05/Accessibility_Guide_Final.pdf), [Untitled](https://ssti.us/wp-content/uploads/sites/1303/2020/05/Accessibility_Guide_Final.pdf)

### spatial_dependence

When: When inferential association models are fit to spatial units or residuals are plausibly spatially structured.

Action: Define and justify a spatial weights matrix (e.g., contiguity or distance/neighbors) aligned with the mechanism and geometry; inspect islands and neighbor counts. Use global Moran's I as a global pattern diagnostic and local statistics only for a localization question with multiplicity-aware interpretation. Consider permutation inference when analytical assumptions are weak. If residual dependence remains, use an appropriate spatial model or robust design rather than trusting naive independent-error standard errors. Report weights and inference choices.

Limits: Moran's I measures spatial autocorrelation, not transport–land-use causality. Results depend on the weights specification; significance does not repair confounding, measurement error, MAUP, or model misspecification. Spatial-lag/error models require substantive specification and are not automatic fixes.

Check: Check weight alignment with observation order/IDs, island handling and reproducibility; compare plausible weights as sensitivity checks, inspect global/local diagnostics and residual maps, and confirm chosen inference matches dependence and multiple-testing context.

Sources: [Global Spatial Autocorrelation with Moran’s I](https://pysal.org/esda/stable/user-guide/global_morans_i.html), [Global Spatial Autocorrelation with Moran’s I](https://pysal.org/esda/stable/user-guide/global_morans_i.html)

### method_sensitivity

When: When deriving transport or land-use metrics and choosing a spatial association model or scale.

Action: Choose variables and methods that measure the intended construct; distinguish Euclidean proximity, network impedance, service supply, and opportunity accessibility. Use opportunity counts for explicit thresholds or decay-weighted sums when a justified impedance decay is required. Use response-appropriate models and treat land-use shares as compositional. Compare meaningful alternate spatial scales, zonings, thresholds/decays, network assumptions, and spatial weights when they could change conclusions.

Limits: There is no universal best geography, threshold, decay, class scheme, spatial weights matrix, or regression. Sensitivity analysis reveals dependence on assumptions but does not identify causal effects. Never treat category codes as interval measurements or counts without an appropriate denominator as rates.

Check: Recompute outcomes under plausible alternative representations of the key constructs; compare estimates, uncertainty, ranks and signs. Check manual examples and mathematical bounds for derived measures; state cases where sensitivity is not assessed.

Sources: [S-maup: Statistical test to measure the sensitivity to the modifiable areal unit problem](https://doi.org/10.1371/journal.pone.0207377), [Untitled](https://ssti.us/wp-content/uploads/sites/1303/2020/05/Accessibility_Guide_Final.pdf)

### interpretation_verification

When: When reporting association outputs, maps, p-values, or model diagnostics from observational transportation/land-use data.

Action: Describe effect size and uncertainty at the actual analysis unit, document assumptions and exclusions, distinguish missing coverage from observed zero, and state limits from aggregation, confounding, temporal mismatch, measurement error, and spatial dependence. Treat Moran's I/LISA as pattern diagnostics, not evidence of causality; do not use causal language without a credible identification design. Verify computed metrics with hand-checkable examples and inspect maps/diagnostics before reporting.

Limits: No checklist or diagnostic proves a model correct or removes unmeasured confounding. Report descriptive results when inferential evidence is weak, but label them descriptive. Statistical significance is not substantive importance.

Check: Check that every reported number has defined units and denominator; independently reproduce a small metric, reconcile table totals, examine residuals and maps, and ensure conclusions do not exceed the design or robustness evidence.

Sources: [S-maup: Statistical test to measure the sensitivity to the modifiable areal unit problem](https://doi.org/10.1371/journal.pone.0207377), [Global Spatial Autocorrelation with Moran’s I](https://pysal.org/esda/stable/user-guide/global_morans_i.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Validated only with builder-authored tests of the normalized land-use entropy helper; no independently supplied reference suite was available.
- No unseen-task evaluation, external domain review, or demonstrated improvement over a baseline was performed.
- Research supports key guidance but does not prescribe a universal CRS, network model, land-use classification, spatial weights matrix, or causal design; users must adapt choices to dataset and study question.
- GIS/statistics APIs vary by installed package version; only the included dependency-free entropy helper was executed.
