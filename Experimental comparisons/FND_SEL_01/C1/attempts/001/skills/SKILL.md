# Skill: Hospital Proximity Indicators with Python GIS

## Purpose

Use this skill to design, calculate, interpret, and validate geographic indicators of proximity to hospitals using Python GIS tools. It applies to point- and area-based population data and to straight-line, geodesic, or transport-network measures.

The central rule is to match the indicator to the question:

- **“How far is the nearest hospital?”** → nearest-facility distance or travel time.
- **“How many hospitals are nearby?”** → facility count within a defined threshold.
- **“What share of people can reach a hospital?”** → population coverage within a distance or travel-time threshold.
- **“How much hospital capacity is available relative to need?”** → capacity-weighted accessibility, such as a gravity measure or 2SFCA.

Do not describe straight-line distance as travel time or as a complete measure of access.

---

## 1. Define the measure before processing data

Before calculating an indicator, establish and document:

1. **Population or origin unit**
   - Individual addresses, population-weighted points, census centroids, grid cells, or administrative areas.
   - Whether the result represents people, households, or geographic units.

2. **Hospital definition**
   - Which facility types qualify: acute-care hospitals, emergency departments, specialty hospitals, or another defined set.
   - Whether facilities must be active and accepting patients.
   - Whether branches, campuses, or multiple entrances represent separate destinations.
   - Which facility attributes indicate supply: beds, staffed beds, services, capacity, or simply facility presence.

3. **Distance or cost**
   - Euclidean (straight-line) distance.
   - Geodesic distance on the Earth’s surface.
   - Network distance or travel time by a specified mode, such as walking or driving.

4. **Thresholds and population**
   - Thresholds such as 5 km, 10 km, or 30 minutes must be justified and reported.
   - Identify the population denominator, reference year, and any exclusions.
   - Decide how to treat origins with missing population or no reachable facilities.

5. **Geographic scope**
   - Include facilities beyond the study boundary when they could serve the study population.
   - Ensure the facility search area is large enough to avoid artificially increasing distances near the boundary.

---

## 2. Choose an appropriate indicator

### Nearest-facility distance

For origin \(i\), with location \(x_i\) and facility locations \(h_j\):

\[
d_i = \min_j d(x_i, h_j)
\]

Use this for a simple proximity measure. Report the distance method and units. This measure does not account for facility capacity, quality, congestion, eligibility, or service availability.

If no qualifying facility exists, represent the distance as **missing or infinite according to the analysis design**, not as zero. Keep a separate indicator for whether any facility was found.

### Facility count within a threshold

\[
C_i(r) = \sum_j I[d(x_i,h_j) \le r]
\]

Use this to measure the number of facilities within a defined distance or travel-time threshold. A count treats every facility equally unless explicitly weighted. Do not interpret the count as capacity or adequacy.

### Population coverage

For population \(P_i\) at origin \(i\), a threshold-based coverage proportion can be calculated as:

\[
\text{Coverage}(r) =
\frac{\sum_i P_i I[d_i \le r]}
{\sum_i P_i}
\]

Use population weights when the intended result is the share of people covered. A share of geographic units covered is a different indicator and can produce a different result.

### Capacity-weighted gravity accessibility

One common form is:

\[
A_i = \sum_j S_j f(c_{ij})
\]

where \(S_j\) is facility supply, \(c_{ij}\) is distance or travel time, and \(f\) is a documented decay function, such as a threshold, inverse-distance, or exponential decay function.

Use a gravity measure when proximity and facility supply both matter. Explain the supply units, decay function, and parameters; results are not comparable across different specifications without care.

### Two-Step Floating Catchment Area (2SFCA)

A basic 2SFCA implementation has two steps:

\[
R_j =
\frac{S_j}
{\sum_{i: c_{ij} \le t} P_i}
\]

\[
A_i =
\sum_{j: c_{ij} \le t} R_j
\]

Here, \(S_j\) is facility supply, \(P_i\) is population, and \(t\) is the catchment threshold. Enhanced versions apply distance-decay weights in one or both steps.

Use 2SFCA when the analysis needs to account for both facility supply and competing population demand. Define the catchment, weighting scheme, supply measure, and handling of zero-demand catchments. Do not present a 2SFCA score as a direct count of beds, patients served, or probability of receiving care.

---

## 3. Select the distance method

### Euclidean distance

Use projected planar distance for local or regional analysis when straight-line proximity is a reasonable approximation. It is fast and reproducible, but ignores roads, rivers, terrain, borders, and transport barriers.

### Geodesic distance

Use geodesic distance when locations span a large area, cross projection zones, or require distances on the Earth’s surface. Use a geodesic-capable method and report the ellipsoid or CRS assumptions when relevant.

### Network distance and travel time

Use a transport network when the question concerns realistic routes or travel times. Specify:

- Network source, date, and geographic coverage.
- Travel mode and permitted links.
- One-way rules, access restrictions, barriers, and turn restrictions where supported.
- Routing cost: length, time, or another impedance.
- Speed assumptions and departure-time assumptions, if applicable.
- How origins and facilities are snapped to the network.

Euclidean distance is often useful as a lower-bound or screening measure, but it should not be labeled as network access. A routed distance or travel time may be unavailable if an origin or facility cannot be connected to the network; record these cases rather than silently dropping them.

---

## 4. Prepare and inspect data

### Required data

Typical inputs include:

- Origin geometries, such as population points, grid cells, or polygons.
- Population counts or other demand values, if computing population-weighted indicators.
- Hospital locations and a facility identifier.
- Optional hospital supply attributes.
- A suitable CRS or network dataset.

### Data checks

Before calculating indicators:

- Confirm that geometries are non-empty and of the expected type.
- Check for invalid geometries where polygon operations are needed.
- Remove or resolve duplicate hospital records, including duplicate campuses or branches.
- Confirm that facility locations represent meaningful access points. A hospital parcel centroid may be far from the usable entrance.
- Check that population values are non-negative and identify missing or suppressed values.
- Confirm that the input date, population year, facility scope, and geographic coverage are suitable for the intended comparison.

Use a consistent facility definition across the study. If a facility’s location or status is uncertain, record the issue and apply an explicit inclusion rule.

---

## 5. CRS and units

Planar distance calculations require an appropriate projected CRS. Reproject **both** origins and facilities into the same CRS before using planar distance operations.

- Prefer a local projected CRS with metre units for local or regional work.
- Do not assume that a CRS with projected coordinates uses metres; some use feet.
- Do not calculate planar distances directly in longitude and latitude.
- For broad or multi-zone study areas, assess distortion or use geodesic or network methods.
- Preserve or record the source CRS and analysis CRS.

GeoPandas generally warns when a distance operation is performed in a geographic CRS. Treat that warning as a reason to reassess the method, not as harmless noise.

---

## 6. Python implementation guidance

Common tools include:

- **GeoPandas** for reading, reprojecting, joining, and managing vector data.
- **Shapely** for geometry operations.
- **SciPy** (`cKDTree`) for efficient point-based nearest-neighbour or radius queries.
- **NetworkX** or **OSMnx** for suitable network analyses.
- A routing service or dedicated routing engine when a validated road or transit travel-time network is required.

### Nearest hospital using GeoPandas

The example below assumes point geometries, a suitable **metre-based projected CRS**, and a unique `hospital_id`. It returns one nearest facility per origin. Equidistant ties are resolved deterministically by the string representation of the facility ID; preserve all tied facilities instead if ties are analytically important.

```python
import geopandas as gpd

def nearest_hospital(origins, hospitals, analysis_crs):
    """
    Return one nearest hospital per origin using planar distance.

    Inputs:
      origins: GeoDataFrame with point geometries
      hospitals: GeoDataFrame with point geometries and hospital_id
      analysis_crs: appropriate projected CRS whose units are metres

    Output:
      GeoDataFrame in analysis_crs with nearest hospital_id and dist_m.
    """
    if origins.crs is None or hospitals.crs is None:
        raise ValueError("Both input GeoDataFrames must have a CRS.")
    if not analysis_crs:
        raise ValueError("Specify an appropriate projected analysis CRS.")
    if hospitals.empty:
        result = origins.to_crs(analysis_crs).copy()
        result["hospital_id"] = None
        result["dist_m"] = float("nan")
        return result

    if "hospital_id" not in hospitals.columns:
        raise ValueError("hospitals must contain a hospital_id column.")
    if hospitals["hospital_id"].isna().any():
        raise ValueError("hospital_id must be populated for every hospital.")

    o = origins.to_crs(analysis_crs).copy().reset_index(drop=True)
    h = hospitals.to_crs(analysis_crs).copy().reset_index(drop=True)

    if o.geometry.is_empty.any() or h.geometry.is_empty.any():
        raise ValueError("Resolve empty geometries before calculating distances.")
    if not o.geometry.geom_type.eq("Point").all():
        raise ValueError("This example requires point origins.")
    if not h.geometry.geom_type.eq("Point").all():
        raise ValueError("This example requires point hospitals.")

    o["_origin_id"] = range(len(o))

    joined = gpd.sjoin_nearest(
        o,
        h[["hospital_id", "geometry"]],
        how="left",
        distance_col="dist_m",
    )

    # sjoin_nearest may return multiple rows for equidistant facilities.
    joined["_facility_tie_key"] = joined["hospital_id"].astype(str)
    joined = (
        joined.sort_values(
            ["_origin_id", "dist_m", "_facility_tie_key"],
            kind="stable",
            na_position="last",
        )
        .drop_duplicates("_origin_id")
        .drop(columns=["_facility_tie_key", "index_right"], errors="ignore")
    )

    return joined.drop(columns=["_origin_id"])
```

Check that `analysis_crs` is appropriate for the study area and uses metres before treating `dist_m` as metres. The function intentionally returns a missing distance when there are no hospital records; it does not infer that an origin is zero distance away.

### Count hospitals within a radius for point data

For large point datasets, a spatial tree can make radius queries efficient. The coordinates must already be in a suitable metre-based projected CRS.

```python
import numpy as np
from scipy.spatial import cKDTree

def count_hospitals_within_radius(origin_points, hospital_points, radius_m):
    """
    Return the number of hospital points within radius_m of each origin point.

    Inputs must be arrays of projected x, y coordinates in metres.
    """
    origins = np.asarray(origin_points, dtype=float)
    hospitals = np.asarray(hospital_points, dtype=float)

    if origins.ndim != 2 or origins.shape[1] != 2:
        raise ValueError("origin_points must have shape (n, 2).")
    if hospitals.ndim != 2 or hospitals.shape[1] != 2:
        raise ValueError("hospital_points must have shape (m, 2).")
    if radius_m < 0:
        raise ValueError("radius_m must be non-negative.")
    if not np.isfinite(origins).all() or not np.isfinite(hospitals).all():
        raise ValueError("Coordinates must be finite.")

    if len(hospitals) == 0:
        return np.zeros(len(origins), dtype=int)

    tree = cKDTree(hospitals)
    return np.array(
        [len(indices) for indices in tree.query_ball_point(origins, radius_m)],
        dtype=int,
    )
```

For polygon origins, do not treat a polygon centroid as a population location without justification. If the goal is population access, use population-weighted points, finer-resolution population data, or a documented method for estimating access across the polygon.

### Network-based measures

For network analysis, conceptually:

1. Build or load a routable network appropriate to the study area and mode.
2. Validate network connectivity and access attributes.
3. Snap origins and hospitals to valid network nodes or edges within an explicit tolerance.
4. Compute shortest-path distance or travel time using the intended impedance.
5. Record unmatched or unreachable locations.
6. Apply catchment thresholds and aggregate the results.

Do not substitute straight-line distance between snapped points for a network route. If using an external routing API, record its network version, mode, service limits, and routing assumptions, and account for rate limits and reproducibility.

---

## 7. Area-based origins and population weighting

A polygon’s centroid may lie outside the polygon or in a location where few or no people live. Using centroids can distort both distance and coverage estimates, especially for large or irregular areas.

Preferred approaches, depending on data availability:

1. Use residential address points or population-weighted points.
2. Use fine-resolution population grids.
3. Calculate access from multiple representative points per area and weight them by population.
4. Use a documented areal method when finer data are unavailable.

For population coverage, aggregate population—not the number of polygons—unless the stated indicator is specifically the share of areas covered. Avoid assigning all population in a large polygon to a single centroid when that assumption could change the result.

When population grids and administrative areas have different boundaries, document how population is assigned or allocated. Do not silently prorate population by area unless uniform population density is a defensible assumption.

---

## 8. Interpretation and expected outputs

A typical output is one record per origin, with fields such as:

- Origin identifier.
- Population value and population year, if relevant.
- Nearest hospital identifier.
- Nearest-facility distance or travel time and units.
- Facility count within each specified threshold.
- Indicator for no facility found or no network route.
- Optional accessibility score and its definition.
- Analysis method, threshold, CRS, and data-version metadata.

Expected patterns are not proof of correctness, but can help diagnose results:

- Nearest distances should be non-negative.
- A radius count should generally be non-decreasing as the radius increases.
- Under the same locations and metric, nearest distance should be no greater than distance to any particular hospital.
- Population coverage should be between 0 and 1, or 0% and 100%.
- A broader set of qualifying facilities should not increase nearest distance or reduce a simple within-threshold count.
- Network travel time and distance may differ substantially from straight-line measures, particularly where barriers or sparse networks exist.

Interpret values in the context of the selected method. A small Euclidean distance does not guarantee a short route, affordable care, available appointments, or clinical suitability.

---

## 9. Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Measuring in longitude/latitude with planar operations | Units are angular and distances are distorted | Reproject appropriately or use geodesic methods |
| Mixing CRS between layers | Produces invalid matches or distances | Reproject both layers to the same analysis CRS |
| Assuming projected units are metres | Distance values may actually be feet or another unit | Inspect CRS units and convert explicitly |
| Using polygon centroids as if they were population locations | Can misrepresent where residents live | Use population-weighted or finer-resolution origins |
| Clipping hospitals exactly to the study boundary | Excludes nearby facilities serving boundary populations | Include a justified external search area |
| Counting duplicate facility records | Inflates counts and may distort nearest-facility results | Deduplicate using facility identifiers and a documented rule |
| Treating every hospital as equivalent | Ignores capacity and service differences | Use an appropriate supply attribute or state the limitation |
| Calling Euclidean distance “travel time” | Misstates the meaning of the measure | Use a routed network and specify the mode |
| Treating missing results as zero | Confuses missingness with no access or zero distance | Keep missing, no-facility, and zero-distance cases distinct |
| Dropping origins that cannot be routed | Can bias coverage toward well-connected locations | Report unmatched or unreachable origins and their population |
| Comparing scores built with different thresholds or decay functions | Differences may reflect specifications rather than access | Standardize methods and report parameters |
| Using area shares as population coverage | Gives equal weight to areas regardless of population | Weight by population when estimating people’s coverage |

---

## 10. Verification and quality assurance

### Data and CRS checks

- Confirm all input layers have known CRSs.
- Check the analysis CRS is appropriate for the study extent and unit.
- Check for empty, invalid, or unexpected geometry types.
- Confirm hospital IDs are complete and duplicates are resolved.
- Summarize missing, zero, negative, and extreme population or supply values.
- Confirm facility counts and population totals before and after filtering.

### Result checks

- Verify all calculated distances are non-negative and in documented units.
- Inspect minimum, median, maximum, and selected quantiles.
- Map origins, facilities, and results, looking for clusters, outliers, gaps, and boundary artefacts.
- Confirm that unmatched and unreachable records are counted and explained.
- For threshold counts, verify that counts do not fall as thresholds increase.
- For coverage, recalculate the numerator and denominator independently and confirm the result is within the valid range.
- Confirm that capacity-weighted measures use the intended supply and population fields and that zero-denominator cases are handled explicitly.

### Independent checks and tests

- Manually calculate distances for a small set of known origin–facility pairs.
- Test a synthetic case with known distances and expected nearest facilities.
- Compare selected planar distances with geodesic distances for the study area to assess distortion.
- For network work, inspect routes and snapping locations for representative origins, including boundary and difficult-to-connect cases.
- Recalculate a sample using an independent method or library where practical.
- Check that results change as expected when a known facility or origin is added, removed, or moved.

Store method parameters, CRS, input versions, filtering rules, code version, and execution date with the outputs. A reproducible indicator should be possible to recalculate from the documented inputs and choices.

---

## 11. Reporting checklist

When publishing or delivering results, state:

- The hospital definition and facility inclusion rules.
- The origin unit and population source, including its year.
- The distance method, CRS or network source, units, mode, and assumptions.
- Thresholds, decay functions, supply measures, and aggregation methods.
- How missing, unreachable, boundary, and duplicate records were handled.
- Whether the result represents people, households, facilities, or geographic units.
- Important limitations, especially that proximity alone does not measure clinical availability, quality, affordability, or realized use.