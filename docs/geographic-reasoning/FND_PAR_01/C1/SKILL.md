# Road Density Measurement in Python GIS

## Purpose

Use this skill to calculate, map, compare, and quality-check road density from vector road data. It covers:

1. **Area-wide road density**: total road length divided by an area.
2. **Grid-based road density**: road length per grid cell area.
3. **Smoothed road density**: a continuous surface derived from local road length.

These measures are related but not interchangeable. Select the measure that matches the question and report its definition, units, spatial scale, and road inclusion rules.

---

## Core definition and units

The basic length-density measure is:

\[
D = \frac{L}{A}
\]

where \(L\) is road centerline length and \(A\) is the area being measured.

Common units are **km of road per km²**. If length is in meters and area is in square meters:

\[
D_{\text{km/km²}} = \frac{1000 \times L_{\text{m}}}{A_{\text{m²}}}
\]

For grid cell \(i\):

\[
D_i = \frac{L_i}{A_i}
\]

where \(L_i\) is the length of road inside the cell and \(A_i\) is the cell’s valid analysis area.

Do not confuse road length density with:

- **Road counts**: number of features or segments.
- **Intersection density**: number of junctions per unit area.
- **Network connectivity or accessibility**: graph-based properties.
- **Kernel density**: a spatially smoothed estimate whose result depends on the kernel and bandwidth.

---

## Choose the method

### Area-wide density

**Use when:** comparing whole jurisdictions, study areas, or time periods with a single summary value.

**Calculate:** total road length inside the area divided by the area’s denominator.

### Grid-based density

**Use when:** mapping local variation, comparing neighborhoods, or producing values suitable for spatial statistics.

**Calculate:** intersect road lines with non-overlapping cells, sum the in-cell lengths, then divide by each cell’s valid area.

### Smoothed density surface

**Use when:** a continuous visualization or neighborhood-scale pattern is needed rather than values tied to sharp grid boundaries.

**Calculate:** smooth a length-density representation using a documented kernel and bandwidth, or use a validated line-kernel-density implementation. A smoothed raster is not the same result as raw grid density.

---

## Workflow

1. Define the study area, road classes, denominator, and desired output scale.
2. Check source data, geometry, duplicates, and CRS.
3. Reproject to a suitable projected CRS with meter units.
4. Clip roads to the analysis area or cells.
5. Measure lengths and areas in the projected CRS.
6. Calculate density and retain intermediate totals.
7. Verify geometry, units, conservation of length, and expected values.
8. Report method, assumptions, units, CRS, filters, and resolution.

---

## Data and measurement decisions

### Define which roads count

Make the inclusion rule explicit. Depending on the question, roads may include or exclude:

- Motorways, ramps, local streets, service roads, and private roads.
- Pedestrian paths, cycleways, tracks, or driveways.
- Proposed or non-operational routes.
- Ferry routes or other non-land connections.

Use attributes and documented rules rather than inferring classes from visual appearance. Keep road-class filters consistent across areas and dates.

### Decide what the denominator represents

The denominator may be:

- Full administrative area.
- Study-area polygon area.
- Land area excluding water or other excluded surfaces.
- Valid area within each grid cell.

If water or uninhabited land is excluded, construct and document that denominator explicitly. A smaller denominator produces a higher density, so do not compare results that use different area definitions without qualification.

For partial cells at a study-area edge, use the area of the cell **inside the analysis mask**, not the full nominal cell area.

### Handle duplicates and carriageways carefully

Exact duplicate geometries can inflate length. Inspect likely duplicates and remove them only when they are erroneous records. Do not automatically dissolve all roads: separate parallel carriageways may be legitimate road length and may need to count separately.

A centerline representation generally measures mapped centerline length, not pavement width, lane length, or travel capacity.

### Treat boundaries consistently

Clip roads to the analysis area before measuring. Roads outside the area must not contribute to its length.

For grid calculations, use a non-overlapping grid and consistent boundary rules. A road lying exactly on a shared cell boundary can be attributed to both cells by some overlay workflows. Detect this case and apply a deterministic assignment rule if it materially affects results.

---

## CRS and units

Length and area should normally be measured in an appropriate **projected CRS with meter units**. Longitude/latitude coordinates are angular, so their planar lengths and areas are not suitable for direct meter-based calculations.

Choose a projection appropriate to the study extent:

- For a local or regional study, a suitable local projected CRS, often a relevant UTM zone, is usually practical.
- For larger regions, choose a projection appropriate for the region and the measurement objective. Equal-area projections preserve area better; distance-preserving or locally suitable projections may better support length. No single projection is distortion-free for all measurements.

For broad regions or high-precision work, evaluate projection distortion and consider measuring length and area using carefully chosen, possibly different, methods. Do not silently mix geodesic length with planar area.

`set_crs()` assigns CRS metadata; it **does not** transform coordinates. Use `to_crs()` to reproject.

---

## Python implementation: area-wide density

This example assumes the road geometries are line features, the AOI is polygonal, and the chosen CRS uses meters.

```python
import math

import geopandas as gpd
import pandas as pd
from pyproj import CRS


def measure_area_road_density(roads, aoi, metric_crs):
    """
    Return a one-row GeoDataFrame with clipped road length, AOI area,
    and road density in km/km².

    Roads are counted as supplied: this function does not remove
    duplicate or overlapping road records.
    """
    if roads.crs is None or aoi.crs is None:
        raise ValueError("Both roads and AOI must have a defined CRS.")

    crs = CRS.from_user_input(metric_crs)
    if not crs.is_projected:
        raise ValueError("metric_crs must be projected.")

    # Require meter-based projected coordinates for the formulas below.
    if not crs.axis_info or not math.isclose(
        crs.axis_info[0].unit_conversion_factor, 1.0, rel_tol=0, abs_tol=1e-9
    ):
        raise ValueError("metric_crs must use meters.")

    roads_m = roads.to_crs(crs)
    aoi_m = aoi.to_crs(crs)

    # Dissolve overlapping AOI features so shared/overlapping polygons
    # do not inflate the denominator.
    aoi_geom = aoi_m.geometry.unary_union
    if aoi_geom is None or aoi_geom.is_empty or aoi_geom.area <= 0:
        raise ValueError("AOI has no positive-area geometry.")

    # Retain line geometries; non-line features are not road length.
    line_mask = roads_m.geometry.geom_type.isin(["LineString", "MultiLineString"])
    roads_m = roads_m.loc[line_mask & roads_m.geometry.notna()].copy()

    if roads_m.empty:
        length_m = 0.0
    else:
        aoi_frame = gpd.GeoDataFrame(
            geometry=[aoi_geom],
            crs=crs,
        )
        clipped = gpd.clip(roads_m, aoi_frame)
        clipped = clipped.loc[
            clipped.geometry.notna()
            & ~clipped.geometry.is_empty
            & (clipped.geometry.length > 0)
        ]
        length_m = float(clipped.geometry.length.sum())

    area_m2 = float(aoi_geom.area)
    density_km_per_km2 = 1000.0 * length_m / area_m2

    return gpd.GeoDataFrame(
        {
            "road_length_m": [length_m],
            "area_m2": [area_m2],
            "road_length_km": [length_m / 1000.0],
            "area_km2": [area_m2 / 1_000_000.0],
            "density_km_per_km2": [density_km_per_km2],
        },
        geometry=[aoi_geom],
        crs=crs,
    )
```

Before using the result, verify that input linework does not contain geometry collections or invalid geometries that require repair or line extraction. Geometry repair should be done deliberately and checked; it can change geometry.

---

## Python implementation: grid-based density

Use a unique cell identifier and a grid whose cells do not overlap. The cells should already be clipped to the valid analysis area if partial edge cells are present.

```python
import geopandas as gpd
import pandas as pd


def measure_grid_road_density(roads, cells, cell_id):
    """
    Calculate line-length density for each cell.

    Preconditions:
      - roads and cells have the same projected, meter-based CRS
      - cells are non-overlapping
      - edge cells are clipped to the intended analysis mask
      - cell_id uniquely identifies each cell
    """
    if roads.crs is None or cells.crs is None:
        raise ValueError("Roads and cells must have a defined CRS.")
    if roads.crs != cells.crs:
        raise ValueError("Reproject roads and cells to the same CRS first.")
    if cell_id not in cells.columns:
        raise ValueError(f"Missing cell identifier: {cell_id}")
    if cells[cell_id].duplicated().any():
        raise ValueError("Cell identifiers must be unique.")

    line_mask = roads.geometry.geom_type.isin(["LineString", "MultiLineString"])
    road_lines = roads.loc[
        line_mask & roads.geometry.notna() & ~roads.geometry.is_empty
    ][["geometry"]].copy()

    cell_frame = cells[[cell_id, "geometry"]].copy()
    cell_frame["area_m2"] = cell_frame.geometry.area

    if (cell_frame["area_m2"] <= 0).any():
        raise ValueError("All cells must have positive area.")

    if road_lines.empty:
        length_by_cell = pd.Series(dtype="float64")
    else:
        pieces = gpd.overlay(
            road_lines,
            cell_frame[[cell_id, "geometry"]],
            how="intersection",
            keep_geom_type=False,
        )
        if pieces.empty:
            length_by_cell = pd.Series(dtype="float64")
        else:
            pieces["length_m"] = pieces.geometry.length
            length_by_cell = pieces.groupby(cell_id)["length_m"].sum()

    result = cell_frame.set_index(cell_id)
    result["road_length_m"] = length_by_cell
    result["road_length_m"] = result["road_length_m"].fillna(0.0)
    result["area_km2"] = result["area_m2"] / 1_000_000.0
    result["road_length_km"] = result["road_length_m"] / 1_000.0
    result["density_km_per_km2"] = (
        result["road_length_km"] / result["area_km2"]
    )

    return result.reset_index()
```

### Grid interpretation and edge cases

- Cells outside the valid analysis area should be omitted or marked as NoData, not reported as zero-road cells.
- A valid cell with no roads should have density **0**, not NoData.
- If a cell is clipped by the AOI, its denominator must be the clipped area.
- Shared-boundary lines may be counted in more than one cell by overlay. Check for this in datasets where boundary-aligned roads are common.
- Overlay can be expensive for large datasets. Use spatial indexes, spatially partitioned processing, or an established spatial database workflow when needed.

---

## Smoothed density surfaces

A continuous density surface can be useful for visualization, but its values depend on the smoothing method and parameters.

A defensible workflow is:

1. Create a road-length representation at an appropriate raster or spatial resolution.
2. Apply a documented line-density kernel, or smooth a length-density raster with a normalized kernel.
3. Record raster cell size, kernel type, bandwidth, edge treatment, and mask.
4. Interpret the result as a smoothed surface, not as exact per-cell road length.

A kernel bandwidth should reflect the scale of the question. A bandwidth that is too large obscures local variation; one that is too small may produce a noisy surface.

Do not rasterize lines as a simple binary “touched pixel” mask and treat the count of occupied pixels as road length. That result varies with pixel size, line orientation, and rasterization rules. Likewise, smoothing a point sample of road vertices is not a line-kernel density unless the method properly accounts for line length.

Near the AOI edge, kernels may extend outside the valid area. Decide whether to allow this edge loss, correct for the valid neighborhood area, or calculate over a larger input region and then mask the output. Document the choice.

---

## Assumptions to state in results

At minimum, document:

- Road source, date, and geometry interpretation.
- Included and excluded road classes.
- Whether duplicate records were checked or removed.
- AOI and denominator definition, including any exclusions such as water.
- CRS and measurement units.
- Whether roads were clipped before measuring.
- Grid size, edge-cell treatment, and boundary assignment rule, if applicable.
- Smoothing method and parameters, if applicable.
- Output units and any rounding.

Comparisons across places or dates are meaningful only when these choices are sufficiently consistent.

---

## Common errors and how to prevent them

| Error | Consequence | Prevention |
|---|---|---|
| Measuring in longitude/latitude | Invalid planar lengths and areas | Reproject to an appropriate projected CRS |
| Assigning a CRS instead of reprojecting | Coordinates are interpreted incorrectly | Use `to_crs()` when transforming |
| Dividing by full cell area for a partial cell | Biased edge-cell density | Use the area inside the valid mask |
| Failing to clip roads to the AOI | Outside roads inflate total length | Clip before measuring |
| Counting duplicate records | Inflated road length | Inspect exact and near-duplicate geometries |
| Dissolving all roads without review | Legitimate parallel roads may disappear | Remove only known duplicate representations |
| Treating road counts as road length | Measure answers a different question | Sum geometry lengths |
| Counting boundary roads in multiple cells | Grid totals may exceed the network total | Detect and apply a consistent boundary rule |
| Confusing NoData with zero | Misleading maps and statistics | Keep outside-mask cells distinct from valid empty cells |
| Using inconsistent filters or denominators | Invalid comparisons | Apply and report consistent rules |
| Using pixel counts as line length | Results vary with raster settings | Use length-weighted methods or exact intersections |
| Averaging cell densities without area weighting | Incorrect aggregate density when cell areas differ | Use total length divided by total valid area |

---

## Verification and quality assurance

### 1. Check inputs

- Confirm both datasets have a defined CRS.
- Confirm the road dataset contains line geometries and the AOI contains polygon geometries.
- Inspect empty, invalid, null, and unexpected geometry types.
- Review the road-class filter and plausible duplicates.
- Confirm the target CRS is appropriate and uses the expected units.

### 2. Check plausibility

- Road length should be non-negative; area should be positive.
- Density should be non-negative.
- Map the clipped roads and AOI together to catch CRS errors, missing coverage, or unexpected clipping.
- Review minimum, maximum, and distribution of grid values. Investigate extreme values rather than removing them automatically.

### 3. Check length conservation

For a grid that fully partitions the AOI and uses a consistent boundary rule, compare:

- Total road length clipped to the AOI.
- Sum of road lengths assigned to the cells.

They should agree within an appropriate tolerance. Differences can indicate gaps, duplicated counting, incorrect cell geometry, boundary effects, or overlay errors.

### 4. Check the aggregate identity

For valid cells covering the AOI:

\[
\frac{\sum_i L_i}{\sum_i A_i}
\]

should equal the length-weighted aggregate density. Equivalently, calculate:

\[
\frac{\sum_i D_i A_i}{\sum_i A_i}
\]

Do not generally use the unweighted mean of cell densities to represent the AOI-wide density. It is only equivalent under appropriate equal-area and complete-coverage conditions.

### 5. Test with a simple fixture

Before running a large job, test a small projected example with known values—for example, one 1 km² cell containing a single 1 km line. Expected density is 1 km/km². Also test a line crossing the cell boundary and a cell with no roads.

### Expected outcomes

A successful calculation produces:

- One area-wide density or a value for each valid cell.
- Road lengths and areas retained as auditable intermediate values.
- Zero values for valid areas with no roads and NoData for areas outside the analysis mask.
- Consistent units and a method that can be reproduced from the recorded inputs and parameters.