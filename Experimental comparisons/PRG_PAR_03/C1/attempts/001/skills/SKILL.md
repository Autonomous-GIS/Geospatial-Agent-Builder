---
name: python-point-in-polygon
description: Reusable guidance for performing, validating, and explaining point-in-polygon analysis with Python GIS tools.
---

# Python GIS: Point-in-Polygon Analysis

## Purpose

Use this skill to determine which polygon or polygons contain each point, count points by polygon, or identify points that have no polygon match. The default implementation uses GeoPandas and Shapely.

A point-in-polygon result depends on more than geometry: coordinate reference systems, boundary rules, polygon overlaps, and the desired output shape all affect the answer. Establish these choices before running the analysis, and report them with the results.

## Decision checklist

Before analyzing data, establish:

1. **Input geometry:** Are the point and polygon layers the expected geometry types?
2. **CRS:** Do both layers have a known, matching coordinate reference system?
3. **Boundary rule:** Should points on polygon edges count as inside?
4. **Overlap rule:** Can a point match more than one polygon? If so, should all matches be kept or should the data be resolved to one polygon?
5. **Output:** Is the task to create point-to-polygon matches, counts per polygon, unmatched points, or a polygon layer with counts?
6. **Data quality:** Are geometries missing, empty, or invalid?

Do not make an unstated choice about boundary points or overlapping polygons.

## Core concepts

### Predicates and boundary behavior

A spatial predicate describes a relationship between two geometries. In a GeoPandas spatial join, the predicate is evaluated as:

```text
left_geometry predicate right_geometry
```

Common choices for points and polygons:

| Predicate | Example join orientation | Boundary behavior |
|---|---|---|
| `within` | points left, polygons right | A point on the polygon boundary is generally not within it. |
| `contains` | polygons left, points right | Equivalent directional relationship to `within`; boundary is excluded. |
| `covers` | polygons left, points right | Includes points on the polygon boundary. |
| `covered_by` | points left, polygons right | Boundary-inclusive counterpart to `covers`, if supported by the installed stack. |
| `intersects` | either orientation | Includes boundary contact; can also match geometries that touch. |

For the ordinary strict-interior rule, use points on the left and polygons on the right with `predicate="within"`. For boundary-inclusive matching, use polygons on the left and points on the right with `predicate="covers"`. This reverse orientation avoids relying on support for `covered_by`.

Boundary-inclusive rules can produce multiple matches for a point lying on a shared edge. They do not, by themselves, define which polygon owns that point.

### CRS and geometry operations

- Both layers must have a defined CRS and must use the same CRS before a spatial join.
- `set_crs()` assigns CRS metadata; it does **not** transform coordinates. Use it only when the coordinates’ actual CRS is known and the metadata is missing or incorrect.
- `to_crs()` transforms coordinates. Use it when converting a layer from a known source CRS to the other layer’s CRS.
- Point-in-polygon topology is evaluated on the geometries as represented in their CRS. For local datasets, a suitable projected CRS is often a sensible working CRS. For global or antimeridian-crossing data, inspect the data and CRS carefully; planar operations can be misleading in such cases.
- Area, distance, and buffer operations have additional CRS requirements. In particular, do not interpret distances or areas in longitude/latitude coordinates as metres or square metres.

### Spatial joins and output cardinality

A spatial join returns matching pairs, not necessarily one row per input point. A point may have:

- no matches, if it is outside all polygons;
- one match, if it is inside exactly one polygon;
- multiple matches, if polygons overlap or boundary rules permit multiple matches.

Keep all matches unless the task explicitly requires one polygon per point. If one match is required, define a defensible resolution rule, such as a priority attribute, smallest containing polygon, or an authoritative boundary layer. Do not silently select the first result.

## Recommended workflow

1. Load the data and inspect CRS, geometry types, row counts, and identifiers.
2. Confirm or transform the CRS.
3. Check missing, empty, and invalid geometries; decide whether to reject, repair, or exclude them.
4. Select and document the boundary rule.
5. Run the spatial join.
6. Inspect duplicate point matches and unmatched points.
7. Aggregate only after deciding how overlaps and boundary matches should be handled.
8. Validate counts and sample matches independently.
9. Preserve source identifiers and record the analysis choices.

## Implementation

### Validate inputs and generate match pairs

This implementation returns one row per point–polygon match. Its temporary identifiers are row positions in the input layers; replace them with stable source IDs when available.

```python
import geopandas as gpd
import numpy as np


def point_polygon_matches(points, polygons, boundary="exclude"):
    """
    Return a GeoDataFrame with one row per point–polygon match.

    Parameters
    ----------
    points : geopandas.GeoDataFrame
        Point geometries with a defined CRS.
    polygons : geopandas.GeoDataFrame
        Polygon or MultiPolygon geometries with a defined CRS.
    boundary : {"exclude", "include"}
        "exclude": polygon interior only (within).
        "include": include boundary points (polygon covers point).

    Returns
    -------
    geopandas.GeoDataFrame
        Columns: point_id, polygon_id, geometry.
        Geometry is the matched point geometry.
    """
    if points.crs is None or polygons.crs is None:
        raise ValueError("Both layers must have a defined CRS.")
    if points.crs != polygons.crs:
        raise ValueError(
            "CRSs differ. Reproject one layer with to_crs() before joining."
        )
    if boundary not in {"exclude", "include"}:
        raise ValueError("boundary must be 'exclude' or 'include'.")

    p = points.geometry.reset_index(drop=True)
    a = polygons.geometry.reset_index(drop=True)

    if p.isna().any() or p.is_empty.any():
        raise ValueError("Points contain missing or empty geometries.")
    if a.isna().any() or a.is_empty.any():
        raise ValueError("Polygons contain missing or empty geometries.")

    point_types = set(p.geom_type)
    polygon_types = set(a.geom_type)
    if not point_types.issubset({"Point"}):
        raise ValueError(f"Expected Point geometries; found {point_types}.")
    if not polygon_types.issubset({"Polygon", "MultiPolygon"}):
        raise ValueError(
            f"Expected Polygon or MultiPolygon geometries; found {polygon_types}."
        )

    if (~a.is_valid).any():
        raise ValueError(
            "Invalid polygon geometries found. Inspect and repair them explicitly "
            "before joining."
        )

    point_layer = gpd.GeoDataFrame(
        {"point_id": np.arange(len(points))},
        geometry=p,
        crs=points.crs,
    )
    polygon_layer = gpd.GeoDataFrame(
        {"polygon_id": np.arange(len(polygons))},
        geometry=a,
        crs=polygons.crs,
    )

    if boundary == "exclude":
        joined = gpd.sjoin(
            point_layer,
            polygon_layer,
            how="inner",
            predicate="within",
        )
        result = joined[["point_id", "polygon_id", "geometry"]].copy()
    else:
        # covers is evaluated as polygon covers point, so polygons are left.
        joined = gpd.sjoin(
            polygon_layer,
            point_layer,
            how="inner",
            predicate="covers",
        )
        result = joined[["point_id", "polygon_id"]].copy()
        result = result.merge(
            point_layer[["point_id", "geometry"]],
            on="point_id",
            how="left",
            validate="many_to_one",
        )
        result = gpd.GeoDataFrame(result, geometry="geometry", crs=points.crs)

    return result.reset_index(drop=True)
```

The function rejects invalid polygons rather than silently repairing them. Geometry repair can change topology or boundaries; inspect the repaired output and document the method if repair is needed. Depending on the installed GeoPandas, Shapely, and spatial-index packages, supported predicates can vary. If a predicate is unavailable, check the installed versions and spatial-index support rather than substituting a different predicate without reviewing its semantics.

### Reproject a layer when necessary

Only transform a layer when its source CRS is known:

```python
if points.crs is None or polygons.crs is None:
    raise ValueError("Determine the source CRS before analysis.")

if points.crs != polygons.crs:
    polygons = polygons.to_crs(points.crs)
```

Do not assign a guessed CRS to make the join run. Confirm the coordinate metadata from the data source or its documentation.

### Count points by polygon, including zero-count polygons

The match table can be grouped by polygon. Starting from all polygons ensures polygons with no matches receive a count of zero.

```python
matches = point_polygon_matches(points, polygons, boundary="exclude")

counts = (
    matches.groupby("polygon_id")
    .size()
    .reindex(range(len(polygons)), fill_value=0)
)

polygons_with_counts = polygons.reset_index(drop=True).copy()
polygons_with_counts["point_count"] = counts.to_numpy()
```

With overlapping polygons, a point may contribute to more than one polygon’s count. If that is not desired, resolve multiple matches using an explicit rule before aggregation.

### Find unmatched points and diagnose multiple matches

```python
match_count_by_point = (
    matches.groupby("point_id")
    .size()
    .reindex(range(len(points)), fill_value=0)
)

unmatched_point_ids = match_count_by_point[match_count_by_point == 0].index
multiply_matched_point_ids = match_count_by_point[match_count_by_point > 1].index
```

These checks are useful for both strict-interior and boundary-inclusive joins. Multiple matches are not automatically errors; they can indicate polygon overlaps or shared-boundary points.

## Assumptions to state

A result is reproducible only if its key choices are known. Record, as appropriate:

- source layers and stable identifiers;
- CRS used for the analysis and any transformations;
- boundary policy (`within` or boundary-inclusive `covers`);
- whether all matches were retained or a single-match rule was applied;
- treatment of missing, empty, or invalid geometries;
- whether overlapping polygons are allowed;
- software versions when predicate support or processing behavior matters.

## Common errors and remedies

| Error or symptom | Likely cause | Remedy |
|---|---|---|
| Join returns no matches | CRS mismatch, incorrect CRS metadata, coordinates in a different area, or genuinely non-overlapping data | Check CRS definitions and inspect coordinates and layer extents before changing anything. |
| One layer has no CRS | Missing metadata | Determine the actual source CRS; assign it only when known, then transform if needed. |
| Boundary points are missing | `within` excludes polygon boundaries | Use boundary-inclusive logic if appropriate, and inspect whether shared edges create multiple matches. |
| Counts exceed the number of points | Overlapping polygons or multiple boundary matches | Inspect per-point match counts; retain all matches or apply an explicit allocation rule. |
| Some polygons are absent from grouped output | Grouping only returned matches drops zero-match polygons | Reindex against all polygon IDs and fill missing counts with zero. |
| Spatial join reports an unsupported predicate | Installed GeoPandas or spatial-index stack does not support it | Check supported predicates and package versions; preserve the intended boundary rule when choosing an alternative. |
| Invalid geometries cause failures or unexpected matches | Polygon topology is invalid | Inspect invalid features and repair them using an explicit, documented method. Recheck geometry type and validity afterward. |
| Results are unstable after sorting or joining | Temporary row-position IDs were mistaken for permanent IDs | Carry stable source keys through the workflow and use them for reporting. |
| “Inside” is confused with “touches” | A broad predicate such as `intersects` was used without considering semantics | Choose the predicate that matches the stated boundary rule; `intersects` is not a general substitute for strict containment. |

## Verification and quality checks

Perform checks that match the intended result:

1. **Input checks:** Confirm CRS equality, expected geometry types, and absence—or documented handling—of missing, empty, and invalid geometries.
2. **Match cardinality:** Count matches per point. Investigate points with multiple matches and explain whether they result from overlaps or boundary behavior.
3. **Unmatched points:** Review a sample of unmatched points on a map or against known locations. Outside points may be expected.
4. **Zero-count polygons:** Confirm the polygon output retains every input polygon and that unmatched polygons have count zero.
5. **Count accounting:** For a non-overlapping layer under a rule that assigns each included point to at most one polygon, the sum of polygon counts should equal the number of matched points. With overlaps or boundary-inclusive matches, this equality may not hold.
6. **Independent spot checks:** For a small sample, compare join results with direct Shapely predicates on the same geometries and CRS. Include an interior point, an exterior point, and a boundary point when possible.
7. **Visual inspection:** Plot polygons, matched points, unmatched points, and multiple-match points with distinct styles. This can expose CRS mistakes, unexpected gaps, or boundary effects.
8. **Reproducibility:** Preserve the chosen predicate, overlap policy, CRS, and stable identifiers with the output or analysis metadata.

A successful spatial join only confirms that the software evaluated the requested predicate. It does not confirm that the CRS, boundary policy, polygon layer, or overlap rule was appropriate; those require separate verification.