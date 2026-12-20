# Python GIS Raster Analysis Pipelines

## Purpose

Use this skill to design, implement, review, and validate raster-analysis pipelines in Python. It covers single- and multi-raster workflows, including inspection, alignment, masking, reprojection, resampling, map algebra, terrain analysis, classification, zonal statistics, and output delivery.

The central rule is:

> A raster operation is only meaningful when its coordinate reference system, grid, pixel semantics, units, data types, and NoData behavior are understood.

Do not treat arrays with the same shape as spatially aligned unless their transforms and CRSs also agree.

---

## When to use this skill

Apply this guidance when a task involves one or more of the following:

- Reading, inspecting, or transforming raster datasets.
- Combining rasters through arithmetic, comparisons, thresholds, or index calculations.
- Resampling or reprojecting rasters.
- Clipping or masking rasters to a region of interest.
- Computing terrain metrics, raster summaries, or zonal statistics.
- Creating classified, continuous, or binary raster products.
- Producing reproducible, validated raster outputs.

Ask for clarification, or document assumptions explicitly, when the task does not specify:

- The target CRS, resolution, extent, or grid alignment.
- The interpretation of NoData, zero, or masked pixels.
- Whether values are continuous measurements, counts, categories, identifiers, or proportions.
- Units, scale factors, offsets, or required output data type.
- Whether the output should retain the source grid or use a new analysis grid.
- Whether area or distance calculations must be geodesically accurate.

---

## Core concepts

### Raster grid

A raster is not just a two-dimensional array. Its spatial meaning depends on:

- **CRS**: coordinate reference system.
- **Affine transform**: maps row and column positions to map coordinates.
- **Width and height**: number of columns and rows.
- **Resolution**: pixel size in map units.
- **Extent**: spatial bounds of the grid.
- **Pixel interpretation**: commonly area-based cells, though some data may represent point samples.
- **Mask and NoData conventions**: which cells are valid.

Two rasters are grid-aligned only when their CRS, transform, dimensions, and pixel layout agree. Matching dimensions or resolution alone is not sufficient.

### Pixel values and units

Before calculation, identify:

- Whether stored values are physical values or encoded integers.
- Any scale and offset metadata.
- Measurement units and expected ranges.
- Whether values represent continuous measurements, counts, categories, bit fields, or identifiers.
- Whether integer storage is appropriate for the output.

For example, a scaled integer elevation raster may require applying a scale factor before arithmetic. Do not assume that metadata is present or applied automatically by every library.

### NoData, masks, and zero

NoData means “not a valid observation”; it is not necessarily the numeric value zero. A zero may be a valid measurement, such as zero rainfall or a class code.

Prefer explicit masks or masked arrays over arbitrary sentinel values in calculations. Be careful when writing results: a numeric sentinel can collide with a valid result, and some file formats or libraries represent validity through an internal mask rather than a stored NoData value.

### Resolution and resampling

Resampling changes the representation of a raster and may change its values.

Choose the method based on data semantics:

| Data type | Typical resampling choices | Notes |
|---|---|---|
| Continuous measurements | `bilinear`, `cubic`, or `average` | Choose based on the analysis and whether smoothing or aggregation is appropriate. |
| Categories, classes, identifiers | `nearest` or sometimes `mode` | Do not use bilinear or cubic interpolation for category codes. |
| Downsampling continuous data | `average` may be appropriate | Confirm whether averaging is meaningful for the variable. |
| Binary masks | `nearest`; possibly `max`/`min` with a defined rule | Specify how partial coverage should be represented. |

Resampling is not neutral. It can smooth extremes, alter class boundaries, or change totals. Record the method in output metadata or pipeline documentation.

### CRS and distance or area

Map units depend on the CRS. In a geographic CRS, coordinates are commonly longitude and latitude in angular units, not metres. For local distance, buffering, slope, area, or other metric calculations, use an appropriate projected CRS or a geodesic method.

Do not assume that reprojecting a raster preserves values exactly; reprojection normally involves resampling.

---

## Recommended Python tools

- **Rasterio**: raster I/O, metadata, windows, masks, reprojection, rasterization, and writing GeoTIFFs.
- **NumPy**: array operations and masked-array handling.
- **GeoPandas**: vector I/O and vector CRS transformations.
- **Shapely**: geometry operations.
- **rioxarray** and **xarray**: labeled, multidimensional, or time-series raster workflows.
- **GDAL**: broad raster format support and advanced raster utilities.
- **PyProj**: explicit CRS transformations and geodesic calculations.
- **rasterstats**: zonal statistics for common vector-over-raster summaries.

Use one clear stack for each task where possible. Avoid mixing libraries without checking their conventions for masks, NoData, transforms, and dimension order.

---

## Standard pipeline workflow

### 1. Inspect inputs before analysis

Record for each raster:

- Driver and format.
- CRS.
- Width and height.
- Bounds and affine transform.
- Resolution and band count.
- Data type for each band.
- NoData value and mask behavior.
- Descriptions, units, scales, offsets, and relevant tags.
- Approximate value range and valid-data coverage.

A quick inspection pattern:

```python
import rasterio

with rasterio.open("input.tif") as src:
    print("CRS:", src.crs)
    print("Size:", src.width, src.height)
    print("Bands:", src.count)
    print("Transform:", src.transform)
    print("Bounds:", src.bounds)
    print("Resolution:", src.res)
    print("Dtypes:", src.dtypes)
    print("NoData:", src.nodata)
    print("Descriptions:", src.descriptions)
    print("Scales:", src.scales)
    print("Offsets:", src.offsets)
```

Do not rely on a filename, sidecar file, or visual display as proof that metadata is correct.

### 2. Define the analysis grid

For multi-raster analysis, explicitly select a target grid:

- Use a reference raster when its grid is appropriate.
- Otherwise define the target CRS, resolution, alignment, and extent.
- Decide whether the target extent is the intersection, union, or a specific area of interest.
- Record the choice and rationale.

Using a reference raster is often the safest way to ensure pixel-by-pixel compatibility, but only if that raster’s CRS, resolution, and extent are suitable for the analysis.

### 3. Align inputs

Reproject or resample each input to the target grid before combining arrays. Check that the final grids match, not merely that they have the same shape.

When using Rasterio, `rasterio.warp.reproject` supports specifying the destination transform, CRS, shape, and resampling method. For a template-driven workflow, use the template’s CRS, transform, width, and height as the destination definition.

Conceptually:

```python
from rasterio.warp import reproject, Resampling

reproject(
    source=source_array,
    destination=destination_array,
    src_transform=source_transform,
    src_crs=source_crs,
    dst_transform=target_transform,
    dst_crs=target_crs,
    resampling=Resampling.bilinear,
    src_nodata=source_nodata,
    dst_nodata=destination_nodata,
)
```

For categorical data, use an appropriate categorical resampler such as `Resampling.nearest`. Define and propagate NoData deliberately.

### 4. Apply masks and perform calculations

- Use valid-data masks to exclude invalid pixels.
- Combine masks from all required inputs.
- Avoid allowing sentinel NoData values to participate in arithmetic.
- Guard against division by zero and invalid logarithms.
- Preserve floating-point precision where calculations require it.
- Select an output type that can represent the expected result and any NoData convention.

For NumPy arrays, consider masked arrays or an explicit Boolean validity mask. Ensure the final mask reflects every input required for the calculation.

### 5. Write outputs with correct metadata

Copy or construct a Rasterio profile using the output grid and intended data type. Set the correct band count, CRS, transform, dimensions, compression, and NoData or mask behavior. Do not blindly copy source metadata if the output data type, band count, or grid has changed.

A basic output pattern:

```python
import rasterio

profile = {
    "driver": "GTiff",
    "height": output_array.shape[0],
    "width": output_array.shape[1],
    "count": 1,
    "dtype": output_array.dtype,
    "crs": target_crs,
    "transform": target_transform,
    "compress": "deflate",
}

if output_nodata is not None:
    profile["nodata"] = output_nodata

with rasterio.open("result.tif", "w", **profile) as dst:
    dst.write(output_array, 1)
```

For large or broadly distributed deliverables, consider tiling, compression, overviews, and Cloud Optimized GeoTIFF (COG) output. Verify the final file with an independent inspection step; do not assume that a successful write guarantees a valid deliverable.

### 6. Validate the result

Validate both the raster’s metadata and its values. See **Verification checklist** below.

---

## Common analysis methods

### Clipping and masking

Use clipping when the output should be limited to an area of interest.

Typical approach:

1. Load the AOI geometry.
2. Confirm its CRS is known.
3. Reproject the geometry to the raster CRS.
4. Apply the geometry as a mask.
5. Decide whether to crop the output to the masked bounds.
6. Preserve or explicitly define the output transform and validity mask.

Rasterio provides `rasterio.mask.mask`. Its `crop` and `filled` options affect output shape and NoData handling. Confirm the returned transform is used when writing a cropped result. Avoid passing geometries in a different CRS from the raster.

### Map algebra and raster indices

Before combining rasters:

- Align them to the same grid.
- Build a joint valid-data mask.
- Check units and scale factors.
- Use floating-point arithmetic when required.
- Handle zero denominators and invalid domains.

For example, a normalized difference calculation should mask locations where the denominator is zero or invalid rather than emitting infinities or NaNs as if they were valid measurements.

### Thresholding and classification

For thresholding:

- Define inclusive or exclusive threshold boundaries.
- Specify behavior for NoData and values outside the valid range.
- Use an integer output type when the result is categorical.
- Document class codes and meanings, ideally through a legend or metadata tags.

For supervised or unsupervised classifications, validate class definitions, training or clustering inputs, class imbalance, and output codes. Do not treat class identifiers as ordered measurements unless that interpretation is justified.

### Terrain analysis

Terrain operations such as slope, aspect, hillshade, and curvature are sensitive to:

- Input elevation units.
- Horizontal CRS units.
- Pixel size and grid alignment.
- The algorithm and neighborhood used.
- Edge and NoData handling.

Use a suitable projected CRS when algorithms expect metric distances. Account for any difference between vertical and horizontal units. Document the algorithm and its parameters. Check output ranges and inspect edge behavior; unexpected striping, extreme values, or widespread NoData may indicate unit or grid problems.

### Zonal statistics

Zonal summaries compute statistics of raster values within vector zones.

Before calculating:

- Ensure zone geometries and raster share a CRS.
- Decide how boundary pixels are handled: center-based inclusion, all-touched inclusion, fractional coverage, or another method.
- Define NoData exclusion and any additional validity mask.
- Consider whether the statistic is meaningful for the raster’s data type.
- Choose an equal-area or appropriate projected CRS if area weighting is required.

Check whether the chosen library implements the desired boundary and NoData semantics. Different tools can produce different results for the same zones and raster.

### Rasterization

When converting vectors to rasters, define:

- Target grid and alignment.
- Feature burn values or attribute.
- Feature overlap priority.
- `all_touched` behavior.
- Background value and NoData.
- Data type and whether values are categorical.

Overlapping features can burn in different orders depending on the tool and input order. Make this behavior explicit if it affects the result.

### Large rasters and windowed processing

For datasets too large to load into memory:

- Read and write in blocks or windows.
- Use the dataset’s block structure where practical.
- Process each window using its own transform and dimensions.
- Keep boundary windows and masks correct.
- Avoid constructing full-size intermediate arrays unnecessarily.

Rasterio’s windowed I/O is a practical choice for block-wise processing. For multi-dimensional or chunked workflows, xarray with an appropriate chunking strategy can help, but chunk size and I/O patterns should be tested rather than assumed to be efficient.

---

## Assumptions and decisions to document

Every production pipeline should document, at minimum:

1. Input datasets and relevant versions or dates.
2. Target CRS and reason for its selection.
3. Target resolution, extent, and grid-alignment rule.
4. Resampling method for each input.
5. NoData and mask handling.
6. Units and any scale or offset conversion.
7. Calculation formula and parameter values.
8. Output data type, NoData representation, and file format.
9. Software environment and key library versions.
10. Validation checks and their results.

If an assumption is unavoidable, label it as an assumption rather than presenting it as source data fact.

---

## Common errors and how to prevent them

| Error | Why it causes problems | Prevention |
|---|---|---|
| Combining arrays that only share the same shape | Their pixels may refer to different places. | Compare CRS, transform, dimensions, and grid alignment. Reproject to an explicit target grid. |
| Reprojecting categories with bilinear interpolation | Produces invalid or fractional category codes. | Use nearest-neighbor or a justified categorical method. |
| Treating NoData as zero | Biases sums, means, thresholds, and indices. | Use masks or masked arrays and explicitly propagate validity. |
| Clipping with geometries in the wrong CRS | Produces empty, misplaced, or incorrect output. | Reproject geometries to the raster CRS before masking. |
| Writing a cropped raster with the original transform | Places pixels at the wrong location. | Use the transform returned by the crop or compute the correct output transform. |
| Using integer output for fractional calculations | Truncates or rounds results. | Choose an appropriate floating-point type and validate the output range. |
| Ignoring scale and offset metadata | Produces incorrect physical values. | Inspect metadata and apply the documented conversion where needed. |
| Calculating slope or distance in degrees | Produces invalid or misleading metric results. | Use a suitable projected CRS or geodesic methods. |
| Using an arbitrary NoData sentinel | May collide with valid data or be mishandled. | Prefer explicit masks where possible; choose and validate sentinels carefully. |
| Assuming a successful write means a correct file | Metadata or values can still be wrong. | Reopen the output and run metadata and value checks. |
| Ignoring resampling effects | Can alter extremes, boundaries, and totals. | Choose a method based on data semantics and validate expected behavior. |
| Processing a large raster as one array | Can exhaust memory or cause excessive copying. | Use windowed or chunked processing. |

---

## Verification checklist

### Spatial checks

- Output opens successfully.
- Output CRS is the intended CRS.
- Output bounds overlap the intended area.
- Output dimensions and transform match the planned grid.
- Pixel size and alignment are correct.
- Cropped outputs have the correct transform.
- No unexpected shift, rotation, or extent change occurred.

### Data checks

- Output data type can represent expected values.
- Valid-data count is plausible.
- NoData or mask behavior is correct.
- Values are finite where expected.
- Minimum, maximum, percentiles, and class frequencies are plausible.
- No unexpected zeros, sentinel values, infinities, or NaNs have entered valid areas.
- Class codes and their meanings match the specification.
- Units and scale conversions are reflected in the output.

### Analytical checks

- Test a small known area or synthetic input with a predictable answer.
- Independently recompute a sample of pixels or zones.
- Compare statistics before and after resampling or masking where appropriate.
- Check edge pixels and areas near NoData boundaries.
- Inspect a visual preview, but do not use visual plausibility as the only test.
- Compare the result against a trusted reference when available.

### Reproducibility checks

- Record software versions and processing parameters.
- Keep the target-grid definition and resampling choices with the job.
- Use deterministic inputs and explicit feature ordering where order matters.
- Retain logs of warnings and validation results.

---

## Practical implementation pattern

A robust pipeline generally follows this sequence:

```text
1. Inspect inputs and confirm metadata.
2. Validate CRS, units, NoData, scale, and data semantics.
3. Define the target grid and analysis extent.
4. Reproject/resample inputs to that grid.
5. Build explicit validity masks.
6. Perform calculations with suitable numeric types.
7. Write outputs with correct spatial metadata.
8. Reopen outputs and verify spatial and value properties.
9. Record parameters, assumptions, and validation results.
```

Keep transformation and analysis steps separate where practical. This makes it easier to identify whether an error comes from input interpretation, grid alignment, calculation logic, or output writing.

---

## Expected outcomes

A correct raster-analysis pipeline should produce outputs that:

- Have a clearly defined CRS, grid, resolution, extent, and pixel interpretation.
- Preserve or intentionally transform the meaning of source values.
- Handle NoData and masks consistently.
- Use resampling appropriate to the data.
- Use data types and units appropriate to the calculation.
- Can be reopened, inspected, and independently checked.
- Include enough documented assumptions and processing details to reproduce the result.