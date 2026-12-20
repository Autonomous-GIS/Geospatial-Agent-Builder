---
name: hospital-proximity-indicators
description: Create, calculate, validate, and explain hospital proximity and spatial-accessibility indicators with Python GIS tools.
---

# Hospital Proximity Indicators: Reusable GIS Knowledge

## Purpose

Use this skill to help design and implement spatial indicators that describe how close people or places are to hospitals, how many hospitals are reachable, or how much healthcare capacity is available relative to population demand.

First distinguish **proximity** from **accessibility**:

- **Proximity** measures spatial closeness, commonly as straight-line distance.
- **Accessibility** accounts for the ability to reach services, potentially using roads, travel time, transport modes, barriers, facility capacity, and competition for services.

A straight-line indicator is not a travel-time indicator. Label and interpret each measure accordingly.

## Recommended workflow

1. **Clarify the question and indicator definition.**
   - Identify the target population or origin units.
   - Define what counts as a hospital.
   - Select the distance or travel-time measure, threshold, and aggregation method.
   - Establish the analysis date and geographic scope.

2. **Inspect and prepare the inputs.**
   - Check geometries, coordinate reference systems (CRSs), units, identifiers, duplicates, missing values, and coverage.
   - Ensure population and hospital data refer to compatible dates and definitions.

3. **Choose the appropriate method.**
   - Use Euclidean distance for simple proximity or screening.
   - Use network distance or travel time when routes, barriers, or mode of transport matter.
   - Use capacity-sensitive methods, such as 2SFCA, when competition and service supply matter.

4. **Calculate indicators using documented assumptions.**
   - Keep intermediate results, such as origin-to-hospital distances or travel times, when practical.
   - Avoid silently substituting one method for another when data are missing.

5. **Validate results and communicate limitations.**
   - Run geometric, numerical, and logical checks.
   - Report the method, units, threshold, data dates, and key assumptions with every output.

## Concepts and indicator choices

### Define the origin

Origins represent the people or places whose access is being measured. Common origins include:

- Population-weighted grid cells.
- Census tracts, districts, or other statistical areas.
- Residential addresses or building locations.
- Settlements or service areas.

A polygon centroid is convenient but may fall outside the polygon or in an unpopulated area. Consider a point-on-surface, a population-weighted centroid, or a population grid when this could distort the result. For large or irregular areas, a single representative point may conceal substantial within-area differences.

Use stable, unique origin identifiers. Retain population or other demand values as numeric fields and document their year and definition.

### Define the hospital

Decide whether the study includes, for example:

- General hospitals only, or also specialist, psychiatric, rehabilitation, or other facilities.
- Public facilities, private facilities, or both.
- Emergency departments, inpatient services, or particular specialties.
- Separate branches or campuses as separate destinations.

A hospital point should represent a usable access location where possible, such as a public entrance, rather than an administrative centroid. Multiple points for one campus can inflate counts; conversely, merging distinct campuses can hide access differences. Deduplicate according to the intended facility definition and preserve facility identifiers.

If measuring capacity, specify the supply variable, such as staffed beds, clinicians, or service-specific capacity. Do not assume facility count is equivalent to capacity or quality.

### Common indicators

Let \(i\) index origins, \(j\) hospitals, \(d_{ij}\) be distance or travel time, \(P_i\) be population at origin \(i\), and \(S_j\) be hospital supply.

**Nearest-hospital distance**

\[
D_i = \min_j d_{ij}
\]

Useful for identifying the closest facility. It does not describe capacity, choice, or competition. Specify what happens when no eligible hospital exists.

**Number of hospitals within a threshold**

\[
C_i(r) = \sum_j \mathbf{1}(d_{ij} \le r)
\]

Useful for measuring local choice or proximity to a defined set of facilities. State whether the threshold is a distance or travel-time threshold and whether the boundary is inclusive.

**Population coverage within a threshold**

\[
\text{Coverage}(r) =
\frac{\sum_i P_i \mathbf{1}(D_i \le r)}
{\sum_i P_i}
\]

Useful for summarizing the share of population within the chosen threshold. It depends on the origin representation and the threshold; it does not measure the quality or capacity of nearby services.

**Population-weighted mean nearest distance**

\[
\bar{D}_{P} = \frac{\sum_i P_i D_i}{\sum_i P_i}
\]

Useful for a population-level summary. Exclude or separately report origins with undefined distances rather than silently treating them as zero.

**Two-Step Floating Catchment Area (2SFCA)**

A basic capacity-sensitive method:

\[
R_j =
\frac{S_j}
{\sum_i P_i \mathbf{1}(d_{ij} \le d_0)}
\]

\[
A_i =
\sum_j R_j \mathbf{1}(d_{ij} \le d_0)
\]

Here \(R_j\) is the supply-to-demand ratio for hospital \(j\), and \(A_i\) is the summed availability at origin \(i\). Enhanced variants use distance-decay weights, multiple travel-time bands, or service-specific eligibility.

2SFCA results depend strongly on the catchment size, travel cost, supply measure, and demand definition. Interpret the output as a relative accessibility measure under those assumptions, not as a direct guarantee of care or a measured clinical outcome.

## Choosing a distance or accessibility method

### Euclidean distance

Use straight-line distance when:

- A simple proximity indicator is the intended measure.
- Network data are unavailable or unreliable.
- The analysis is a screening exercise and the limitation is clearly reported.

For short distances in a suitable projected CRS, planar Euclidean distance is usually practical. It can overstate real-world access where roads are indirect, rivers or mountains create barriers, or crossings are limited.

For wide geographic areas, areas spanning multiple UTM zones, or global analyses, use an appropriate geodesic method or a suitable regional projection. Do not compute distances in longitude and latitude as though coordinate units were metres.

### Network distance or travel time

Use network-based measures when the question concerns route-based access or travel time. Choose the network and cost model to match the question:

- Walking, driving, public transport, or another stated mode.
- Distance, estimated time, or generalized cost.
- Relevant one-way restrictions, speeds, turn restrictions, bridges, ferries, and barriers.
- A defensible departure time or timetable for time-dependent transport.

A shortest-path distance is not automatically a travel time. Travel-time estimates require valid edge costs and assumptions about speed, congestion, schedules, or mode. Network snapping, disconnected components, and access from a road to a hospital entrance can materially affect results.

### Catchment thresholds and decay

Thresholds such as distance bands or travel-time limits are policy or study choices, not universal facts. Use values justified by the research question, local standards, or a sensitivity analysis. If the threshold is uncertain, report results for multiple plausible values.

Distance-decay weights can represent declining likelihood or convenience with increasing travel cost. Document the function and its parameters. Do not present a decay-weighted score as a probability unless it has been calibrated for that interpretation.

## Python implementation guidance

### Typical tools

- **GeoPandas** and **Shapely**: vector data, geometry operations, spatial joins.
- **PyProj**: CRS transformation and geodesic calculations.
- **SciPy**: spatial indexes such as `cKDTree` for efficient point-to-point search.
- **NetworkX**: graph analysis and shortest paths.
- **OSMnx**: acquiring and preparing OpenStreetMap street networks where appropriate.
- **Rasterio**, **xarray**, or **rasterstats**: raster population and zonal workflows.
- **Pandas** and **NumPy**: tabular processing and indicator calculation.

Check library versions because spatial-join, nearest-join, and geometry APIs may differ.

### Inspect and prepare vector inputs

```python
import geopandas as gpd

origins = gpd.read_file("origins.gpkg")
hospitals = gpd.read_file("hospitals.gpkg")

assert origins.crs is not None, "Origins have no CRS."
assert hospitals.crs is not None, "Hospitals have no CRS."

print(origins.crs)
print(hospitals.crs)
print(origins.geometry.geom_type.value_counts(dropna=False))
print(hospitals.geometry.geom_type.value_counts(dropna=False))
```

Check for null or empty geometries, invalid geometries, duplicate records, missing population, and unexpected geometry types. Repair invalid geometries only when appropriate, and record any repair. Avoid discarding records without reporting their effect.

For planar distance calculations, transform both datasets into the same suitable **projected CRS with linear units**, usually metres:

```python
analysis_crs = origins.estimate_utm_crs()
origins_m = origins.to_crs(analysis_crs)
hospitals_m = hospitals.to_crs(analysis_crs)
```

`estimate_utm_crs()` is a convenience for geographically compact study areas, not a universal choice. Review the selected CRS, especially for large, multi-zone, or high-latitude studies. A CRS labelled as projected may use feet or another unit; verify units before applying thresholds.

### Nearest hospital using GeoPandas

If supported by the installed GeoPandas version, `sjoin_nearest` can return the nearest facility and its distance:

```python
nearest = gpd.sjoin_nearest(
    origins_m,
    hospitals_m[["hospital_id", "geometry"]],
    how="left",
    distance_col="distance_m",
)
```

Check whether ties are returned as multiple rows. If exactly one match is required, define a deterministic tie-breaking rule, such as selecting the lowest stable hospital ID after sorting. Confirm that the output distance is in the intended units.

For large point datasets, a spatial index or `scipy.spatial.cKDTree` can improve performance. A KD-tree over ordinary projected coordinates returns planar Euclidean distances; do not use it on longitude/latitude coordinates as if degrees were uniform distance units.

### Hospitals within a Euclidean threshold

With a projected CRS, GeoPandas versions supporting the `dwithin` spatial-join predicate can identify pairs within a threshold:

```python
threshold_m = 10_000

pairs = gpd.sjoin(
    origins_m[["origin_id", "geometry"]],
    hospitals_m[["hospital_id", "geometry"]],
    how="left",
    predicate="dwithin",
    distance=threshold_m,
)

counts = (
    pairs.dropna(subset=["hospital_id"])
         .groupby("origin_id")["hospital_id"]
         .nunique()
         .rename("hospital_count")
)

origins_m["hospital_count"] = (
    origins_m["origin_id"].map(counts).fillna(0).astype("int64")
)
```

Confirm that the installed GeoPandas and spatial-index backend support the predicate. Otherwise, use a spatial index to preselect candidates and calculate exact distances, or use an explicit distance matrix for appropriately sized datasets. Count unique facility IDs, not join rows, if duplicate records or multiple geometry components are possible.

For large origin and hospital datasets, avoid constructing a full \(N \times M\) distance matrix unless memory use is known to be acceptable. Process in batches, use spatial indexes, or use a network-routing workflow designed for many-to-many queries.

### Network travel costs

A typical network workflow is:

1. Obtain or build a network suitable for the selected mode.
2. Ensure the network covers origins, hospitals, and connecting routes.
3. Assign valid edge costs, such as distance or travel time.
4. Snap origin and hospital access points to network nodes or edges using a documented method.
5. Calculate shortest paths or a travel-time matrix.
6. Handle unsnapped points, disconnected components, and unreachable destinations explicitly.

For an undirected distance graph in NetworkX, a basic route calculation is:

```python
import networkx as nx

# G must contain an edge attribute named "travel_time_min".
travel_times = nx.single_source_dijkstra_path_length(
    G,
    source=origin_node,
    weight="travel_time_min",
)
```

This example calculates travel times from one origin to reachable graph nodes. For many origins and hospitals, use an approach that avoids repeating unnecessary graph searches. Validate that the chosen graph directionality and edge weights match the travel mode. A road network suitable for driving is not automatically suitable for walking or public transport.

If using OpenStreetMap or another volunteered or third-party network, record the extraction date, network filters, routing assumptions, and known completeness limitations.

### Capacity-sensitive access

For 2SFCA or related methods, construct origin–hospital pairs using the selected distance or travel-time catchment. Aggregate demand consistently and apply the method’s documented supply measure.

Check that:

- Supply and demand are measured for compatible service populations and time periods.
- The same population is not unintentionally counted multiple times.
- Facilities with missing or zero supply are treated according to an explicit rule.
- Each origin–hospital pair uses the intended travel cost.
- Catchment boundaries and distance-decay weights are applied consistently.

Use a service-specific demand population when possible. For example, a specialist service may require a relevant population group rather than total population.

## Assumptions to document

Every result should state, as applicable:

- What constitutes a hospital and whether facilities or campuses are deduplicated.
- The hospital location definition, such as entrance, address, or point-on-surface.
- The origin unit and representative-point method.
- Population source, year, and any population allocation method.
- Distance type: planar straight-line, geodesic, network distance, or modelled travel time.
- CRS, distance units, travel mode, and network source or date.
- Thresholds, catchment rules, and whether boundaries are inclusive.
- Supply and demand variables for capacity-based methods.
- Handling of missing data, unreachable origins, zero supply, ties, and out-of-area facilities.
- Any weighting, decay, or interpolation method.
- Geographic boundaries and whether facilities outside the study area were included.

Include nearby hospitals outside an administrative study boundary when they could plausibly serve its population, unless the study explicitly measures access only to in-boundary facilities. If out-of-boundary facilities are excluded, describe the resulting edge effect.

## Common errors and how to avoid them

- **Measuring in degrees:** Transform to a suitable projected CRS or use a geodesic method.
- **Assuming CRS units are metres:** Inspect the CRS and verify its units before choosing a threshold.
- **Treating straight-line distance as travel time:** Name the measure accurately and explain the limitation.
- **Using administrative centroids without review:** Check whether representative points lie in populated and accessible locations.
- **Counting duplicate facilities:** Deduplicate according to the hospital definition and count unique IDs.
- **Using a facility centroid as an entrance:** Recognize that a misplaced point can alter short-distance results and network snapping.
- **Ignoring ties in nearest-facility results:** Define a tie policy or retain all equal-distance matches.
- **Treating no match as zero distance:** Use a missing value or a separate unreachable flag for undefined nearest distance.
- **Silently dropping missing populations or geometries:** Quantify exclusions and report how they affect coverage and summaries.
- **Using only hospitals inside the study boundary:** Consider cross-boundary access and edge effects.
- **Assuming all hospitals have equal capacity:** Use a documented capacity measure or clearly label a facility-count indicator.
- **Mixing data years or definitions:** Check temporal consistency and describe unavoidable differences.
- **Calculating large all-pairs matrices without memory planning:** Use spatial indexes, batching, or appropriate routing tools.
- **Ignoring barriers and network disconnections:** Check connectivity, snapping distances, and unreachable origins.
- **Applying a threshold without justification:** Explain its basis and test sensitivity where feasible.
- **Interpreting an accessibility score as a health outcome:** These indicators describe modelled spatial access, not service quality, utilization, or health impact.

## Expected outcomes

Depending on the chosen method, typical outputs include:

- A nearest hospital ID and distance or travel time for each origin.
- A count of hospitals within one or more specified thresholds.
- A binary or continuous coverage flag for each origin.
- Population-weighted summaries such as the share of residents within a threshold.
- A capacity-sensitive accessibility score for each origin.
- A map or table showing spatial patterns and, where relevant, data-quality flags.

Preserve the origin identifier and indicator definition in the output. Use clear field names that encode the method or threshold, such as `nearest_dist_m` or `hosp_count_10km_euclid`. Avoid ambiguous names such as `access` unless the methodology is recorded elsewhere.

## Verification and quality assurance

### Input checks

- Confirm all inputs have a known CRS and geometries of expected types.
- Inspect null, empty, invalid, and duplicate records.
- Check that hospital locations fall in plausible places and that origins are represented appropriately.
- Compare input counts with source documentation where available.
- Verify that population and supply values are numeric, nonnegative where appropriate, and in the expected units.

### Calculation checks

- Verify all distances are nonnegative and expressed in the documented units.
- Confirm every matched nearest distance is no greater than the distance to any other eligible hospital in a test sample.
- Check that within-threshold counts are nonnegative integers.
- Confirm counts do not decrease when the threshold increases.
- Confirm coverage is between zero and one (or zero and 100 percent) and does not decrease as the threshold increases.
- Check that the nearest distance is missing or flagged—not zero—when no eligible hospital is reachable.
- For network methods, inspect a sample of routes on a map and compare selected travel costs with plausible route calculations.
- For 2SFCA, inspect demand denominators and supply-to-demand ratios; identify facilities with zero or unexpectedly small catchment demand.

### Independent and sensitivity checks

- Manually calculate distances or routes for a small set of origins.
- Compare Euclidean and network results to identify areas where route detours or barriers matter.
- Compare results using plausible alternative thresholds, origin representations, or facility definitions.
- Review maps of origins, hospitals, nearest links, and unreachable areas for spatial artifacts.
- Compare summary statistics with a trusted source or a separately implemented calculation where possible.

### Reproducibility checks

- Save the input data references, analysis date, CRS, parameters, and software versions.
- Keep intermediate tables or sufficient metadata to reproduce the result.
- Record exclusions, geometry repairs, facility deduplication rules, and network preparation steps.
- Make the final output’s units and meaning understandable without relying on undocumented code.

## Interpretation guidance

Describe findings in terms of the defined model—for example, “the estimated share of population within a 30-minute driving route of a general hospital”—rather than making broader claims about healthcare availability. Results are conditional on facility definitions, data completeness, origin representation, travel assumptions, and chosen thresholds. Use sensitivity analysis and local context when those choices could materially change conclusions.