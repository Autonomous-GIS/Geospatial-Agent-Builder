# Hospital Proximity Indicators in Python GIS

## Purpose

Use this skill to design, calculate, validate, and explain indicators describing how close people or places are to hospitals. It covers straight-line proximity, road-network travel access, threshold-based coverage, and capacity-aware accessibility.

The appropriate method depends on the question. A straight-line distance is not a travel time; being near a hospital does not necessarily mean that it is open, reachable, or able to provide the relevant service.

## When to use this skill

Apply it when asked to:

- Find the nearest hospital to each population location.
- Measure distance or travel time to a hospital.
- Estimate the population within a distance or travel-time threshold.
- Compare hospital access across areas or population groups.
- Account for hospital capacity or competition for services.
- Build reproducible indicators from point, polygon, network, or gridded data.

Do not select a method solely because it is easy to compute. First identify the intended interpretation of “access,” the eligible hospital types, the population or origin units, and the relevant mode of travel.

---

## Core concepts

### Proximity is not the same as access

Proximity measures physical closeness. Access may also depend on:

- Road and pedestrian networks, water crossings, terrain, and barriers.
- Travel mode, speed, directionality, congestion, and time of day.
- Facility hours, services, capacity, and eligibility.
- Transport availability, affordability, and other non-spatial barriers.

Name the indicator precisely. For example, use **straight-line distance to the nearest mapped hospital**, not “hospital access,” unless the method supports that broader claim.

### Define the analysis before calculating

Document:

1. **Origin units:** population-grid cells, settlements, census areas, addresses, or another set of locations.
2. **Population measure:** total residents, age-specific population, or another relevant group.
3. **Destination definition:** hospitals included, exclusions, services, and operational status.
4. **Impedance:** straight-line distance, network distance, or travel time.
5. **Thresholds:** such as distance or minutes, with a rationale and citation where applicable.
6. **Aggregation:** individual origin, administrative area, or population-weighted summary.
7. **Time and provenance:** data dates, sources, processing choices, and known limitations.

Thresholds and facility eligibility are study decisions, not universal constants.

### Keep distance, travel time, and capacity distinct

- **Nearest distance:** distance from an origin to its nearest eligible hospital.
- **Nearest travel time:** modeled time along a specified network and mode.
- **Coverage:** population or origins within a defined distance or travel-time threshold.
- **Capacity-aware accessibility:** a measure that accounts for facility supply and population demand, such as a two-step floating catchment area (2SFCA) measure.

Report units and interpretation with every indicator.

---

## Method selection

| Question | Suitable method | Main limitation |
|---|---|---|
| How far is each origin from the nearest hospital as the crow flies? | Projected Euclidean nearest distance | Ignores networks and barriers |
| How far is the nearest hospital along mapped roads? | Shortest-path network distance | Requires a suitable connected network |
| How long might travel take? | Network travel-time routing | Depends on mode, speed, access restrictions, and time assumptions |
| What share of people is within a threshold? | Population-weighted threshold coverage | Threshold can conceal variation within and beyond it |
| How well does supply serve demand? | 2SFCA or enhanced 2SFCA | Sensitive to catchments, decay weights, and supply/demand definitions |

Use more than one measure when a single measure could mislead. For example, report both nearest distance and population-weighted coverage, or compare straight-line and network results as a sensitivity check.

---

## Inputs and data requirements

### Origins

Typical origin data include:

- Point locations with a population attribute.
- Population-grid cells represented by centroids or another documented representative point.
- Census polygons with a population attribute.

For polygon origins, a centroid may fall outside a concave polygon or across a barrier. Consider a population-weighted centroid or disaggregated population grid when available. A geometric centroid is a computational representative point, not necessarily where residents live.

### Hospitals

At minimum, retain:

- A stable facility identifier.
- Point geometry.
- Facility name and type, if available.
- Operational status and reference date.
- Relevant services or capacity, if the analysis uses them.
- Data source and any cleaning decisions.

Use actual entrances or network-access points where available. A point representing a large hospital campus may not correspond to a reachable entrance. Deduplicate records only after checking whether they represent duplicate records, separate campuses, or distinct service locations.

### Coordinate reference systems

- Inspect and verify the source CRS for every dataset.
- Do not assign a CRS with `set_crs` unless the coordinates’ CRS is known. Use `to_crs` to transform coordinates.
- Do not calculate ordinary planar distances directly in longitude/latitude degrees.
- For local or regional analysis, use an appropriate projected CRS with distance units in metres or feet.
- For large, multi-zone, or global analyses, use geodesic methods or an appropriate strategy that accounts for projection distortion.
- Record the output units and CRS.

---

## Python workflow

Common tools include:

- `geopandas` for vector data and spatial joins.
- `shapely` for geometry operations.
- `pyproj` for CRS transformations and geodesic calculations.
- `networkx` and a network-data source such as OSMnx for routing.
- `numpy` and `pandas` for indicator calculations.
- `rasterio` or `xarray` for gridded data.

### 1. Inspect and prepare data

```python
import geopandas as gpd

origins = gpd.read_file("origins.gpkg")
hospitals = gpd.read_file("hospitals.gpkg")

assert origins.crs is not None, "Origins CRS is missing."
assert hospitals.crs is not None, "Hospitals CRS is missing."
assert "population" in origins.columns
assert origins.geometry.notna().all()
assert hospitals.geometry.notna().all()

# Apply the study's documented eligibility criteria.
eligible = hospitals.loc[
    hospitals["status"].eq("operational")
].copy()

# Choose an appropriate local projected CRS for the study area.
metric_crs = "EPSG:XXXX"  # Replace with a suitable, documented CRS.

origins_m = origins.to_crs(metric_crs)
hospitals_m = eligible.to_crs(metric_crs)
```

Do not use the example placeholder CRS. Choose and document a projection appropriate to the study extent and intended accuracy. Check that population values are numeric, nonnegative where appropriate, and associated with the correct origins.

### 2. Calculate nearest straight-line distance

```python
# Use a stable facility identifier if available.
if "hospital_id" not in hospitals_m.columns:
    hospitals_m = hospitals_m.reset_index(names="hospital_id")

nearest = gpd.sjoin_nearest(
    origins_m,
    hospitals_m[["hospital_id", "geometry"]],
    how="left",
    distance_col="nearest_distance_m",
)

# Equidistant facilities can produce more than one joined row.
# Resolve ties explicitly if one row per origin is required.
nearest = (
    nearest.sort_values(["nearest_distance_m", "hospital_id"])
           .drop_duplicates(subset=origins_m.index.name or "index", keep="first")
)
```

Depending on the input index, preserving an explicit origin ID before the join is safer than relying on the index:

```python
origins_m = origins_m.reset_index(drop=True)
origins_m["origin_id"] = origins_m.index

nearest = gpd.sjoin_nearest(
    origins_m,
    hospitals_m[["hospital_id", "geometry"]],
    how="left",
    distance_col="nearest_distance_m",
)

nearest = (
    nearest.sort_values(["nearest_distance_m", "hospital_id"])
           .drop_duplicates("origin_id")
)
```

The result is a **planar straight-line distance** in the units of the projected CRS. A `left` join retains origins when no destination is matched; check for null distances and distinguish “no eligible hospital found” from zero distance.

Use `max_distance` only when it matches the analysis question. A search limit can create unmatched origins; it does not mean their true nearest hospital is infinitely far away.

### 3. Calculate threshold coverage

For origin-level distance `nearest_distance_m` and population `population`, a population-weighted coverage percentage is:

```python
threshold_m = 20_000  # Example only; choose and justify for the study.

within = nearest["nearest_distance_m"].le(threshold_m)

population_total = nearest["population"].sum()
population_within = nearest.loc[within, "population"].sum()

coverage_pct = (
    100 * population_within / population_total
    if population_total > 0
    else float("nan")
)
```

This estimates the share of population assigned to origins within the threshold. It does **not** estimate the exact share of residents inside the threshold when origins are large polygons or coarse grid cells. Consider finer population data or a documented within-cell allocation method when that distinction matters.

For area-level summaries, aggregate numerator and denominator first, then divide:

```python
area_summary = (
    nearest.groupby("area_id", dropna=False)
    .apply(
        lambda df: df.loc[df["nearest_distance_m"].le(threshold_m), "population"].sum()
        / df["population"].sum()
        if df["population"].sum() > 0 else float("nan")
    )
    .rename("population_share_within_threshold")
    .reset_index()
)
```

Avoid taking an unweighted mean of origin-level percentages when the requested statistic is a population share.

---

## Network distance and travel time

Use network routing when the question concerns realistic movement along roads, paths, or another transport network.

### Implementation outline

1. Select the travel mode and network type: driving, walking, cycling, public transit, or another mode.
2. Obtain a network covering all origins, destinations, and plausible routes between them.
3. Verify edge directionality, access restrictions, connectivity, and relevant barriers.
4. Add an appropriate edge cost:
   - Length for network distance.
   - Travel time derived from speed and length for a simplified time model.
   - A routing-engine cost for mode-specific or time-dependent travel where available.
5. Snap origins and hospital access points to valid network nodes or edges.
6. Route from origins to eligible destinations and retain the minimum cost.
7. Record how disconnected origins, inaccessible facilities, and ties are handled.

A nearest network node is not necessarily the nearest hospital entrance. Snapping errors can produce large errors near rivers, divided roads, campuses, or disconnected networks. Where accuracy matters, use network-edge snapping and access points that reflect actual entry locations.

For repeated origin-to-facility calculations, use a routing engine or a carefully designed shortest-path workflow rather than recomputing full paths unnecessarily. For a small analysis, NetworkX shortest-path algorithms can be adequate; for large networks, use a scalable routing service, graph engine, or precomputed travel-time matrix.

### Travel-time assumptions

If travel time is estimated from edge lengths and speeds, document:

- Speed source and whether values vary by road class.
- Whether speeds are assumed or observed.
- Mode-specific restrictions and turn costs.
- Whether traffic, time of day, and one-way streets are represented.
- Whether access and egress time are included.
- Whether the measure is travel time only or door-to-door time.

Do not describe a simple length/speed estimate as observed travel time.

---

## Capacity-aware accessibility: 2SFCA

Use a 2SFCA-family measure when the goal is to account for both service supply and competing demand, not merely proximity.

A basic 2SFCA method has two steps:

1. For each hospital \(j\), calculate a supply-to-demand ratio within its catchment:

\[
R_j = \frac{S_j}{\sum_{k: d_{kj} \leq d_0} P_k}
\]

2. For each origin \(i\), sum the ratios of hospitals within its catchment:

\[
A_i = \sum_{j: d_{ij} \leq d_0} R_j
\]

Where:

- \(S_j\) is a documented measure of supply, such as beds or relevant service capacity.
- \(P_k\) is the demand population at origin \(k\).
- \(d_{ij}\) is distance or travel time from origin \(i\) to hospital \(j\).
- \(d_0\) is the catchment threshold.
- \(A_i\) is a relative accessibility score, not a guarantee of available care.

Enhanced versions may apply distance-decay weights, multiple catchments, or mode-specific travel costs. Explain the formula, catchment, supply measure, and interpretation. Do not mix incompatible supply measures or population denominators. A beds-per-person ratio is not directly comparable to a clinician-per-person ratio without clear interpretation.

A generic implementation should use a distance/time matrix between origins and facilities, apply the chosen catchment and weights, aggregate demand around each facility, and then aggregate facility ratios around each origin. For large matrices, use sparse or spatially indexed operations rather than constructing an unnecessarily dense all-pairs matrix.

---

## Expected outputs

Produce outputs with clear, stable identifiers and explicit units. Typical fields include:

- `origin_id`
- `nearest_hospital_id`
- `nearest_distance_m` or `nearest_time_min`
- `population`
- `within_threshold` or `threshold_name`
- `area_id`, where applicable
- Capacity-aware accessibility score, if calculated

Recommended deliverables:

- A GeoPackage or other spatial output retaining the origin geometry.
- A summary table at the requested reporting level.
- A methods note covering data dates, eligibility, CRS, impedance, thresholds, and limitations.
- A map or chart that distinguishes missing results from zero values.

Keep raw measures when practical; do not replace distances with categories without retaining or documenting the underlying values.

---

## Assumptions and limitations to state

- Hospital records and operational status are sufficiently current and complete.
- Facility points represent locations relevant to access; campus points may not represent entrances.
- The population measure matches the question and reference year.
- Origin locations reasonably represent where the population lives.
- The selected CRS or geodesic method is suitable for the study extent.
- Straight-line measures ignore barriers; network measures are only as good as the network and routing assumptions.
- A threshold is an analytical choice and should not be treated as a universal standard.
- Proximity or modelled accessibility does not establish service availability, affordability, quality, or patient eligibility.
- Aggregate results may conceal within-area variation and can be affected by the choice of origin boundaries or resolution.

---

## Common errors and how to avoid them

### Measuring degrees as metres

**Error:** Calculating planar distances from longitude/latitude coordinates.

**Prevention:** Reproject to an appropriate metric CRS, or use a geodesic method. Check the resulting units.

### Confusing CRS assignment and transformation

**Error:** Using `set_crs` to “convert” coordinates.

**Prevention:** Use `set_crs` only to declare a known source CRS; use `to_crs` to transform coordinates.

### Including ineligible or duplicate facilities

**Error:** Counting closed facilities, non-hospital clinics, or duplicate records as separate destinations.

**Prevention:** Define destination eligibility, inspect duplicates, and preserve the facility identifier and cleaning rules.

### Treating straight-line distance as travel time

**Error:** Interpreting Euclidean proximity as realistic journey time.

**Prevention:** Label the measure accurately. Use an appropriate network and mode when travel is the intended concept.

### Using unsuitable origins

**Error:** Treating a large administrative polygon’s centroid as the location of all residents.

**Prevention:** Prefer population grids or finer origins; use population-weighted representatives when justified; report limitations.

### Losing origins during joins

**Error:** Using an inner join or a distance cutoff that silently drops unmatched origins.

**Prevention:** Use a left join where appropriate, inspect null results, and report unmatched counts.

### Mishandling ties or duplicate output rows

**Error:** Assuming one nearest facility always exists or accepting multiple tied join rows unintentionally.

**Prevention:** Check origin counts before and after joining. Define whether to retain all tied destinations or select one deterministically.

### Averaging percentages incorrectly

**Error:** Taking the mean of origin-level percentages to represent a population share.

**Prevention:** Sum covered population and divide by total population at the reporting level.

### Overstating precision

**Error:** Reporting highly precise distances or times from coarse, uncertain inputs.

**Prevention:** Match rounding and language to source accuracy. Document model assumptions and uncertainty.

---

## Verification and quality assurance

Run checks before interpreting or publishing results.

### Data checks

- Confirm CRS values and coordinate plausibility.
- Check for empty, invalid, or null geometries.
- Check for duplicate facility IDs and unexpected facility types.
- Check population values for nulls, nonnumeric values, negatives, and implausible totals.
- Record the number of origins and eligible facilities before and after filtering.

### Result checks

- Confirm the output has the expected number of unique origins.
- Confirm distances are nonnegative and in the expected units.
- Confirm nearest facilities are eligible and distance values are finite where a match exists.
- Inspect unmatched origins and determine whether they are outside the search extent, disconnected, or missing valid destinations.
- Confirm threshold coverage lies between 0% and 100%, with a positive, documented denominator.
- For a sequence of increasing thresholds, population coverage should not decrease.
- For multiple nearest-distance thresholds, the number of origins within threshold should not decrease as the threshold grows.
- Check 2SFCA supply and demand totals, catchment membership, and score behavior under known test cases.

### Spatial checks

- Map origins, hospitals, and the resulting indicator.
- Inspect a sample of origins against their assigned nearest facilities.
- Investigate unexpected long distances, clusters of zero distances, sharp boundary effects, and isolated areas.
- For network routing, map snapped points and routes for representative and problematic locations.
- Compare results with an independent method or a small manually checked sample.

### Sensitivity checks

Where appropriate, compare results using:

- Alternative justified thresholds.
- Straight-line versus network impedance.
- Different representative-point methods or population resolutions.
- Alternative facility eligibility or capacity definitions.
- Different travel speeds, modes, or routing assumptions.

Large changes across reasonable choices indicate that results depend on assumptions; report that uncertainty rather than presenting one specification as definitive.

---

## Reporting language

Prefer specific statements, such as:

> “The indicator is the population-weighted share of residents assigned to grid-cell origins whose projected straight-line distance to the nearest eligible operational hospital is at most the specified threshold.”

For network results, name the mode, network source, and travel-time assumptions. For 2SFCA results, explain the supply measure, demand population, impedance, catchment, weighting, and that the score represents relative modeled accessibility rather than guaranteed care availability.