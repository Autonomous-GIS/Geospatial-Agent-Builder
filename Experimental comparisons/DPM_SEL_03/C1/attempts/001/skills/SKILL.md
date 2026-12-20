---
name: python-gis-road-feature-selection
description: Reusable guidance for selecting road features from vector GIS data with Python, including attribute, spatial, proximity, and network-based selection.
---

# Python GIS Road Feature Selection

## Purpose

Select road features from GIS datasets accurately, reproducibly, and with clear selection semantics. Use this skill when a task asks to identify roads by attributes, location, distance, connectivity, or route membership.

The default operation is **feature selection**: return the original road features that meet a criterion. Do not silently clip, split, simplify, or alter road geometries. If the user wants only the portions inside an area, treat that as a separate geometry-processing operation and state that the output will differ.

## Core principles

1. **Clarify what “select” means.** A road can intersect a zone without being entirely inside it. A road near a point is not the same as a road intersecting a point buffer.
2. **Check the coordinate reference system (CRS) before spatial operations.** Distances and buffers require a suitable projected CRS with known linear units.
3. **Choose predicates deliberately.** `intersects`, `within`, and `crosses` answer different questions.
4. **Preserve source features and provenance.** Retain original attributes and geometries unless the task requires otherwise. Record the selection method and important parameters.
5. **Validate the result.** Check counts, CRS, geometry type, selected examples, and whether the result satisfies the requested rule.

## Selection methods

| User intent | Typical method | Important distinction |
|---|---|---|
| Select by road class, name, status, or other fields | Attribute filter | Handle nulls, inconsistent casing, and coded values explicitly. |
| Roads touching or entering a polygon | `intersects` | Includes roads that merely touch the boundary. Returns whole road features. |
| Roads entirely inside a polygon | `within` or an explicitly chosen coverage predicate | A line on the polygon boundary may not count as within. Confirm the desired boundary rule. |
| Roads crossing a polygon | `crosses` or an intersection-based rule | `crosses` has specific topological semantics; it does not mean “any overlap.” |
| Roads near a point, line, or polygon | Buffer or distance-based selection | Use a projected CRS; specify whether distance is to the feature geometry or a derived point such as a centroid. |
| Nearest road to a point | Nearest spatial join or geometry distance | Specify whether to return one road or all tied nearest roads, and whether to impose a maximum distance. |
| Roads forming a route or connected network | Network graph analysis | Spatial proximity alone does not establish network connectivity or valid routing. |
| Road portions inside a study area | Clip/intersection | This changes geometries and may split features; it is not ordinary feature selection. |

## Standard workflow

### 1. Clarify the request

Resolve these questions when they affect the result:

- What is the input road layer and which fields identify road features?
- Is the desired output a subset of original features or clipped road segments?
- What boundary behavior is intended: touch, overlap, cross, or fully contained?
- For proximity, what is the distance, unit, reference geometry, and tie behavior?
- For network analysis, what counts as connected and how should one-way restrictions be handled?
- What output format and fields should be retained?

If the request is underspecified, choose a conservative interpretation, state it, and avoid implying stronger semantics than the method provides.

### 2. Inspect the data

Before selecting, inspect:

- CRS and coordinate units
- Geometry types (`LineString`, `MultiLineString`, and any unexpected types)
- Feature count and null or empty geometries
- Relevant attribute names, types, nulls, and representative values
- Unique or stable feature identifiers
- Whether the layer has already been filtered or clipped

Example:

```python
import geopandas as gpd

roads = gpd.read_file("roads.gpkg")

print("CRS:", roads.crs)
print("Features:", len(roads))
print("Geometry types:", roads.geometry.geom_type.value_counts(dropna=False))
print(roads.dtypes)
print(roads.geometry.isna().sum(), "null geometries")
print(roads.geometry.is_empty.sum(), "empty geometries")
```

Do not assume a field called `road_type`, `class`, or `id` exists. Inspect the schema and use the actual field names.

### 3. Check and prepare the CRS

- Use `to_crs(...)` to transform coordinates. Do not assign a CRS with `set_crs(...)` unless the coordinates are already in that CRS and only the metadata is missing or incorrect.
- For buffers, distances, and nearest-road calculations, use a projected CRS appropriate for the area and with known linear units.
- Do not interpret distances in a geographic CRS as metres: longitude/latitude coordinates are angular units.
- An estimated local UTM CRS can be useful for a compact study area, but may be unsuitable for broad, multi-zone, polar, or dateline-spanning data. Choose an appropriate CRS for the study area and document it.

```python
if roads.crs is None:
    raise ValueError("Road layer has no CRS; determine the correct CRS before analysis.")

# Example only: choose a suitable projected CRS for the actual study area.
roads_m = roads.to_crs("EPSG:32618")
```

Ensure every layer used in a spatial operation has the same CRS. Reproject a copy when possible so the original source data remains unchanged.

## Implementation patterns

Examples use GeoPandas and Shapely. They assume the input layers have valid CRS metadata and compatible geometry types. Check installed package versions if a predicate or operation is unavailable.

### Attribute selection

Use direct comparisons for simple conditions and parentheses around each condition when combining Boolean expressions.

```python
# Example field names and values only; replace them with values from the data.
selected = roads.loc[
    roads["road_class"].notna()
    & roads["road_class"].isin(["primary", "secondary"])
].copy()
```

For case-insensitive matching:

```python
name = roads["name"].astype("string")
selected = roads.loc[name.str.contains("Main Street", case=False, na=False)].copy()
```

Use `na=False` or an explicit null rule for string filters. Do not rely on implicit comparisons against null values. For compound rules, keep the logic readable and record the exact conditions.

### Select roads intersecting polygons

This example returns each original road feature at most once, even if it intersects multiple polygons. It does not clip roads to polygon boundaries.

```python
import geopandas as gpd

def select_roads_by_polygon(roads, zones, predicate="intersects"):
    """Return original road rows matching a spatial predicate against zones."""
    if roads.crs is None or zones.crs is None:
        raise ValueError("Both layers must have a defined CRS.")

    zones = zones.to_crs(roads.crs) if zones.crs != roads.crs else zones

    # Reset only an internal copy so selection remains reliable even if
    # the source has duplicate index labels.
    road_copy = roads.reset_index(drop=True).copy()
    road_copy["_selection_row"] = range(len(road_copy))

    joined = gpd.sjoin(
        road_copy,
        zones[["geometry"]],
        how="inner",
        predicate=predicate,
    )

    positions = joined["_selection_row"].drop_duplicates().to_numpy()
    return roads.iloc[positions].copy()

# Examples:
touching_or_overlapping = select_roads_by_polygon(roads, study_area, "intersects")
fully_inside = select_roads_by_polygon(roads, study_area, "within")
```

Confirm that the requested predicate is supported by the installed GeoPandas/spatial-index stack. Spatial joins can produce multiple rows per road when a road matches multiple zones; deduplicate when the desired output is one row per road. If zone-level match details are needed, retain the joined table instead of deduplicating.

Predicate guidance:

- `intersects`: any shared space, including boundary contact.
- `within`: the road geometry is within the zone geometry; do not assume this includes boundary-only cases.
- `crosses`: use only when topological crossing semantics are intended.
- For “any portion overlaps the area,” `intersects` is generally closer to the intended selection than `within`.
- For “entire road is covered, including its boundary,” consider `zone.covers(road)` semantics and test representative boundary cases. Predicate direction matters.

### Select roads within a distance of points

Buffer the points in a suitable projected CRS, then use an intersection join. This selects **whole road features** that intersect a buffer, not only the nearby road segments.

```python
def select_roads_near_points(roads, points, distance):
    """
    Select whole roads intersecting buffers around points.

    `distance` is expressed in the linear units of the projected CRS.
    """
    if roads.crs is None or points.crs is None:
        raise ValueError("Both layers must have a defined CRS.")
    if roads.crs.is_geographic:
        raise ValueError("Project roads to a suitable projected CRS before buffering.")
    if distance < 0:
        raise ValueError("Distance must be non-negative.")

    points = points.to_crs(roads.crs) if points.crs != roads.crs else points
    buffers = points[["geometry"]].copy()
    buffers["geometry"] = buffers.geometry.buffer(distance)

    return select_roads_by_polygon(roads, buffers, predicate="intersects")

nearby_roads = select_roads_near_points(roads_m, stops_m, distance=100)
```

A buffer around a point represents all locations within the specified planar distance. Use a distance operation or nearest join instead when the task asks for an actual nearest distance or nearest feature rather than a threshold area.

For roads near polygons, buffering the polygons also works in a projected CRS. Be explicit about whether the distance is measured from the polygon boundary or from a representative point.

### Find the nearest road to each point

Use a projected CRS. GeoPandas’ nearest join may return multiple rows for tied nearest features. Set a maximum search distance when a distant match should not be reported as a meaningful nearby road.

```python
def nearest_roads(points, roads, max_distance=None):
    """Return nearest road matches; distances use the projected CRS units."""
    if points.crs is None or roads.crs is None:
        raise ValueError("Both layers must have a defined CRS.")
    if roads.crs.is_geographic:
        raise ValueError("Project data to a suitable projected CRS first.")

    points = points.to_crs(roads.crs) if points.crs != roads.crs else points

    return gpd.sjoin_nearest(
        points,
        roads,
        how="left",
        max_distance=max_distance,
        distance_col="distance",
    )

matches = nearest_roads(points_m, roads_m, max_distance=500)
```

Check the result for unmatched points, tied matches, and distance units. A nearest geometric road is not necessarily reachable by a vehicle and may be separated by a barrier.

### Clip road geometries only when requested

Feature selection returns original road lines. If the task instead requests the linework inside a boundary, use an overlay or geometry intersection and expect geometries to be shortened, split, or changed. Preserve the source road ID so output segments can be traced back to their original features. Validate the resulting geometry types and handle geometry collections if they occur.

## Network-based selection

Use a routable graph when the request depends on connectivity, route membership, travel time, or direction of travel. Typical tools include NetworkX with a prepared graph, or a road-network package such as OSMnx where appropriate.

Before analysis, establish:

- How line endpoints and intersections are converted into graph nodes and edges
- Whether crossings at different elevations should connect
- Whether one-way restrictions and access rules apply
- Whether edge cost is distance, time, or another impedance
- Whether disconnected components and snapping tolerances need special handling

A GIS line layer is not automatically a valid routing graph. A road that is close to another road may not connect to it. Conversely, topology errors or missing elevation information may create false connections.

## Performance and data handling

- Filter by attributes before expensive spatial operations when it is safe to do so.
- Use GeoPandas spatial joins or spatial indexes for large datasets rather than comparing every road with every zone in Python.
- Read only the required columns and spatial extent when the data source supports it.
- Use GeoPackage or another suitable spatial format for outputs that need CRS and geometry support.
- Keep source data unchanged; write selected results to a new output or a clearly named layer.
- Preserve stable source IDs. Do not use row order as a persistent identifier across exports or data revisions.
- Record selection parameters, CRS, software versions where relevant, and input dataset identifiers for reproducibility.

## Common errors and prevention

| Error | Why it causes problems | Prevention |
|---|---|---|
| Buffering or measuring in longitude/latitude coordinates | Distances are in angular units and vary spatially. | Reproject to a suitable projected CRS with known units first. |
| Using `within` when any overlap is intended | Roads partly inside a zone are omitted. | Use `intersects` or a clearly defined overlap rule. |
| Treating `intersects` as “inside” | Roads touching a boundary may be included. | Specify and test the intended boundary behavior. |
| Confusing selection with clipping | The output may contain altered or split geometries. | Keep original features for selection; clip only when asked. |
| Ignoring duplicate join matches | A road matching several zones may appear several times. | Deduplicate by a stable road ID or retain duplicates only when match-level output is required. |
| Relying on a non-unique dataframe index | Index-based selection can return unintended rows. | Use a unique temporary row identifier or stable feature ID. |
| Assigning the wrong CRS with `set_crs` | Coordinates are interpreted incorrectly and spatial results become invalid. | Verify source metadata; use `to_crs` for coordinate transformation. |
| Assuming all nearest roads are reachable | Geometric closeness ignores barriers, access, and connectivity. | Use network analysis when routing or access is the actual question. |
| Filtering strings without handling nulls or case | Valid matches may be missed or nulls may behave unexpectedly. | Normalize values as needed and specify null behavior. |
| Silently dropping invalid or empty geometries | Results become hard to explain or reproduce. | Count and report exclusions; repair only when justified and document the repair. |

## Expected outcomes

A successful feature selection should produce:

- A GeoDataFrame with the intended subset of original road features
- The source CRS and relevant attributes preserved
- One row per source road unless the requested output is explicitly match-level
- A clearly stated selection criterion and parameter values
- No unintended geometry modification
- A meaningful result count, including zero results when no features meet the criteria

If the output is empty or unexpectedly large, do not assume the operation succeeded. Recheck CRS, units, predicate, filter values, input extent, and geometry validity.

## Verification checklist

Before delivering results, verify:

1. **CRS:** Output CRS matches the intended working or delivery CRS.
2. **Count:** Report input and selected feature counts; explain exclusions if appropriate.
3. **Uniqueness:** Confirm whether source road IDs are unique in the output.
4. **Geometry:** Check for null, empty, or unexpected geometry types.
5. **Rule compliance:** Test representative selected and unselected roads against the stated criterion.
6. **Boundary behavior:** Inspect cases that only touch a polygon boundary or lie partly inside it.
7. **Distance behavior:** Confirm distance units and test examples near the threshold.
8. **Join behavior:** Check for duplicate matches or unmatched features where relevant.
9. **Visual review:** If feasible, plot the selection with the input boundaries or query features to identify obvious CRS or predicate errors.
10. **Reproducibility:** Record the input layer, method, predicate, attribute expression, CRS, distance, and output location.

Example geometry checks:

```python
def summarize_selection(result):
    return {
        "features": len(result),
        "crs": str(result.crs),
        "null_geometries": int(result.geometry.isna().sum()),
        "empty_geometries": int(result.geometry.is_empty.sum()),
        "geometry_types": result.geometry.geom_type.value_counts(dropna=False).to_dict(),
    }

print(summarize_selection(selected))
```

For critical analyses, also verify results against a small independently checked sample or a second implementation of the same rule. A visually plausible map alone does not establish that the predicate, units, or attribute logic is correct.