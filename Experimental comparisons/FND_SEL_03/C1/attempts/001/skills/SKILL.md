---
name: population-proximity-estimation
description: Methods and implementation guidance for estimating how many people live near, can reach, or are served by locations using Python GIS.
---

# Population Proximity Estimation in Python GIS

## Purpose

Use this skill to design, implement, and verify GIS analyses that relate population to places or services. Typical questions include:

- How many people live within a specified distance of a facility?
- What population is within a travel-time threshold of a service?
- What is the nearest facility for each population area?
- How many people are served by at least one location?
- Which locations have the largest nearby population?

Always define what “near” or “accessible” means before selecting a method. Euclidean distance, network distance, and travel time are different measures and can produce materially different results.

## Core concepts

### Define the quantity being estimated

Common measures include:

1. **Population within a distance of each destination**  
   For destination \(j\), sum population located within distance \(r\). This is useful for facility catchments and site comparisons.

2. **Population within a distance of any destination**  
   Count each person or population unit once if it is near at least one destination. This measures total coverage. Overlapping service areas must not be counted repeatedly.

3. **Population by nearest destination**  
   Assign each population location to its nearest destination, then aggregate population by destination. Specify how ties are handled.

4. **Population accessibility**  
   Count opportunities or estimate access using a distance-decay function, travel time, or a supply-demand model. This is not necessarily a simple population count.

5. **Population exposure or proximity distribution**  
   Report distances, thresholds, or population shares, such as the percentage of population within 1, 5, or 10 km.

Record the unit of analysis, distance definition, threshold, population reference date, and counting rule in every result.

### Choose the representation that matches the population data

- **Population raster with counts per cell:** Sum cell counts. A cell count is not a density.
- **Population raster with density:** Multiply density by the relevant cell area before summing. Confirm the density units, such as people per square kilometre.
- **Census or administrative polygons:** Estimate the share of each polygon’s population inside the area of interest. This requires an allocation assumption.
- **Population points or address points:** Sum point-level weights for points meeting the distance rule. Do not treat unweighted points as population unless each point represents one person or household.
- **Gridded population estimates:** Treat the output as modeled or allocated population, not as a direct count of observed residents.

A population dataset’s metadata should say whether values are counts, density, households, or another measure.

## Select a method

### Euclidean buffers or distance

Use planar Euclidean distance for local-scale screening when straight-line distance is a valid proxy for proximity. It is often appropriate for initial comparisons, but it does not account for barriers, street layout, or travel mode.

Use network distance or travel time when the question concerns practical access, for example walking access to a clinic. Build or obtain a routable network appropriate to the travel mode and include relevant restrictions or barriers.

Use geodesic distance or geodesic buffers for large areas, cross-zone studies, or analyses where projection distortion is material. Do not buffer longitude/latitude coordinates using a distance expressed in metres.

### Raster zonal summation

Use a population raster when it offers the required spatial detail and coverage.

- For a **cell-count raster**, sum counts for cells selected by a documented inclusion rule.
- For a **density raster**, integrate density over the area of each intersecting cell.
- For a result sensitive to buffer boundaries, use fractional cell coverage rather than counting whole cells. A common approximation assumes population is uniformly distributed within each cell; this is still an assumption.
- For high-resolution or large datasets, process in windows or use specialized zonal-statistics tools rather than loading the entire raster into memory.

A raster cell center rule, an all-touched rule, and fractional overlap can return different estimates. Choose deliberately and state which was used.

### Polygon-based allocation

Use census or other population polygons if raster data is unavailable or unsuitable. The simplest approach assumes population is uniformly distributed across each polygon:

\[
P_{\text{inside}} =
\sum_i P_i \times \frac{A_i \cap A_{\text{area}}}{A_i}
\]

where \(P_i\) is the population of polygon \(i\), and areas are computed in an appropriate projected equal-area CRS.

This assumption can be poor when polygons contain uninhabited land, large parks, water, or uneven settlement. If possible, use a dasymetric allocation, such as weighting by residential land, buildings, address points, or a population raster. Document the weighting data and allocation rule.

### Nearest destination

For point origins and point destinations, use a spatial index or nearest-neighbor structure in an appropriate projected CRS. For polygon or line destinations, calculate distance to the actual geometry, not only to its centroid, unless centroid distance is specifically the intended measure.

When assigning population represented by raster cells, cell centers are an approximation. Use smaller cells or a more appropriate allocation method if this approximation affects the decision.

### Accessibility beyond a hard threshold

A cumulative-opportunity measure counts destinations or opportunities within a threshold. A gravity measure gives closer opportunities greater weight, for example:

\[
A_i = \sum_j O_j f(c_{ij})
\]

where \(O_j\) is an opportunity at destination \(j\), \(c_{ij}\) is travel cost, and \(f\) is a specified decay function.

A two-step floating catchment area (2SFCA) or related method may be appropriate when access depends on both service capacity and competing population demand. These methods require explicit definitions of supply, demand, catchment, and impedance. They should not be presented as simple counts of people near a facility.

## Implementation guidance

### CRS and units

Before spatial operations:

1. Check the CRS of every input.
2. Transform inputs to a suitable common CRS.
3. Use a local projected CRS with distance units appropriate to the study for planar distance and buffering.
4. Use an equal-area projection for area-based population allocation.
5. For large extents, evaluate distortion and use geodesic methods when needed.

EPSG:4326 coordinates are in degrees. A buffer of `1000` in that CRS is not a 1,000-metre buffer.

### Basic GeoPandas workflow

This example estimates the population in census polygons covered by a buffer around each destination. It assumes population is uniformly distributed within each census polygon and uses a projected equal-area CRS for area calculations. Overlapping buffers are evaluated separately, so the same population can contribute to more than one destination’s result.

```python
import geopandas as gpd

# Inputs should have valid geometry and a known source CRS.
destinations = gpd.read_file("destinations.gpkg")
census = gpd.read_file("population_polygons.gpkg")

population_col = "population"
distance_m = 1000

# Choose these for the study area; do not copy blindly.
distance_crs = "EPSG:32632"   # Example only: projected CRS with metres
area_crs = "EPSG:6933"        # Example only: equal-area CRS

destinations = destinations.to_crs(distance_crs).reset_index(drop=True)
census = census.to_crs(distance_crs).reset_index(drop=True)

if census[population_col].isna().any():
    raise ValueError("Population values contain missing data.")
if (census[population_col] < 0).any():
    raise ValueError("Population values contain negative values.")

destinations["destination_id"] = destinations.index
buffers = destinations[["destination_id", "geometry"]].copy()
buffers["geometry"] = buffers.geometry.buffer(distance_m)

# Use equal-area geometries for area fractions.
buffers_area = buffers.to_crs(area_crs)
census_area = census[[population_col, "geometry"]].to_crs(area_crs).copy()
census_area["census_area"] = census_area.geometry.area

pieces = gpd.overlay(
    census_area,
    buffers_area,
    how="intersection",
    keep_geom_type=False,
)

pieces["intersection_area"] = pieces.geometry.area
pieces["area_fraction"] = (
    pieces["intersection_area"] / pieces["census_area"]
).clip(lower=0, upper=1)
pieces["estimated_population"] = (
    pieces[population_col] * pieces["area_fraction"]
)

estimates = (
    pieces.groupby("destination_id", as_index=False)["estimated_population"]
    .sum()
)

# Retain destinations with zero estimated population.
result = destinations.merge(estimates, on="destination_id", how="left")
result["estimated_population"] = result["estimated_population"].fillna(0)
```

Check that input polygons are valid, population values are numeric and correctly interpreted, and the selected CRS is suitable for the study area. Geometry repair can change features; if used, record the repair and inspect affected geometries.

For a total population near **any** destination, dissolve or union the buffers before intersecting with population units. Do not sum per-destination estimates when buffers overlap unless repeated counting is intended.

### Raster population workflow

For a count raster, a simple rasterio approach can sum cells selected by the rasterization rule. This example uses the default center-based inclusion rule. It does not calculate fractional coverage.

```python
import numpy as np
import rasterio
from rasterio.mask import mask
from shapely.geometry import mapping

# buffer_geom must be in the raster's CRS.
with rasterio.open("population_counts.tif") as src:
    buffer_in_raster_crs = buffer_geom  # Reproject before this step if needed.

    data, _ = mask(
        src,
        [mapping(buffer_in_raster_crs)],
        crop=True,
        all_touched=False,  # Document the cell-inclusion rule.
        filled=False,
    )

    band = data[0]  # Masked array; nodata cells remain masked.
    values = band.compressed()

    if np.any(values < 0):
        raise ValueError("Unexpected negative population values.")

    population_nearby = float(values.sum())
```

Important considerations:

- Confirm that the raster stores counts per cell. If it stores density, convert density to population using cell area and the raster’s density units.
- The raster and buffer must use the same CRS, and the raster CRS must be known.
- `all_touched=True` includes any touched cell and can inflate estimates, especially for small buffers or coarse cells.
- A cell-center rule can exclude cells that partly overlap the buffer. Use fractional zonal statistics when boundary effects matter.
- For geographic-coordinate rasters, cell area changes with latitude. Do not assume a constant square-metre cell area.
- Handle nodata explicitly. Do not replace nodata with zero unless metadata or analysis design justifies that interpretation.
- For large rasters, use windowed processing or a suitable zonal-statistics library. For fractional cell coverage, use a tool that computes coverage fractions and document the within-cell population assumption.

### Nearest distance and assignment

For point geometries in a suitable projected CRS, GeoPandas can find a nearest destination:

```python
import geopandas as gpd

# origins and destinations must be projected into an appropriate CRS.
nearest = gpd.sjoin_nearest(
    origins,
    destinations[["destination_id", "geometry"]],
    how="left",
    distance_col="distance_m",
)
```

Check the GeoPandas and spatial-index backend versions, especially if using options for multiple equidistant matches. Specify a tie rule if more than one destination is equally close. For large point datasets, spatial indexes or `scipy.spatial.cKDTree` can improve performance, but a point-based tree measures point-to-point distance and does not automatically measure distance to polygon or line boundaries.

For network access, compute network costs using an appropriate routing engine or network-analysis library. Validate that the network is connected where expected, travel speeds and restrictions are reasonable, and each population location can be snapped to the network using a documented rule.

## Assumptions and limitations to report

Report assumptions that affect interpretation, including:

- The population surface’s reference date, resolution, units, and source.
- The method for allocating population within polygons or raster cells.
- The distance measure: straight-line, geodesic, network distance, or travel time.
- The CRS and distance units.
- The buffer threshold and boundary-inclusion rule.
- Whether overlapping destination catchments may count the same population more than once.
- Treatment of water, uninhabited land, nodata, and areas outside the study boundary.
- Any use of centroids, snapped points, or generalized geometries.
- Whether destinations are assumed to be available to everyone within a threshold.
- Known temporal mismatches between population, facility, and network data.

A proximity estimate is not necessarily a measure of actual service use, capacity, quality, or equitable access. Interpret it in the context of the population model and distance assumptions.

## Common errors

- Buffering in a geographic CRS and treating coordinate units as metres.
- Summing a density raster as though its values were cell counts.
- Applying square-metre cell area to a geographic raster or to a raster whose units differ.
- Counting every cell touched by a buffer without recognizing the upward bias this can introduce.
- Treating nodata as zero or silently dropping it.
- Using polygon centroids as if they represented all residents in large or irregular polygons.
- Assuming uniform population distribution across large census polygons without noting the limitation.
- Summing overlapping destination estimates to claim unique population coverage.
- Measuring to facility centroids when facility boundaries are the intended target.
- Comparing results from different population dates, projections, thresholds, or inclusion rules as though they were directly comparable.
- Clipping the study area too tightly and losing population near its edge.
- Ignoring geometry validity, duplicate features, missing identifiers, or negative population values.
- Presenting Euclidean distance as travel distance or practical access.

## Expected outputs

Produce outputs that make the estimate interpretable and reproducible. Depending on the task, include:

- A table or spatial layer with destination ID, estimated population, distance threshold, method, and relevant source or date fields.
- For nearest-destination work, destination ID and distance for each origin or population unit.
- For coverage work, both unique population covered and, where useful, per-destination counts.
- A map showing population or estimates, destinations, boundaries, and the study area.
- A methods note listing CRS, units, inclusion rule, allocation assumption, and treatment of overlaps and nodata.
- Quality-control summaries such as number of features processed, missing values, invalid geometries, and population totals.

Fractional allocation may produce non-integer estimates. Keep adequate precision during calculation; round only for presentation.

## Verification and quality assurance

Use independent checks before accepting results:

1. **CRS and unit checks:** Confirm all layers have known CRSs, transformations succeeded, and distance and area units match the intended calculations.
2. **Input checks:** Inspect population totals, nulls, negative values, duplicate IDs, invalid geometries, raster nodata, raster resolution, and value units.
3. **Spatial spot checks:** Map a sample of buffers, population units, and raster cells. Verify that obvious nearby and distant locations are classified correctly.
4. **Boundary checks:** Compare center-based, all-touched, or fractional methods on representative cases. Large differences signal sensitivity to raster resolution or boundary rules.
5. **Monotonicity checks:** For the same data and method, estimated population within a buffer should not decrease as its radius increases.
6. **Coverage checks:** A unique-population estimate for a union of catchments should be no greater than the total valid population in the analysis area. Per-destination totals may sum to more because of overlap.
7. **Conservation checks:** For polygon allocation, ensure estimated contributions do not exceed each polygon’s population when the target area is a subset and the allocation fraction is capped at one.
8. **Nearest-distance checks:** Distances should be nonnegative; the assigned destination should be no farther than alternative candidates within a verification sample.
9. **Benchmark checks:** Recalculate a small test area by hand or with a second method. Compare totals and investigate material discrepancies.
10. **Sensitivity checks:** Where the estimate supports a decision, compare reasonable alternatives such as a different threshold, population source, allocation method, or network versus Euclidean distance.
11. **Reproducibility checks:** Save software versions, input identifiers, parameters, CRS choices, and processing steps. Rerun the workflow on a small fixed test dataset and confirm stable results.

Do not treat numerical precision as accuracy. The output’s uncertainty is often dominated by population-data quality, spatial allocation assumptions, boundary rules, and the chosen meaning of proximity.