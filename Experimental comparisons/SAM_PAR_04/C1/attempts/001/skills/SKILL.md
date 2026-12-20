# Road Density Measurement in Python GIS

## Purpose

Use this skill to calculate, map, interpret, and validate road density from road centerlines and geographic areas using Python GIS tools.

Road density is usually the total length of road within an area divided by that area’s size:

\[
D_i = \frac{L_i}{A_i}
\]

where \(L_i\) is road length inside area \(i\), and \(A_i\) is the chosen area denominator.

The most common unit is **road kilometres per square kilometre** (`km/km²`). Always state which road classes, area denominator, date, and spatial method the result represents.

---

## Choose the right measure

“Road density” can refer to several different measures. Clarify the requested measure before processing.

| Measure | Definition | Typical use |
|---|---|---|
| **Length density** | Road length in an area ÷ area size | Comparing road provision across polygons or grid cells |
| **Road coverage** | Road surface area ÷ area size | Estimating land occupied by roads; requires road-width data or assumptions |
| **Intersection density** | Number of network junctions ÷ area size | Describing network connectivity; requires junction rules |
| **Raster line density / kernel density** | Smoothed road-length contribution around locations | Visualizing spatial concentration; depends strongly on bandwidth and cell size |

Do not use length density as a proxy for travel time, accessibility, capacity, or connectivity. Those require network-based measures and additional information.

---

## Core decisions and assumptions

Before calculating, determine and document:

1. **Road definition:** Which road types are included? Decide whether to include tracks, private roads, ramps, service roads, pedestrian paths, or ferry links.
2. **Data date and coverage:** A missing road is not the same as a road-free area. Confirm that the source is complete enough for the intended interpretation.
3. **Spatial units:** Use a suitable projected coordinate system with metre units for planar lengths and areas.
4. **Area denominator:** Decide whether density uses the full polygon, land area only, inhabited area, or another mask.
5. **Spatial resolution:** Polygon or grid size affects the resulting values. Report the chosen scale.
6. **Boundary rules:** Decide how roads lying exactly on shared polygon or cell boundaries are allocated.
7. **Overlapping areas:** Determine whether overlapping polygons should each receive the road length in their overlap. If not, resolve overlaps before aggregation.

A density is meaningful only in relation to these choices.

---

## Recommended workflow

1. Inspect the road and area datasets, their CRS, geometry types, attributes, and date.
2. Select and clean the road features.
3. Choose an appropriate projected CRS and reproject both datasets.
4. Validate polygon geometry and check for overlapping areas or gaps.
5. Intersect road centerlines with each analysis area.
6. Sum the length of the intersected line portions.
7. Divide by the selected area denominator.
8. Validate units, totals, maps, and representative individual areas.
9. Save the output with its CRS, method, units, and assumptions documented.

---

## Data preparation

### Inspect inputs

Check at minimum:

- Both datasets have a defined CRS.
- Roads contain line geometries; analysis areas contain polygon geometries.
- Road classes and identifiers are understood.
- There are no unexpected empty or invalid geometries.
- Road duplicates and overlapping road representations have been investigated.
- Area features do not overlap unintentionally.
- The analysis areas cover the intended study area.

A missing or incorrect source CRS must be corrected from reliable metadata before reprojecting. `set_crs()` assigns a CRS; it does **not** transform coordinates. Use `to_crs()` to transform coordinates.

### Select and clean roads

Filter the road layer to the classes appropriate for the analysis. Remove or resolve:

- Duplicate centerlines, including duplicate records with different IDs.
- Non-road features such as paths or ferry routes, unless explicitly included.
- Invalid or empty geometries.
- Road segments outside the intended study area.

Do not assume identical road IDs imply identical geometry, or that duplicate geometries have identical IDs. Where possible, use source-specific identifiers and topology-aware checks. Reversed line direction does not make two otherwise identical lines distinct for length purposes.

If using road classes with different definitions or source reliability, consider reporting separate density measures rather than combining them without explanation.

### Choose a CRS

Planar geometry lengths and areas are measured in the units of the CRS. Do not calculate road density directly in longitude/latitude coordinates: degrees are not consistent distance or area units.

- For a compact study area, a suitable local projected CRS, often an appropriate UTM zone, may be practical.
- For large regions, use a projection suited to the region and the measurement. Area calculations over large areas may require an equal-area projection. Length calculations may need a locally appropriate projection, geodesic methods, or regional partitioning.
- Do not assume every CRS named “metre” preserves lengths or areas equally well over a large extent.
- If the projected CRS uses feet, convert explicitly or reproject to an appropriate metre-based CRS.

For a local or regional analysis, a projected metre-based CRS is often an acceptable operational choice if its distortion is appropriate for the study area. Record that choice.

---

## Calculation method: length density by polygon

For polygon \(i\):

1. Intersect each road centerline with the polygon.
2. Measure the resulting line portions.
3. Sum those lengths.
4. Divide by the polygon area.

The usual conversion is:

\[
D_i\;(\mathrm{km/km^2}) =
\frac{L_i\;(\mathrm{m}) \times 1000}
{A_i\;(\mathrm{m^2})}
\]

Equivalently, calculate road length in kilometres and polygon area in square kilometres, then divide.

Do **not** spatially join polygons to whole road features and sum each road’s full length. That assigns the entire road length to every polygon the road touches.

### Example using GeoPandas

This example assumes that:

- `roads` contains cleaned road centerlines.
- `zones` contains valid, non-overlapping analysis polygons.
- `zone_id` uniquely identifies each zone.
- The selected projected CRS is appropriate for the study and uses metres.
- Road and polygon geometries have been checked for validity and duplicates.
- Any relevant road-class filtering has already been applied.

```python
import geopandas as gpd
import pandas as pd
from pyproj import CRS

def road_density_by_polygon(
    roads: gpd.GeoDataFrame,
    zones: gpd.GeoDataFrame,
    zone_id: str,
    metric_crs: str,
) -> gpd.GeoDataFrame:
    """Return road length and length density for each polygon.

    Density units are road km per km². `metric_crs` must be a
    suitable projected CRS whose linear units are metres.
    """
    if roads.crs is None or zones.crs is None:
        raise ValueError("Both input layers must have a defined CRS.")
    if zone_id not in zones.columns:
        raise ValueError(f"{zone_id!r} is not a column in zones.")
    if zones[zone_id].duplicated().any():
        raise ValueError("zone_id must be unique for this calculation.")

    target = CRS.from_user_input(metric_crs)
    if not target.is_projected:
        raise ValueError("metric_crs must be projected.")
    if not target.axis_info or not all(
        abs(axis.unit_conversion_factor - 1.0) < 1e-9
        for axis in target.axis_info[:2]
    ):
        raise ValueError("metric_crs must use metres for its horizontal axes.")

    roads_m = roads.to_crs(target)
    zones_m = zones.to_crs(target)

    line_types = {"LineString", "MultiLineString"}
    roads_m = roads_m[
        roads_m.geometry.notna()
        & ~roads_m.geometry.is_empty
        & roads_m.geometry.geom_type.isin(line_types)
    ].copy()

    polygon_types = {"Polygon", "MultiPolygon"}
    if not zones_m.geometry.geom_type.isin(polygon_types).all():
        raise ValueError("zones must contain Polygon or MultiPolygon geometries.")

    # Keep only fields needed for the overlay to reduce memory use.
    road_input = roads_m[["geometry"]].copy()
    zone_input = zones_m[[zone_id, "geometry"]].copy()

    parts = gpd.overlay(
        road_input,
        zone_input,
        how="intersection",
        keep_geom_type=False,
    )

    if parts.empty:
        length_by_zone = pd.Series(dtype="float64")
    else:
        # Points produced by an intersection contribute zero length.
        parts["length_m"] = parts.geometry.length
        length_by_zone = parts.groupby(zone_id)["length_m"].sum()

    result = zones_m.copy()
    result["area_km2"] = result.geometry.area / 1_000_000
    result["road_km"] = (
        result[zone_id].map(length_by_zone).fillna(0.0) / 1_000
    )

    result["road_density_km_per_km2"] = (
        result["road_km"] / result["area_km2"]
    )
    result.loc[result["area_km2"] <= 0, "road_density_km_per_km2"] = float("nan")

    return result
```

Use an appropriate CRS in place of `metric_crs`, for example a local projected CRS selected for the study area. Do not choose a CRS solely because it uses metres.

This function treats a zone with no intersecting roads as having zero road length and density, provided its area is valid. A zone with no valid denominator should have a missing density, not zero.

### Boundary and overlap effects

The intersection calculation requires an explicit policy for special cases:

- **Shared polygon borders:** A road coincident with a shared border may be counted in both polygons. Decide whether that is appropriate, and test for it where boundary roads are common.
- **Overlapping polygons:** Roads in the overlap are counted for each polygon. Resolve overlaps or accept and document this behaviour.
- **Grid cell borders:** A road lying exactly on a cell boundary can be assigned to both adjacent cells by an intersection-based method. If that is undesirable, use a consistent allocation rule, such as assigning boundary segments to one cell or splitting their length proportionally.
- **Gaps:** Road length in gaps between polygons is not assigned to any polygon.

For standard administrative polygons, counting a border road in both adjoining areas may be an accepted convention, but it should not go unnoticed. If the results must sum exactly across a partition, define and implement a non-duplicating allocation policy.

---

## Other density methods

### Density for grid cells

Use a regular grid when a consistent spatial scale is required rather than existing administrative boundaries. Generate cells in an appropriate projected CRS, calculate intersected road length per cell, and divide by cell area. Specify grid size and origin: changing either can change the result.

Partial edge cells need a denominator policy. Either use the actual cell area within the study area or exclude cells below a stated coverage threshold.

### Road density for a masked land area

If the denominator excludes water, parks, or other areas, calculate the actual valid denominator area for each zone:

\[
D_i = \frac{\text{road length assigned to zone }i}
{\text{valid denominator area in zone }i}
\]

Do not simply subtract water area from the denominator while leaving roads crossing the excluded area in the numerator unless that is intentional. Document how roads on bridges, causeways, and water boundaries are treated. A land mask may also alter the numerator if road portions outside land are excluded.

### Raster line density and kernel density

A kernel density surface spreads road-length contributions around nearby lines. It is useful for displaying spatial concentration, but it is **not** the same as unsmoothed length per administrative area.

Specify:

- Raster cell size.
- Kernel or search radius (bandwidth).
- Whether the calculation uses road length as a weight.
- Kernel normalization and output units.
- Edge treatment, including effects near the study-area boundary.

A larger bandwidth produces a smoother, more generalized surface; a smaller one retains more local variation. Test multiple reasonable bandwidths when interpretation depends on local patterns. Avoid describing a kernel density value as simple `km/km²` unless the method and normalization make those units valid.

### Intersection density

Intersection density counts network junctions per unit area. It requires a definition of a junction, including treatment of:

- Grade-separated crossings that do not connect.
- Roundabouts.
- Dead ends.
- Divided roads.
- Multipart lines and near-miss endpoints.

Do not count geometric crossings as network connections unless the source topology supports that interpretation.

---

## Interpretation and reporting

Report enough detail for someone else to reproduce and interpret the measurement:

- Road source, date, and included classes.
- Analysis extent, polygon or grid resolution, and boundary allocation rule.
- CRS used for length and area.
- Numerator and denominator definitions.
- Whether overlapping roads or polygons were resolved.
- Density units and any exclusions or masks.
- Software and key library versions when reproducibility matters.

For an overall density across multiple non-overlapping zones, calculate:

\[
D_{\mathrm{overall}} =
\frac{\sum_i L_i}{\sum_i A_i}
\]

Do not generally average zone densities to obtain the overall result. An unweighted mean gives a small zone the same influence as a large one; it is appropriate only when the requested statistic is the mean of zone-level densities.

---

## Common errors and their remedies

| Error | Why it is a problem | Remedy |
|---|---|---|
| Measuring in geographic degrees | Lengths and areas are not in consistent physical units | Reproject to a suitable projected CRS or use a documented geodesic method |
| Summing whole road lengths after a spatial join | Roads can be assigned in full to multiple polygons | Intersect lines with polygons before measuring |
| Mixing metres and kilometres | Produces values wrong by factors of 1,000 or 1,000,000 | Convert explicitly and label units |
| Using an unsuitable projection for a large region | Projection distortion can bias lengths or areas | Select a projection suited to the extent and measure |
| Counting duplicate road records | Inflates road length and density | Detect and resolve duplicate or overlapping centerlines |
| Counting all visible crossings as junctions | Grade-separated crossings may not connect | Use network topology and explicit junction rules |
| Using different road filters across areas | Makes area comparisons inconsistent | Apply the same documented filters throughout |
| Treating missing data as zero roads | Confuses source coverage with real absence | Flag incomplete coverage; use missing values where appropriate |
| Dividing by the wrong area | Changes the meaning of the indicator | State whether the denominator is total, land, inhabited, or masked area |
| Ignoring boundary roads or overlapping polygons | Can duplicate road length in aggregates | Define a consistent allocation policy and validate it |
| Comparing densities at different spatial scales | Aggregation changes measured patterns | Compare like-for-like units or explain the scale difference |

---

## Verification and quality control

### 1. Check units and magnitudes

Confirm that:

- The measurement CRS is projected and uses the expected units.
- Length is in metres before conversion, or the conversion is adjusted for the CRS.
- Area is in square metres before conversion, or is explicitly converted.
- Output field names clearly indicate units.

There is no universal “correct” road-density range. Compare results with relevant local knowledge, published reference data, and the included road classes.

### 2. Inspect geometry and spatial coverage

Map the roads, polygons, and calculated density together. Look for:

- Missing or clipped roads.
- Unexpected gaps or concentrations.
- Incorrectly reprojected layers.
- Invalid polygons or slivers.
- Roads outside the intended extent.
- Regions with unexpectedly sparse source coverage.

### 3. Recalculate representative areas manually

Select a small sample of areas that includes:

- One with no roads.
- One with a road crossing a boundary.
- One with several road classes or dense roads.
- One near the edge of the study extent.

Inspect the intersected road portions and independently confirm length and area calculations.

### 4. Check length totals

For a complete, non-overlapping polygon partition with consistent boundary treatment, compare:

- Total road length clipped to the study-area union.
- Sum of road lengths assigned to the polygons.

They should agree within an appropriate numerical tolerance. Differences may reveal gaps, overlaps, boundary duplication, clipping mistakes, or inconsistent geometry handling. If the polygons do not cover the full study area, compare only the portion covered by them.

### 5. Check area totals and polygon topology

Compare the sum of polygon areas with the area of their union. A substantial difference can indicate polygon overlaps. Also check for unintended gaps where complete coverage is expected.

### 6. Check calculation behaviour

Confirm that:

- Valid zones with no roads return zero length and density.
- Invalid or zero-area zones do not return misleading density values.
- Increasing road length while holding area fixed increases density.
- Increasing valid area while holding road length fixed decreases density.
- The result is unchanged by feature ordering.

### 7. Test sensitivity where decisions matter

Where the result may inform policy or comparisons, rerun the calculation with plausible alternatives for:

- Road-class inclusion.
- CRS or regional partitioning.
- Grid size or polygon scale.
- Land-area mask.
- Boundary-road allocation.
- Kernel bandwidth, if producing a smoothed surface.

Report materially different results as methodological sensitivity, rather than presenting a single value as independent of these choices.

---

## Expected outputs

A polygon-based result normally contains:

- Original polygon identifier and attributes.
- `area_km2`: selected denominator area.
- `road_km`: road length assigned to the polygon.
- `road_density_km_per_km2`: road kilometres per square kilometre.
- CRS and metadata describing the method and assumptions.

A density map should use a legend that identifies the measure and units. Consider showing road data or coverage information alongside density so that areas with incomplete source data are not mistaken for genuinely low-density areas.