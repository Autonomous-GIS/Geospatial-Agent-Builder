# Hospital Proximity Indicators in Python GIS

## Purpose

Use this skill to design, calculate, interpret, and validate spatial indicators describing how close people or places are to hospitals. It covers straight-line proximity, road-network travel, threshold-based access, facility counts, and capacity-aware accessibility.

Hospital proximity is not a single measure. Choose a method that matches the question, available data, and intended interpretation. Clearly distinguish **geographic closeness** from **healthcare access**: a nearby hospital may not offer the needed service, accept the population in question, or have available capacity.

## When to use this skill

Apply this guidance when working with questions such as:

- How far is each community from its nearest hospital?
- What share of residents live within a given travel time?
- How many hospitals are reachable from each area?
- Which areas have relatively low hospital capacity relative to population need?
- How do these indicators vary across neighborhoods or regions?

Before calculating, clarify:

1. **Who or what is the origin?** Residents, census polygons, addresses, grid cells, or another set of locations?
2. **What qualifies as a hospital?** Which facility types, services, operating statuses, and reference date?
3. **What does “proximity” mean?** Straight-line distance, road distance, travel time, or another measure?
4. **What is the travel mode and scenario?** Driving, walking, transit, emergency response, typical or peak conditions?
5. **What is the output unit?** Origin point, grid cell, administrative area, or population-weighted summary?
6. **Is proximity sufficient?** If capacity, service eligibility, or demand matters, use a capacity-aware measure where possible.

If these choices are unspecified, state assumptions and avoid presenting a simple distance measure as a complete measure of healthcare access.

## Core concepts

### Origins, destinations, and attributes

- **Origins** represent people or places seeking care. They may be individual points or area representatives such as centroids.
- **Destinations** represent hospitals. Check that each record is a distinct, valid facility and that its location and attributes are current.
- **Demand** is the population or expected need associated with origins.
- **Supply** may be represented by beds, clinicians, service capacity, or a simpler facility count. A hospital point alone does not describe capacity.

### Indicator families

| Method | Typical result | Use when | Important limitation |
|---|---|---|---|
| Nearest straight-line distance | Distance to closest hospital | Screening, simple comparisons, or when network data are unavailable | Ignores roads, barriers, and travel conditions |
| Nearest network distance or travel time | Shortest route cost to a hospital | Travel burden is the question and a suitable network is available | Depends on network completeness, routing assumptions, and access connectors |
| Count within a threshold | Number of hospitals within distance or time threshold | Choice or local supply is of interest | Treats facilities as interchangeable unless filtered or weighted |
| Population within a threshold | Share or count of residents within a threshold | Reporting coverage or equity | Depends on population representation and threshold choice |
| Capacity-aware accessibility | Supply relative to reachable demand | Comparing access while accounting for facility capacity and competition | Requires defensible supply, demand, and impedance data |

### Distance and travel time are not interchangeable

Straight-line distance is a geometric measure. Network distance follows a transport network. Travel time additionally requires speeds, transit schedules, or other impedance assumptions. State which one is reported and use explicit units.

### Area representatives and population weighting

A polygon centroid is not necessarily where residents live; it may fall outside the polygon or in an uninhabited area. For population-weighted analyses, prefer geocoded residential locations, population-weighted centroids, small-area cells, or population rasters when available. If using one representative point per area, report that limitation.

## Recommended workflow

1. **Define the indicator and assumptions.** Specify the facility definition, origin geography, metric, mode, threshold, reference date, and aggregation method.
2. **Inspect and clean inputs.** Check coordinate reference systems, missing or invalid geometries, duplicate facilities, coordinate plausibility, population values, and facility attributes.
3. **Choose a spatial representation.** Use projected coordinates for planar distances. Select an appropriate network and representative origins for route-based calculations.
4. **Calculate the indicator.** Use one consistent definition for all origins. Preserve unreachable or missing results as explicit values rather than silently replacing them.
5. **Aggregate and interpret.** Use population-weighted summaries when the question concerns residents. Avoid treating polygon counts as population coverage.
6. **Validate.** Test known cases, inspect outliers and maps, compare with an independent calculation or source, and record assumptions and software versions.
7. **Deliver reproducible outputs.** Include a machine-readable table, metadata, units, method, and limitations.

## Python implementation guidance

Common tools include:

- `geopandas` and `shapely` for vector data and spatial operations
- `pyproj` for coordinate reference systems
- `scipy.spatial` for efficient nearest-neighbor queries
- `networkx` and optionally `osmnx` for network routing
- `rasterio` and zonal-statistics tools for population rasters

Use versions compatible with the project environment and check the installed APIs. Do not assume a particular national dataset, CRS, facility definition, or travel threshold.

### Input checks

Check CRS and geometry before spatial analysis:

```python
import geopandas as gpd

origins = gpd.read_file("origins.gpkg")
hospitals = gpd.read_file("hospitals.gpkg")

if origins.crs is None or hospitals.crs is None:
    raise ValueError("Both layers need a known CRS.")

origins = origins[origins.geometry.notna() & ~origins.geometry.is_empty].copy()
hospitals = hospitals[
    hospitals.geometry.notna() & ~hospitals.geometry.is_empty
].copy()

if not origins.geometry.geom_type.isin(["Point"]).all():
    raise ValueError("Create or select point origins before point-distance analysis.")
if not hospitals.geometry.geom_type.isin(["Point"]).all():
    raise ValueError("Hospital locations must be points for this workflow.")
```

Also inspect:

- Duplicate facilities, especially duplicate records at the same address
- Null, zero, or implausible population and capacity values
- Facility status, type, and service attributes
- Coordinates outside the study area or inconsistent with the stated CRS
- Whether the study area needs a buffer so edge origins can reach facilities outside it

Do not remove apparent duplicates automatically: multiple records may represent distinct services at a shared site, while duplicate records can also inflate facility counts. Resolve according to the analysis definition.

### Straight-line distance to the nearest hospital

For a compact study region, reproject both layers to a suitable **local projected CRS with metre units** before measuring distance. `estimate_utm_crs()` can be useful for a region that fits a UTM zone, but it is not suitable for every study area. For large or multi-zone regions, choose an appropriate regional projection or use geodesic calculations.

```python
# For a compact study area; confirm the selected CRS is appropriate.
metric_crs = origins.estimate_utm_crs()
if metric_crs is None:
    raise ValueError("Choose an appropriate projected CRS explicitly.")

origins_m = origins.to_crs(metric_crs)
hospitals_m = hospitals.to_crs(metric_crs)

nearest = gpd.sjoin_nearest(
    origins_m,
    hospitals_m[["geometry", "hospital_id"]],
    how="left",
    distance_col="nearest_distance_m",
)
```

The output distance is in the projected CRS’s coordinate units. Verify those units are metres before naming the field `nearest_distance_m`. Preserve the matched hospital identifier and handle ties explicitly if multiple hospitals are equally near. If multiple matches are returned, do not assume there is exactly one result row per origin; resolve ties according to a documented rule or retain all tied destinations.

For large datasets, a spatial index or nearest-neighbor tree may be more efficient than repeated geometry comparisons. Ensure both datasets use the same CRS and that the chosen distance method matches the intended measurement.

### Distance threshold and facility count

To count hospitals within a straight-line threshold, use a spatial index or a spatial join in a suitable projected CRS. Define whether a hospital exactly on the threshold is included, and verify that each facility is counted once per origin.

A count within a threshold measures the number of qualifying facilities, not their capacity or service availability. If facilities have types or services, filter them before counting or report separate counts.

### Network distance and travel time

Use a network method when the question concerns travel along roads, paths, or transit. A routing workflow generally requires:

1. A network appropriate to the travel mode and study area.
2. Edge costs, such as length or travel time, with consistent units.
3. Origins and hospitals snapped to the network.
4. Appropriate connectors between locations and the network.
5. Routing that respects directionality, access restrictions, and barriers.
6. Explicit handling of disconnected or unreachable locations.

With an `osmnx`/`networkx` graph, a typical workflow is to obtain an appropriate graph, add or validate edge lengths and travel-time attributes, snap points to graph nodes, and calculate weighted shortest paths. For example, `networkx.shortest_path_length` can calculate a route cost between node pairs with a named edge-weight attribute. For many origins and destinations, use a scalable routing strategy rather than issuing a full shortest-path query for every possible pair.

A network result is only as reliable as the network and impedance data. Road length alone is not travel time. Assigning a single assumed speed to each road type is a modeling choice, not an observed travel-time measurement. Include ferry links, restricted roads, turn costs, traffic, transit schedules, and access rules only if the data and method support them.

For directed networks, routing from an origin to a facility may differ from routing in the opposite direction. Validate route direction and edge weights. Include a realistic connector cost from each location to its snapped network node when that matters; snapping alone can understate access cost. Treat facilities outside the network coverage or disconnected from it as unreachable or unresolved, not as zero distance.

### Threshold-based coverage

For each origin, define a clear indicator such as:

- `nearest_travel_time_min <= threshold_min`
- `hospital_count_within_threshold >= 1`
- `population_served_within_threshold`

A coverage rate across origins is not necessarily a population coverage rate. For population coverage, weight by population, for example:

\[
\text{Population coverage}
=
\frac{\sum_i P_i \cdot I_i}{\sum_i P_i}
\]

where \(P_i\) is the population associated with origin \(i\) and \(I_i\) is 1 when the origin meets the stated criterion, otherwise 0. State how origins with missing or unknown population are handled.

Do not choose a threshold solely because it is convenient. Use a policy standard, study requirement, or sensitivity analysis, and report the threshold and travel mode.

### Capacity-aware accessibility: 2SFCA

When capacity and competing demand matter, a Two-Step Floating Catchment Area (2SFCA) measure is one possible method.

1. For each hospital \(j\), calculate a supply-to-demand ratio:

\[
R_j =
\frac{S_j}
{\sum_{i: c_{ij} \leq T} P_i}
\]

2. For each origin \(i\), sum ratios from hospitals within the specified catchment:

\[
A_i =
\sum_{j: c_{ij} \leq T} R_j
\]

Here, \(S_j\) is a defined supply measure, \(P_i\) is population or demand, \(c_{ij}\) is distance or travel impedance, and \(T\) is the catchment threshold. A larger \(A_i\) indicates greater modeled supply relative to reachable demand; it is not a guarantee of a clinical appointment or actual access.

Use 2SFCA only when the supply and demand definitions are defensible. For example, bed counts may not represent outpatient capacity. Variants can apply distance-decay weights, different catchments for the two steps, or service-specific eligibility. Report the variant, impedance, threshold, supply unit, demand unit, and treatment of zero-demand catchments. Avoid comparing scores from differently specified models as if they shared a common scale.

## Assumptions to document

Record the following for every analysis:

- Hospital inclusion criteria, operating status, services, source, and reference date
- Origin definition, population source and date, and spatial resolution
- CRS and distance method
- Travel mode, network source and date, edge-cost construction, and routing direction
- Thresholds and boundary/tie rules
- Whether facilities outside the study boundary are included
- Supply and demand measures for capacity-aware analyses
- Treatment of missing, invalid, duplicated, or unreachable records
- Software and relevant package versions

If the available data do not support a requested interpretation, say so. For example, nearest road distance alone cannot establish that care is affordable, clinically appropriate, or available.

## Common errors and remedies

- **Measuring in longitude and latitude:** Planar distance in degrees is not a reliable distance in metres. Reproject or use geodesic methods.
- **Assuming every projected CRS uses metres:** Verify its units before assigning field names or converting values.
- **Comparing layers in different CRSs:** Reproject before spatial joins, overlays, or distance calculations.
- **Using polygon centroids as residential locations without qualification:** They can be unrepresentative or fall outside the polygon. Use more appropriate population locations where possible.
- **Treating straight-line distance as travel distance:** Label the result accurately and use a network for route-based questions.
- **Omitting nearby hospitals just outside the study boundary:** Include a suitable surrounding area or explain that edge results may be overstated.
- **Counting duplicate facilities or services as separate hospitals:** Define the counting unit and deduplicate or group records accordingly.
- **Using road length as travel time without justification:** Construct a documented impedance model or obtain suitable travel-time data.
- **Ignoring one-way streets, barriers, or disconnected network components:** Use a directionally correct network and inspect unreachable results.
- **Treating facility count as capacity:** Counts do not describe staffing, beds, services, eligibility, or congestion.
- **Calling an unweighted share of areas a population coverage rate:** Weight by population when the claim concerns people.
- **Silently dropping nulls or unreachable origins:** Retain, flag, and report them; explain their effect on summaries.
- **Reporting arbitrary thresholds as universal standards:** Cite the rationale or show sensitivity to alternative thresholds.

## Expected outputs

A well-documented analysis commonly produces:

- A per-origin table with a stable origin identifier, indicator value, units, matched facility or facility count, and status/quality flags
- Optional area-level or population-weighted summaries
- A map showing values, missing or unreachable origins, facilities, and study boundaries
- Metadata describing definitions, sources, CRS, method, assumptions, threshold, and date
- Validation notes and known limitations

Use explicit field names, such as `nearest_distance_m`, `nearest_travel_time_min`, `hospitals_within_30min`, or `population_covered`, rather than ambiguous names such as `distance` or `access`.

## Verification checklist

Before accepting results, verify:

1. **CRS and units:** Both inputs were transformed correctly, and reported units match the actual CRS or cost field.
2. **Counts and joins:** The number of output records is expected; spatial joins have not duplicated origins unexpectedly.
3. **Known cases:** Manually calculate a few origins with easily checked nearest facilities or routes.
4. **Range and distribution:** Inspect minima, maxima, quantiles, zeros, nulls, and unusual outliers. Confirm values are plausible for the study area.
5. **Spatial pattern:** Map results and investigate unexpected clusters, abrupt boundaries, or isolated extreme values.
6. **Network integrity:** Check disconnected components, snapping distances, missing edge weights, and unreachable origins.
7. **Facility coverage:** Confirm important hospitals, edge facilities, and facility filters are represented as intended.
8. **Population totals:** Compare input and aggregated population totals; investigate unexplained losses or duplication.
9. **Sensitivity:** Where choices materially affect conclusions, compare reasonable alternatives for thresholds, CRS, representative origins, or travel assumptions.
10. **Reproducibility:** Re-run from source data and recorded settings; confirm the output schema, counts, and summary statistics are stable.

## Recommended agent response pattern

When delivering an analysis, briefly state:

1. **Indicator:** What was measured and for whom.
2. **Method:** Straight-line, network, threshold, or capacity-aware; include units.
3. **Key assumptions:** Facility definition, travel mode, threshold, and population representation.
4. **Results:** Main summary and output location or schema.
5. **Validation:** Checks performed and any unresolved issues.
6. **Limitations:** What the indicator does not measure and which data gaps could affect interpretation.