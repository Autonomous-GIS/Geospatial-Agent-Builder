# Skill: Mapping Overlapping Point Data in Python GIS

## Purpose

Help a Python-based GIS agent create clear, accurate, and reproducible maps when point features overlap or are too dense to inspect individually.

The central rule is:

> Treat overlap as a visualization problem unless the analysis explicitly calls for changing or aggregating the data. Preserve original locations and attributes; keep any display-only geometry or aggregation separate and clearly labeled.

## Goals

A good overlapping-point map should:

- Show where points occur without implying false locations or precision.
- Make meaningful concentrations and outliers visible.
- Represent counts and other quantities with an appropriate visual encoding.
- Preserve a path back to the original features when individual inspection matters.
- Use a suitable coordinate reference system (CRS), map scale, and level of detail.
- Be reproducible and verifiable.

## First assess the data and the task

Before choosing a method, determine:

1. **What does one point represent?** An event, address, facility, sample, or an already aggregated location?
2. **Are coordinates exactly duplicated, merely close together, or both?**
3. **Must every feature remain individually identifiable?** This favors jitter, clustering, or interactive spidering.
4. **Is the goal to show individual locations, concentration, or both?**
5. **How many points are there, and at what map scales will the result be viewed?**
6. **What is the positional accuracy?** Do not displace points by more than their known uncertainty without an explicit reason.
7. **Are points weighted or categorized?** For example, does each point represent one event, or does it have a population or value field?
8. **Will the map be static, interactive, or both?**

Check geometry types, null geometries, coordinate ranges, CRS, duplicate coordinates, and relevant fields. Confirm that coordinate columns have not been mistaken for latitude/longitude or vice versa.

## Choose a method

| Situation | Preferred methods | Important caveat |
|---|---|---|
| A few points overlap exactly | Draw order, transparency, count labels, or display-only jitter | Overdrawn symbols conceal individual features |
| Many points overlap locally, but feature-level inspection matters | Interactive clustering with spiderfying; small, constrained display jitter for a static map | Jitter changes displayed locations, not source locations |
| Density or broad spatial pattern is the main message | Hexbin, regular grid, kernel density, or raster aggregation | Aggregation hides individual locations and depends on resolution |
| Very large point dataset | Rasterization, aggregation, or tiled web rendering | Rendering every point as a vector symbol can be slow |
| Several map scales are required | Multiscale approach: aggregate at small scales, show points at large scales | A single representation is rarely appropriate at every scale |
| Points have meaningful categories or time attributes | Facets, filters, category-aware clustering, or separate layers | Overusing color and symbols can make dense maps unreadable |

Often the best result combines views: for example, a density overview plus a zoomable map of individual points.

## Core concepts and methods

### 1. Draw order and transparency

Plot smaller or less important points first and larger or emphasized points last. Partial transparency can reveal some density structure, especially when points are moderately crowded.

**Use when:** overlap is limited and individual point locations remain useful.

**Limitations:**

- Transparency is not a reliable count scale. Overlapping transparent symbols produce nonlinear visual effects.
- Dense opaque symbols can hide points beneath them.
- Plot order can make some categories appear more prominent than others.

If density is the intended message, use an explicit density or count encoding rather than expecting viewers to infer counts from opacity.

### 2. Display-only jitter

Jitter moves symbols slightly on the map to expose points that would otherwise occupy the same or nearly the same location.

**Use when:** individual records must remain visible in a static map, especially for exact duplicate coordinates.

**Requirements:**

- Work in a suitable **projected CRS** so offsets use meaningful linear units.
- Keep an untouched copy of the original geometry.
- Make displacement small and appropriate to the map scale and positional accuracy.
- Label or document the method where the displacement could be mistaken for true location.
- Never use jittered geometry for distance, containment, routing, or other spatial analysis.

Jitter can suggest that nearby points have distinct true locations, even when their true locations are unknown. Avoid it when positional accuracy is critical or when the display displacement could change interpretation.

### 3. Interactive clustering and spiderfying

Interactive tools can combine nearby markers at small scales and expand a cluster when zoomed. Spiderfying spreads markers around a common location when the user selects an overlapping cluster.

**Use when:** users need to explore individual records on a web map.

**Limitations:**

- Cluster counts describe the features included by the clustering implementation and its current zoom, not necessarily a statistical density.
- Clustering can obscure category differences unless configured to preserve or expose them.
- Test cluster behavior at several zoom levels and around map boundaries.

Tools include Leaflet-based approaches such as Folium marker clustering, and other web-map frameworks with clustering or spiderfy support.

### 4. Grid or hexagon aggregation

Assign points to regular cells and summarize a field such as count, sum, or mean. Hexagons can reduce directional artifacts associated with square grids, but neither shape is universally superior.

**Use when:** the purpose is to communicate area-level concentration or a stable summary rather than individual feature locations.

**Design choices:**

- Cell size determines the spatial detail shown. Choose it in relation to study-area size, map scale, and the question.
- Define edge behavior and study-area boundaries. Cells crossing a boundary may be clipped, excluded, or included in full; state the choice.
- Use counts for counts and an appropriate statistic for weighted data.
- Do not compare counts from unequal-area cells as though they were directly comparable. Consider counts per area when that is the intended measure.
- Choose sequential color ramps for ordered values and diverging ramps only for meaningful positive/negative deviations.

### 5. Kernel density estimation (KDE)

KDE creates a smoothed surface from point locations. Its bandwidth controls the smoothing distance; cell size controls the output raster resolution.

**Use when:** a continuous visual summary of event concentration is useful.

**Limitations:**

- KDE is not a raw count map. It distributes influence around points.
- The bandwidth can strongly change the apparent hotspots; document and test it.
- Edge effects, study-area boundaries, and projection choice can affect results.
- Weighted KDE may be appropriate when points represent different quantities, but weights must be justified.

### 6. Rasterization and other high-volume techniques

For very large datasets, rasterize counts or another summary at an appropriate resolution, or use a tiled/vector-tile workflow for interactive maps. Rasterization improves rendering performance but makes individual features harder to inspect.

Choose a resolution that supports the intended viewing scale and avoids implying more detail than the source data supports.

## Implementation guidance

### Check and prepare the GeoDataFrame

Use a projected CRS for display offsets, distance-based clustering, and grid operations that require linear units. Do not assume that all CRSs use metres; some projected CRSs use feet. For global or wide-area data, choose a projection appropriate to the region and purpose.

```python
import geopandas as gpd

gdf = gpd.read_file("points.gpkg")

if gdf.crs is None:
    raise ValueError("Input data has no CRS; identify its true CRS before mapping.")

gdf = gdf.loc[gdf.geometry.notna()].copy()

if not gdf.geometry.geom_type.eq("Point").all():
    raise ValueError("Expected Point geometries; inspect or convert non-point features.")

print("CRS:", gdf.crs)
print("Features:", len(gdf))
print("Exact duplicate coordinates:",
      gdf.geometry.map(lambda geom: (geom.x, geom.y)).duplicated().sum())
```

Do not assign a CRS merely to make a plotting library accept the data. Use `set_crs` only when the existing coordinates are known to be in that CRS. Use `to_crs` to transform coordinates from a known CRS.

### Deterministic display-only jitter for exact duplicates

The function below offsets only groups with exactly identical XY coordinates. It returns a copied GeoDataFrame, leaving the input untouched. `radius` is in the projected CRS’s coordinate units.

```python
from collections import defaultdict
from math import pi, sqrt
import geopandas as gpd
from shapely.geometry import Point

def jitter_exact_duplicates(gdf, radius):
    """
    Create display-only geometries by spreading exact duplicate Point
    coordinates within `radius` of their original location.

    Preconditions:
      - gdf contains Point geometries.
      - gdf is in a suitable projected CRS.
      - radius is expressed in the CRS's linear units.

    The input GeoDataFrame is not modified. Do not use the returned
    geometries for spatial analysis.
    """
    if gdf.crs is None or not gdf.crs.is_projected:
        raise ValueError("Reproject to a suitable projected CRS first.")
    if radius < 0:
        raise ValueError("radius must be non-negative.")
    if not gdf.geometry.geom_type.eq("Point").all():
        raise ValueError("All geometries must be Points.")

    groups = defaultdict(list)
    for position, geom in enumerate(gdf.geometry):
        groups[(geom.x, geom.y)].append(position)

    display_geometries = list(gdf.geometry)

    golden_angle = pi * (3 - sqrt(5))
    for positions in groups.values():
        n = len(positions)
        if n < 2 or radius == 0:
            continue

        # Input order makes the result deterministic for a fixed input.
        for i, position in enumerate(positions):
            r = radius * sqrt((i + 0.5) / n)
            angle = i * golden_angle
            original = gdf.geometry.iloc[position]
            display_geometries[position] = Point(
                original.x + r * __import__("math").cos(angle),
                original.y + r * __import__("math").sin(angle),
            )

    result = gdf.copy()
    result["geometry_original"] = result.geometry
    result = result.set_geometry(
        gpd.GeoSeries(display_geometries, index=result.index, crs=gdf.crs)
    )
    return result
```

Use the result only for visualization. For example:

```python
display_gdf = jitter_exact_duplicates(gdf, radius=20)  # CRS units
```

Choose `radius` deliberately. A radius of 20 means 20 CRS units, not 20 screen pixels. If symbols still overlap, consider a cluster, count symbol, inset, or aggregation rather than increasing displacement without limit. For map output at different extents or figure sizes, reassess the visual spacing.

For nearby-but-not-identical points, first define what “nearby” means in the context of the data and positional accuracy. Do not group points by an arbitrary coordinate rounding rule without checking how that rule behaves at cell boundaries.

### Plotting individual points

In Matplotlib, scatter size `s` is measured in points squared, not map units. It is not directly comparable to a distance in the data CRS.

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(10, 8))

# Plot less prominent points first.
display_gdf.plot(
    ax=ax,
    markersize=8,
    color="steelblue",
    alpha=0.55,
    linewidth=0,
)

ax.set_aspect("equal")
ax.set_title("Point locations")
ax.set_axis_off()
plt.show()
```

For a count field or categories, use an intentional visual encoding and supply a readable legend. Check that symbol size reflects area appropriately: if a symbol should represent four times the quantity, its **area** should generally be four times as large, not its radius or diameter.

### Hexbin overview with Matplotlib

For a projected GeoDataFrame, Matplotlib’s `hexbin` can provide a quick count overview.

```python
import matplotlib.pyplot as plt

x = gdf.geometry.x.to_numpy()
y = gdf.geometry.y.to_numpy()

fig, ax = plt.subplots(figsize=(10, 8))
hb = ax.hexbin(
    x,
    y,
    gridsize=45,
    mincnt=1,
    cmap="viridis",
)
fig.colorbar(hb, ax=ax, label="Point count")
ax.set_aspect("equal")
ax.set_title("Point counts by hexagonal bin")
ax.set_axis_off()
plt.show()
```

Choose `gridsize` relative to the map extent and intended resolution. The resulting bins are a visualization summary, not point locations. If points carry weights, pass the appropriate weight values as `C` and choose a suitable reduction function; label the colorbar with the actual summarized quantity.

## Common errors and how to avoid them

- **Jittering in longitude and latitude:** offsets then vary in ground distance and direction. Reproject to a suitable CRS first.
- **Overwriting source geometry:** retain original geometry and attributes; store display geometry separately.
- **Using display geometry for analysis:** this can change distances, joins, and boundary membership. Analyze original geometry.
- **Applying large jitter to make a map look clearer:** this can imply false locations. Use aggregation, clustering, or an inset instead.
- **Treating opacity as a count:** alpha compositing is nonlinear and affected by plotting order. Use an explicit count or density encoding.
- **Using KDE or cell counts without stating resolution:** bandwidth and cell size materially affect the result.
- **Comparing counts in unequal areas:** use area-normalized values when that is the intended comparison.
- **Using a geographic CRS for distance thresholds:** distance units may be degrees, not metres. Reproject or use a suitable geodesic method.
- **Ignoring positional uncertainty:** apparent fine-scale patterns may not be supported by the source accuracy.
- **Misinterpreting missing coordinates as zeros:** null or invalid coordinates must be identified, not plotted at `(0, 0)`.
- **Showing every point at every zoom level:** use scale-dependent aggregation, clustering, or rasterization for dense data.
- **Misleading symbol-size scaling:** verify that the visual property viewers compare—usually symbol area—matches the data relationship.
- **Overloading the map:** too many colors, categories, labels, and outlines reduce legibility. Simplify, filter, facet, or offer interactive exploration.

## Assumptions to state

Document assumptions that affect interpretation, including:

- The input CRS and any transformation applied.
- Whether points were jittered, clustered, aggregated, or smoothed.
- Jitter distance and the fact that it affects display only.
- Grid cell size, KDE bandwidth, raster resolution, or clustering settings.
- Whether values are counts, rates, weighted sums, or another statistic.
- How boundaries, missing geometries, and positional uncertainty were handled.
- The scale or zoom range for which the map was designed.

Do not infer that exact duplicate coordinates are duplicate records or that separate records at one coordinate represent separate real-world locations without domain evidence.

## Verification and quality control

Before delivering a map or derived layer, verify both the data and the visual result.

### Data checks

- Confirm that the CRS is present, correct, and suitable for the operation.
- Confirm that invalid and empty geometries have been handled explicitly.
- Compare input and output feature counts where individual features should be retained.
- Confirm original geometries and identifying attributes remain unchanged.
- For jitter, measure displacement and check that it never exceeds the specified limit.
- For aggregation, verify that summarized counts or weights reconcile with the included source features. Account explicitly for excluded points and boundary rules.
- Check for unintended units, coordinate swaps, and points outside the expected study area.

Example checks for display-only jitter:

```python
import numpy as np

# `gdf` is the original and `display_gdf` is the jittered copy.
assert len(display_gdf) == len(gdf)
assert display_gdf.crs == gdf.crs

distances = display_gdf.geometry.distance(gdf.geometry)
assert np.all(distances.to_numpy() <= 20 + 1e-9)  # radius used above
```

### Map checks

- Check the map at its intended physical size and output resolution.
- Inspect crowded areas at full extent and at relevant zoom levels.
- Verify that the legend, units, and title describe the displayed quantity.
- Look for symbols obscuring important boundaries, labels, or other layers.
- Confirm that the visual representation does not imply unsupported location precision.
- Test interactive controls, filters, and cluster counts at multiple zoom levels.
- Compare alternative cell sizes or smoothing parameters when using aggregation or KDE; ensure the main message is not an artifact of one arbitrary setting.

## Expected outcomes

Depending on the chosen method, a successful result should provide one or more of the following:

- Individual point locations that are easier to inspect without changing the analysis data.
- A clear count or concentration overview when individual symbols are too dense.
- An interactive map that exposes details progressively as users zoom or select features.
- A reproducible map whose choices, limitations, and spatial resolution are documented.

If no method makes the map both legible and faithful to the data, provide multiple views rather than forcing a single representation to do everything.