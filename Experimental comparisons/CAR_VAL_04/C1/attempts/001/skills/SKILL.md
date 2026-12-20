# Terrain Map Validation with Python GIS

## Purpose

Use this skill to validate terrain datasets and terrain-derived map products using Python GIS tools. The goal is to find data, geospatial, numerical, and cartographic problems; distinguish confirmed errors from warnings; and report reproducible evidence.

Terrain validation can involve:

- Digital elevation models (DEMs), digital surface models (DSMs), and bare-earth digital terrain models (DTMs)
- Elevation-derived rasters such as slope, aspect, hillshade, and curvature
- Contours and other vector derivatives
- Terrain maps assembled from multiple tiles or sources
- Terrain data intended for a particular analysis, scale, or map specification

A dataset can be technically valid yet unsuitable for a particular purpose. Always state what was checked, what assumptions were made, and which requirements were unavailable.

## Operating principles

1. **Identify the product and its intended use before judging it.** A DSM is not necessarily an erroneous DTM; it may be the wrong product for the request.
2. **Check metadata and numeric properties before visual interpretation.**
3. **Respect coordinate reference systems, units, vertical datums, NoData, and raster transforms.**
4. **Separate hard failures, warnings, and observations.** Do not label a plausible but unusual terrain value as an error without evidence.
5. **Use independent checks where possible.** For example, compare declared slope with slope recalculated from elevation, or compare a raster boundary with its documented footprint.
6. **Preserve source data.** Validate on read-only inputs and write diagnostics to separate outputs.
7. **Make results reproducible.** Record paths, software versions, parameters, tolerances, and summary counts.

## Core concepts

### DEM, DSM, and DTM

- **DEM** is often used generically for an elevation raster.
- **DSM** represents the upper surface, including buildings and vegetation.
- **DTM** usually represents bare-earth terrain.
- Terminology varies by producer. Verify the product definition and metadata instead of inferring it from the filename.

### Horizontal and vertical reference systems

A raster may have a horizontal CRS and a separate vertical datum or height reference. A valid horizontal CRS does not prove that elevations use the expected vertical datum.

Check:

- Horizontal CRS authority, units, axis order, and coordinate operation
- Whether horizontal coordinates are geographic or projected
- Elevation units, such as metres or feet
- Vertical datum and height type, such as orthometric or ellipsoidal height
- Whether vertical conversion has already been applied

Do not combine elevations from different vertical datums or units without an explicit conversion.

### Raster grid geometry

For a raster, validate:

- Width and height
- Number of bands and data types
- Affine transform, including pixel size, rotation, and origin
- CRS
- Bounds and alignment with related rasters
- NoData representation and mask behavior

For north-up rasters, pixel width is normally positive and pixel height is normally negative in the affine transform. Rotated grids are possible, so do not assume all valid rasters have zero rotation.

### NoData and masks

NoData may be represented by a numeric sentinel, an internal mask, alpha band, or a combination. A sentinel may also be a valid elevation in some contexts. Inspect the raster mask and metadata, not only the raw values.

Never include invalid cells in statistics or terrain calculations. Do not silently convert NoData to zero; zero elevation can be valid.

### Resolution and accuracy

Pixel size is not the same as positional or vertical accuracy. A 1 m grid does not guarantee 1 m accuracy. Suitability depends on source quality, processing, scale, and intended analysis.

### Edge effects

Terrain derivatives need neighboring cells. Slope, aspect, and curvature near raster boundaries or NoData gaps may be incomplete or biased. Validate derivatives away from edges or use an appropriate processing buffer.

## Recommended toolset

Common Python libraries:

- `rasterio` for raster metadata, windows, masks, and I/O
- `numpy` for array checks and statistics
- `pyproj` for CRS inspection and transformations
- `geopandas` and `shapely` for vector footprints, contours, and boundaries
- `scipy` for local numerical operations where needed
- `richdem`, GDAL, GRASS GIS, or WhiteboxTools for terrain and hydrologic algorithms

Record library and algorithm versions when results need to be reproducible. Different software may use different slope, aspect, NoData, and edge conventions.

## Validation workflow

### 1. Establish requirements

Before running tests, identify:

- Expected product type: DEM, DSM, DTM, or derivative
- Area of interest and expected extent
- Required CRS, horizontal units, vertical units, and datum
- Required resolution, format, data type, and NoData behavior
- Expected value ranges or accuracy specification, if supplied
- Whether the product is for visualization, measurement, engineering, hydrology, or another use
- Reference data available for comparison

If requirements are missing, report checks as exploratory rather than pass/fail against an unstated specification.

### 2. Inventory inputs

List files, identify formats, inspect metadata, and confirm that each file can be opened. For tiled products, check for missing, duplicate, or inconsistent tiles.

For large rasters, prefer windowed or block-based processing instead of loading the entire dataset into memory.

### 3. Validate metadata and grid geometry

Check CRS, transform, bounds, dimensions, data type, band count, resolution, masks, and NoData. Compare metadata against the stated requirements and related datasets.

### 4. Validate numeric content

Compute valid-cell count and percentage, minimum, maximum, mean, standard deviation, selected percentiles, and counts of non-finite values. Inspect spatial patterns in addition to summary statistics: a plausible global range can hide local corruption.

Use robust summaries such as percentiles because a few extreme values can dominate min/max or mean.

### 5. Validate coverage, seams, and alignment

Check that coverage matches the intended area, that tile edges align where required, and that overlapping datasets do not have unexplained gaps or discontinuities.

### 6. Validate derivatives and topology

If products include slope, aspect, contours, or hydrologic outputs, verify their metadata, range, consistency, and relationship to the elevation source.

### 7. Review spatial evidence

Create diagnostic maps or overlays for flagged regions. Check hillshade, elevation, masks, slope, tile boundaries, and reference data together. Visual inspection supplements, but does not replace, numeric checks.

### 8. Report findings

For each check, report:

- Test and parameters
- Result: pass, warning, fail, or not assessed
- Evidence: counts, ranges, locations, or discrepancy values
- Assumptions and limitations
- Recommended next action

Do not claim positional or vertical accuracy solely from internal consistency checks.

## Core validation methods

### A. Metadata and CRS checks

Inspect CRS and transform before interpreting coordinates or pixel sizes.

```python
import rasterio

with rasterio.open("elevation.tif") as src:
    print("CRS:", src.crs)
    print("Bounds:", src.bounds)
    print("Size:", src.width, src.height)
    print("Bands:", src.count)
    print("Dtypes:", src.dtypes)
    print("Transform:", src.transform)
    print("NoData:", src.nodata)
    print("Resolution:", src.res)
```

For CRS comparisons, compare CRS objects or normalized authority information rather than raw WKT strings, which can differ in formatting while representing equivalent systems.

**Flag or investigate:**

- Missing or unparseable CRS
- Geographic coordinates where projected units are required for metric terrain calculations
- Unexpected coordinate units or axis order
- Missing or conflicting vertical-unit metadata
- Grid bounds outside the expected area
- Unexpected resolution, rotation, or pixel alignment
- Inconsistent metadata among tiles in a purportedly uniform mosaic

A CRS being present does not prove it is correct. Compare against authoritative project metadata or known control locations where available.

### B. Raster content and NoData checks

Example for a single-band raster:

```python
import numpy as np
import rasterio

def raster_summary(path):
    with rasterio.open(path) as src:
        if src.count != 1:
            raise ValueError(f"Expected one band, found {src.count}")

        values = src.read(1, masked=True)
        valid = np.asarray(values.compressed())

        if valid.size == 0:
            return {"valid_cells": 0, "status": "no valid cells"}

        finite = np.isfinite(valid)
        valid = valid[finite]

        if valid.size == 0:
            return {"valid_cells": 0, "status": "no finite valid cells"}

        return {
            "valid_cells": int(valid.size),
            "min": float(np.min(valid)),
            "p01": float(np.percentile(valid, 1)),
            "median": float(np.percentile(valid, 50)),
            "p99": float(np.percentile(valid, 99)),
            "max": float(np.max(valid)),
            "mean": float(np.mean(valid)),
            "std": float(np.std(valid)),
            "crs": str(src.crs),
            "bounds": tuple(src.bounds),
            "resolution": tuple(src.res),
            "nodata": src.nodata,
        }
```

For large datasets, compute statistics block by block or use GDAL/Rasterio statistics rather than reading the whole raster into memory. Confirm whether stored statistics are current; they may be stale or calculated over a different mask.

**Investigate:**

- No valid cells or unexpectedly high invalid-cell percentage
- NaN or infinite valid values
- Values outside the product specification
- Large flat regions, repeated sentinel values, or suspicious stripes
- Abrupt changes associated with tile boundaries
- All-zero or constant data where terrain variation is expected

Elevation bounds are context-dependent. Sea-level and below-sea-level values are valid in many areas; negative values are not automatically errors.

### C. Grid alignment and mosaic checks

For rasters intended to share a grid, compare CRS, pixel size, rotation terms, and origin alignment. Equal CRS and resolution do not guarantee pixel alignment.

For north-up grids, two rasters align when their origins differ by an integer number of pixels in each axis, within a tolerance appropriate to floating-point transform representation. Use affine transforms rather than comparing rounded bounds alone.

For overlaps, calculate elevation differences only over cells representing the same ground locations. Reprojecting or resampling can change values and should be disclosed.

Check:

- Gaps and overlaps in tile coverage
- Duplicate or missing tile identifiers
- Seams in overlap areas
- Misaligned origins
- Different pixel sizes, data types, NoData conventions, or processing histories

### D. Range and outlier checks

Use supplied specifications where available. Otherwise, use broad, region-aware screening thresholds and label them as screening rules, not universal validity limits.

Possible tests:

- Elevation outside a documented regional or product range
- Local spikes or pits relative to neighboring cells
- Abrupt changes much larger than nearby relief
- Repeated values or quantization inconsistent with the stated data type
- Excessive flat areas or stair-step patterns

A local outlier test can compare a cell to a neighborhood median or robust spread, but it must account for real cliffs, buildings, shorelines, and sharp landforms. Flag candidates for review rather than automatically editing them.

### E. Derivative consistency checks

Recalculate derivatives only when the input units, CRS, grid geometry, NoData behavior, and algorithm are understood.

For a projected grid with horizontal units in metres and elevations in metres, slope can be calculated from horizontal elevation gradients. For geographic coordinates, horizontal spacing varies with latitude; do not apply a metre-based gradient directly to degree coordinates. Reproject to a suitable local projected CRS or use software that correctly handles geodesic spacing.

A simple NumPy gradient is useful for diagnostic checks, but it is not guaranteed to match a production terrain algorithm. It is sensitive to edge handling, NoData, grid rotation, and derivative convention.

Check derivative products against expected ranges and source data:

- Slope in degrees should generally be in `[0, 90]`; percent slope uses a different scale and can exceed 100.
- Aspect conventions differ, especially for flat cells and angle wraparound.
- Hillshade depends on illumination azimuth, altitude, vertical exaggeration, and algorithm.
- Curvature is algorithm- and scale-dependent and should not be judged against a universal range.

When comparing aspect, account for circularity. For example, 359° and 1° differ by 2°, not 358°.

### F. Contour validation

For contour vectors, check:

- CRS and units
- Elevation attribute presence, type, and units
- Contour interval and index-contour conventions
- Geometry validity and unexpected empty or multipart features
- Duplicate or near-duplicate contours
- Elevation values consistent with the DEM
- Contours clipped or extended according to the requested boundary

Sample the DEM along contour lines or near their vertices, allowing for raster interpolation and positional tolerance. Do not expect exact agreement when contours and DEM differ in source, interpolation, smoothing, resolution, or vertical datum.

Contours that cross or touch may be valid in cliffs or complex geometry; topology issues require contextual review.

### G. Hydrologic checks (when relevant)

Hydrologic conditioning is not a neutral correction. Determine whether the DEM is raw, hydro-enforced, filled, breached, or otherwise conditioned before assessing sinks or drainage.

Potential checks:

- Unexpected isolated sinks or pits
- Flow paths interrupted by NoData or tile seams
- Rivers or lakes inconsistent with surface flow
- Drainage paths crossing ridges
- Flow accumulation artifacts caused by flats or edges

Do not assume all depressions are errors. Natural closed basins and engineered depressions may be real. Validate against the intended hydrologic specification and reference hydrography.

### H. Reference comparison

When authoritative reference elevations or checkpoints are available:

1. Verify horizontal CRS, vertical datum, units, epoch if relevant, and coverage compatibility.
2. Use appropriate sampling or interpolation at checkpoint locations.
3. Exclude invalid cells and document exclusions.
4. Calculate bias, mean absolute error, RMSE, and robust percentiles of residuals.
5. Inspect residuals spatially for trend, clustering, and land-cover dependence.
6. Compare results with the product’s stated accuracy metric and test protocol.

A reference dataset is not error-free. Its uncertainty, sampling design, resolution, and collection date affect conclusions. Avoid presenting a residual statistic as product accuracy unless the comparison method and uncertainty support that interpretation.

## Applying checks by use case

### General terrain-map delivery

Prioritize file readability, CRS, extent, resolution, valid-data coverage, NoData handling, units, and visible seams. Verify that the map’s legend and metadata describe the actual product.

### Slope or engineering analysis

Confirm projected horizontal units, vertical units, vertical datum, source resolution, interpolation history, and derivative method. Compare output slope against an independent calculation or control areas. A technically valid DEM may still be unsuitable for engineering without a documented accuracy assessment.

### Cartographic hillshade

Check illumination parameters, vertical exaggeration, NoData edges, contrast, and whether the hillshade is being mistaken for elevation. A hillshade is a visualization product, not a substitute for an elevation surface.

### Hydrology

Determine whether conditioning is required and whether it has been applied. Inspect flow continuity, boundaries, sinks, and interaction with hydrography. Report conditioning steps because they alter the surface.

### Multi-tile or multi-source products

Check grid alignment, vertical reference compatibility, overlap differences, seam artifacts, resolution transitions, source dates, and processing consistency. Do not mosaic first if doing so would hide source-specific metadata or seams.

## Implementation guidance

- Use windowed reads for large rasters and preserve masks.
- Keep raw values separate from display-scaled values.
- Avoid implicit reprojection or resampling; specify method and target grid.
- Use nearest-neighbor resampling for categorical masks; for elevations, choose a method suited to the purpose and document it.
- Do not use bilinear or cubic interpolation as an accuracy correction.
- For slope or other derivatives, ensure horizontal and vertical units are compatible. Convert explicitly when required.
- Use an appropriate projected CRS for local metric derivatives; avoid one projection across an area too large for its distortion tolerance.
- Treat vertical datum conversion as a geodetic operation, not a simple unit conversion.
- Preserve source metadata and write derived diagnostics to new files.
- Use checksums or file inventories when data integrity and delivery tracking matter.
- Log software versions, input file identifiers, thresholds, and processing parameters.
- Make thresholds configurable and distinguish specification thresholds from heuristic screening thresholds.

## Common errors and how to avoid them

| Error | Why it matters | Correct practice |
|---|---|---|
| Treating missing CRS as WGS 84 | Invents spatial meaning and can misplace data | Obtain authoritative CRS information; do not guess |
| Treating degrees as metres | Produces incorrect distance and terrain derivatives | Reproject appropriately or use geodesic-aware methods |
| Assuming all NoData is `-9999` | May include invalid cells or discard valid values | Inspect masks, metadata, and actual values |
| Replacing NoData with zero | Creates artificial pits, flats, or coastlines | Preserve masks through calculations |
| Comparing rasters with equal resolution but different origins | Compares different ground locations | Verify affine-grid alignment |
| Mixing vertical units or datums | Creates systematic elevation offsets | Identify and convert references explicitly |
| Flagging all negative elevations as invalid | Excludes valid below-sea-level terrain | Use regional and product-specific criteria |
| Comparing slope products from different algorithms as exact matches | Methods and edge rules differ | Compare within justified tolerances and document algorithms |
| Ignoring aspect wraparound | Misstates differences near north | Use circular angular differences |
| Treating visual smoothness as proof of accuracy | Smooth data can be biased or oversmoothed | Use metadata and independent references |
| Treating all pits as artifacts | Natural depressions may be genuine | Use product and hydrology requirements |
| Trusting cached raster statistics | They may be stale or mask-inconsistent | Recompute or verify statistics |
| Reporting an unexplained pass/fail | Makes the result unauditable | State test, threshold, evidence, and assumptions |

## Verification and quality assurance

A validation result is more trustworthy when the following are verified:

1. **Repeatability:** The same inputs and parameters produce the same findings.
2. **Independent spot checks:** Sample flagged and unflagged locations and inspect their source values and map context.
3. **Unit sanity:** Confirm pixel size, elevation units, derivative units, and CRS units are consistent.
4. **Mask sanity:** Compare valid-cell counts and inspect representative NoData boundaries.
5. **Spatial sanity:** Map outliers, residuals, seams, and coverage gaps rather than relying only on global statistics.
6. **Reference sanity:** Check reference CRS, datum, date, accuracy, and sampling method.
7. **Tolerance sanity:** Tie thresholds to specifications or explicitly label them as heuristic.
8. **Output integrity:** Reopen generated diagnostic files and verify CRS, bounds, dimensions, data type, masks, and expected values.
9. **Software traceability:** Record versions and processing settings for tools that may have algorithm-dependent behavior.

A useful final report separates:

- **Pass:** The tested requirement was met using the stated criterion.
- **Fail:** Evidence shows a requirement was not met.
- **Warning:** A potential issue needs contextual review or a specification is missing.
- **Not assessed:** The required information or reference data was unavailable.

## Suggested validation report structure

```text
Dataset:
Purpose:
Inputs and software versions:

Requirements:
- Product type:
- CRS / horizontal units:
- Vertical units / datum:
- Resolution:
- Extent:
- Accuracy specification:
- Other constraints:

Checks:
- Metadata and grid:
- NoData and coverage:
- Numeric range and outliers:
- Alignment and seams:
- Derivative or contour consistency:
- Reference comparison:

Findings:
- Status:
- Evidence:
- Locations or affected files:
- Assumptions and limitations:
- Recommended action:
```

A good terrain validation does not merely produce a “valid” label. It explains which properties were tested, what evidence supports the result, and what remains uncertain.