# Python GIS Skill: Road-Length Measurement

## Purpose

Measure, summarize, clip, and validate road-centerline lengths from vector GIS data using Python. Use this skill when a task asks for road length, road mileage, length by road class or jurisdiction, or the length of roads within a study area.

The result is only meaningful when the measurement method, coordinate reference system (CRS), road-selection rules, and treatment of duplicates and boundaries are explicit.

## Core concepts

### What “road length” means

A road-length total is normally the sum of the lengths of selected line geometries representing road centerlines. It is not automatically:

- The length of a vehicle’s route through a road network.
- The length of pavement on the ground, including width.
- A count of unique physical roads.
- A count of lanes or carriageways.
- A total for a particular jurisdiction or road class unless those features are selected or grouped accordingly.

For example, divided highways commonly have two centerlines. Summing both measures centerline mileage, not the length of the named highway counted once. Neither interpretation is inherently correct; choose the one that matches the task and document it.

### Planar versus geodesic length

- **Planar length** measures lines in the coordinate plane of a projected CRS. It is appropriate when the data is in a suitable local or regional projection and projection distortion is acceptable.
- **Geodesic length** measures distances along the reference ellipsoid. It is useful for long, wide-area, polar, or otherwise poorly served regions where a single projected CRS may introduce material distortion.
- A longitude/latitude CRS uses angular coordinates. Its raw geometry length is in degrees, not metres or miles. Do not report it as a ground distance.

### CRS assignment versus transformation

- **Assigning** a CRS declares what existing coordinates mean. In GeoPandas, this is `set_crs`; it does not change coordinate values.
- **Transforming** coordinates to another CRS is done with `to_crs`.
- Never assign a CRS simply to silence an error. Confirm the source CRS from reliable metadata or the data provider.

### Units and precision

A projected CRS may use metres, international feet, US survey feet, or another unit. GeoPandas/Shapely return lengths in the coordinate units. Convert units explicitly or transform to a suitable metric CRS.

Coordinate precision is not measurement accuracy. The accuracy of a reported result is also limited by source scale, digitizing quality, positional accuracy, data completeness, and the chosen measurement model.

## Recommended workflow

1. **Clarify the measurement**
   - Define whether the request is centerline length, unique named-road length, length per carriageway, route distance, or another quantity.
   - Define the feature selection: road classes, access restrictions, status, date, private roads, trails, ramps, and any exclusions.
   - Decide whether to measure entire features or only portions inside a boundary.

2. **Inspect the input**
   - Confirm the CRS is known and coordinates plausibly match it.
   - Check geometry types, null and empty geometries, validity where relevant, and duplicate or overlapping records.
   - Inspect identifiers and attributes that determine road inclusion or grouping.

3. **Choose a measurement method**
   - Use a suitable projected CRS for local or regional work.
   - Use geodesic length when projection distortion may be significant or for broad/global coverage.
   - State the CRS, ellipsoid, units, and method in the output metadata or report.

4. **Apply selection and spatial operations**
   - Filter roads according to the agreed definition.
   - For length within a study boundary, intersect the lines with the boundary before measuring.
   - For totals by region, decide how roads lying on shared boundaries should be assigned or counted.

5. **Calculate and summarize**
   - Calculate length per feature before aggregation so results can be audited.
   - Convert to the requested unit.
   - Group only by the requested attributes, preserving a clear relationship to source features.

6. **Validate and report**
   - Check units, totals, feature counts, unusual values, duplicates, and spatial coverage.
   - Record assumptions, exclusions, method, CRS, ellipsoid if applicable, and software/library versions when reproducibility matters.

## Choosing a method

### Use projected planar length when

- The study area is local or regional.
- A suitable projected CRS exists for the area.
- Its scale distortion is acceptable for the required accuracy.
- The analysis includes operations such as clipping, buffering, or area calculations that are best performed in a projected CRS.

For a small area, a suitable local projection is usually preferable to Web Mercator. UTM can be a reasonable default for a compact area within one zone, but is not universally appropriate. `estimate_utm_crs()` is a convenience for local datasets, not a projection-selection guarantee.

### Use geodesic length when

- The study area is very large, spans multiple projection zones, or is global.
- A single projected CRS would introduce unacceptable scale distortion.
- The task specifically calls for ellipsoidal surface distance.

Geodesic length measures the ellipsoidal length of each represented segment. It does not correct inaccuracies or generalize the source geometry.

## Implementation guidance

Common libraries:

```python
import geopandas as gpd
import numpy as np
from pyproj import CRS
```

### Inspect and prepare data

```python
roads = gpd.read_file("roads.gpkg")

if roads.crs is None:
    raise ValueError("Input CRS is unknown; confirm it before measuring.")

print(roads.crs)
print(roads.geom_type.value_counts(dropna=False))
print("Features:", len(roads))
print("Null geometries:", roads.geometry.isna().sum())
print("Empty geometries:", roads.geometry.is_empty.sum())
```

Do not discard records silently. Decide how to handle null, empty, non-line, or malformed geometries and report that decision. Road-length calculations should normally use `LineString` or `MultiLineString` geometries. If the input contains other geometry types, inspect them rather than assuming they represent roads.

### Projected planar length in metres

Choose a CRS appropriate to the study area. For a local dataset in a geographic CRS, an estimated UTM CRS can be a starting point:

```python
if roads.crs.is_geographic:
    target_crs = roads.estimate_utm_crs()
    if target_crs is None:
        raise ValueError("Could not estimate a suitable local projected CRS.")
else:
    target_crs = roads.crs  # Verify that this projected CRS is appropriate.

roads_projected = roads.to_crs(target_crs)
crs = CRS.from_user_input(roads_projected.crs)

if crs.is_geographic:
    raise ValueError("Planar length requires a projected CRS.")

unit_to_m = crs.axis_info[0].unit_conversion_factor
length_m = roads_projected.geometry.length * unit_to_m
length_km = length_m / 1000
length_mi = length_m / 1609.344
```

If the original projected CRS uses feet, the conversion factor converts its coordinate-unit lengths to metres. For highest confidence, transform to an explicitly selected metric CRS instead of relying on the source CRS. Confirm that the CRS’s units and area of use are appropriate.

### Geodesic length

Use the ellipsoid associated with the source CRS when suitable:

```python
geod = CRS.from_user_input(roads.crs).get_geod()

def geodesic_length_m(geom):
    if geom is None or geom.is_empty:
        return np.nan
    return geod.geometry_length(geom)

roads["length_m"] = roads.geometry.apply(geodesic_length_m)
roads["length_km"] = roads["length_m"] / 1000
```

This assumes the geometries are in the CRS declared by `roads.crs`. If geometries are in another CRS, transform them to the declared CRS first. For a geometry collection or mixed geometry data, extract or otherwise handle line components explicitly before passing geometries to the geodesic operation.

If a task requires a particular ellipsoid, select it explicitly and document it rather than relying on the CRS default.

### Length within a boundary

Clip roads to the boundary before measuring the portions inside it. Perform the intersection in a suitable projected CRS for local or regional analysis:

```python
roads_m = roads.to_crs(target_crs)
boundary_m = boundary.to_crs(target_crs)

boundary_union = boundary_m.geometry.union_all()
clipped = roads_m.copy()
clipped.geometry = roads_m.geometry.intersection(boundary_union)

clipped["length_m"] = clipped.geometry.length * unit_to_m
```

`unit_to_m` must correspond to the CRS used for `roads_m`. Intersections may produce empty or non-line geometries; inspect them and measure only the resulting line components where needed. For totals by polygon or jurisdiction, intersect roads with each polygon and group the resulting lengths. Be aware that a road coincident with a shared boundary may be counted in both polygons. Define a rule if totals must be mutually exclusive.

For very large areas, select a projection appropriate to the clipping region or use a geodesic workflow designed for the task. Do not use a poorly suited projection merely because it is convenient.

### Summarize by attribute

Calculate feature-level lengths first, then aggregate:

```python
roads["length_km"] = length_m / 1000

summary = (
    roads.groupby("road_class", dropna=False)["length_km"]
    .sum()
    .reset_index()
)
```

Decide explicitly whether missing class values should be included, excluded, or reported as a separate category. Apply road-selection filters before summarizing and preserve enough identifiers to trace totals back to source features.

## Data preparation and geometry handling

- **Duplicates:** Exact duplicate records can inflate totals. Inspect stable feature IDs and geometries. Do not remove features solely because they have similar names or overlap; divided carriageways, ramps, and parallel roads may be legitimate.
- **Overlaps:** Summing overlapping lines counts each record’s length. If the request is for unique physical coverage, a deliberate line-union or deduplication method may be required, but it can erase meaningful attributes and network structure.
- **Multipart features:** A `MultiLineString` length is the sum of its parts. Exploding multipart features usually does not change the total, but can affect identifiers and grouping.
- **Invalid geometries:** Geometry repair is more commonly necessary for polygons used in clipping than for line length itself. Validate or repair geometries using an appropriate method, retain the original data for comparison, and check whether repair changed the linework.
- **Filtering:** Ensure the source layer represents roads and not a broader transport network containing tracks, paths, proposed roads, or retired segments unless those are in scope.

## Common errors and how to avoid them

| Error | Consequence | Prevention |
|---|---|---|
| Measuring in longitude/latitude and treating degrees as metres | Invalid lengths and potentially misleading totals | Reproject for planar measurement or calculate geodesically |
| Using `set_crs` instead of `to_crs` | Coordinates are mislabeled rather than transformed | Use `set_crs` only to declare a known source CRS; use `to_crs` to transform |
| Assuming projected coordinates are metres | Totals may be off by a unit-conversion factor | Inspect CRS axis units and convert explicitly |
| Using an unsuitable projection for a large region | Scale distortion biases lengths | Choose a projection for the area or use geodesic measurement |
| Clipping after calculating whole-feature length | Reports entire road features, including portions outside the area | Intersect lines with the study boundary before calculating length |
| Summing duplicate or overlapping records unintentionally | Inflated totals | Inspect IDs, duplicates, and overlap; define whether centerlines are counted per record or uniquely |
| Dissolving roads without considering attributes | Loses classes, identifiers, direction, or carriageway distinctions | Retain source attribution or define a specific dissolve rule |
| Treating map-matched route distance as total road length | Measures a different quantity | Distinguish network route calculations from geometric feature-length sums |
| Reporting excessive decimal precision | Implies accuracy the source data does not support | Round results to a precision appropriate to the source and purpose |
| Repairing or simplifying geometry without review | Can alter measured linework | Record the operation and compare lengths before and after |

## Expected outcomes

A reproducible measurement should produce:

- A length per source feature, or per clipped feature when measuring within an area.
- A clearly defined unit, such as metres, kilometres, or miles.
- Optional summaries by road class, jurisdiction, or other requested attributes.
- A record of the selected roads, geometry handling, CRS and method, unit conversion, boundary rule, and any exclusions.
- Counts of included, excluded, null, empty, and otherwise problematic records where applicable.

The output should not imply that geometric centerline length equals actual traveled distance or physical pavement length unless the data and method support that interpretation.

## Verification and quality checks

1. **CRS and units**
   - Confirm the source CRS is present and plausible.
   - Confirm the measurement CRS is suitable and its units are understood.
   - Ensure the reported units match the conversion applied.

2. **Geometry and coverage**
   - Check null and empty geometries, non-line geometry types, and the geographic extent.
   - Confirm the road layer covers the intended study area and has not been clipped or filtered unexpectedly.

3. **Feature-level values**
   - Inspect the shortest and longest features, zero-length features, and unusually long records.
   - Check whether implausible values result from bad coordinates, invalid geometries, or multipart features.

4. **Totals and duplicates**
   - Compare feature count and total length before and after filters, clipping, or geometry repair.
   - Inspect duplicate IDs and exact or near-overlapping lines.
   - Confirm that carriageways and boundary-coincident roads are handled according to the stated definition.

5. **Independent checks**
   - For a compact region, compare projected and geodesic totals. Investigate large differences; the acceptable difference depends on projection, region, source quality, and required accuracy.
   - Manually calculate a known test line or compare a sample with an independent GIS tool.
   - Check the result against a plausible reference range or published total, while allowing for differences in road definitions and data vintage.

6. **Transformation and clipping checks**
   - Verify that reprojection did not shift the study area unexpectedly.
   - For clipped data, confirm resulting geometries lie within the boundary and that clipping changed only the expected portions.
   - Where appropriate, check that the sum of clipped lengths is no greater than the corresponding total length of the input roads, accounting for boundary rules and duplicate counting.

Avoid using a universal percentage tolerance for validation. Set tolerances based on the projection, scale, source accuracy, study area, and purpose of the analysis.

## Reporting template

> Road length was calculated as the sum of selected road-centerline geometries. Features were [selection rules]. Length was measured using [planar/geodesic] distances with [CRS and units, or ellipsoid]. Roads were [clipped/not clipped] to [boundary rule]. Duplicate, multipart, null, empty, and boundary-coincident features were handled by [rule]. Results are reported in [units]. Source data: [dataset and date].