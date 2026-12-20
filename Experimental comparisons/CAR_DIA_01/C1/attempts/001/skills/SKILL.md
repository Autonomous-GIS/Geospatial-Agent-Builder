# Point Distribution Mapping in Python

## Purpose

Create accurate, interpretable maps and analyses of point locations using Python. This skill covers point-data validation, coordinate systems, point maps, aggregation, density surfaces, clustering, spatial statistics, and quality assurance.

The goal is to choose a method that matches the question—not to apply a visually appealing technique by default. A map of observed points, a smoothed density surface, and a statistical cluster analysis answer different questions and must not be presented as interchangeable.

## Core principles

1. **Clarify what each point represents.** A point may be an event, address, facility, sampled location, or an imprecise geocoded position. Its meaning determines which analyses are valid.
2. **Use an appropriate coordinate reference system (CRS).** Longitude and latitude are angular coordinates, not planar distances. Reproject before distance-based analysis, buffering, area calculation, KDE, or grid construction.
3. **Define the study area and denominator.** Counts, rates, and densities answer different questions. A high count may reflect more people, more observation, or a larger area rather than a higher underlying risk.
4. **Match method to question.** Raw point maps show locations; aggregation summarizes counts; KDE smooths spatial intensity; clustering methods identify patterns under their own assumptions.
5. **Preserve and report analytical choices.** Document filters, CRS, spatial resolution, bandwidth, boundary rules, weights, and statistical settings.
6. **Verify results independently.** Check counts, geometry, units, coordinate ranges, and sensitivity to reasonable parameter changes.

## Method selection

| Question | Appropriate starting method | Important caveat |
|---|---|---|
| Where are the observed locations? | Raw point map | Overplotting can hide concentration and frequency. |
| How many events are in each administrative area? | Point-in-polygon counts | Counts are not rates; boundary points need an explicit rule. |
| Where are counts concentrated on a regular surface? | Square or hexagonal bin counts | Results depend on grid size and origin. |
| Where is point intensity spatially concentrated? | Kernel density estimation (KDE) | Bandwidth controls smoothing; a KDE is not automatically a rate. |
| Are points more clustered than expected under a stated null model? | Nearest-neighbor analysis, Ripley’s K/L, or a point-pattern test | Results depend on the study window and null assumptions. |
| Where are dense groups of points? | DBSCAN or another clustering method | Parameter choice matters; detected groups are not automatically statistically significant. |
| How do area-level counts or rates vary? | Polygon map, often choropleth | Normalize counts when area or population exposure differs. |

Do not describe KDE, grid counts, or DBSCAN output as proof of statistically significant clusters unless a suitable inferential test supports that conclusion.

## Recommended workflow

### 1. Clarify the question and data meaning

Establish:

- What a row and a point represent.
- Whether multiple points at the same location are separate events, duplicate records, or repeated measurements.
- The time period and any event filters.
- The intended study area and whether it is a complete observation window.
- Whether locations are exact, address-geocoded, manually placed, or intentionally jittered.
- Whether a population-at-risk, person-time, traffic volume, or other exposure denominator is required.
- Whether privacy restrictions apply.

Do not remove repeated coordinates automatically. Duplicate coordinates may be valid repeated events.

### 2. Inspect and validate the data

Use GeoPandas for vector data and Shapely-backed geometry operations.

```python
import geopandas as gpd

points = gpd.read_file("events.gpkg")

if points.crs is None:
    raise ValueError("Input CRS is missing; determine it from reliable metadata.")

points = points[points.geometry.notna()].copy()
points = points[~points.geometry.is_empty].copy()

if not points.geom_type.eq("Point").all():
    raise ValueError("Expected point geometries.")

print("Rows:", len(points))
print("CRS:", points.crs)
print("Bounds:", points.total_bounds)
```

For tabular longitude/latitude data, specify the source CRS; do not assume coordinates are WGS84 without checking:

```python
points = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(df["longitude"], df["latitude"]),
    crs="EPSG:4326",  # Use only if the source coordinates are confirmed WGS84.
)
```

Check coordinate ranges against the claimed CRS and study region. Plausible-looking coordinates do not prove that the CRS is correct. Review records outside the study area, null or invalid coordinates, duplicate identifiers, and suspicious geocoding patterns.

### 3. Choose a suitable CRS

For distance- and area-based operations, use a projected CRS appropriate to the study region. A local UTM zone can be suitable for many local studies; an equal-area projection is preferable when area comparison is central. For large or multi-zone regions, choose a projection designed for the full extent.

```python
# Example only: choose a CRS appropriate to the actual study area.
analysis_crs = "EPSG:32633"

points_m = points.to_crs(analysis_crs)
```

Do not use a fixed example EPSG code without checking its geographic suitability. EPSG:3857 is convenient for some web maps but is generally not suitable for accurate area or distance analysis, especially at high latitudes.

### 4. Define the study window and population at risk

Use a study boundary that reflects the observation process, not merely the visible map extent. Edge effects matter for KDE and point-pattern statistics: locations near the edge have fewer possible neighbors inside the window.

If comparing locations or periods, check whether the observation process and coverage are comparable. Consider population, time at risk, reporting intensity, road length, or another exposure measure where relevant.

### 5. Select and produce the map or analysis

Use the method guidance below. Keep exploratory visualization distinct from inferential analysis.

### 6. Validate, interpret, and document

Run the verification checks in this skill and record parameter choices and limitations alongside the map.

## Point visualization

### Raw point map

Use a raw point map to show observed locations when the point volume and overlap are manageable. Use a clear basemap or boundary context, sensible point size, transparency, and a legend or note explaining the symbol.

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(9, 9))
points_m.plot(
    ax=ax,
    markersize=8,
    color="#b2182b",
    alpha=0.55,
    linewidth=0,
)
ax.set_aspect("equal")
ax.set_title("Observed event locations")
ax.set_axis_off()
plt.tight_layout()
```

**Interpretation:** each mark represents an observed record (unless symbols are weighted). Dense-looking areas may result from overplotting and should not be treated as a calibrated density estimate.

For high-volume data, consider transparency, smaller symbols, sampling for display only, or aggregation. Never silently sample the data used for analysis.

### Proportional symbols

Use symbol size to represent a nonnegative quantity attached to each point, such as facility capacity. State whether symbol area or radius is proportional to the value. Prefer scaling symbol **area** to the quantity; direct radius scaling exaggerates differences. Handle zero and missing values explicitly.

## Counts within polygons

Use point-in-polygon aggregation when the question concerns administrative or other reporting units.

```python
import pandas as pd

# polygons must have a unique, stable identifier and a known CRS.
polygons = gpd.read_file("areas.gpkg")
area_id = "area_id"

if polygons.crs is None or area_id not in polygons.columns:
    raise ValueError("Polygons need a CRS and a stable area identifier.")
if polygons[area_id].duplicated().any():
    raise ValueError("Area identifier must be unique.")

polygons_m = polygons.to_crs(points_m.crs)

# 'within' assigns interior points; points exactly on boundaries may remain unmatched.
joined = gpd.sjoin(
    points_m[["geometry"]],
    polygons_m[[area_id, "geometry"]],
    how="left",
    predicate="within",
)

counts = joined.groupby(area_id, dropna=True).size()
polygons_m["event_count"] = (
    polygons_m[area_id].map(counts).fillna(0).astype("int64")
)

unassigned = joined[area_id].isna().sum()
print("Unassigned points:", unassigned)
print("Input points:", len(points_m))
print("Assigned points:", int(polygons_m["event_count"].sum()))
```

**Boundary policy:** `within` excludes points exactly on polygon boundaries. A different predicate such as `covered_by` may assign boundary points to multiple adjacent polygons. If boundary points occur, choose and document a deterministic policy—for example, assign to one polygon using a stable priority rule—or report them separately. Do not allow a spatial join to silently double-count events.

Check for overlaps or gaps in the polygon layer. If polygons overlap, a point may join to multiple units even if it is not on a shared boundary.

### Counts, rates, and densities

- **Count:** number of events in a unit.
- **Rate:** events divided by an appropriate exposure, often multiplied by a reporting scale such as 1,000.
- **Area density:** events per unit area.
- **Population-standardized rate:** events relative to population at risk; use only when the population denominator matches the event definition and period.

Avoid dividing event counts by polygon area when the relevant exposure is population, operating time, road length, or another quantity. A choropleth of raw counts may mainly reflect differences in unit size or population.

## Grid and hexagon aggregation

Use regular bins to summarize local counts and reduce overplotting. Grid counts depend on grid size and origin; compare several reasonable configurations before making strong claims. Choose a cell size that suits the spatial scale of the question and the positional accuracy of the data. Very small cells can create a misleading impression of precision.

For each cell, report counts or an explicitly defined rate. Use a projected CRS with suitable units. Include empty cells within the study window if the map is intended to show the full area, and distinguish zero from missing coverage.

Do not compare cell counts across unequal cell areas without normalization. Hexagons are a visual and aggregation choice, not a guarantee of unbiased results.

## Kernel density estimation (KDE)

KDE produces a smoothed estimate of point intensity over space. It is useful for visualizing broad concentration patterns and is sensitive to the bandwidth (smoothing distance), kernel, study window, and edge treatment.

A basic implementation with scikit-learn:

```python
import numpy as np
from sklearn.neighbors import KernelDensity

xy = np.column_stack([points_m.geometry.x, points_m.geometry.y])

bandwidth = 1000  # Example: 1,000 units in the projected CRS, typically meters.
kde = KernelDensity(kernel="gaussian", bandwidth=bandwidth).fit(xy)

xmin, ymin, xmax, ymax = points_m.total_bounds
cell = 250  # Example grid spacing in CRS units.
x = np.arange(xmin, xmax + cell, cell)
y = np.arange(ymin, ymax + cell, cell)
xx, yy = np.meshgrid(x, y)
grid_xy = np.column_stack([xx.ravel(), yy.ravel()])

# These are log density values per CRS-unit squared for the fitted KDE.
log_density = kde.score_samples(grid_xy)
density = np.exp(log_density).reshape(xx.shape)
```

This example is a basic planar KDE and does not correct for study-area boundaries. It also evaluates a rectangular grid over the point extent; for production work, mask results to the study window and consider edge correction where appropriate.

**Bandwidth guidance:**

- A smaller bandwidth shows local variation but may produce noisy peaks.
- A larger bandwidth shows broader trends but can merge distinct concentrations.
- Select bandwidth based on the process and intended map scale; inspect more than one plausible value.
- If point locations have known positional uncertainty, do not imply finer spatial precision than the data support.

A KDE of unweighted points estimates a smoothed spatial intensity of observed events, not automatically a probability, rate, or risk surface. To estimate a rate, a meaningful exposure surface and appropriate numerator/denominator treatment are required. State the units and normalization used. Be cautious about interpreting edge peaks or boundary effects.

## Clustering and spatial statistics

### Nearest-neighbor distance

Use nearest-neighbor distances to summarize spacing or as a diagnostic. A mean nearest-neighbor distance alone does not establish statistical clustering; comparison requires an explicit null model and study window.

### DBSCAN

Use DBSCAN when the task is to identify groups of points meeting a distance and minimum-neighbor threshold, while allowing noise points.

- `eps` is the neighborhood distance in the projected CRS’s units.
- `min_samples` is the minimum number of nearby observations, including the point itself in scikit-learn’s convention.
- Test plausible values and report them.
- DBSCAN may not work well where cluster density varies substantially.
- A DBSCAN cluster is a density-based grouping, not proof of a statistically significant hotspot.

### Ripley’s K/L and point-pattern inference

Use Ripley’s K/L or related point-pattern methods to assess clustering or dispersion across distance scales relative to a stated null model, often complete spatial randomness within a defined window.

Account for:

- A valid study window and edge correction.
- The appropriate null model and any inhomogeneity in the point process.
- The observation process and geocoding uncertainty.
- Simulation or permutation settings and uncertainty.
- Multiple distance scales when interpreting significance.

A homogeneous null model may be inappropriate when population, roads, sampling effort, or opportunity varies spatially. Consider inhomogeneous methods or a defensible exposure model when those factors affect where points can occur.

### Polygon-based spatial autocorrelation

For area-level counts or rates, methods such as global or local Moran’s I can identify spatial association among neighboring areas. These methods require a specified spatial-weights structure and suitable input values. Raw counts may be dominated by population or area differences; choose rates or another statistically appropriate variable before analysis. Local tests should account for multiple testing and should not be interpreted as independent proof of causation.

## Mapping and presentation guidance

- Use sequential color ramps for nonnegative counts or intensities; use diverging ramps only for meaningful values around a reference point.
- Include a legend with units and explain whether values are counts, rates, densities, or smoothed estimates.
- Label the study period, CRS or map projection where relevant, data source, and important processing choices.
- Avoid class breaks that imply precise thresholds unless those thresholds have meaning. State the classification method for choropleths.
- Preserve zero-count areas and distinguish them from no-data areas.
- Make the map scale and output resolution appropriate to the analysis. A detailed display does not increase the precision of the data.
- Protect sensitive locations. Apply approved aggregation, masking, or displacement policies and disclose any intentional location transformation where appropriate. Do not publish identifiable point locations without authorization.

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Treating longitude/latitude as meters | Distances, buffers, and grid sizes become invalid. | Reproject to a suitable projected CRS before planar calculations. |
| Assigning the wrong or missing CRS | Reprojection may produce plausible but incorrect locations. | Confirm source metadata; setting a CRS is not the same as transforming coordinates. |
| Using raw counts as risk | Counts confound exposure, population, coverage, and area. | Use an appropriate denominator or describe the result strictly as counts. |
| Dropping duplicate coordinates | Repeated events may be valid observations. | Deduplicate only with a documented record-level rule. |
| Double-counting boundary points | Spatial joins can return multiple matches. | Define and test a deterministic boundary policy. |
| Selecting KDE bandwidth for visual appeal alone | Different bandwidths can change apparent hotspots. | Report bandwidth and show sensitivity across plausible values. |
| Calling KDE output a rate | A smoothed point intensity lacks an exposure denominator. | Label it accurately or construct a defensible rate estimate. |
| Interpreting DBSCAN groups as significant clusters | DBSCAN is a grouping algorithm, not an inferential test. | Use suitable inferential methods for claims of significance. |
| Ignoring edge effects | Boundary locations have fewer potential neighbors and can bias results. | Define the observation window and use appropriate edge handling. |
| Mapping zeros as missing or vice versa | The map misrepresents data coverage and event absence. | Preserve zero values and encode missing coverage separately. |
| Using an unsuitable projection | Areas and distances can be distorted. | Select a CRS for the geography and measurement task. |
| Treating geocoded coordinates as exact | Positional uncertainty may exceed the analysis scale. | Review geocoding quality and choose a suitable scale and resolution. |

## Verification checklist

Before delivering a result, verify the following.

### Data and geometry

- [ ] The source CRS is known, correctly assigned, and appropriate for analysis after reprojection.
- [ ] Geometry is non-null, non-empty, and of the expected type.
- [ ] Coordinate bounds and sample locations are plausible for the study region.
- [ ] Input filtering and duplicate handling are documented.
- [ ] Positional accuracy and any privacy transformations are understood.

### Counts and aggregation

- [ ] The number of input points is recorded before and after filtering.
- [ ] The polygon identifier is unique.
- [ ] The assigned-point total is reconciled with the input count and unassigned-point total.
- [ ] No points are unintentionally counted more than once.
- [ ] Boundary, overlap, and gap behavior is tested.
- [ ] Zero-count areas are retained; missing data is not confused with zero.

### Density, grids, and clustering

- [ ] Distance and area units are appropriate and reported.
- [ ] KDE bandwidth or grid size is documented and tested for sensitivity.
- [ ] KDE output is labeled as intensity, density, or rate according to its actual construction.
- [ ] Study-window masking and edge effects are considered.
- [ ] DBSCAN parameters or statistical null model and weights are documented.
- [ ] Conclusions are not stronger than the method supports.

### Map and interpretation

- [ ] The title, legend, units, study period, and data source are clear.
- [ ] The color scheme and classification communicate the intended quantity.
- [ ] Map extent, scale, and resolution do not imply unsupported precision.
- [ ] Limitations, exposure assumptions, and privacy considerations are stated.

Useful invariants include:

```python
# Input count should equal assigned + unassigned under a one-row-per-point join.
assert len(joined) == len(points_m)

# Aggregated counts should equal the number of assigned points.
assert int(polygons_m["event_count"].sum()) == int(joined[area_id].notna().sum())
```

These checks assume the join produces at most one polygon match per point. If a join produces multiple matches, diagnose overlaps or boundary handling before using these assertions.

## Expected outcomes

A sound point-distribution mapping workflow should produce:

- A documented and spatially valid point dataset for analysis.
- A map or summary that answers the stated question using an appropriate method.
- Counts, rates, intensities, or cluster labels whose meaning and units are explicit.
- Reconciled point totals and documented treatment of boundaries and missing data.
- Results that remain interpretable under reasonable changes to key parameters.
- A clear statement of uncertainty, limitations, and any assumptions about exposure, observation, or privacy.

Spatial patterns are descriptive or model-dependent evidence. Do not infer causation, individual risk, or statistical significance from a map alone.