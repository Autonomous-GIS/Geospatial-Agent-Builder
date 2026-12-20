---
name: polygon-representative-locations
description: Select, compute, and validate representative point locations for polygon features using Python GIS libraries.
---

# Polygon Representative Locations

## Purpose

Use this skill when a GIS task needs one point associated with each polygon, such as a map label anchor, feature marker, summary location, or point output derived from polygon data.

First determine what “representative” means for the task. Different methods answer different questions:

- **Centroid:** Where is the polygon’s area-weighted center?
- **Interior point:** What point is guaranteed to lie within the polygon?
- **Pole of inaccessibility:** What interior point is farthest from the polygon boundary?
- **Weighted or constrained location:** Where are people, activity, access, or another task-specific quantity concentrated?

Do not treat these methods as interchangeable.

## Core concepts

### Centroid

A polygon centroid is its area-weighted geometric center. For a multipart geometry, the centroid reflects the area distribution across components.

- **Use when:** The mathematical center is wanted for analysis, comparison, or visualization where an outside point is acceptable.
- **Do not assume:** The centroid lies inside the polygon. It may fall outside concave polygons, polygons with holes, or dispersed multipart features.
- **Do not use as a label anchor without checking:** A label point outside its feature is often undesirable.

### Interior point (`representative_point`)

Shapely’s `representative_point()` returns a point within the geometry. It is a practical default for placing one point inside a polygon.

- **Use when:** The point must be associated with, or appear inside, the polygon.
- **Trade-off:** The point is not necessarily central, visually optimal, or far from the boundary.
- **Multipart consideration:** A point is located in one component, not in all components. Choose which component to represent.

### Pole of inaccessibility (`polylabel`)

The pole of inaccessibility is the point in a polygon that maximizes distance from the polygon boundary. Shapely provides an approximate implementation through `shapely.ops.polylabel`.

- **Use when:** A visually central interior anchor is needed, especially for labels in irregular polygons.
- **Trade-off:** It is more computationally expensive than `representative_point()` and is approximate. Its tolerance is expressed in the geometry’s coordinate units.
- **Multipart consideration:** Run it on individual polygon components, then select a result according to the task’s component policy.

### Task-specific locations

A geometric center may not represent a feature’s practical or statistical location. If the task asks for where people live, where activity occurs, or where access is best, use suitable weights or constraints instead. Examples include:

- A population-weighted mean of raster cell centers.
- A network-accessible location, such as the nearest point on a road network.
- A point constrained to a parcel, service area, or other eligible region.

Such locations may not lie inside the original polygon unless explicitly constrained and verified.

## Recommended workflow

1. **Clarify the intended meaning.** Decide whether the point should be mathematically central, guaranteed inside, visually useful, or weighted by another quantity.
2. **Inspect the input.** Check geometry types, empty and null geometries, validity, multipart features, holes, and coordinate reference system (CRS).
3. **Choose the method and multipart policy.** For example, use an interior point in the largest component for a single feature marker, or evaluate every component when the largest interior clearance is required.
4. **Compute in an appropriate CRS.** Use a projected CRS for distance- or area-based calculations and for interpreting `polylabel` tolerance in linear units.
5. **Preserve feature identity.** Keep identifiers, attributes, index, and CRS associated with their output points.
6. **Validate the results.** Check output geometry types, missing values, CRS, and containment where containment is expected.
7. **Record choices.** Document the method, CRS, component policy, tolerance, and any geometry repair.

## Python implementation

The following Shapely-based helper supports centroids, interior points, and poles of inaccessibility. It processes polygonal components independently, including polygons nested inside a `GeometryCollection`.

```python
from math import isfinite

from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import polylabel, unary_union


def _polygon_parts(geom):
    """Return polygon components from a Polygon, MultiPolygon, or collection."""
    if geom is None or geom.is_empty:
        return []

    if isinstance(geom, Polygon):
        return [geom]

    if isinstance(geom, MultiPolygon):
        return list(geom.geoms)

    # GeometryCollections may contain polygons alongside non-polygon geometries.
    if hasattr(geom, "geoms"):
        return [
            part
            for child in geom.geoms
            for part in _polygon_parts(child)
        ]

    return []


def representative_location(
    geom,
    method="interior",
    component_policy="largest",
    tolerance=1.0,
):
    """
    Return one Shapely Point for a polygonal geometry.

    Parameters
    ----------
    geom:
        Shapely Polygon, MultiPolygon, or geometry collection containing polygons.
    method:
        "centroid", "interior", or "polylabel".
    component_policy:
        "largest" selects the component with greatest area for interior/polylabel.
        "max_clearance" selects the candidate farthest from its component boundary.
        For centroid, all polygon components are combined.
    tolerance:
        Positive finite tolerance in coordinate units for polylabel. Ignored by
        other methods.

    Returns
    -------
    shapely.geometry.Point

    Raises
    ------
    ValueError
        If there are no polygon components, an input component is invalid, or an
        option is unsupported.
    """
    parts = _polygon_parts(geom)
    if not parts:
        raise ValueError("Input has no non-empty polygon components.")

    if any(not part.is_valid for part in parts):
        raise ValueError(
            "Input contains an invalid polygon component. Repair or inspect it "
            "before computing a representative location."
        )

    if method not in {"centroid", "interior", "polylabel"}:
        raise ValueError("method must be 'centroid', 'interior', or 'polylabel'.")

    if component_policy not in {"largest", "max_clearance"}:
        raise ValueError(
            "component_policy must be 'largest' or 'max_clearance'."
        )

    if method == "centroid":
        # The centroid can lie outside the polygonal area.
        return unary_union(parts).centroid

    if method == "polylabel":
        if not isfinite(tolerance) or tolerance <= 0:
            raise ValueError("tolerance must be a positive finite number.")
        candidates = [
            (part, polylabel(part, tolerance=tolerance))
            for part in parts
        ]
    else:
        candidates = [
            (part, part.representative_point())
            for part in parts
        ]

    if component_policy == "largest":
        # Stable tie-break: retain the first component among equal-area components.
        return max(candidates, key=lambda item: item[0].area)[1]

    # For interior points, this compares representative points only; it does not
    # compute the true maximum clearance of each component.
    return max(
        candidates,
        key=lambda item: item[0].boundary.distance(item[1]),
    )[1]
```

### Implementation notes

- `largest` is a common policy for labeling a multipart feature: place the point in its largest component.
- With `polylabel` and `max_clearance`, each component gets its own pole-of-inaccessibility candidate, and the candidate with the greatest boundary distance is selected. This approximates the best location across the multipart feature, subject to the `polylabel` tolerance.
- With `interior` and `max_clearance`, the helper selects the most interior **representative-point candidate**. It does not search for the true maximum-clearance point; use `polylabel` for that purpose.
- Centroids are computed from the union of polygon components. This avoids counting overlapping polygon components multiple times, but union can be computationally expensive.
- If overlapping components have a meaningful multiplicity for the analysis, do not union them without considering that data model.

## GeoPandas usage

```python
import geopandas as gpd

# gdf is a GeoDataFrame whose active geometry contains polygonal features.
# Choose a projected CRS appropriate to the study area before using distances
# or a polylabel tolerance interpreted in linear units.
work = gdf.to_crs("EPSG:XXXX")

points = [
    representative_location(geom, method="polylabel", tolerance=10)
    if geom is not None and not geom.is_empty
    else None
    for geom in work.geometry
]

point_series = gpd.GeoSeries(points, index=work.index, crs=work.crs)

# Preserve the polygon data and add a point column.
result = work.copy()
result["representative_point"] = point_series

# To make the points the active geometry while retaining the polygons:
result["source_polygon"] = result.geometry
result = result.set_geometry("representative_point")
```

Replace `"EPSG:XXXX"` with a suitable projected CRS for the study area. Do not copy that placeholder into production code. If the source data is already in an appropriate projected CRS, it may not need transformation. For global, polar, or antimeridian-crossing data, choose a method and CRS appropriate to the geography rather than assuming one local projection is suitable.

## CRS and units

- Shapely performs planar geometry operations. It does not automatically interpret longitude and latitude as geodesic coordinates.
- In a geographic CRS, coordinates are usually in degrees. A `polylabel` tolerance of `10` then means 10 degrees, not 10 metres.
- Centroids computed directly from longitude/latitude are planar coordinate centroids, not geodesic centroids.
- For local or regional work, project to a suitable projected CRS before distance- or area-sensitive calculations.
- For large, global, polar, or antimeridian-crossing polygons, select an appropriate projection or a geodesic workflow and verify its behavior for the study area.
- Keep the CRS on output point data and ensure it matches the coordinates actually stored.

## Invalid and exceptional geometries

Common inputs requiring explicit handling include:

- **Null or empty geometry:** Decide whether to preserve a missing output or report an error. Do not silently replace it with an arbitrary point.
- **Invalid polygon:** Self-intersections, malformed rings, or other topology issues can cause errors or misleading results.
- **GeometryCollection:** It may include polygons and non-polygon geometries. Decide whether to extract only polygonal parts, as in the helper, or reject mixed geometry types.
- **Non-polygon geometry:** A line or point does not have a polygon representative location under this skill’s methods.
- **Tiny or narrow polygons:** A point may be close to the boundary even when correctly inside; inspect scale and precision.
- **Multipart geometry:** One point cannot represent every disconnected component. Choose and document the component policy.

If repair is justified, inspect the result before using it. Shapely versions that provide `make_valid` can be used to create repaired output, but repair may change geometry type, split features, or produce collections. Extract polygonal parts deliberately and compare area, component count, and topology against the source. Avoid silently repairing data because the change may affect downstream results.

## Common errors and misconceptions

- **Assuming a centroid is inside:** Test containment if inside placement is required; use an interior point or `polylabel` instead.
- **Assuming `representative_point()` is central:** It guarantees a useful in-geometry point, not an optimal visual or geometric center.
- **Using an inappropriate `polylabel` tolerance:** Tolerance is in coordinate units. Check the CRS and choose a tolerance appropriate to feature size and required precision.
- **Ignoring multipart components:** A valid point may be placed in a small island or remote fragment. Set a component policy aligned with the task.
- **Treating a point inside one component as representative of all components:** Document that the output represents one selected component.
- **Dropping the CRS or feature association:** Preserve the original index or a stable feature identifier when creating point outputs.
- **Replacing invalid geometry without review:** Geometry repair can materially alter the feature.
- **Assuming visual centrality equals practical relevance:** Use weighted or constrained methods when the question concerns population, access, activity, or facilities.

## Expected outcomes

- Each valid polygonal input produces one Shapely `Point`.
- `centroid` can produce a point outside the polygonal area.
- `interior` produces a point within a selected polygon component.
- `polylabel` produces an approximate maximum-clearance point within a selected polygon component.
- Null or empty inputs may be preserved as missing values by the calling code, or rejected if a strict output is required.
- GeoPandas point outputs should retain the intended feature association and CRS.

## Verification

Check results according to the selected method and task:

1. **Output type:** Confirm each non-missing output is a `Point`.
2. **CRS:** Confirm the point layer’s CRS matches the coordinate values and intended analysis.
3. **Feature association:** Confirm output rows, index, and stable identifiers match the source features.
4. **Containment:** For methods that must return an in-feature point, test against the polygonal geometry. `covers` is generally a robust predicate for checking whether a geometry covers the point.
5. **Centroid exception:** Do not fail a centroid-only workflow solely because the centroid is outside; report or flag it if the downstream task needs inside placement.
6. **Multipart selection:** Confirm the point lies in the intended component, such as the largest component.
7. **Polylabel quality:** Check that the point is inside the selected component and that its distance to the boundary is plausible. Smaller tolerance generally increases computation and can improve approximation.
8. **Visual inspection:** Plot a sample of complex, small, multipart, or unusual features over the source polygons. Visual review can reveal CRS mistakes and unexpected component choices.
9. **Regression checks:** For automated workflows, test empty inputs, invalid polygons, concave shapes, holes, multipart features, and known centroids or label locations.

Example containment check for a point expected to be inside its polygon:

```python
polygonal_area = unary_union(_polygon_parts(source_geometry))
assert polygonal_area.covers(output_point)
```

Use `covers` on the intended polygonal area, not on an unrelated or unrepaired source geometry. For workflows where a strict interior rather than boundary-inclusive coverage is required, test the appropriate predicate and account for coordinate precision.