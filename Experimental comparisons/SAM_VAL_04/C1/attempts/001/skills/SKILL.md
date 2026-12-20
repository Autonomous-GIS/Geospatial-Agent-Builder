---
name: geospatial-distance-measurement
description: Choose, calculate, and validate distances in Python GIS workflows, including point-to-point, feature-to-feature, nearest-neighbor, raster, and network distances.
---

# Geospatial Distance Measurement in Python

## Purpose

Use this skill whenever a GIS task asks how far apart locations or features are, which feature is nearest, or how to create or interpret a distance surface. Choose the distance method to match the question: “distance” may mean straight-line distance, ellipsoidal distance, travel distance, or accumulated cost, and these are not interchangeable.

## Core principles

1. **Define what is being measured.** Identify the source and target geometries, whether the desired distance is between points or whole features, and whether the question concerns straight-line, network, or cost distance.
2. **Check the coordinate reference system (CRS) before calculating.** Most Python geometry distance operations are planar and use the coordinate units of the CRS.
3. **Make units explicit.** Record the calculation CRS, the method, and the output units.
4. **Validate results.** Check plausible ranges, known examples, geometry quality, and the assumptions behind the calculation.

## Choose the appropriate distance

| Question | Recommended method | Important limitation |
|---|---|---|
| Straight-line distance between features in a local or regional area | Planar geometry distance in a suitable projected CRS | Accuracy depends on projection and area of use |
| Point-to-point distance over long distances, across large regions, or near the poles | Ellipsoidal geodesic distance | Point-to-point geodesic distance is not automatically the geodesic minimum between arbitrary geometries |
| Nearest feature among many points or geometries | Projected spatial join or spatial index | Ties and output distance units require attention |
| Distance through roads, paths, rivers, or another connected network | Network routing | Requires a suitable network and routing assumptions |
| Distance accounting for barriers, slope, or movement cost | Raster or graph cost-distance analysis | Not equivalent to straight-line distance |
| Distance from every raster cell to a target | Euclidean distance transform or GIS distance tool | Pixel size, transform, and grid geometry affect the result |

## 1. Inspect and prepare data

For each layer, inspect:

- Its CRS and whether that CRS is actually correct.
- Geometry type, coordinate order, geometry validity, and missing or empty geometries.
- The geographic extent and whether it crosses the antimeridian or spans multiple projection zones.
- The desired output units and required precision.

In GeoPandas, `gdf.crs` reports the CRS. **Do not calculate planar distances directly in a geographic CRS** such as EPSG:4326: its coordinate units are degrees, not metres, and degrees do not correspond to a constant ground distance.

Use `to_crs()` to transform coordinates into a measurement CRS. Use `set_crs()` only to assign or correct CRS metadata when the coordinates are already expressed in that CRS; it does **not** transform coordinates.

```python
# Transform coordinates when the current CRS is known and correct.
projected = gdf.to_crs("EPSG:32610")  # Example only; choose for the data's location.

# Do not use this to reproject coordinates:
# projected = gdf.set_crs("EPSG:32610")
```

For a local or regional study, an appropriate UTM zone or regional projected CRS may work well. `gdf.estimate_utm_crs()` can suggest a UTM CRS based on data bounds, but review the result: UTM is not a universal solution for data spanning zones, large regions, or polar areas. Choose a projection suited to the study area and accuracy requirements. Equal-area projections preserve area, not necessarily distance. Web Mercator (EPSG:3857) is generally not suitable for accurate measurement.

If the data spans a very large area, crosses the antimeridian, or needs high-accuracy global distances, prefer an ellipsoidal method or a carefully selected regional approach.

## 2. Planar distances with GeoPandas and Shapely

Shapely and GeoPandas geometry distance operations are planar. For two geometries, the result is the minimum two-dimensional Cartesian distance between them. For intersecting or touching geometries, this distance is zero.

```python
# Both GeoSeries must be in the same suitable projected CRS.
distance_native_units = left.geometry.distance(right.geometry)
```

`GeoSeries.distance()` aligns GeoSeries by index by default. Confirm that rows are intended to match; otherwise, pair geometries explicitly or use an appropriate join. The result is in the CRS axis units—for example, metres for many projected CRSs, but feet for some.

To produce an explicit unit conversion:

```python
distance_km = distance_native_units / 1000  # Only if native units are metres.
```

Do not assume every projected CRS uses metres. Check the CRS definition and convert accordingly.

### Nearest feature with GeoPandas

For nearest geometry matching in a projected CRS, use `sjoin_nearest`:

```python
import geopandas as gpd

# Reproject both layers to the same suitable projected CRS first.
nearest = gpd.sjoin_nearest(
    origins_projected,
    targets_projected,
    how="left",
    distance_col="distance",
)

# `distance` uses the projected CRS's axis units.
```

Notes:

- `sjoin_nearest` finds nearest geometry matches; it does not calculate route distance.
- If multiple target geometries are equally near, the result can contain multiple matches for an origin. Do not assume a single row per origin.
- Use `max_distance` when a search radius is appropriate and supported by the installed GeoPandas version. Confirm whether unmatched origins are retained and how ties are represented.
- Verify index and column naming after the join, especially if the input layers have overlapping field names.
- GeoPandas may warn when distance operations use a geographic CRS. Treat that warning as a reason to reassess the method, not as a harmless units issue.

For point-only projected data too large for repeated pairwise comparisons, a spatial index or `scipy.spatial.cKDTree` can be efficient. A KD-tree on raw longitude and latitude coordinates does **not** yield correct Euclidean ground distances. Project coordinates appropriately first, or use an explicitly geodesic-capable method.

## 3. Ellipsoidal point-to-point distance

For two longitude/latitude points, use an ellipsoid-aware inverse geodesic calculation. `pyproj.Geod.inv` returns forward azimuth, back azimuth, and distance in metres.

```python
from pyproj import Geod

geod = Geod(ellps="WGS84")

lon1, lat1 = -123.1, 49.3
lon2, lat2 = -122.3, 48.9

azimuth1, azimuth2, distance_m = geod.inv(lon1, lat1, lon2, lat2)
distance_km = distance_m / 1000
```

Pass coordinates in longitude, latitude order to `Geod.inv`. Confirm that source coordinates are actually in the expected geographic CRS before using them.

For a GeoSeries of point geometries in longitude/latitude coordinates, apply the inverse calculation pairwise after confirming the point pairs and coordinate order:

```python
from pyproj import Geod

geod = Geod(ellps="WGS84")

def geodesic_distance_m(point_a, point_b):
    _, _, distance = geod.inv(point_a.x, point_a.y, point_b.x, point_b.y)
    return distance
```

This method computes point-to-point ellipsoidal distance. It does not directly give the shortest geodesic distance between arbitrary lines or polygons. For those cases, use a suitable projected geometry workflow with an accuracy assessment, or a specialized geodesic geometry method. A local projection may be adequate for limited extents, but its distortion must be acceptable for the task.

For geodesic line length, `Geod.geometry_length()` can measure a geometry’s length on the ellipsoid where supported by the installed pyproj version. Check the library version and geometry type, and distinguish line length from distance between two geometries.

## 4. Network and cost distance

Use a network method when the question concerns travel along connected features, such as driving, walking, or flow through a river network. A straight-line buffer or nearest-neighbor join does not answer “closest by road” or “shortest travel time.”

A typical network workflow is:

1. Obtain or construct a network appropriate to the mode of travel.
2. Snap origins and destinations to the network using a documented tolerance.
3. Assign edge costs, such as length or travel time, and any restrictions.
4. Run a shortest-path algorithm.
5. Report the route cost and the network, routing profile, and assumptions used.

Use raster or graph cost-distance methods when movement cost varies across space or barriers matter. Specify cell size, connectivity, cost units, barrier treatment, and whether costs represent distance, time, or another quantity. Such outputs are accumulated costs, not ordinary Euclidean distances.

## 5. Raster distance

A Euclidean distance transform is appropriate for distance from raster cells to the nearest target cell when the raster grid and cell dimensions are handled correctly. For example, `scipy.ndimage.distance_transform_edt` supports per-axis sampling for regularly spaced cells:

```python
from scipy.ndimage import distance_transform_edt

# `target_mask` is True for target cells. The transform computes distance
# from nonzero cells, so invert the mask if target cells are True.
distance = distance_transform_edt(
    ~target_mask,
    sampling=(pixel_size_y, pixel_size_x),
)
```

This simplified example assumes a regular grid with orthogonal axes and suitable pixel sizes. It does not by itself account for a rotated or skewed affine transform, geographic coordinates with varying ground resolution, barriers, or travel costs. For those cases, use a raster GIS method or transform/regrid the data appropriately. Verify whether the output is measured from cell centers and document the convention.

## 6. Common errors and how to prevent them

- **Measuring in degrees:** Reproject for planar measurement or use a geodesic method.
- **Wrong CRS metadata:** Confirm coordinates and CRS; assigning a CRS does not transform coordinates.
- **Using a poor projection:** Select one suited to the location and accuracy requirement. Avoid assuming Web Mercator is measurement-accurate.
- **Assuming units:** Check CRS axis units before labeling output as metres or kilometres.
- **Confusing distance types:** Straight-line distance, ellipsoidal distance, network distance, and cost distance answer different questions.
- **Ignoring feature shape:** Geometry distance is the minimum separation between geometries, not necessarily centroid-to-centroid distance. If centroids are required, calculate them explicitly and state that definition.
- **Treating a point-to-point geodesic as a geometry distance:** Use an appropriate geometry method for lines and polygons.
- **Ignoring ties:** Nearest joins can return multiple equally near targets. Define a tie-breaking rule if one result is required.
- **Using raw longitude/latitude in a KD-tree:** These coordinates are angular and have latitude-dependent ground scale.
- **Ignoring geometry problems:** Empty, invalid, or unexpected geometries can produce missing or misleading results. Inspect and repair only when appropriate; document any changes.
- **Overlooking Z coordinates:** Many common Shapely/GeoPandas distance operations are two-dimensional and ignore elevation. For 3D distance, define a compatible coordinate system and calculate it explicitly.
- **Overstating precision:** More decimal places do not make a measurement more accurate. Consider source-data accuracy, projection distortion, and geodesic assumptions.

## 7. Validation and verification

Before accepting results, verify the following:

1. **CRS:** Inputs have known, correct CRSs. Planar inputs share a suitable projected CRS, or the geodesic calculation receives correct longitude/latitude coordinates.
2. **Units:** The output unit matches the CRS axis units or the geodesic method’s documented units. Convert explicitly.
3. **Known cases:** Test a coincident pair (expected zero), a simple known-distance example, and representative points from the study area.
4. **Plausibility:** Compare minimum, maximum, and sample distances with the study extent and expected values. Investigate unexpectedly large, negative, infinite, or missing results.
5. **Geometry behavior:** Check whether the result should be centroid-to-centroid, point-to-point, or minimum geometry-to-geometry distance. Test intersections and touching features where zero is expected.
6. **Nearest results:** Confirm that each origin’s selected target is actually nearest under the intended metric. Inspect ties and unmatched features.
7. **Independent spot checks:** Recalculate a small sample with an independent method—for example, compare local projected point distances with ellipsoidal point-to-point distances, or inspect a few cases in a trusted GIS.
8. **Precision:** Compare differences against the task’s tolerance, not just numerical equality. Document relevant projection, data, and algorithm limitations.

## Expected outcomes

A reliable distance workflow produces measurements whose definition, method, CRS, and units are explicit. Results should be reproducible, plausible for the study area, and validated against known or independently calculated cases. If the requested meaning of “distance” is ambiguous, ask for clarification or state the chosen interpretation and its limitations before reporting results.