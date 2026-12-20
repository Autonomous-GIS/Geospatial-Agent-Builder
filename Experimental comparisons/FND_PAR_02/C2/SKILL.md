# Python GIS for Hospital Capacity Indicators

## Capability and scope

Use this guidance to define, calculate, map, and check descriptive measures of hospital bed supply and potential geographic access. Inputs may be facility tables or point layers, administrative polygons, gridded/census population, and (optionally) a routable network. No single definition of “capacity,” hospital type, denominator, geography, time period, or adequacy threshold is universal. First translate the analytic question into a named construct and method. This skill does not infer care quality, actual patient access, unmet need, or policy adequacy from bed counts alone.

## The geography of care capacity governs hospital indicators

**A bed count belongs to a real service system whose patients may cross administrative boundaries.** Begin with which care resource is needed, where it can be delivered, and which populations can realistically reach and use it—before forming capacity ratios or catchments.

1. **Identify operational supply:** Licensed, installed, staffed, occupied and clinically available beds are different constructs. Distinguish sites, campuses, regional referral centers and specific services (such as emergency or intensive care), with status and measurement date.
2. **Define the service geography:** A hospital located within a county does not necessarily serve only county residents; a county without a hospital may have reachable care across its border. Administrative inventory is not equivalent to a patient-facing service market.
3. **Define demand:** Specify resident/eligible population, health need, age structure, period and location support where relevant. The denominator for area-normalized nominal supply differs from demand competing for reachable providers.
4. **Select the indicator from the question:** Inventory totals address resources physically located in an area; beds per resident is crude administrative supply; travel impedance measures modeled access; FCA/2SFCA-like methods use reachable supply and competing populations under explicit service and travel assumptions.
5. **Diagnose extremes geographically:** A very high beds-per-resident ratio may reflect a tertiary referral center, a small resident denominator or duplicate campus reporting. A low ratio may reflect cross-border availability or source incompleteness, not necessarily unmet care needs.
6. **Keep claims bounded:** Bed counts alone cannot establish occupancy, readiness, acceptability, affordability, quality or realized treatment.

**Decision record:** service definition and operational date, facility/site identity, actual capacity, population geography, patient catchments, indicator and parameter rationale, uncertainty and unsupported access claims.

## 1. Define the measure before coding

Write a short indicator specification: numerator and facility scope; bed concept/status; reference date or period; denominator, date, and geography; output scale; spatial assignment/access method; exclusions; and source versions. Keep this specification with the output (metadata, sidecar JSON, or report).

Distinguish:

- **Bed inventory / nominal capacity:** facility-reported total, which may mean licensed, installed, staffed, or otherwise available beds. Do not relabel one as another.
- **Staffed/available beds:** operational supply for the stated time; definitions and snapshot timing matter.
- **Occupied beds or occupancy:** realized use relative to a stated operational capacity and interval; a point-in-time occupancy is not an annual utilization rate. Keep units and periods aligned.
- **Workforce:** headcount, full-time equivalents, and shifts are distinct from beds. A beds-per-person rate says nothing directly about safe staffing.
- **Geographic distribution/access:** where supply is located or potential travel/access, not the same as total system capacity or service utilization.

Common international bed-density metadata define inpatient beds across public/private, general/specialized hospitals and rehabilitation centres, often acute and chronic care; local sources may differ. Metadata also caution that beds per population is a crude indicator affected by both supply and demand and that cross-source comparability can be limited. Treat those as source-specific definitions, not defaults for all facility datasets.

## 2. Choose an appropriate output

- **Facility/area totals:** answer “how many recorded beds are located in this area?” Requires a defensible one-time facility-to-area assignment. Counts are not rates.
- **Beds per population:** \(r_a = B_a/P_a \times k\), where \(B_a\) is the explicitly defined bed numerator, \(P_a\) is matching resident population, and \(k\) is a stated scale such as 1,000. Keep counts and denominator alongside the rate. Unknown or zero population is not zero access: report the rate as missing/undefined and flag the area. A pooled regional rate is \(\sum_a B_a/\sum_a P_a \times k\), not the unweighted mean of area rates.
- **Area density:** beds per unit of land area describes concentration, not access or population adequacy; use only if that is the question.
- **Nearest facility/distance:** a screening descriptor. Prefer network travel time/distance when the question concerns actual travel and valid roads, modes, barriers, and routing are available. State origin representation and travel assumptions.
- **Potential spatial access:** if competition among population locations for facilities matters, use a transparent allocation/access model. Basic 2SFCA uses facility supply divided by demand in a facility catchment, followed by summing facility ratios accessible from each population location. Enhanced forms add distance decay and/or variable catchments. These are potential-access scores, not observed patient flows. State catchment, impedance, population, facility scope and weights; test sensitivity. Evidence reviews note that catchment/distance assumptions are consequential and behavioral validation is often unavailable.

Do not assume administrative residents use hospitals only in their own area. Use boundary rates as a clear descriptive baseline; do not present them as a model of cross-boundary access.

## 3. Python implementation pattern

Use pandas/GeoPandas for tabular validation and vector operations; use rasterio/xarray or equivalent for population grids; use an explicitly configured routing engine/network library for road travel. Check installed versions and API signatures before relying on examples. Never silently infer source field meaning from a column name.

### Data preparation

1. Inspect schemas, data dictionaries, units, geometry, date coverage, nulls, category values, and unique identifiers. Filter to the requested facility class, operating status, and reference period. Resolve duplicate facility records using documented logic; do not simply sum duplicates.
2. Parse counts as numeric and identify negative, fractional, implausible, or suppressed values. Keep unknown distinct from zero. Verify facility and population vintages align as closely as possible and disclose mismatches.
3. Validate geometries and coordinates. Check geocoding quality and facilities outside the study boundary; distinguish true edge facilities from bad coordinates. If repairing geometry, record the method and compare before/after.
4. Check each layer's CRS. Use `to_crs()` to transform coordinates; `set_crs()` only assigns CRS metadata to coordinates already known to be in that CRS. Use a suitable projected CRS with known units for planar distances, areas and buffers; do not measure metres or area in longitude/latitude degrees. GeoPandas operations are planar, not network or 3D operations.

### Area summaries and rates

For point facilities assigned to polygons, choose a predicate and boundary policy (for example, point within polygon, with separate handling of points on boundaries). Spatial joins can produce multiple matches for boundary/intersect predicates. Examine match counts, unmatched facilities and facility IDs before aggregation; prevent duplicate beds. Validate the post-assignment sum against eligible input beds and explain any intentionally excluded/out-of-area facilities.

Join aggregated numerator to population using stable geography IDs, not names alone. Assert expected join cardinality; distinguish missing population from zero. Compute formula explicitly, retain numerator/denominator, and calculate regional summaries from summed numerators and denominators. For population grids, preserve cell totals and use population-weighted assignment/intersection where feasible; area-weighting population into polygons assumes uniform within-cell distribution. Avoid treating an area centroid as representative of its population without justification.

### Accessibility

Create an origin-destination matrix from population locations to eligible hospitals using the selected impedance (network travel time/distance, or clearly labeled straight-line proxy). Test units and route completeness. For 2SFCA-like methods, document the exact equations and weights. Do not replicate a facility's full supply into each overlapping local catchment as an area total; overlapping catchments require demand-aware allocation if interpreting relative access. An optional tested matrix helper is provided in `helpers/capacity_indicators.py`; it is a basic binary/weighted 2SFCA implementation, not a routing tool or policy model.

## 4. Common failures and interpretation limits

- Adding licensed, staffed, available, and occupied beds together, or mixing incompatible specialties/statuses/time periods.
- Summing repeated facility snapshots or alternate source records as independent hospitals.
- Dividing by mismatched population geography/year, averaging rates without weighting, or turning missing/zero population into a zero rate.
- Treating per-capita beds as adequacy, unmet need, affordability, actual access, quality, or occupancy.
- Assigning a facility to multiple areas via `intersects` and counting its full supply in all; ignoring facilities just outside administrative boundaries.
- Buffering or measuring distance in a geographic CRS; assuming straight-line proximity equals travel accessibility.
- Presenting 2SFCA scores as observed utilization, or selecting catchments/decay functions without sensitivity or justification.
- Comparing jurisdictions/years with different sources or definitions as if perfectly comparable.
- Mapping raw counts in unequal-population areas and implying relative service availability; use a suitable rate or clearly label count maps. Choropleth classification can exaggerate small differences; show units, denominator, missingness and reference year.

### Geographic capacity falsification

Trace high and low capacity regions to original facility sites, resource definitions, operational status, referral functions, population denominators and cross-border hospitals where relevant. Check a multi-campus system and a regional referral center before interpreting a local ratio. If a facility sits just outside the reporting polygon, evaluate whether the question is about inventory or reachable services. If rankings change under plausible patient travel or provider competition assumptions, report this as geographic sensitivity; do not infer clinical adequacy from a mechanically correct rate.

## 5. Verification and expected deliverables

Expected results are a documented table/layer with indicator value, numerator, denominator where relevant, geography/facility identifiers, reference dates, units, method, and missing/quality flags. A map is optional and should not replace a machine-readable result or methods note.

Run checks that can detect errors, not only successful execution:

- **Definition checks:** source metadata, facility scope/status, numerator units, dates, duplicates and exclusions are reviewed and recorded.
- **Arithmetic checks:** independently recompute sample rates and regional pooled rate; assert finite rates have positive denominators; check rates are not accidentally scaled by 100 instead of 1,000 (or vice versa).
- **Conservation/cardinality checks:** reconcile total eligible beds before and after one-area assignment; count matched/unmatched/multiply matched facilities; verify population joins preserve expected areas and population totals.
- **Geospatial checks:** CRS and units are explicit; inspect representative features, edge/boundary cases, invalid geometries, routes and unreachable origins; test a known distance/route.
- **Model checks:** for a tiny hand-calculable supply-demand matrix, verify 2SFCA ratios/scores; a facility outside all catchments contributes zero, added competing demand cannot increase a facility's supply-demand ratio, and sensitivity to catchments/weights is reported.
- **Interpretation checks:** compare a map and summary statistics; inspect outliers and missing areas; state that these are descriptive or potential-access estimates, and list assumptions and known data gaps.

When metadata or fine-grained population are missing, proceed with a clearly labeled descriptive inventory or rate if its numerator/denominator are defensible; do not invent access or adequacy claims to fill the gap.

## Evidence and validation boundary

The linked evidence supports only the specific source definitions, GeoPandas planar-operation semantics, and 2SFCA method cautions cited in the package references. It does not establish a universal hospital-capacity definition, suitable catchment threshold, adequacy benchmark, or installed-library compatibility. No independent external benchmark dataset was available for this build. The helper's self-authored tests are arithmetic/edge-case checks, not independent validation of an applied hospital indicator.

## Decision rules and supporting evidence

### separate_nominal_beds_from_actual_capacity

When: A request or dataset says only 'hospital capacity' or 'beds' without specifying the bed concept, facility scope, status, or reference time.

Action: Specify the real care service and patient geography before counting: distinguish eligible clinical capacity from licensed inventory, provider campuses, service types, operating status and regional referral demand. Then define and label a numerator before calculation. Inspect source metadata for included facility types and whether counts are inpatient, available, licensed, staffed, occupied, or another category; filter and aggregate only the intended facility types/status/time. If metadata are absent, report the metric as an observed source count with the ambiguity explicit, not as staffed or available capacity.

Limits: The common World Bank/WHO bed indicator includes inpatient beds in public, private, general and specialised hospitals and rehabilitation centres and often acute and chronic care, but this scope cannot be assumed for every local dataset. Bed counts alone do not measure service quality, occupancy, specialties, or operational availability.

Check: Compare fields and filters to source metadata; inspect facility category/status counts, duplicate facility IDs and missing values; reconcile facility-level sum with published total if available.

Sources: [Glossary | DataBank](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SH.MED.BEDS.ZS)

### denominator_must_match_rate

When: Calculating a beds-per-population rate or comparing areas/time periods.

Action: Check that the numerator and denominator represent the same meaningful supply or patient population for the stated decision; a count of beds inside a jurisdiction may not estimate care available to its residents. Then use a matching population geography and time reference, state scale explicitly (e.g. beds per 1,000 residents), and calculate numerator / denominator * scale only where denominator is positive and known. Preserve unknown denominators as missing; do not turn them into zero. Report beds and population alongside the rate.

Limits: The WHO/World Bank-style density is a crude supply-and-demand context indicator, not a direct estimate of need, adequacy, affordability, or access. Comparability depends on source definitions and monitoring; a source's aggregation convention such as weighted-average must not be blindly reapplied to local data.

Check: Recompute rates independently for selected rows; assert denominator positive for every finite rate, match numerator/denominator reference periods and geographies, and check weighted totals by summing bed numerator/population denominator rather than averaging area rates.

Sources: [Glossary | DataBank](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SH.MED.BEDS.ZS), [Glossary | DataBank](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SH.MED.BEDS.ZS)

### choose_access_method_fit_for_question

When: The question asks about where capacity is located or who can reach it, rather than only administrative-area totals.

Action: Choose method by question and available data: use boundary aggregation for area inventory; population-weighted grids/centroids for within-area variation; straight-line nearest distance only for screening; network travel time/distance when travel access matters and road/network plus mode assumptions are credible. For catchment capacity or competing demand, use a transparent allocation/access model (e.g. 2SFCA), not a plain nearest-facility count.

Limits: Administrative supply assigned to residents assumes residents use facilities in their area; centroids and Euclidean distances omit network barriers and within-zone heterogeneity. 2SFCA scores are potential access measures, dependent on catchment, distance-decay, facility scope and demand assumptions; method review notes empirical behavior validation is often lacking.

Check: Document catchment, impedance and facility assumptions; inspect travel-time matrix against known routes and edge cases; compare nearest distance/area summaries to spot implausible results and perform sensitivity analysis on key assumptions.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/article/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/article/10.1186/1476-072x-11-50)

### crs_joins_and_geometry_checks

When: Using GeoPandas for point-in-area attribution, buffers, distances, or spatial overlays.

Action: Check CRS is present and correct; use to_crs to transform coordinates (not set_crs to relabel them), and use a suitable projected CRS with known linear units for planar distances/areas/buffers. For area assignment, choose and document a boundary predicate; check facilities on shared borders and aggregate join matches explicitly. Validate geometry, facility IDs, duplicate records, unmatched points, join cardinality, and conservation of bed totals.

Limits: GeoPandas spatial operations are planar; a geometric join does not model travel networks, elevation, capacity competition, or facility catchments by itself. Boundary intersections may produce more than one match; do not silently double count.

Check: Use CRS equality/assertions and confirm units; test known coordinate transform and boundary cases; count match multiplicity and unmatched features; compare pre/post aggregate supply and inspect geometries before/after any repair.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### avoid_double_counting_supply_in_catchments

When: A spatial access metric allows the same hospital to be within reach of multiple population locations or catchments.

Action: If reporting an area inventory, assign and aggregate facility capacity once by an explicit spatial rule. If modeling potential access, use an explicit demand-aware allocation such as 2SFCA: calculate each facility's supply-to-demand ratio over its catchment, then sum contributing ratios for each population location using the declared impedance weights. Do not copy whole hospital supply into every overlapping catchment and call the result population access.

Limits: Simple 2SFCA assumes catchment behavior and demand competition structures; weighted accessibility scores are not conservation of beds assigned to actual patients and cannot establish actual utilization. State whether weights are binary or decaying and how travel impedance is measured.

Check: For a tiny synthetic supply-demand matrix, hand-calculate facility ratios and population scores; check that facilities outside all catchments contribute zero, increasing competing demand cannot increase supply/demand ratio, and run sensitivity to catchment and impedance weights.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/article/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/article/10.1186/1476-072x-11-50)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- General method guidance; no jurisdiction-specific definitions, thresholds, or local policy sources have been researched.
- No independent supplied test suite or benchmark data was available; eight self-authored arithmetic cases for the included helper passed but do not establish correctness for real GIS datasets.
- The helper tests bed-rate arithmetic and an abstract 2SFCA matrix only; it does not perform GIS joins, routing, source-data QA, or empirical validation.
- Source evidence includes one World Bank indicator metadata page, a peer-reviewed 2SFCA methods assessment, and GeoPandas API documentation; verify current library APIs and source applicability for the deployment environment.
- Potential accessibility scores are not observed patient flows, actual availability, quality, or adequacy; empirical travel behavior and policy requirements remain context-specific.
