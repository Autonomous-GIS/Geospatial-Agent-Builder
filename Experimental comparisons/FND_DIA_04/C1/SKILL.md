# Python GIS Skill: Terrain and Land-Cover Analysis

## Purpose

Use this skill to plan, implement, validate, and document terrain and land-cover analyses with Python GIS tools. It covers raster preparation, terrain derivatives, land-cover summaries, terrain–land-cover integration, change analysis, and result verification.

The goal is not merely to produce maps or statistics. Results must be spatially aligned, expressed in meaningful units, appropriate to the input data’s scale, and reproducible.

## When to Use This Skill

Apply this skill when asked to:

- Derive slope, aspect, curvature, terrain position, roughness, or hydrologic features from elevation data.
- Summarize land-cover classes by polygon, watershed, administrative area, or terrain zone.
- Compare terrain and land cover, such as forest cover by elevation band or land-cover distribution by slope.
- Estimate land-cover area, fragmentation, or change over time.
- Prepare raster and vector inputs for a defensible GIS analysis.
- Validate, explain, or troubleshoot terrain and land-cover outputs.

## Core Principles

1. **Choose the analysis scale before choosing the algorithm.** Resolution, neighborhood size, and polygon size affect results.
2. **Use a suitable coordinate reference system (CRS).** Terrain derivatives require meaningful horizontal distances. Area calculations require meaningful pixel areas.
3. **Align rasters before combining them.** Matching CRS alone is insufficient; grids must also agree in resolution, origin, extent, and pixel alignment.
4. **Respect data type.** Land-cover codes are categorical; elevation and most terrain derivatives are continuous.
5. **Keep NoData distinct from valid values.** Never let missing cells silently become zero or a class code.
6. **Record processing choices.** Save CRS, resolution, resampling method, neighborhood size, units, class definitions, software versions, and input provenance.
7. **Validate both computation and interpretation.** A syntactically successful run can still produce invalid or misleading results.

## Typical Python Tooling

- **Raster I/O and raster operations:** `rasterio`, `numpy`, `scipy`, `xarray`, `rioxarray`
- **Vector I/O and geometry operations:** `geopandas`, `shapely`, `pyproj`
- **Terrain and hydrology:** GDAL utilities, `whitebox`, GRASS GIS, SAGA GIS, or another documented terrain-processing library
- **Raster–vector summaries:** `rasterstats`, `exactextract`, or `rasterio` with explicit masking
- **Plotting and inspection:** `matplotlib`, `contextily` where appropriate
- **Environment and provenance:** `pyproj`, package version reporting, command logs

Prefer well-tested geospatial algorithms over improvised implementations when a standard tool is available. For advanced analysis, check the chosen library’s conventions, edge behavior, and version-specific options.

---

## 1. Inspect Inputs Before Analysis

### Raster checks

For every raster, inspect:

- CRS and coordinate units
- Width, height, bounds, transform, and pixel size
- Number of bands and band descriptions
- Data type, scale, offset, and NoData value
- Value range and distribution
- Masked or invalid cells
- Whether the raster is tiled, compressed, or internally overviews-enabled

For a DEM, also inspect:

- Elevation units, such as metres or feet
- Whether elevations are orthometric or ellipsoidal if vertical accuracy matters
- Whether the DEM is a surface model, terrain model, or another elevation product
- Source, acquisition date, nominal resolution, and known artifacts

For land cover, also inspect:

- Class codes and their definitions
- Whether codes are nominal categories, ordered categories, or probabilities
- Whether “unknown,” “cloud,” “outside coverage,” and “unclassified” have distinct codes
- Product date, minimum mapping unit, and classification accuracy information

### Vector checks

Inspect:

- CRS and geometry type
- Invalid or empty geometries
- Duplicate features and duplicate identifiers
- Area or length units implied by the CRS
- Whether geometries overlap or leave gaps
- Whether geometries cross the raster boundary

Reproject vectors explicitly when necessary. Do not assign a CRS to data merely to make it match another dataset; assigning a CRS changes interpretation, while reprojection changes coordinates.

```python
import geopandas as gpd

zones = gpd.read_file("zones.gpkg")
print(zones.crs)
print(zones.geometry.is_empty.sum())
print((~zones.geometry.is_valid).sum())
```

Repair invalid geometries only when appropriate, and record the repair. A repair can change geometry and therefore affect area or zonal results.

---

## 2. Establish a Common Analysis Grid

Before raster arithmetic, class-by-class comparison, or pixelwise change analysis, establish a target grid with:

- A projected CRS suitable for the study region
- A justified cell size
- A defined origin and extent
- A consistent NoData policy

Reproject and resample each input onto that grid.

### Resampling choices

- **Categorical rasters:** nearest neighbor is the usual default. Use mode or area-based aggregation only when the analysis explicitly calls for it and the implementation is understood.
- **Continuous rasters:** bilinear or cubic interpolation is often suitable for visualization or resampling. For downsampling, consider aggregation or area-aware methods to avoid aliasing.
- **Elevation for derivatives:** avoid unnecessary reprojection and repeated resampling. Each resampling can smooth or alter terrain.

Do not use bilinear or cubic resampling for class codes: the resulting values may not correspond to any valid class.

### Grid alignment

Two rasters are aligned only if they share:

- CRS
- Pixel size
- Pixel origin and alignment
- Compatible bounds and dimensions

A half-cell offset can cause substantial errors in pixelwise comparisons and zonal summaries.

### Area and distance CRS

For regional analysis, use a projected CRS whose distortion is acceptable for the study. For area totals, prefer an equal-area projection appropriate to the region. For terrain derivatives, use a projected CRS with horizontal distance units known and suitable for the study scale.

A projected CRS is not automatically suitable: some projections distort area or distance significantly outside their intended region. For large or multi-zone areas, use region-appropriate projections, geodesic methods, or a documented equal-area grid.

---

## 3. Terrain Analysis

### 3.1 Slope

Slope is the steepness of the elevation surface, derived from local elevation change.

Common output units:

- **Degrees:** 0–90 degrees
- **Percent rise:** \(100 \times \text{rise}/\text{run}\); values can exceed 100%

Use degrees for angular interpretation and many terrain classifications. Use percent rise where slope is conventionally expressed as grade, such as some engineering or erosion contexts. State the units in the output name and metadata.

Slope depends on:

- DEM resolution and vertical accuracy
- Horizontal and vertical units
- Derivative algorithm, such as Horn or Zevenbergen–Thorne
- Neighborhood and edge treatment
- Surface artifacts, vegetation, buildings, and interpolation

For standard workflows, use a documented implementation such as GDAL or WhiteboxTools rather than an unverified custom formula.

Example with GDAL:

```bash
gdaldem slope dem.tif slope_degrees.tif -compute_edges
```

To request percent rise with GDAL:

```bash
gdaldem slope dem.tif slope_percent.tif -p -compute_edges
```

Check the installed GDAL version and command help before relying on optional flags or algorithm choices. The `-compute_edges` option calculates values near raster edges using available neighboring data; edge results may be less reliable than interior results.

**Important:** horizontal and vertical units must be compatible. If horizontal coordinates are metres and elevations are feet, correct the scale or convert elevations before calculating slope. A wrong unit ratio can produce plausible-looking but incorrect output.

### 3.2 Aspect

Aspect is the direction a slope faces. Aspect conventions vary between tools. Common conventions report degrees clockwise from north, but flat cells may be represented by NoData, a sentinel value, or a special category.

Before interpreting or reclassifying aspect, document:

- Angle convention
- Whether north is 0° or another value
- Direction of increase
- Flat-area encoding
- Whether the output is degrees or radians

Aspect is circular data: 359° and 1° are close, not far apart. Do not calculate ordinary arithmetic means of aspect values. For summaries, use circular statistics or convert aspect to sine and cosine components before averaging.

Aspect is unstable on nearly flat ground. Mask or separately report flat areas when directional interpretation matters.

### 3.3 Curvature

Curvature describes change in slope and may be calculated in profile, plan, or other forms. Sign conventions and units differ across software. Use it only when the selected algorithm and interpretation are documented.

Common applications include landform interpretation and terrain controls on flow. Curvature is sensitive to DEM noise and scale. Consider smoothing only when justified, document the filter and its scale, and compare results with the original surface.

### 3.4 Terrain position and roughness

- **Topographic Position Index (TPI):** compares a cell’s elevation with a neighborhood mean. Positive values indicate relatively high ground and negative values relatively low ground, relative to the chosen neighborhood.
- **Terrain Ruggedness Index (TRI):** summarizes elevation differences among a cell and its neighbors; definitions vary by implementation.
- **Roughness:** often measures local elevation range or variation.

These are scale-dependent. Choose neighborhood size based on the landform being studied, not merely the software default. Report the neighborhood dimensions in map units or cells, the statistic used, and any standardization or classification thresholds.

### 3.5 Hydrologic terrain processing

For flow networks and catchments, a typical sequence is:

1. Inspect and, if justified, condition the DEM.
2. Fill or breach depressions using a documented method.
3. Calculate flow direction.
4. Calculate flow accumulation.
5. Select a stream initiation threshold appropriate to the region and DEM resolution.
6. Delineate streams or watersheds from verified outlets.

Depression filling is not automatically appropriate: some depressions are real. Alternatives such as breaching, selective conditioning, or preserving known lakes may be preferable. Record the method and parameters.

Flow-accumulation thresholds are resolution-dependent. A fixed number of cells does not represent a fixed contributing area across different cell sizes. Convert thresholds to area where possible and inspect the resulting network against reference data or imagery.

Hydrologic outputs can be sensitive to DEM artifacts, sinks, road embankments, culverts, and tile edges. Verify outlets, drainage paths, and watershed boundaries before using the results for decisions.

---

## 4. Land-Cover Analysis

### 4.1 Treat land cover as categorical data

A land-cover raster encodes classes, not quantities. Do not average class codes or calculate continuous statistics such as mean and standard deviation on the raw codes.

For class summaries, calculate:

- Cell counts by class
- Proportion or percentage by class
- Area by class, if cell areas are valid for the calculation
- Optional cross-tabulations between dates or other categories

Report the legend and whether unknown or masked cells were excluded.

### 4.2 Zonal class summaries

For each zone, a typical summary includes counts, valid area, class areas, class percentages, and NoData or unclassified area. Make the pixel-in-polygon rule explicit:

- **Center-based:** count pixels whose centers fall inside a polygon.
- **All-touched:** include every pixel touched by a polygon.
- **Fractional coverage:** weight pixels by the portion of each cell inside the polygon.

These methods can differ substantially for small or narrow polygons and coarse rasters. Fractional extraction is often preferable when accurate boundary-area weighting is important, but it can be more computationally intensive.

For equal-area projected rasters with constant-size pixels, class area can be estimated as count multiplied by cell area. The determinant of the affine transform gives pixel area in squared map units:

```python
pixel_area_map_units = abs(transform.a * transform.e - transform.b * transform.d)
```

Convert to the desired area unit only after confirming the CRS axis units. For a geographic-coordinate raster, pixel area varies with latitude; do not use a single constant area per cell for reliable area totals. Reproject to an appropriate equal-area grid or calculate per-cell geodesic areas.

### 4.3 Example: center-based class counts by polygon

This example assumes that:

- The raster is categorical and contains integer class codes.
- The polygons are in the raster CRS.
- Pixel counts are sufficient, or cell area is constant and suitable.
- The chosen rasterization rule is center-based (`all_touched=False`).

```python
import numpy as np
import rasterio
from rasterio.mask import mask
from shapely.geometry import mapping

with rasterio.open("landcover.tif") as src:
    zones = zones.to_crs(src.crs)
    nodata = src.nodata

    rows = []
    for zone_id, geom in zip(zones["zone_id"], zones.geometry):
        if geom is None or geom.is_empty:
            continue

        data, _ = mask(
            src,
            [mapping(geom)],
            crop=True,
            filled=False,
            all_touched=False,
        )

        band = data[0]
        valid = ~np.ma.getmaskarray(band)
        values = np.asarray(band)[valid]

        if nodata is not None:
            values = values[values != nodata]

        classes, counts = np.unique(values, return_counts=True)
        total = int(counts.sum())

        for class_code, count in zip(classes, counts):
            rows.append({
                "zone_id": zone_id,
                "class_code": int(class_code),
                "pixel_count": int(count),
                "percent_of_valid": (
                    100.0 * count / total if total else np.nan
                ),
            })
```

Review the masks and NoData behavior of the input. Depending on the source, invalid pixels may be indicated by an internal mask rather than only by the dataset’s NoData value. Use the mask as the primary validity indicator and verify it against the raster metadata.

For production work, add explicit checks for empty zones, duplicate zone identifiers, class legend completeness, and the desired boundary rule. Consider `exactextract` for fractional coverage or large datasets.

### 4.4 Class reclassification

Reclassify only with an explicit mapping from original values to output classes. Validate that:

- Every valid source code is accounted for.
- Unknown and NoData codes remain distinguishable.
- The output data type can represent all new codes.
- The legend is saved with the output.
- No unintended values were introduced.

Do not infer class meaning from numeric order unless the data documentation says the classes are ordered.

### 4.5 Landscape metrics

Patch size, edge density, connectivity, and fragmentation metrics can be useful, but depend on:

- Raster resolution and minimum mapping unit
- Class definitions
- Four- or eight-neighbor connectivity
- Treatment of NoData and study-area boundaries
- Whether patches are defined across tile or zone boundaries

Document these choices. Metrics from different products, resolutions, or class legends may not be comparable without harmonization.

---

## 5. Terrain–Land-Cover Integration

A common workflow is to classify terrain into bands and summarize land-cover composition within each band or within zones.

Example approach:

1. Prepare DEM and land-cover raster on a suitable common grid, if pixelwise comparison is required.
2. Calculate terrain derivatives with documented units and algorithms.
3. Define terrain bands using explicit thresholds, such as elevation intervals or slope ranges.
4. Exclude or report cells invalid in either input.
5. Calculate class counts or areas for each terrain band.
6. Compare results with the independent distributions of terrain and land cover.

Use meaningful, predeclared thresholds when possible. Data-driven thresholds can be useful but should be described, retained in metadata, and tested for sensitivity.

Be alert to spatial autocorrelation: neighboring cells are not independent observations. Pixel counts provide descriptive coverage, not automatically valid inferential statistics. For statistical tests or predictive models, use methods that account for spatial dependence, sampling design, and potential confounders.

---

## 6. Change Analysis

For two land-cover dates:

1. Check that dates, legends, study areas, and product specifications are understood.
2. Harmonize class schemes before calculating change.
3. Align both rasters to the same grid and use the same NoData policy.
4. Create a transition matrix using only cells valid at both dates.
5. Report gains, losses, persistence, and unobserved area separately.
6. Interpret changes in light of classification error and product differences.

Do not treat every pixel-level class difference as real land-cover change. Differences may result from classification error, sensor conditions, grid alignment, or changes in class definitions. Where accuracy information is available, consider error-adjusted area estimates and uncertainty intervals rather than reporting raw pixel totals as exact.

---

## 7. Implementation and Performance Guidance

### Raster processing

- Use windowed or block-based processing for rasters too large to fit in memory.
- Preserve masks and NoData semantics through every operation.
- Use explicit output data types and compression settings.
- Write intermediate results only when they support debugging, reuse, or auditability.
- Avoid repeatedly reprojecting or resampling the same data.
- Build and retain raster overviews when appropriate for display and review.

### Vector processing

- Filter features spatially before expensive raster extraction.
- Check geometry validity and CRS before masking.
- Use stable identifiers when joining results back to source features.
- Avoid relying on row order as a feature identifier.

### Reproducibility

Save or log:

- Input paths and source identifiers
- CRS and target grid definition
- Tool and package versions
- Processing commands and parameters
- Class crosswalks and thresholds
- NoData and masking rules
- Output paths and checksums when required
- Validation results and known limitations

---

## 8. Common Errors and How to Avoid Them

| Error | Why it matters | Prevention |
|---|---|---|
| Calculating terrain derivatives in longitude/latitude degrees | Horizontal distances are not uniform map units and vary by latitude | Use an appropriate projected CRS or a method designed for geographic coordinates |
| Mixing elevation and horizontal units | Produces incorrect slope and related derivatives | Convert units or specify the correct vertical-to-horizontal scale |
| Averaging land-cover class codes | Numeric codes are labels, not measurements | Use counts, proportions, or a documented class transition matrix |
| Using continuous resampling on class rasters | Creates invalid or meaningless class values | Use nearest neighbor or a justified categorical aggregation method |
| Combining rasters that differ by a fraction of a cell | Misaligns class and terrain values | Verify transform, resolution, and grid origin; warp to a common grid |
| Treating NoData as zero | Adds false elevations, classes, or areas | Preserve masks and distinguish missing data from valid zero values |
| Calculating area directly in a geographic CRS with constant pixel area | Cell area changes with latitude | Use an equal-area grid or per-cell geodesic area |
| Ignoring boundary rules in zonal extraction | Counts differ near polygon edges | State whether extraction is center-based, all-touched, or fractional |
| Using a stream threshold in cell counts across different resolutions | Represents different contributing areas | Define thresholds in area units and document the conversion |
| Interpreting aspect arithmetic means | Circular angles wrap around at 360° | Use circular statistics or sine/cosine components |
| Assuming output conventions are universal | Tools differ in units, angle conventions, flat-cell values, and algorithms | Check documentation and inspect output values |
| Overinterpreting fine-resolution results | Raster detail may exceed source accuracy or classification precision | Match claims to data scale, accuracy, and minimum mapping unit |

---

## 9. Verification and Quality Assurance

### Input and grid checks

- Confirm that all intended inputs opened successfully.
- Confirm vector and raster CRSs are known and compatible.
- Compare raster transforms and dimensions before pixelwise analysis.
- Check value ranges, masks, and category codes against documentation.
- Confirm that the analysis extent is appropriate and not unintentionally truncated.

### Terrain checks

- Slope values should be within the expected range for the output convention; percent slope may exceed 100.
- Flat regions should not show arbitrary aspect directions unless the tool uses a documented flat-area convention.
- Inspect hillshades, slope, and aspect together against the DEM and known terrain.
- Compare summary statistics and representative locations with an independent GIS tool or documented reference where feasible.
- Inspect edges, seams, voids, pits, spikes, and artifacts.
- Confirm that output units and algorithm settings match metadata and filenames.

### Land-cover checks

- Count valid, NoData, unknown, and unclassified cells separately.
- Confirm that only expected class codes occur.
- Check that class percentages sum to approximately 100% over the intended valid area, allowing for rounding.
- Compare totals against known study-area size or product statistics.
- Inspect maps and sample areas for class displacement, clipping, or unexpected resampling artifacts.

### Zonal and area checks

- Confirm each output zone corresponds to the correct feature identifier.
- Test a small, manually inspectable polygon.
- Compare center-based and all-touched counts for small or boundary-sensitive zones to understand sensitivity.
- Verify that class-area totals do not exceed the valid zonal area except where the chosen weighting or overlap rules permit it.
- Check whether overlapping polygons intentionally double-count area.

### Change checks

- Confirm that both dates use the same class crosswalk and grid.
- Ensure the transition matrix includes only cells valid at both dates, unless a different rule is documented.
- Check row and column totals against valid-cell totals for each date.
- Review the largest transitions spatially and against source imagery or independent reference data.

---

## 10. Expected Outcomes

A well-executed analysis should produce:

- Georeferenced rasters with documented CRS, units, resolution, algorithm, and NoData behavior.
- Terrain layers whose values and conventions are plausible and interpretable.
- Land-cover summaries with explicit class definitions and valid-area denominators.
- Zonal results traceable to stable feature identifiers.
- Change outputs that distinguish observed class transitions from missing coverage.
- A concise report or metadata record describing assumptions, parameters, limitations, and validation checks.

Results should be described at a scale supported by the input data. Avoid presenting raster-derived counts or area estimates as exact when classification error, spatial resolution, boundary rules, or projection distortion introduce uncertainty.

## Recommended Deliverable Checklist

- [ ] Input inventory and source dates
- [ ] CRS and unit review
- [ ] Target grid specification
- [ ] Resampling and masking rules
- [ ] Terrain algorithm and output units
- [ ] Land-cover legend and any crosswalk
- [ ] Zonal boundary rule and area method
- [ ] Validation checks and their outcomes
- [ ] Known limitations and uncertainty notes
- [ ] Reproducible processing script or command log
