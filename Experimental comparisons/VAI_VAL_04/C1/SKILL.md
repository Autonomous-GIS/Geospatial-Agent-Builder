# Population Proximity Estimation in Python GIS

## Purpose

Estimate how many people live within a specified distance of places, services, hazards, or other features. This skill covers choosing an appropriate proximity model, preparing spatial data, calculating population estimates, handling overlap and uncertainty, and verifying results.

Use it for questions such as:

- How many people live within 500 m of a clinic?
- What share of a city’s population is within a 10-minute walk of a park?
- How many people are near a proposed facility?
- Which communities are farthest from emergency services?

A proximity estimate is a model, not a direct count of individual people. The result depends on the population data, distance definition, spatial resolution, and assumptions used.

---

## 1. Choose the right proximity model

| Method | Appropriate when | Main limitation |
|---|---|---|
| **Euclidean buffer** | Screening, broad comparisons, or straight-line distance questions | Ignores roads, barriers, and travel conditions |
| **Network distance or travel time** | Access depends on streets, paths, bridges, or travel mode | Requires a suitable network and routing assumptions |
| **Raster population overlay** | A population grid is available and fine-grained estimates are needed | Results depend on raster resolution and cell-value semantics |
| **Census-area selection** | Only census polygons and counts are available | Boundary-based selection can over- or undercount |
| **Areal or dasymetric interpolation** | Counts must be transferred between mismatched zones | Requires allocation assumptions or auxiliary data |

Before calculating, establish:

1. **What is being measured?** People near each facility, people near any facility, or distance/accessibility for each population location?
2. **What is the distance measure?** Straight-line distance, network distance, or travel time?
3. **What is the population source?** Raster counts, raster density, or polygon counts?
4. **How are overlaps handled?** Count people once across all facilities, or report a separate estimate for each facility?
5. **What is the reference date?** Population and facility data may represent different years.

---

## 2. Core concepts and assumptions

### Population counts versus population density

A population raster may store either:

- **Population per cell:** each pixel contains an estimated number of people. Summing selected pixels is meaningful, subject to the boundary-cell rule.
- **Population density:** each pixel contains people per area unit, such as people/km². Multiply density by the intersected area before summing.

Never assume which type a raster contains. Check its metadata and documentation. Also check whether values have a scale factor, such as stored integers representing tenths of a person.

### Boundary-cell rules

A geometry may intersect only part of a raster cell. Common approaches are:

- **Cell-center inclusion:** include a cell if its center falls inside the geometry.
- **All-touched inclusion:** include any cell touched by the geometry.
- **Fractional allocation:** allocate a cell’s value in proportion to the area intersecting the geometry.

For a population-count cell, fractional allocation assumes population is uniformly distributed within the cell. This can be reasonable for fine grids, but may be poor near coastlines, settlement edges, or highly uneven land use.

### Spatial resolution and the ecological fallacy

A population grid or census polygon does not identify where each individual lives. Small buffer estimates from coarse population data may be unreliable even if the arithmetic is correct. Avoid interpreting an area-level estimate as an exact count of residents within that distance.

### Overlapping facilities

The sum of populations within each facility’s buffer can exceed the population near **any** facility because people may lie in multiple buffers.

Report the intended metric explicitly:

- **Per-facility estimates:** overlap is counted separately for each facility.
- **Unique population near at least one facility:** use the union of buffers or otherwise deduplicate locations.
- **Population served by nearest facility:** assign each population location to one facility according to a stated rule.

---

## 3. Coordinate systems and distance units

Distances and areas are only meaningful when coordinate units are understood.

- Do not create metre-based buffers in longitude/latitude coordinates (degrees).
- Reproject vectors to a suitable projected CRS before buffering or calculating planar distances.
- Choose a projection appropriate to the study region. A local UTM zone can work for compact regions; use an appropriate local or equal-area projection where area calculations matter.
- Verify the CRS of every layer. Assigning a CRS is not the same as reprojecting coordinates.
- For very large regions, high latitudes, or global analyses, use geodesic methods or a carefully chosen projection.

Example:

```python
import geopandas as gpd

sites = gpd.read_file("sites.gpkg")
study_area = gpd.read_file("study_area.gpkg")

if sites.crs is None or study_area.crs is None:
    raise ValueError("All spatial layers must have a defined CRS.")

# Pick a projected CRS appropriate for the study region.
analysis_crs = study_area.estimate_utm_crs()
sites_m = sites.to_crs(analysis_crs)
study_area_m = study_area.to_crs(analysis_crs)

# Buffer distances are now in metres if the chosen CRS uses metres.
buffers_500m = sites_m.copy()
buffers_500m["geometry"] = sites_m.geometry.buffer(500)
```

`estimate_utm_crs()` is a convenience, not a universal projection-selection rule. Confirm that the chosen CRS is appropriate for the study extent and measurement.

---

## 4. Raster-based proximity estimation

### When to use it

Use a population raster when:

- the raster is suitable for the study date and region;
- finer spatial detail than census polygons is needed; and
- its cell values and units are documented.

Raster overlay is often a practical choice for estimating population inside buffers, service areas, or other catchments.

### Center-inclusion example for a population-count raster

This example sums complete count cells whose centers fall inside a geometry. It does **not** fractionally allocate boundary cells.

```python
import numpy as np
import rasterio
from rasterio.mask import mask
from shapely.geometry import mapping
from shapely.ops import transform as transform_geometry
from pyproj import Transformer

def population_count_center_rule(pop_raster, geometry, geometry_crs):
    """
    Sum population-count raster cells whose centers fall inside geometry.

    Assumptions:
    - Raster values are population counts per cell, not density.
    - Raster values are already in persons, with no undocumented scale factor.
    - geometry_crs is the CRS of geometry.
    """
    with rasterio.open(pop_raster) as src:
        if src.crs is None:
            raise ValueError("Population raster has no CRS.")

        # Transform geometry into the raster CRS.
        transformer = Transformer.from_crs(
            geometry_crs, src.crs, always_xy=True
        )
        geom_raster = transform_geometry(transformer.transform, geometry)

        # all_touched=False uses the rasterization center rule.
        result, _ = mask(
            src,
            [mapping(geom_raster)],
            crop=True,
            all_touched=False,
            filled=False,
        )

        band = result[0]
        values = band.compressed()  # Excludes masked/nodata cells.

        # Exclude non-finite values if present.
        values = values[np.isfinite(values)]
        return float(values.sum())
```

Use this for one geometry or apply it to each facility buffer. For many geometries or large rasters, repeated masking may be slow; use windowed processing, spatial indexing, rasterized zones, or a zonal-statistics workflow.

### All-touched alternative

Setting `all_touched=True` includes every cell touched by the geometry. This commonly gives a larger estimate for small or narrow zones. It is not a fractional method and should not be described as one.

Compare center and all-touched estimates as a sensitivity check when boundary effects could be important.

### Fractional-cell allocation

For a population-count cell \(i\), a common fractional estimate is:

\[
P_{\text{zone}} = \sum_i P_i \times
\frac{A(\text{cell}_i \cap \text{zone})}{A(\text{cell}_i)}
\]

where \(P_i\) is the cell’s population count. This assumes uniform population within each cell.

For a density raster, use:

\[
P_{\text{zone}} = \sum_i D_i \times A(\text{cell}_i \cap \text{zone})
\]

where \(D_i\) is density and area is expressed in units consistent with the density (for example, km² for people/km²).

Fractional allocation is preferable when boundary cells are a substantial share of the estimate, but it requires correct cell geometries and area calculations. Avoid calculating areas in degrees. For large or high-latitude regions, use an appropriate equal-area CRS or geodesic area calculations.

### Raster scaling, nodata, and masked areas

Check all of the following before summing:

- nodata values are excluded;
- masked ocean or uninhabited cells are not mistakenly treated as zero or as valid population;
- raster scale and offset are applied if documented;
- the band being read is the correct population measure;
- negative values are handled according to the data provider’s documentation;
- raster values are not density values being incorrectly summed as counts.

---

## 5. Vector population data

### Census polygons

If each census polygon stores a population count, a simple method is to sum polygons selected by a spatial rule, such as “polygon intersects buffer.” This is easy but may count the full population of polygons that are only partly inside the buffer.

Possible rules include:

- **Centroid inside:** count a census polygon if its centroid is inside the buffer.
- **Any intersection:** count the full polygon population if any part intersects.
- **Area-weighted allocation:** allocate counts in proportion to intersected area.
- **Dasymetric allocation:** allocate counts using more informative data such as residential land use or a population grid.

Area-weighted allocation from source polygon \(j\) to target zone \(k\) is:

\[
\widehat{P}_{jk} = P_j \times
\frac{A(S_j \cap T_k)}{A(S_j)}
\]

where \(P_j\) is the source-zone population. This assumes uniform population within each source polygon. It can be misleading when population is concentrated in only part of a polygon.

### Dasymetric allocation

Use dasymetric methods when auxiliary data can improve the distribution of population, for example:

- residential land-use polygons;
- building footprints or dwelling counts;
- land-cover classes;
- address points;
- a trusted population grid.

Allocate source counts only to eligible areas, with weights that reflect expected residential population. Document the weights and verify that the allocated total preserves the source population, except where exclusions are intentional.

### Areal interpolation safeguards

When transferring population between zonal systems:

1. Reproject data to an appropriate area-measurement CRS.
2. Overlay source and target polygons.
3. Calculate intersection areas or allocation weights.
4. Allocate each source count across target pieces.
5. Check that allocations across targets reconcile to the source totals.
6. Document exclusions, slivers, and any unallocated population.

---

## 6. Network distance and travel time

### When to use it

Use network-based catchments when straight-line distance is a poor proxy for access, such as where:

- rivers, highways, rail lines, steep terrain, or gated areas constrain movement;
- the question concerns walking, cycling, driving, or public transport;
- travel time is more meaningful than distance.

A network service area represents locations reachable within a network distance or travel-time threshold. It is not generally equivalent to a circular buffer.

### Typical workflow

1. Obtain or build a network suitable for the travel mode and date.
2. Check network connectivity, directionality, barriers, and access restrictions.
3. Select origins (facilities) and define a cost attribute, such as metres or minutes.
4. Compute shortest-path distances or service areas.
5. Overlay the catchment with population locations or population data.
6. State how population within catchments is counted and how overlaps are handled.

Libraries such as `osmnx` and `networkx` can support network workflows, but data completeness and routing rules must be checked. OpenStreetMap coverage and tagging can vary. A walk network should not silently be used for driving or wheelchair-accessibility questions.

For population grids, one approximation is to connect each cell’s representative point to the network and measure its network distance to a facility. This can fail for cells far from the network, cells spanning barriers, or cases where the representative point is not a valid access point. Treat such matching as an explicit model assumption.

---

## 7. Accessibility and proximity metrics

Choose a metric that matches the question.

### Cumulative population within a threshold

\[
P(r) = \text{population within distance or travel cost } r
\]

Useful for questions such as “How many people are within 1 km?”

### Unique population near any facility

Calculate population inside the **union** of all facility catchments, so overlapping areas are counted once.

### Per-facility coverage

Calculate a separate population estimate for each facility. Overlap is expected; do not sum these values and label the result a unique population total.

### Nearest-facility distance

Calculate the distance from each population location (such as a grid-cell center or residential address) to its nearest facility, then summarize population-weighted distances or proportions within thresholds.

### Population-weighted access indicators

For population locations \(i\), a common summary is:

\[
\bar{d} =
\frac{\sum_i P_i d_i}{\sum_i P_i}
\]

where \(P_i\) is population and \(d_i\) is distance to the nearest facility. Report how locations and distances were defined.

---

## 8. Practical workflow

1. **Clarify the question and measure.** Define the feature, population, threshold, distance type, and overlap rule.
2. **Inspect inputs.** Check source, date, CRS, geometry validity, units, raster semantics, and nodata.
3. **Choose a method.** Match data resolution and method to the required accuracy.
4. **Prepare geometries.** Repair invalid geometries where appropriate, reproject, and define buffers or network catchments.
5. **Calculate population.** Apply the selected boundary-cell or polygon-allocation rule.
6. **Handle overlap deliberately.** Distinguish per-site counts from unique population coverage.
7. **Calculate summaries.** Report counts, proportions, and distances with appropriate denominators.
8. **Test sensitivity.** Compare plausible alternative thresholds, boundary rules, or allocation methods.
9. **Document assumptions.** Record data versions, CRS, code parameters, exclusions, and limitations.
10. **Verify results.** Use the checks below before publishing.

---

## 9. Common errors and how to avoid them

### Buffering in degrees

**Error:** Buffering longitude/latitude coordinates by a numeric value intended to represent metres.  
**Fix:** Reproject to an appropriate projected CRS first, or use geodesic methods.

### Confusing assignment with reprojection

**Error:** Changing CRS metadata without changing coordinates.  
**Fix:** Use coordinate transformation (`to_crs` in GeoPandas) when the coordinates must be reprojected. Only assign a CRS when the coordinates already use that CRS.

### Summing density as if it were counts

**Error:** Summing people/km² values across cells.  
**Fix:** Multiply density by intersected cell area in km².

### Counting full boundary cells without disclosure

**Error:** Treating a center-rule or all-touched sum as an exact fractional population count.  
**Fix:** Name the rule and consider fractional allocation or sensitivity testing.

### Double-counting people across facilities

**Error:** Summing overlapping per-facility estimates and calling the result the population served by any facility.  
**Fix:** Use a union or unique population locations for an “any facility” measure.

### Using centroid or intersection rules as if they were exact

**Error:** Assigning a whole census polygon’s population based only on an intersection or centroid.  
**Fix:** Use an explicitly stated allocation method and explain its assumptions.

### Ignoring nodata and raster masks

**Error:** Treating nodata as zero, or allowing invalid values into the sum.  
**Fix:** Inspect raster masks, nodata metadata, and valid-value ranges.

### Treating straight-line distance as travel access

**Error:** Interpreting a circular buffer as reachable walking or driving access.  
**Fix:** Use a suitable network or clearly label the metric as Euclidean proximity.

### Ignoring temporal mismatch

**Error:** Combining current facilities with population estimates from a different year without caveat.  
**Fix:** Record dates and assess whether change could affect the result.

### Unchecked geometry errors

**Error:** Buffering or overlaying invalid geometries and trusting the output.  
**Fix:** Check `is_valid`, repair geometries when appropriate, and compare feature counts and areas before and after repair.

---

## 10. Verification and expected outcomes

A correct workflow should produce results that are numerically plausible, reproducible, and consistent with the stated assumptions.

### Minimum checks

- **CRS check:** all operations use compatible CRSs, and buffer units are known.
- **Geometry check:** features are valid, non-empty, and in the expected study area.
- **Population check:** raster and polygon values are in the expected ranges and units.
- **Nodata check:** invalid and masked cells are excluded.
- **Mass-balance check:** allocated population approximately reconciles to source totals when the method is intended to preserve them.
- **Overlap check:** a union estimate is no greater than the sum of per-facility estimates.
- **Monotonicity check:** for nested distance thresholds, cumulative population should not decrease as the threshold increases, apart from numerical or processing errors.
- **Boundary-rule check:** all-touched results will often be at least as large as center-rule results, though geometry and rasterization details may affect comparisons.
- **Visual check:** map buffers or service areas together with population data, study boundaries, and facilities.
- **Independent spot check:** calculate a few locations manually or with an independent method.
- **Sensitivity check:** compare reasonable choices, such as different thresholds, center versus fractional allocation, or Euclidean versus network distance.

### Interpreting differences

Differences between methods are informative:

- A large center-versus-all-touched difference can indicate that boundary cells dominate the estimate.
- A large Euclidean-versus-network difference can indicate barriers or an indirect street network.
- Large changes under alternative census allocation methods indicate that available population data are too coarse for a precise small-area estimate.

Do not force methods to agree. Explain why they differ and identify which method best matches the research question.

---

## 11. Reporting checklist

A clear report should state:

- population dataset, year, resolution, and whether values are counts or density;
- facility dataset and reference date;
- distance type and threshold, including units and travel mode;
- CRS or area-measurement approach;
- raster boundary rule or polygon allocation method;
- treatment of nodata, water, and unallocated areas;
- whether overlapping facility catchments are counted separately or deduplicated;
- any sensitivity checks and material limitations;
- result units, denominator, and whether estimates are rounded.

Use language such as **“estimated population within 500 m under a cell-center inclusion rule”** rather than implying an exact count of people.