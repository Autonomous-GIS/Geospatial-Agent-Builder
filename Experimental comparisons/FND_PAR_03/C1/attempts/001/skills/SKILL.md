# Python GIS Skill: Polygon Shape Analysis

## Purpose

Analyze polygon geometry and quantify its shape using Python geospatial tools. Produce interpretable, reproducible metrics while accounting for coordinate reference systems (CRSs), geometry validity, holes, multipart features, measurement units, and scale.

Use this skill when comparing polygon form, screening geometries, summarizing boundaries, or preparing shape attributes for mapping or statistical analysis. Shape metrics describe geometry; they do **not** by themselves explain spatial relationships, causes, or quality.

## Core principles

1. **Choose a suitable projected CRS before measuring.** Planar area, length, and shape metrics computed directly in longitude/latitude are generally invalid because angular units are not uniform linear units.
2. **State the measurement convention.** For example, perimeter may include hole boundaries; a multipart feature may be measured as one feature or component by component.
3. **Treat metrics as scale- and resolution-dependent.** Boundary detail, digitizing tolerance, and generalization can strongly affect perimeter-based metrics.
4. **Check geometry before analysis.** Empty, invalid, zero-area, or non-polygonal geometries require explicit handling.
5. **Do not interpret one metric in isolation.** Use metrics suited to the question, document their definitions, and inspect representative geometries.

## Workflow

1. **Clarify the analysis**
   - Identify the unit of analysis: feature, polygon component, or dataset summary.
   - Decide whether multipart features should be kept together or split into components.
   - Decide how holes are treated. Shapely’s `length` includes interior-ring boundaries; its `area` subtracts holes.
   - Specify the intended measurement units and any required output fields.

2. **Inspect the input**
   - Confirm the geometry column, CRS, geometry types, feature identifiers, and missing values.
   - Check validity and empties before calculating metrics.
   - Review multipart features, holes, slivers, and unusually small or large polygons.

3. **Select and document a CRS**
   - Use a suitable local or regional projected CRS for planar shape measurements.
   - A UTM zone can be suitable for a local study area, but may be inappropriate for large, cross-zone, polar, or dateline-crossing datasets.
   - An equal-area CRS is appropriate when area comparisons are primary; it does not necessarily preserve lengths, angles, or shape.
   - For perimeter and shape metrics, choose a projection with low distortion over the study area. For wide extents, consider regional methods or report projection limitations.
   - Do not assume projected units are metres. They may be feet or another unit.

4. **Calculate metrics**
   - Prefer a small set of metrics that directly answers the question.
   - Keep metric definitions, units, and multipart conventions with the output.

5. **Validate results**
   - Check expected mathematical relationships and investigate exceptions.
   - Compare selected results with a map and, where useful, an independent calculation.
   - Record geometry repairs, discarded remnants, CRS choices, software versions, and analysis parameters.

## Common polygon metrics

Let \(A\) be polygon area, \(P\) its perimeter, and \(H\) its convex hull.

| Metric | Definition | Interpretation and cautions |
|---|---|---|
| Area | \(A\) | In squared CRS units. Holes are subtracted. |
| Perimeter | \(P\) | In CRS units. Shapely includes both exterior and interior ring lengths and sums boundaries for multipart geometries. |
| Isoperimetric quotient / circularity | \(4\pi A/P^2\) | Near 1 for a disk; smaller values indicate a less compact boundary. Sensitive to boundary detail and holes. |
| Solidity | \(A/A_H\), where \(A_H\) is convex-hull area | Near 1 for a convex, filled shape. For multipart geometries, gaps between components reduce this feature-level value. |
| Perimeter convexity ratio | \(P_H/P\) | Near 1 for convex shapes. The denominator includes holes when using Shapely’s geometry length. |
| Bounding-box fill | \(A/A_B\) | Fraction of the axis-aligned bounding box occupied by the polygon. Depends on map-axis orientation. |
| Rotated-rectangle fill | \(A/A_R\) | Fraction of the minimum-area rotated bounding rectangle occupied by the polygon. |
| Elongation | \(L/S\) | Long side divided by short side of the minimum rotated rectangle. At least 1; can be unstable for nearly square shapes. |
| Orientation | Angle of the long side of the minimum rotated rectangle | Axial direction relative to the projected x-axis, not a compass bearing. Unstable for nearly square or irregular shapes. |

Metric names and formulas are not universal across software or disciplines. Store the formula or a citation in metadata when results need to be compared with other products.

## Metric selection: how and when

- **Compactness or circularity:** Use to compare overall boundary compactness. It is sensitive to fine boundary detail, resolution, and holes.
- **Solidity:** Use to measure concavity or occupied area relative to the convex hull. For multipart features, it also reflects separation between components.
- **Bounding rectangles and elongation:** Use to describe directional extent and rectangular occupancy. The axis-aligned box is sensitive to map rotation; the rotated box is less so.
- **Orientation:** Use for broad directional patterns, not as a stable property of nearly square or highly irregular polygons. Treat orientation as an axial angle: directions 0° and 180° are equivalent.
- **Component-level analysis:** Use when multipart features represent separate real-world objects. Feature-level area, perimeter, solidity, and orientation may conceal substantial differences among components.
- **Area and perimeter alone:** Use as basic size descriptors, not as complete measures of shape. The same area can have very different boundaries.

## Implementation guidance

Recommended Python packages:

- `geopandas` for tabular and vector workflows.
- `shapely` for geometry operations.
- `pyproj` for CRS information and transformations.
- `numpy` or `pandas` for summaries and downstream analysis.

The following implementation assumes **valid, non-empty Polygon or MultiPolygon geometries already in an appropriate projected CRS**. It returns measurements in the CRS’s linear units and squared linear units; it does not silently repair geometry.

```python
import math

from shapely.geometry import Polygon, MultiPolygon


def polygon_shape_metrics(geom):
    """Return planar shape metrics for a valid Polygon or MultiPolygon.

    Lengths use the geometry's CRS units; areas use squared CRS units.
    Shapely geometry.length includes interior-ring boundaries.
    """
    if geom is None or geom.is_empty:
        raise ValueError("Geometry is missing or empty.")
    if not isinstance(geom, (Polygon, MultiPolygon)):
        raise TypeError(f"Expected Polygon or MultiPolygon, got {geom.geom_type}.")
    if not geom.is_valid:
        raise ValueError("Geometry is invalid; inspect or repair it explicitly.")

    area = geom.area
    perimeter = geom.length

    if area <= 0 or perimeter <= 0:
        raise ValueError("Geometry must have positive area and perimeter.")

    hull = geom.convex_hull
    hull_area = hull.area
    hull_perimeter = hull.length

    min_rect = geom.minimum_rotated_rectangle
    if not isinstance(min_rect, Polygon):
        raise ValueError("Minimum rotated rectangle is degenerate.")

    # A non-degenerate rectangle has four distinct corners and a closing point.
    corners = list(min_rect.exterior.coords)[:-1]
    if len(corners) != 4:
        raise ValueError("Could not determine minimum-rectangle dimensions.")

    edges = []
    for i in range(4):
        x1, y1 = corners[i]
        x2, y2 = corners[(i + 1) % 4]
        dx, dy = x2 - x1, y2 - y1
        edges.append((math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))))

    lengths = [length for length, _ in edges]
    short_side = min(lengths)
    long_side = max(lengths)

    # Orientation is an axis, so normalize to [-90, 90).
    long_edge_angle = max(edges, key=lambda item: item[0])[1]
    orientation_deg = ((long_edge_angle + 90) % 180) - 90

    bounds_width = geom.bounds[2] - geom.bounds[0]
    bounds_height = geom.bounds[3] - geom.bounds[1]
    bounds_area = bounds_width * bounds_height

    return {
        "area": area,
        "perimeter": perimeter,
        "circularity": 4 * math.pi * area / perimeter**2,
        "solidity": area / hull_area if hull_area > 0 else math.nan,
        "perimeter_convexity": (
            hull_perimeter / perimeter if perimeter > 0 else math.nan
        ),
        "bbox_fill": area / bounds_area if bounds_area > 0 else math.nan,
        "rotated_rect_fill": area / min_rect.area if min_rect.area > 0 else math.nan,
        "elongation": long_side / short_side if short_side > 0 else math.nan,
        "orientation_deg": orientation_deg,
    }
```

Example GeoPandas usage:

```python
import geopandas as gpd
import pandas as pd

gdf = gpd.read_file("polygons.gpkg")

if gdf.crs is None:
    raise ValueError("Input CRS is unknown; assign or determine it before measuring.")
if gdf.crs.is_geographic:
    raise ValueError("Reproject to a suitable projected CRS before planar analysis.")

# Select an appropriate projected CRS for the study area before this step.
# Example only; do not use a projected CRS merely because it is projected.
metrics = pd.DataFrame(
    [polygon_shape_metrics(geom) for geom in gdf.geometry],
    index=gdf.index,
)

result = gdf.join(metrics)
```

For a local dataset, `GeoDataFrame.estimate_utm_crs()` can suggest a UTM CRS, but inspect whether the study area fits that zone and whether its distortion is acceptable. After choosing a CRS, reproject with `gdf.to_crs(target_crs)`. Keep the original CRS and the measurement CRS in the deliverable’s metadata.

### Geometry validity and repair

- Check `geom.is_valid` and `geom.is_empty`; use `GeoSeries.is_valid` and `GeoSeries.is_empty` for dataset-wide checks.
- Use `shapely.make_valid` when a repair is justified and document that geometries changed.
- A repair can return a `GeometryCollection` or include non-polygonal remnants. Decide explicitly whether to retain only polygonal parts, how to combine them, and whether discarded parts matter.
- Do not use `buffer(0)` as an undocumented universal repair. It may change geometry and is not a substitute for inspecting the problem.
- Recheck validity, geometry type, area, and feature count after any repair.

### Multipart features and holes

A `MultiPolygon` is measured as one feature by the example above: area and length are aggregated, while the convex hull and bounding rectangle span all components. This can make feature-level solidity, elongation, and orientation describe the distribution of components rather than the shape of any single component.

If individual components are the meaningful units, explode multipart geometries before measuring, retain a parent-feature identifier, and calculate component-level metrics. If both scales matter, report both feature-level and component-level results.

## Assumptions and limitations

- Measurements are planar: they assume the projected coordinate space is suitable for the study area.
- The example does not convert units. For example, a CRS measured in feet yields perimeter in feet and area in square feet.
- The example includes hole boundaries in perimeter, while holes reduce area.
- Shape metrics depend on geometry resolution, digitizing practices, and generalization. Perimeter-based metrics can change substantially when a boundary is densified or simplified.
- Minimum rotated rectangles can change orientation sharply for nearly square or irregular geometries.
- A single feature-level metric can hide within-feature variation, especially for multipart geometries.
- No universal threshold defines “compact,” “elongated,” or “irregular.” Establish thresholds for the application and validate them against representative examples.
- Comparisons across regions require a consistent, appropriate measurement method and consideration of projection distortion.

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Measuring in longitude/latitude | Degrees are not uniform linear units; planar area and length are misleading. | Reproject to a suitable CRS or use an explicitly geodesic method. |
| Assuming every projected CRS uses metres | Values may be in feet or other units. | Inspect CRS axis units and label output accordingly. |
| Comparing different CRSs or conventions | Differences may reflect measurement choices rather than shape. | Use consistent methods; document CRS, units, hole treatment, and multipart policy. |
| Ignoring invalid or empty geometries | Operations may fail or yield unreliable results. | Check validity and empties; repair only with explicit review. |
| Treating multipart features as single objects without checking | Feature-level metrics can describe component spacing instead of component shape. | Inspect multipart features; report component-level metrics when appropriate. |
| Interpreting circularity as resolution-independent | Small boundary changes can alter perimeter and therefore circularity. | Standardize scale, resolution, and preprocessing; perform sensitivity checks. |
| Treating orientation as a bearing | The returned angle is relative to projected x/y axes and is axial. | Convert carefully if a bearing is needed and account for projection/grid north. |
| Using thresholds without validation | Metric distributions depend on geometry and application. | Inspect maps and distributions; justify thresholds with domain knowledge. |

## Expected outcomes

A successful analysis should produce:

- One output row per analyzed feature, or per component if explicitly exploded.
- Clearly named metrics with documented formulas, units, and CRS.
- Explicit handling or reporting of missing, empty, invalid, and repaired geometries.
- Values that satisfy expected geometric constraints, subject to small floating-point tolerance.
- A reproducible record of software versions, CRS, preprocessing, multipart policy, and measurement conventions.

Do not expect a shape metric alone to classify features correctly or explain why a shape exists. Treat it as a geometric descriptor.

## Verification checklist

1. **Input checks**
   - Confirm the CRS is known and appropriate.
   - Check for missing, empty, invalid, and non-polygonal geometries.
   - Compare feature and component counts before and after preprocessing.

2. **Metric invariants**
   - Area, perimeter, and rectangle dimensions should be positive for non-degenerate polygons.
   - Solidity and bounding-box or rotated-rectangle fill should generally be in \([0, 1]\), allowing a small numerical tolerance.
   - Circularity should generally be in \((0, 1]\) for valid planar polygons using the stated perimeter convention.
   - Elongation should be at least 1, allowing a small numerical tolerance.
   - Investigate values outside these ranges rather than clipping them automatically.

3. **Visual and independent checks**
   - Map a sample of high and low metric values, including outliers and multipart features.
   - Compare a few area and perimeter values with an independent GIS or a hand-checkable simple polygon.
   - Confirm that holes and multipart components are represented as intended.
   - Repeat the analysis after a reasonable change in boundary resolution or projection when sensitivity is important.

4. **Reproducibility**
   - Save the measurement CRS, units, metric definitions, geometry-repair decisions, and package versions alongside the results.
   - Preserve a stable feature identifier so output metrics can be traced back to source geometries.