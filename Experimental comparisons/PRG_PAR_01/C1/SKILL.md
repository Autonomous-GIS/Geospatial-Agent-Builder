---
name: python-gis-proximity
description: Reusable guidance for implementing, selecting, and validating geospatial proximity operations in Python GIS workflows.
---

# Python GIS Proximity Programming

## Purpose

Use this skill to design and implement proximity analysis with Python geospatial tools. Proximity analysis includes finding nearest features, measuring geometry-to-geometry distance, selecting features within a threshold, creating buffers, and calculating raster or network distances.

The central rule is: **define what “near” means before choosing an algorithm.** The right method depends on the geometry types, distance model, coordinate reference system (CRS), threshold semantics, and whether distance is measured in a straight line or along a network.

## 1. Clarify the analysis

Before writing code, establish:

1. **What is being compared?** Points, lines, polygons, raster cells, or network nodes and edges?
2. **What does distance mean?**
   - Minimum distance between geometries
   - Distance between centroids or representative points
   - Straight-line distance through space
   - Travel distance or time along a network
   - Distance from raster cells to target cells
3. **What is the unit?** Metres, feet, kilometres, or another unit?
4. **What is the output?** A distance value, nearest-feature ID, matched pairs, a buffer polygon, or a raster?
5. **How should ties and thresholds behave?**
   - Return one nearest feature or all equally nearest features?
   - Is a feature exactly at the threshold included?
   - Should unmatched records remain in the output?
6. **What geographic extent is involved?** A local study area, a large region, or a global dataset?

If these details are unclear, state a reasonable assumption or ask for clarification. Do not silently substitute centroid distance for geometry distance, or straight-line distance for network distance.

## 2. Choose the right distance model

### Planar distance

Use planar distance for local or regional analysis after transforming data into an appropriate projected CRS. Planar distance is what Shapely and GeoPandas geometry operations generally calculate.

For example, `geometry.distance(other_geometry)` measures the minimum two-dimensional Cartesian distance between geometries. It does not automatically calculate geodesic distance, and it does not account for elevation.

### Geodesic distance

Use geodesic distance when measurements must follow the Earth’s curved surface, especially for global or very large-area comparisons. Suitable approaches include `pyproj.Geod` or transforming coordinates and calculating ellipsoidal distances.

Do not interpret degree-based distances from longitude/latitude coordinates as metres. A degree of longitude varies in ground distance with latitude.

### Network distance or travel time

Use a routing graph when “near” means reachable along roads, paths, pipes, or another network. Euclidean proximity can identify nearby candidates, but it does not represent travel distance, travel time, network connectivity, or barriers. Libraries such as NetworkX or OSMnx can support network workflows.

### Geometry distance versus representative-point distance

- Geometry-to-geometry distance is the minimum distance between any points on the two geometries.
- Centroid distance measures between geometry centroids. A polygon centroid can lie outside a concave polygon or inside a hole.
- A representative interior point, such as Shapely’s `representative_point()`, is often preferable when a point inside a polygon is required.

State which definition is being used. It can change the result substantially.

## 3. CRS and units

### Rules

- Inspect the CRS of every input layer before measuring distance.
- If a CRS is missing, obtain it from reliable metadata or the data provider. Do not guess and assign one.
- Use `set_crs()` only to declare the CRS of coordinates already known to be in that CRS.
- Use `to_crs()` to transform coordinates from one CRS to another.
- For local planar measurements, select a suitable projected CRS for the study area. A local UTM CRS can be appropriate for compact areas, but not necessarily for areas spanning multiple zones or for broad regional/global analysis.
- Check the projected CRS’s units. Projected does not always mean metres; some CRSs use feet.

Example:

```python
# Choose this CRS based on the study area and required accuracy.
analysis_crs = "EPSG:32618"

sources_m = sources.to_crs(analysis_crs)
targets_m = targets.to_crs(analysis_crs)

# Distances returned by planar geometry operations use the CRS's coordinate units.
```

`estimate_utm_crs()` can help select a local UTM CRS for compact datasets, but it is not a universal CRS-selection strategy. Review the result, especially for datasets near zone boundaries or with a large extent.

## 4. Common proximity operations

### A. Nearest feature

Use `geopandas.sjoin_nearest()` to find the nearest feature in another layer. Project both layers first if the intended distance is planar.

```python
import geopandas as gpd

sources_m = sources.to_crs(analysis_crs)
targets_m = targets.to_crs(analysis_crs)

nearest = gpd.sjoin_nearest(
    sources_m,
    targets_m[["target_id", "geometry"]],
    how="left",
    distance_col="distance",
)
```

Expected behavior:

- Each source is matched to its nearest target.
- `distance` is reported in the units of the analysis CRS.
- With `how="left"`, sources without a match remain in the result, with missing target fields.
- Equally near targets may produce multiple rows for a source. Do not assume the result always has exactly one row per source.

Use `max_distance` to limit candidate matches when supported by the installed GeoPandas version:

```python
nearest = gpd.sjoin_nearest(
    sources_m,
    targets_m[["target_id", "geometry"]],
    how="left",
    max_distance=500,
    distance_col="distance",
)
```

Here, `500` is in the CRS units. With a left join, sources with no target within the maximum distance remain unmatched.

If exactly one target per source is required, define a deterministic tie-break rule, such as lowest target ID, highest priority, or a secondary attribute. Arbitrarily keeping the first row can make results depend on input order or library implementation.

### B. All features within a distance threshold

If the installed GeoPandas and spatial-index stack supports the `dwithin` predicate, use it for threshold-based matching:

```python
pairs = gpd.sjoin(
    sources_m,
    targets_m[["target_id", "geometry"]],
    how="inner",
    predicate="dwithin",
    distance=250,
)
```

This returns all matching pairs whose geometries are within the specified distance. The threshold is in CRS units. Confirm that the installed versions support `dwithin`; support depends on the underlying spatial-index stack as well as the GeoPandas API.

A spatial join with `predicate="intersects"` on buffered geometries is an alternative for some workflows, but buffering approximates circular boundaries with polygons and may affect results near the threshold. For exact threshold behavior, prefer a supported `dwithin` query or use the spatial index to generate candidates and then calculate exact geometry distances.

### C. Buffer

Use a buffer when the desired result is an area around each geometry or when another operation needs those areas.

```python
buffers = sources_m.copy()
buffers.geometry = buffers.geometry.buffer(100)
```

The buffer distance uses the CRS units. A buffer around a line or polygon is also valid; it expands the geometry by that distance.

Considerations:

- A buffer is a polygonal approximation to a curved boundary.
- The `resolution` parameter controls the number of segments used to approximate each quarter-circle in Shapely versions that expose this parameter.
- Decide whether to retain one buffer per input feature or dissolve buffers into a combined area.
- Do not buffer longitude/latitude coordinates when the intended distance is in metres.

### D. Direct geometry distance

For a small number of comparisons, calculate distances directly:

```python
distance = geometry_a.distance(geometry_b)
```

This returns the minimum planar distance in coordinate units. It is not geodesic. For many features, avoid nested Python loops; use GeoPandas spatial joins, Shapely vectorized operations, or a spatial index to reduce candidate comparisons.

### E. Closest points between geometries

To locate the points on two geometries that realize their minimum separation, use Shapely’s `nearest_points`:

```python
from shapely.ops import nearest_points

point_on_a, point_on_b = nearest_points(geometry_a, geometry_b)
```

This is useful for finding a closest location, not just a distance. The geometries should use a suitable planar CRS if the result is intended to represent metric distances and locations.

### F. Raster proximity

For a raster distance-to-target calculation, define which cells count as target cells and confirm the raster’s CRS, transform, resolution, and NoData behavior.

A common method is `scipy.ndimage.distance_transform_edt()`. It calculates distance from each non-zero cell to the nearest zero cell. With a projected, north-up raster whose pixels are not rotated or sheared:

```python
import numpy as np
from scipy.ndimage import distance_transform_edt

# target_mask is True for target cells and False otherwise.
# The distance transform measures from each cell to the nearest zero cell,
# so invert the mask to make target cells zero.
dist = distance_transform_edt(
    ~target_mask,
    sampling=(abs(pixel_height), abs(pixel_width)),
)
dist[target_mask] = 0
```

This measures between pixel centers and uses the `sampling` values as pixel spacing. It does not automatically measure distance to target-cell boundaries. The simple spacing method assumes a north-up grid without rotation or shear; reproject or use an appropriate method for more complex transforms. Decide explicitly how NoData cells should affect distance calculations.

## 5. Implementation guidance

### Validate inputs before analysis

Check:

- Both layers have a known CRS.
- The geometries are non-empty and of expected types.
- IDs used to identify features are present and suitably unique.
- The analysis CRS is suitable for the study extent and the required units.
- Invalid geometries are handled intentionally.

Invalid geometries can cause failures or unexpected overlay results. Inspect validity first. Use a repair operation, such as Shapely’s `make_valid`, only when appropriate; repair can change geometry structure or meaning. Record how many features were changed, dropped, or left unusable.

### Preserve identifiers and output meaning

Keep stable source and target IDs in results. After a spatial join, inspect generated index columns and attribute names to confirm which record is which. Rename or retain columns deliberately rather than relying on ambiguous names.

If output geometries should remain in the original CRS, calculate in the analysis CRS and transform the resulting geometry back afterward. Distance values are still in the analysis CRS’s units; document that explicitly.

### Scale to large datasets

Spatial joins and nearest-neighbor operations generally use spatial indexes to avoid comparing every possible pair. For large workloads:

- Filter to the study area and relevant feature types before matching.
- Retain only needed columns in joins.
- Use a suitable spatial index and supported predicates.
- Avoid materializing all pairwise distances unless the task requires them.
- For repeated queries against the same targets, build or reuse an index where the library API permits.

### Handle nulls, empties, and duplicates

- Exclude or report null and empty geometries before distance operations.
- Treat missing nearest matches as expected outcomes when a maximum search distance is applied.
- Check for duplicate target IDs if IDs are meant to uniquely identify features.
- Decide whether multipart geometries should remain intact or be exploded into parts. Exploding can change which component is considered nearest and may produce multiple matches for one original feature.

## 6. Frequent errors and how to avoid them

| Error | Why it is a problem | Better approach |
|---|---|---|
| Measuring in longitude/latitude degrees | Units are angular and vary geographically | Transform to a suitable projected CRS or use a geodesic method |
| Using `set_crs()` to transform coordinates | It relabels coordinates without changing them | Use `to_crs()` for coordinate transformation |
| Assuming a projected CRS uses metres | Some projected CRSs use feet or other units | Inspect CRS axis units and document distance units |
| Using centroid distance when geometry distance was requested | Centroids may not represent the closest locations | Use geometry distance, or state and justify a representative-point method |
| Treating nearest as network-nearest | Straight-line proximity ignores routes and barriers | Use a network graph for travel distance or time |
| Assuming `sjoin_nearest()` always returns one row per source | Ties can produce multiple nearest matches | Define a tie policy and test row counts |
| Applying buffers in geographic coordinates | The buffer radius is in degrees, not metres | Project to a suitable CRS before buffering |
| Using a broad or unsuitable projection | Distances may have unacceptable distortion | Select a CRS appropriate to extent and accuracy needs |
| Ignoring empty or invalid geometries | Operations may fail or silently omit records | Validate and report geometry issues before analysis |
| Assuming threshold matching is inclusive without testing | Boundary behavior and floating-point precision matter | Define the rule and test features at, just below, and just above the threshold |
| Using a centroid for a concave polygon as an interior point | The centroid may fall outside the polygon | Use `representative_point()` when an interior point is required |

## 7. Assumptions to document

For every proximity result, record the relevant assumptions:

- Distance definition: geometry-to-geometry, centroid-to-centroid, geodesic, or network-based.
- CRS used for calculation and its units.
- Threshold value and whether the boundary is inclusive.
- Treatment of ties, unmatched records, invalid geometries, and multipart geometries.
- Whether buffers or raster-cell distances are approximations.
- Any filtering, exclusions, or geometry repairs applied.
- Software versions when behavior depends on GeoPandas, Shapely, GEOS, PyProj, SciPy, or a spatial-index implementation.

## 8. Verify correctness

Do not rely on successful execution alone. Check that the output matches the intended definition.

### Basic checks

1. **CRS and units:** Confirm all calculation geometries use the intended CRS and that distance units are understood.
2. **Counts:** Compare input counts, matched counts, unmatched counts, and output pair counts against expectations.
3. **Nulls and empties:** Confirm that no unexpected null or empty geometries entered the calculation.
4. **Distance range:** Check for negative, infinite, or implausibly large distances.
5. **Nearest consistency:** For matched nearest pairs, verify that the reported distance agrees with a direct geometry-distance calculation on a sample.
6. **Threshold rule:** Confirm every returned threshold match meets the required distance rule and that features just outside the threshold are excluded.
7. **Ties:** Test cases with equidistant targets and confirm the chosen tie policy.
8. **Visual inspection:** Plot a representative sample of sources, targets, buffers, or matched pairs, especially near boundaries and outliers.

### Useful invariants and tests

- A geometry’s distance to itself should be zero.
- Geometry distance should be symmetric: `a.distance(b) == b.distance(a)` within a numerical tolerance.
- A nearest match’s distance should not exceed the distance to any other candidate target.
- Buffer radius and reported CRS units should agree.
- A geometry pair exactly on a threshold should behave according to the documented inclusive/exclusive rule.
- Results for a small subset should agree with a transparent brute-force calculation.
- If converting results between CRSs, the IDs and intended features should remain unchanged.

Use a small test dataset with known answers before running a large workflow. Include cases for no match, one match, tied nearest features, threshold boundary cases, multipart geometries, empty geometries, and invalid geometries where relevant.

## 9. Expected outputs

Choose output structure to match the question:

- **Nearest-feature analysis:** one or more rows per source with source ID, target ID, and distance; unmatched sources may have null target fields.
- **Threshold matching:** one row per qualifying source-target pair, with distance if requested.
- **Buffer analysis:** geometries representing the area within the specified distance of each input geometry.
- **Closest-point analysis:** closest locations on both geometries and optionally their distance.
- **Raster proximity:** a raster of distances with documented units, target-cell definition, and NoData behavior.
- **Network proximity:** path distance or travel time and, where required, the route or network path used.

A good result is not merely a number or geometry. It also makes its CRS, units, matching semantics, exclusions, and limitations clear.