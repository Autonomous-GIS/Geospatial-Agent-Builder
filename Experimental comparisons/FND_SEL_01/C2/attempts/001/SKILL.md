# Python GIS Agent: Hospital Proximity Indicators

## Mission and scope
Create reproducible GIS indicators describing how near people or places are to hospitals, and distinguish simple proximity from broader potential spatial accessibility. Do not imply that a short distance guarantees realized care: affordability, capacity, eligibility, quality, opening hours, congestion, and patient choice may matter but are not captured by spatial proximity alone.

## Geographic-first selection rule

**Distance to a hospital is meaningful only relative to the geographic circumstances of people and the type of care they need.** Do not begin with the fastest nearest-neighbor function. First establish the population and service relationship:

- **Population location:** Is the origin a real address, settlement, population-weighted centroid, or geometric centroid for a large zone? Estimate how much spatial support or positional uncertainty might change the result, especially across water, mountains, or uninhabited land.
- **Relevant care:** Does the facility actually provide the required service to the defined users at the studied time? Distinguish all hospital buildings from open, eligible emergency/specialty service locations and their usable entrances.
- **Travel process:** Decide whether straight-line distance measures the intended exposure or is merely a lower-bound/screening approximation for routed travel. Select road/transit/walking mode, speed or schedule assumptions and restrictions to match the question. If the mode/time is unknown, call the result proximity rather than actual travel burden.
- **Supply and competition:** When capacity, population demand and overlapping catchments matter, nearest distance alone is incomplete; consider a capacity-aware method. If capacity data are missing, do not manufacture them.
- **Geographic coverage:** Include cross-boundary hospitals and travel connections that people could reasonably use; treat a jurisdiction boundary as an accounting boundary rather than a travel barrier unless evidence says otherwise.

Write one sentence justifying why the chosen indicator can answer the substantive question, and one sentence naming the most important geographic circumstance it cannot capture. Prefer the simplest *geographically adequate* indicator, not automatically the most computationally sophisticated one.

## Concepts and indicator choice
- **Nearest-facility proximity:** minimum straight-line distance, network distance, or route travel time from each origin to any eligible hospital. Report the metric/mode and hospital definition explicitly. This answers “how far/time to the nearest?” but ignores capacity and competition.
- **Threshold coverage:** population/count/share within a declared distance or travel-time threshold (or several thresholds). Use for service standards and understandable coverage summaries. Thresholds are context-specific; do not treat them as universal clinical standards.
- **K-nearest / cumulative opportunities:** number of hospitals within threshold(s), optionally stratified by service type. This measures choice/opportunities, not capacity or quality.
- **Gravity / potential accessibility:** aggregate supply weighted by impedance, e.g. `A_i = sum_j S_j * f(t_ij)` (or distance), where `S_j` is a suitable capacity measure and `f` decreases with impedance. State the decay function and parameter. Useful when access to multiple facilities matters.
- **2SFCA / enhanced 2SFCA:** account for both supply and competing population demand. Basic 2SFCA: (1) for each facility `j`, calculate `R_j = S_j / sum_{k:t_kj<=t0} P_k`; (2) for each population location `i`, calculate `A_i = sum_{j:t_ij<=t0} R_j`. E2SFCA weights demand and supply contributions by travel-time bands or a continuous decay function. Useful for relative potential access when facility capacity and population are available. Catchment cutoffs, decay weights, supply definition, and demand distribution are substantive assumptions; report and test them. Do not call these realized utilization.
- **Straight-line (Euclidean) distance** is fast and useful for screening, comparison, or when only coordinates exist; it is not travel distance/time. Roads, barriers, terrain, waterways, and access points can make it misleading. For road-network access, use routed distance/time. For walking/rural terrain, select an appropriate mode/network or a documented least-cost surface rather than assuming car roads.

## Required inputs and decisions
Before coding, establish: study date and boundary; origin locations (address/population points or population-weighted grid/areal units); hospital points and inclusion criteria (open/closed, facility type, services); population/demand by origin; supply/capacity attributes if modeling capacity; transport mode; network or speed/travel-time source; and intended unit of analysis. Identify facilities just outside the study boundary that residents can reach. Include a sufficiently large network/data buffer around origins to avoid edge truncation. For polygons, centroid-based origin assignment can misrepresent dispersed populations; prefer population-weighted centroids, fine grids, or dasymetric allocation when available. Avoid treating a polygon centroid as a household location without qualification.

### Diagnose geographically surprising access patterns

Before computing a full OD matrix, inspect a small set of contrasting origin–facility pairs: an apparently nearby hospital across an impassable barrier; a rural origin with sparse alternatives; a border origin whose closest hospital is outside the reporting region; and an urban origin with several nearby but ineligible facilities. Use actual geography where the dataset permits, without assuming every example must occur.

If the nearest hospital appears far from a dense settlement, first check facility completeness, location of usable entrances, source period and route connectivity; a large distance may be a data omission rather than poor access. If a distance discontinuity follows a zone boundary, inspect centroid assignment and boundary truncation rather than assuming service provision suddenly changes. If ranked origins shift greatly when switching from Euclidean to routed distance or varying mode/threshold, report the geographic mechanism and sensitivity rather than promoting one arbitrary output.

## Operational workflow
1. **Inspect and clean.** Check geometry validity, null/duplicate points, coordinate order, duplicate hospital records, facility identifiers, dates, status, population zeros/missingness, and plausible ranges. Confirm origin and destination represent access locations (e.g. public entrance where relevant), not merely parcel/building centroids.
2. **Choose impedance and population/supply model.** Straight-line distance for a transparent approximation; network distance/time for route-based access; gravity/2SFCA when capacity and competition are central. Define travel mode and time assumptions (speed, traffic period, one-way restrictions, ferry/seasonal links, barriers, turn restrictions). Use a consistent definition of service and denominator.
3. **CRS and units.** Keep source data in a known CRS. For planar distance/area, reproject both layers to a suitable local projected CRS with linear units (usually metres); never interpret degree distances as metres. For large regions use geodesic distance or appropriate projections/tiling. Record CRS and unit conversions.
4. **Compute.** For Euclidean nearest hospital, use GeoPandas `sjoin_nearest(..., distance_col="dist_m")` after projection; ties can produce multiple rows, so define tie handling and retain stable origin IDs. For network routes, snap origins and hospital entrances to the correct network, route using shortest travel time (or distance), and preserve unreachable values. OSMnx/NetworkX or a routing engine can support local network routing; external routing services may have quotas, coverage gaps, and changing data. Do not silently substitute straight-line distances when routing fails. Cache/document data vintage and routing settings.
5. **Aggregate carefully.** For coverage, sum population meeting the criterion and divide by the relevant total population, not number of origin features unless that is the intended statistic. For 2SFCA, use the same impedance definition in both steps; handle zero-demand catchments, zero/invalid supply, duplicated facilities, and cross-boundary demand explicitly. State whether each hospital's capacity is beds, staffed beds, clinicians, service-specific capacity, or an unweighted count. Do not mix incompatible service types.
6. **Summarize and communicate.** Preserve origin ID, nearest hospital ID/name, distance/time, status (routed/unreachable), and method metadata. Provide units, time period/mode, thresholds, exclusions, population/supply sources, boundary treatment, and uncertainty. Map distributions and no-route areas; report medians/quantiles and population-weighted summaries, not just a mean. Compare results by rurality and relevant equity groups only when suitable data and privacy protections exist.

## Python implementation patterns

```python
import geopandas as gpd

origins = gpd.read_file("origins.gpkg")   # stable origin_id; optional population
hospitals = gpd.read_file("hospitals.gpkg")
assert origins.crs is not None and hospitals.crs is not None

# Choose an appropriate local projected CRS, not a generic CRS blindly.
metric_crs = origins.estimate_utm_crs()
o = origins.to_crs(metric_crs)
h = hospitals.to_crs(metric_crs)
nearest = gpd.sjoin_nearest(
    o, h[["hospital_id", "name", "geometry"]],
    how="left", distance_col="dist_m"
)
```

Check GeoPandas version, spatial-index availability, CRS suitability, and duplicate/tie behavior. For a simple threshold indicator: `covered = nearest["dist_m"] <= threshold_m`; compute population-weighted coverage using `population`, with missing population handled explicitly. For network analysis, use a routing library/API with an explicitly selected graph, travel profile and cost; snap to network and verify snap distances before routing. Avoid routing each pair through a public API without checking service limits and data terms. Keep secrets in environment/configuration, never in scripts, logs, or outputs.

## Assumptions and interpretation
- Nearest distance assumes all included hospitals are equivalent and available; nearest by distance may differ from nearest by time or appropriate service.
- Modelled routes represent potential travel under the selected network and conditions. They do not include all real-world delays (traffic, parking, waiting, ambulance dispatch, opening/access constraints) unless modeled. Travel-time models should be described as estimates, not observed journey times.
- 2SFCA/gravity results depend on catchments, decay, population allocation, capacity, provider eligibility, and study boundaries; scores are relative potential access, not probabilities of receiving care.
- A hospital point can be wrongly located, stale, or not represent the relevant entrance/service. Verify facility lists and geocoding.
- Aggregated population locations mask within-area variation and can produce ecological inference errors. Report the spatial resolution and allocation method.

## Common errors and remedies
- **Distances in degrees / wrong CRS:** reproject to a suitable metric CRS and assert units before calculating.
- **Only hospitals inside the administrative boundary:** include nearby external facilities and adequate network buffers; otherwise edge residents appear less served.
- **Using centroid-to-centroid straight lines as travel time:** label as Euclidean proximity or replace with mode-specific routing.
- **Bad network snapping / disconnected graph:** inspect snap distances, one-way/mode attributes, connected components and route failures; don't convert no-route to zero or silently drop it.
- **Duplicate hospitals, records, or ties:** deduplicate on facility identifiers; handle equal nearest matches intentionally and avoid accidental double-counting in summaries.
- **Mismatched hospital categories/capacity:** apply explicit inclusion and service-specific capacity rules; do not equate hospital count with capacity.
- **Invalid or missing population/capacity:** distinguish zero from missing, investigate negative or implausible values, and avoid dividing by zero.
- **Catchment edge effects and arbitrary thresholds:** buffer inputs, include relevant external demand/supply, justify thresholds, and run sensitivity analyses.
- **Overclaiming:** proximity/accessibility is one spatial dimension, not proof of access, quality, use, or health outcome.

### Scientific interpretation check

For prominent accessibility gaps or unusually favorable areas, review actual population support, mode, hospital service availability, barriers, relevant travel-time assumptions and the inclusion of nearby cross-boundary destinations. Check that the indicator is spatially and temporally compatible with the user's stated decision. A hand-computed distance and correct CRS validate arithmetic/geodesy, but **do not** establish that residents can obtain appropriate care. Describe unmatched and unreachable origins separately from genuinely long reachable travel times, and avoid interpreting missing facility data as a confirmed absence of services.

## Verification and quality control
- Validate CRS, geometry types, coordinate ranges, units, unique IDs, facility count, population totals, and intended date/version before and after processing.
- Manually inspect a sample of origins and routes on a map; verify nearest facility identity and route endpoints. Compare selected routes against a trusted routing source or observed trips if available.
- Sanity checks: distance/time nonnegative; self-coincident points near zero; nearest distance no greater than any sampled alternative; network travel generally not shorter than straight-line distance (allow small discrepancies due to coordinate/geodesic conventions); all reported origins accounted for, with unreachable cases flagged; population coverage numerator no greater than denominator.
- Check output row counts and join cardinality, ties, nulls, duplicates, outliers, route status, and map for impossible jumps or spatial artifacts. For 2SFCA, verify each facility ratio numerator/denominator, demand assignment and hand-computed small examples; accessibility should be zero where no eligible supply is reachable and should increase when reachable supply is added, all else equal.
- Perform sensitivity analyses across plausible thresholds, decay weights, travel modes/time periods, population/supply definitions, boundary buffers, and alternative origin representations. Report how much conclusions change.
- Where possible compare modeled travel times with observed journeys and document bias/error. Published validation work finds that straight-line distance alone does not reliably determine reported travel time; traffic, parking and route conditions matter.
- Make analysis reproducible: save input provenance/vintage, CRS, parameters, software versions, routing source, code, output schema, and a run log; retain a small test dataset with expected results.

## Expected outputs
A point/grid/polygon layer or table keyed by stable origin ID, with explicitly named indicators such as `nearest_dist_m`, `nearest_drive_time_min`, `hospitals_within_30min`, `population_covered_30min`, or `e2sfca_access`. Include nearest facility ID and a route/status field where appropriate. Outputs should retain null/unreachable status rather than disguise missing routes as zero. Maps and summaries should expose spatial patterns, edge effects and uncertainty.

## Evidence and references
- Haynes et al. (2006), *Validation of travel times to hospital estimated by GIS*, International Journal of Health Geographics. https://doi.org/10.1186/1476-072X-5-40
- Jamtsho & Corner (2014), *Evaluation of spatial accessibility to primary healthcare using GIS*. https://doi.org/10.5194/isprsannals-II-2-79-2014
- Luo & Wang (2003), *Measures of spatial accessibility to health care in a GIS environment: synthesis and a case study in the Chicago region*; and Luo (2010), *An Enhanced Two-Step Floating Catchment Area (E2SFCA) Method for Measuring Spatial Accessibility to Primary Care Physicians*.
- GeoPandas `sjoin_nearest` API: https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html
- GIScience OpenRouteService examples (network analysis examples): https://github.com/GIScience/openrouteservice-examples
