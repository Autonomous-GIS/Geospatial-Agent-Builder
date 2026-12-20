# Hospital Proximity Indicators in Python GIS

## Purpose

Use this skill to select, calculate, document, and validate geographic indicators of access to hospitals. It covers straight-line proximity, network distance and travel time, catchment coverage, and capacity-aware spatial accessibility.

Hospital proximity is a **modeled geographic measure**, not a guarantee of care availability or a clinical judgment. Interpret results in light of the data, travel mode, hospital services, and population represented.

## When to use this skill

Apply this workflow when asked to:

- Measure distance or travel time from people, neighborhoods, or other locations to hospitals.
- Estimate the share of a population within a distance or travel-time threshold.
- Count hospitals or hospital capacity available within a catchment.
- Compare access across places or population groups.
- Create a repeatable indicator, map, or analysis dataset from spatial inputs.

First clarify the intended meaning of “access” if it is ambiguous. In particular, determine whether the user wants:

1. **Geometric proximity**: distance “as the crow flies.”
2. **Network accessibility**: distance or time over a transport network.
3. **Capacity-aware accessibility**: proximity adjusted for hospital capacity and competing demand.
4. **Service-specific access**: access to hospitals that offer a specified service, such as emergency care or maternity services.

Do not treat these measures as interchangeable.

## Core concepts and indicator choices

### Nearest-hospital distance

For each origin \(i\), calculate the minimum distance to any eligible hospital \(j\):

\[
d_i = \min_j d(i,j)
\]

Use this for simple proximity comparisons. State whether \(d\) is straight-line distance, network distance, or travel time. Nearest distance alone does not account for capacity, quality, congestion, or whether a hospital offers the needed service.

### Threshold coverage

For a chosen threshold \(T\), report whether an origin is covered:

\[
covered_i = 1(d_i \leq T)
\]

A population coverage estimate is:

\[
coverage = \frac{\sum_i P_i \cdot covered_i}{\sum_i P_i}
\]

where \(P_i\) is the population represented by origin \(i\). Define the threshold, travel mode, and whether the boundary is inclusive (`<= T`). Use appropriate, consistently defined origins and population weights.

### Number of hospitals within a threshold

For each origin, count eligible facilities with \(d(i,j) \leq T\). This measures nearby choice, not capacity or service availability. Deduplicate facilities that have multiple records or entrances unless those records intentionally represent separate service locations.

### Capacity-aware access: two-step floating catchment area (2SFCA)

Use 2SFCA or a related gravity model when hospital capacity and demand competition matter. For hospital \(j\), calculate a supply-to-demand ratio:

\[
R_j = \frac{C_j}{\sum_i P_i f(t_{ij})}
\]

Then calculate access for origin \(i\):

\[
A_i = \sum_j R_j f(t_{ij})
\]

where:

- \(C_j\) is a documented capacity measure, such as staffed beds or specialist clinicians.
- \(P_i\) is population or another appropriate demand measure.
- \(t_{ij}\) is travel time or distance.
- \(f(t)\) is a travel-impedance weight.

For classic binary 2SFCA, \(f(t)=1\) within the chosen catchment and 0 outside it. Enhanced versions use distance-decay weights, such as Gaussian or piecewise weights. Document the chosen function, thresholds, capacity units, and interpretation. Do not call an indicator “capacity-aware” if it only counts facilities.

### Catchment areas

A buffer around a hospital is a **distance-based** catchment, not necessarily a realistic travel-time service area. Use network service areas or isochrones for travel-time catchments. Overlapping catchments are expected; define whether a population is counted once, assigned to the nearest facility, or counted in each facility’s catchment.

## Required inputs and assumptions

Check that inputs provide, or can be reasonably assigned:

- Origin geometries and a stable origin identifier.
- Hospital geometries and a stable facility identifier.
- Facility eligibility: what qualifies as a hospital, and whether service-specific filtering is needed.
- For population-based indicators, population counts aligned to the origin units.
- For capacity-aware indicators, a capacity field with meaningful, comparable units.
- For network analyses, a routable network, travel mode, and routing assumptions.

Common assumptions include:

- Hospital locations represent usable entrances or service locations.
- The facilities dataset is sufficiently complete for the study area.
- The selected travel mode and network approximate actual journeys.
- Population is distributed appropriately within its reporting units.
- The indicator is static unless temporal conditions, traffic, closures, and operating hours are modeled.

State assumptions explicitly. If inputs cannot support the requested measure, explain the limitation and offer the closest valid alternative.

## Recommended workflow

1. **Define the indicator.** Specify origins, eligible hospitals, distance or travel-time method, travel mode, thresholds, population weights, and desired output.
2. **Inspect and clean data.** Check identifiers, missing values, geometry types, invalid or empty geometries, duplicate facilities, and coordinate reference systems (CRSs).
3. **Choose the spatial method.** Use projected geometry for local planar distances; geodesic calculation for appropriate global or large-area distance work; a routing network for route distance or travel time.
4. **Calculate and summarize.** Preserve origin identifiers and relevant facility or population attributes.
5. **Validate.** Run the checks below, including spot checks against an independent method or known examples.
6. **Deliver reproducibly.** Save outputs with units, method, thresholds, source dates, CRS, assumptions, and processing parameters.

## CRS and measurement guidance

- Never interpret raw longitude/latitude coordinate differences as meters.
- For local or regional planar distance, reproject both layers to a suitable projected CRS with meter units, such as an appropriate local UTM zone. Confirm the CRS is appropriate for the study extent.
- For large regions, high latitudes, or cross-zone analyses, consider geodesic distances or a carefully chosen regional projection.
- Record the CRS and output units. Check that computed values have plausible magnitudes.
- Reproject geometries, not just CRS metadata. Assigning a CRS to coordinates that are already in a different CRS does not transform them.

## Python implementation: nearest straight-line distance

Typical dependencies:

```bash
pip install geopandas shapely pyproj pandas
```

Example using GeoPandas. Replace field names and `metric_crs` with values appropriate for the data and study area.

```python
import geopandas as gpd

origin_id = "origin_id"
facility_id = "hospital_id"
metric_crs = "EPSG:32618"  # Example only: choose for the study area.

origins_m = origins.to_crs(metric_crs)
hospitals_m = hospitals.to_crs(metric_crs)

# Remove unusable geometries before the spatial operation.
origins_m = origins_m[
    origins_m.geometry.notna() & ~origins_m.geometry.is_empty
].copy()
hospitals_m = hospitals_m[
    hospitals_m.geometry.notna() & ~hospitals_m.geometry.is_empty
].copy()

# Avoid ambiguous column names in the join.
facilities_for_join = hospitals_m[[facility_id, "geometry"]].rename(
    columns={facility_id: "nearest_hospital_id"}
)

nearest = gpd.sjoin_nearest(
    origins_m[[origin_id, "geometry"]],
    facilities_for_join,
    how="left",
    distance_col="nearest_distance_m",
)
```

Important details:

- `sjoin_nearest` can return multiple rows for exact nearest-distance ties. Decide whether to preserve all ties or apply a documented tie-break rule.
- A missing nearest facility usually indicates an empty/invalid facility layer, unmatched geometry, or another data issue. Do not silently replace missing values with zero.
- This produces planar geometry distance in the projected CRS. It is not road distance or travel time.
- If origins are polygons, distance to the polygon is not necessarily distance from its residents. Consider populated grid cells, population-weighted points, or a documented representative-point method.

## Threshold counts and population coverage

For modest datasets, a spatial join can identify all origin–facility pairs within a threshold. Use projected geometries and consistent units.

```python
threshold_m = 10_000

pairs = gpd.sjoin(
    origins_m[[origin_id, "geometry"]],
    hospitals_m[["geometry"]],
    how="inner",
    predicate="dwithin",
    distance=threshold_m,
)

counts = (
    pairs.groupby(origin_id)
    .size()
    .rename("hospital_count_within_threshold")
)

result = origins_m[[origin_id]].merge(
    counts, on=origin_id, how="left"
)
result["hospital_count_within_threshold"] = (
    result["hospital_count_within_threshold"].fillna(0).astype(int)
)
```

`dwithin` availability depends on the installed GeoPandas/Shapely stack. If unavailable, use buffers plus a spatial join or another suitable spatial-index method. Ensure each facility is counted once per origin.

For a population coverage estimate from a nearest-distance result:

```python
# population_field must contain nonnegative population counts.
result = nearest[[origin_id, "nearest_distance_m"]].merge(
    origins_m[[origin_id, "population"]],
    on=origin_id,
    how="left",
)

result["covered"] = result["nearest_distance_m"].le(threshold_m)

total_population = result["population"].sum()
covered_population = result.loc[result["covered"], "population"].sum()

coverage_share = (
    covered_population / total_population
    if total_population > 0 else None
)
```

Check for missing population values before summarizing. Decide whether to exclude, impute, or separately report them; do not silently treat unknown population as zero.

## Network distance and travel time

Use a routable network when the question concerns realistic journeys. Choose a routing source and travel mode appropriate to the study, such as driving, walking, or public transit. A road network does not automatically model public transit, pedestrian access, ferry links, turn restrictions, traffic, or opening hours.

Typical approaches include:

- A routing engine or API (for example, OSRM, OpenRouteService, or Valhalla).
- A locally prepared network analyzed with a graph library such as NetworkX.
- A GIS routing service with a documented network and impedance model.

A robust network workflow should:

1. Prepare a connected, directed network appropriate to the travel mode.
2. Snap origins and hospitals to valid network locations, recording snap distances.
3. Compute route distance or travel time using a documented edge cost.
4. Record unreachable pairs separately from valid long routes.
5. Consider one-way restrictions, ferries, barriers, turn costs, and boundary effects.
6. For travel time, state how speeds were obtained and whether congestion or time-of-day effects are included.

For many origins and facilities, avoid calculating every origin–hospital route if only the nearest hospital or threshold coverage is needed. Use routing-matrix services, graph algorithms designed for multiple sources, or a service-area method where appropriate. Confirm the direction of travel: a directed road network can produce different origin-to-destination and destination-to-origin costs.

Do not label network distance as travel time. Do not imply that a modeled time reflects real-time conditions unless the routing data actually include them.

## Population and polygon considerations

Population counts attached to polygons are not point locations. Assigning an entire polygon’s population to its centroid can create substantial errors, especially for large, irregular, or sparsely populated polygons.

Prefer, where available:

- Population grid cells or small-area population points.
- Population-weighted centroids.
- Dasymetric allocation using inhabited land or address data.
- Multiple representative points weighted by population.

For polygon-based coverage, define the rule used to assign coverage: centroid covered, any area covered, a specified share of population covered, or population-weighted point coverage. These rules answer different questions.

## Common errors and how to avoid them

- **Using degrees as meters:** Reproject before planar distance calculations, or use a geodesic method.
- **Using an unsuitable projected CRS:** Select and document a CRS appropriate to the study area and validate distances against known examples.
- **Confusing Euclidean and network distance:** Name the method in field names, tables, maps, and reports.
- **Using hospital names as unique identifiers:** Prefer stable IDs; names can be duplicated or misspelled.
- **Counting duplicate facility records:** Deduplicate or define the intended facility unit (campus, building, entrance, or service site).
- **Including irrelevant facilities:** Filter by hospital type, operational status, or required service when data allow.
- **Ignoring ties:** Nearest joins may return multiple equal-distance facilities.
- **Treating missing routes as zero or infinity without explanation:** Preserve a distinct unreachable/missing status and report its count.
- **Using centroids as population locations without justification:** Evaluate polygon size, population distribution, and alternative allocation methods.
- **Comparing indicators with different thresholds or modes:** Standardize definitions before comparison.
- **Interpreting proximity as quality or availability:** Access also depends on capacity, service mix, affordability, wait times, and demand.
- **Overlooking boundary effects:** Include facilities outside the study boundary far enough to serve residents inside it. A study-area clip of hospitals can falsely increase measured distances.
- **Ignoring temporal mismatch:** Note the dates of population, facility, and network data; avoid combining incompatible periods without disclosure.

## Expected outputs

A well-documented analysis may produce:

- An origin-level table with stable origin ID, nearest facility ID, distance or travel time, threshold coverage, hospital count, population, and data-quality flags.
- A summary table with population-weighted coverage and clearly defined denominators.
- Optional maps showing origins, hospitals, routes or service areas, and indicator values.
- Metadata stating method, units, CRS, travel mode, threshold, facility eligibility, capacity or population fields, source dates, and assumptions.

Use unambiguous field names, for example `nearest_euclidean_m`, `nearest_drive_time_min`, or `hospital_count_within_30min`.

## Verification and quality assurance

Before accepting results:

1. **Inspect inputs:** Confirm expected coordinate ranges, CRSs, geometry types, identifiers, duplicate counts, and missing or invalid geometries.
2. **Check units and ranges:** Distances and times should be nonnegative, plausible, and consistent with the chosen CRS and region.
3. **Spot-check records:** Manually compare a sample of origins with mapped locations or independently calculated distances/routes.
4. **Check thresholds:** Origins exactly at the threshold should follow the documented inclusive or exclusive rule. Confirm coverage is consistent with nearest distance.
5. **Check monotonicity:** Increasing a distance or time threshold should not reduce the number of covered origins or population, assuming the same data and method.
6. **Check counts:** Hospital counts should be nonnegative integers. A facility should not be counted multiple times for the same origin unless intentionally represented as multiple service locations.
7. **Check population totals:** Confirm the population denominator, missing-value treatment, and weighted numerator. Coverage shares should be between 0 and 1.
8. **Check network outcomes:** Review snapped locations, disconnected network components, unreachable origins, and unusually long or slow routes.
9. **Compare methods where useful:** Euclidean distance is generally no greater than route distance for comparable locations and units; major exceptions may indicate CRS, snapping, or data problems. Do not expect the two measures to be numerically interchangeable.
10. **Test invariants:** For a 2SFCA implementation, verify nonnegative inputs, clearly defined decay weights, consistent capacity units, and sensible results in a small hand-calculated example.
11. **Record reproducibility details:** Save the code version, package versions, input dates, CRS, routing source, parameters, and any manual exclusions.

Report limitations alongside results, especially when facility completeness, population allocation, network realism, or service-specific information is uncertain.