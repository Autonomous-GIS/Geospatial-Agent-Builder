---
name: polygon-representative-locations
description: Choose, compute, and verify representative point locations for polygon and multipolygon data in Python GIS workflows.
---

# Polygon Representative Locations

## Purpose

Use this skill to create one or more point locations that stand for polygon features. The right location depends on what “representative” means: an area centroid, a point guaranteed to lie inside the polygon, or a point with maximum clearance from the boundary.

Do not treat these methods as interchangeable. State the intended use and choose the method accordingly.

## Decision guide

| Need | Recommended method | Important qualification |
|---|---|---|
| Mathematical center of area | **Centroid** | Can fall outside a concave polygon, in a hole, or between multipart components. |
| A point inside the feature | **Point on surface** (`representative_point()`) | Guaranteed to be within a valid polygonal geometry, but not necessarily central. For a multipolygon, the selected component is not a meaningful ranking unless chosen explicitly. |
| An interior point with good clearance for labels | **Pole of inaccessibility** (`polylabel`) | Approximate and tolerance-dependent; compute in a suitable projected CRS. |
| One location per component | Apply a method separately to each polygon part | Produces multiple points per source feature; preserve a part identifier. |

Typical choices:

- **Area statistics or geometric analysis:** centroid, after choosing a suitable projected CRS.
- **Point-in-polygon joins, geocoding proxies, or guaranteed interior locations:** point on surface.
- **Cartographic labels in irregular polygons:** pole of inaccessibility, or point on surface when speed and simplicity matter.
- **Multipart features where the largest island/region should represent the feature:** explicitly select the largest component before computing an interior point.
- **Multipart features where every part matters:** produce one point per component instead of silently selecting one.

## Key concepts

### Centroid

A centroid is the area-weighted center of a polygonal geometry in a planar coordinate system. Holes subtract from the area. For a multipolygon, the centroid is calculated for the whole geometry, so it may lie outside every component.

Use a centroid when its geometric meaning is desired, not merely because it sounds like a representative point. Test whether it is covered by the polygon if an interior location is also required.

### Point on surface

In Shapely, `geometry.representative_point()` returns a point on the surface of a non-empty geometry. For valid polygonal geometries, it is a practical choice when the result must be inside the feature.

It is not an optimized “center.” Its position may change with geometry structure or software implementation. For a multipolygon, it returns a point in the geometry but does not express a policy such as “use the largest island.”

Use `covers(point)` for verification. `contains(point)` excludes boundary points and can be more sensitive to boundary and precision details.

### Pole of inaccessibility

The pole of inaccessibility is the point inside a polygon with the greatest distance to its boundary. Shapely’s `shapely.ops.polylabel` finds an approximation controlled by a tolerance. It is often useful for placing labels in narrow, concave, or irregular polygons.

The tolerance is expressed in the coordinate units of the input geometry. A tolerance of `10` means ten CRS units—not necessarily ten metres. For multipolygons, compute per component and choose a component according to a declared policy, such as greatest clearance or greatest area.

## Coordinate reference systems

Shapely performs planar, Cartesian calculations. GeoPandas methods such as `centroid`, `representative_point`, and `to_crs` do not make those calculations geodesic.

1. Confirm the input has a known CRS. Do not guess or assign a CRS merely to make an operation run.
2. Use a suitable **projected working CRS** for calculations. For local data, a suitable local projected CRS or UTM zone may work. For broad or global data, choose a projection appropriate to the extent and purpose.
3. Choose the projection with the method in mind:
   - Area calculations are best supported by an appropriate equal-area projection.
   - Distance-based methods such as `polylabel` need distance distortion to be acceptable over the feature.
4. Transform output points back to the source CRS when required.
5. Treat antimeridian-crossing, polar, or very large features as special cases. They may need splitting, wrapping, or a geodesic-capable workflow before planar processing.

A geographic CRS with coordinates in degrees is not appropriate for ordinary planar centroid or distance calculations. Do not interpret a tolerance in degrees as a ground distance.

## Python implementation

The following function expects valid `Polygon` or `MultiPolygon` features in a GeoDataFrame with a known CRS. It requires a projected working CRS, retains input attributes and index, and returns point geometry in the source CRS.

For multipolygons:

- `component_policy="whole"` leaves the geometry intact for point-on-surface. The chosen component is not explicitly ranked.
- `component_policy="largest_area"` selects the component with greatest area for point-on-surface or `polylabel`.
- `component_policy="largest_clearance"` selects the component whose approximate pole of inaccessibility has the greatest boundary clearance.
- Centroids are always computed for the whole geometry, regardless of component policy.

```python
import geopandas as gpd
from pyproj import CRS
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import polylabel


def polygon_representative_locations(
    gdf,
    *,
    method="inside",
    working_crs=None,
    component_policy="whole",
    tolerance=1.0,
):
    """
    Return one point per polygon feature.

    Parameters
    ----------
    gdf : geopandas.GeoDataFrame
        Must have a known CRS and Polygon or MultiPolygon active geometry.
    method : {"centroid", "inside", "polylabel"}
        "centroid" computes the planar area centroid of the whole feature.
        "inside" uses Shapely's representative_point().
        "polylabel" uses shapely.ops.polylabel().
    working_crs : CRS-like, optional
        Projected CRS for calculations. If omitted, the source CRS is used,
        but it must be projected.
    component_policy : {"whole", "largest_area", "largest_clearance"}
        Policy for selecting a component for "inside" and "polylabel".
        "whole" is meaningful for "inside"; for "polylabel" on a
        MultiPolygon, the largest-area component is selected.
    tolerance : float
        polylabel tolerance in working-CRS units.

    Returns
    -------
    geopandas.GeoDataFrame
        Input attributes and index with point geometry in the source CRS.
        Empty input geometries yield missing point geometries.
    """
    if gdf.crs is None:
        raise ValueError("Input GeoDataFrame must have a known CRS.")

    valid_methods = {"centroid", "inside", "polylabel"}
    if method not in valid_methods:
        raise ValueError(f"method must be one of {sorted(valid_methods)}")

    valid_policies = {"whole", "largest_area", "largest_clearance"}
    if component_policy not in valid_policies:
        raise ValueError(
            f"component_policy must be one of {sorted(valid_policies)}"
        )

    source_crs = CRS.from_user_input(gdf.crs)
    work_crs = CRS.from_user_input(working_crs or gdf.crs)
    if not work_crs.is_projected:
        raise ValueError(
            "Use a suitable projected working_crs for planar calculations."
        )

    if method == "polylabel" and tolerance <= 0:
        raise ValueError("tolerance must be greater than zero.")

    work = gdf.to_crs(work_crs) if work_crs != source_crs else gdf.copy()

    def polygon_parts(geom):
        if isinstance(geom, Polygon):
            return [geom]
        if isinstance(geom, MultiPolygon):
            return list(geom.geoms)
        raise TypeError(
            "Expected Polygon or MultiPolygon geometry; "
            f"received {geom.geom_type}."
        )

    def pole_and_clearance(part):
        pole = polylabel(part, tolerance=tolerance)
        clearance = pole.distance(part.boundary)
        return pole, clearance

    def select_component(geom, policy):
        parts = polygon_parts(geom)
        if len(parts) == 1:
            return parts[0]

        if policy == "whole":
            # polylabel requires a single Polygon; use an explicit,
            # deterministic fallback for that method.
            policy = "largest_area"

        if policy == "largest_area":
            return max(parts, key=lambda part: part.area)

        if policy == "largest_clearance":
            return max(
                parts,
                key=lambda part: pole_and_clearance(part)[1],
            )

        raise ValueError(f"Unsupported component policy: {policy}")

    points = []
    for geom in work.geometry:
        if geom is None or geom.is_empty:
            points.append(None)
            continue

        if not geom.is_valid:
            raise ValueError(
                "Invalid polygon geometry encountered. Repair or reject "
                "invalid geometries explicitly before computing locations."
            )

        if not isinstance(geom, (Polygon, MultiPolygon)):
            raise TypeError(
                "Expected Polygon or MultiPolygon geometry; "
                f"received {geom.geom_type}."
            )

        if method == "centroid":
            point = geom.centroid

        elif method == "inside":
            target = (
                geom
                if component_policy == "whole"
                else select_component(geom, component_policy)
            )
            point = target.representative_point()

        else:  # method == "polylabel"
            target = select_component(geom, component_policy)
            point = polylabel(target, tolerance=tolerance)

        points.append(point)

    attributes = work.drop(columns=[work.geometry.name]).copy()
    point_series = gpd.GeoSeries(
        points,
        index=work.index,
        crs=work.crs,
        name="geometry",
    )
    result = gpd.GeoDataFrame(
        attributes,
        geometry=point_series,
        crs=work.crs,
    )

    if work_crs != source_crs:
        result = result.to_crs(source_crs)

    return result
```

Example:

```python
# Choose and verify a suitable projected CRS for the data.
work_crs = "EPSG:32610"  # Example only; choose for the actual study area.

inside_points = polygon_representative_locations(
    polygons,
    method="inside",
    working_crs=work_crs,
    component_policy="largest_area",
)

label_points = polygon_representative_locations(
    polygons,
    method="polylabel",
    working_crs=work_crs,
    component_policy="largest_clearance",
    tolerance=5,  # Five units in the working CRS.
)

centroids = polygon_representative_locations(
    polygons,
    method="centroid",
    working_crs=work_crs,
)
```

If using an automatically estimated local CRS, inspect the result and confirm it is suitable for the data extent. Automatic UTM estimation is not a general solution for global, multi-zone, polar, or antimeridian-crossing datasets.

## Handling multipart and repaired geometries

Decide what a feature represents before reducing a `MultiPolygon` to one point:

- **Whole-feature centroid:** compute the centroid of the full multipolygon; it may fall in a gap between parts.
- **Any interior point:** compute `representative_point()` on the full valid geometry; the selected part is not ranked.
- **Largest component:** select by area, then compute the chosen point on that component.
- **Most label-friendly component:** calculate a pole for each component and select the one with greatest clearance.
- **All components:** explode or iterate over polygon parts and return one point per part, preserving the source feature ID and adding a part ID.

Invalid geometries should not be silently repaired during point generation. If repair is required, use an explicit process such as Shapely’s `make_valid`, inspect the resulting geometry types, and retain only polygonal parts according to a documented rule. Repair can produce a `GeometryCollection`, multiple polygons, or lower-dimensional remnants. Do not assume `buffer(0)` is a universally safe repair method.

## Common errors and how to avoid them

- **Centroid is outside the polygon:** This is expected for some shapes, holes, and multipart features. Use point on surface or `polylabel` if an interior point is required.
- **Coordinates look wrong or are far from the feature:** Check that the source CRS is correctly defined and that `to_crs` was used to transform coordinates. Assigning a CRS is not a transformation.
- **Distance tolerance is unreasonable:** Check the projected CRS units and set `polylabel` tolerance accordingly.
- **A multipolygon point is on an unexpected island:** Declare and implement a component-selection policy, or output a point per component.
- **Geometry is invalid or empty:** Inspect and handle these cases explicitly. Empty geometries should not be treated as successful results.
- **A collection or line geometry causes an error:** Extract polygonal parts under an explicit policy; do not pass arbitrary geometry collections into polygon-only processing.
- **Global data produces distorted or implausible results:** Use an appropriate regional projection, split special geometries where necessary, or choose a method that accounts for geodesic geometry.
- **A point on the boundary fails a strict `contains` test:** Use `covers` for the normal topological check and inspect precision or geometry validity if needed.
- **Z values appear to have no effect:** These methods are planar 2D operations; they do not compute a three-dimensional representative location.

## Expected outcomes

A successful workflow should produce point geometry with one output point per input feature, unless the workflow intentionally emits one point per component. Input attributes and feature identifiers should remain attached.

Expected properties by method:

- **Centroid:** represents the planar area centroid; may be outside the polygon.
- **Point on surface:** lies on or within the polygonal geometry, but may not be centrally located.
- **Polylabel:** lies within the selected polygon component and approximates the location with greatest boundary clearance; the approximation depends on tolerance.

Empty inputs may produce missing output geometries. Report these separately rather than presenting them as valid locations.

## Verification checklist

Verify results in the working CRS, where the calculation was performed:

1. **Output structure:** Confirm the output row count and index match the input, unless a per-component workflow intentionally changes them.
2. **Geometry type:** Non-empty outputs should be points.
3. **Missing values:** Count and report missing or empty source geometries and missing output points.
4. **Interior condition:** For point-on-surface and pole-of-inaccessibility results, confirm that the source polygon covers the point:
   ```python
   for polygon, point in zip(work.geometry, result_work.geometry):
       if point is not None and not polygon.covers(point):
           raise ValueError("Interior-location verification failed.")
   ```
   If a component was selected, check against that component or the full source geometry, as appropriate.
5. **Centroid condition:** Do not require a centroid to be covered. Instead, report how many centroids fall outside their source feature if that matters to the use case.
6. **Polylabel quality:** Check `point.distance(polygon.boundary)` for each result and confirm tolerance is appropriate. A smaller tolerance generally costs more computation but refines the approximation; it does not guarantee an exact solution.
7. **Visual inspection:** Map the source polygons with the points, especially for multipolygons, narrow features, holes, and unusual geometries.
8. **Round-trip CRS check:** If output was transformed back to the source CRS, verify its CRS metadata and spot-check locations after transformation. For topological verification, prefer the calculation CRS to avoid transformation and precision artifacts.

Use verification rules that match the method’s intended guarantee: an interior-point method should be covered by its polygon, while a centroid need not be.