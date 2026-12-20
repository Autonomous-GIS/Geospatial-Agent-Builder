# Scalable Raster Processing with Python

## Purpose

Use this skill when designing, implementing, reviewing, or debugging Python workflows that read, transform, analyze, or publish raster data at scales that may exceed available memory.

The goal is to produce raster results that are:

- Correct in their spatial reference, grid alignment, values, and NoData behavior.
- Scalable in memory and runtime.
- Reproducible and inspectable.
- Written in formats suited to downstream use, such as tiled GeoTIFFs or Cloud Optimized GeoTIFFs (COGs).

Do not assume that a raster fits in memory, that two rasters share a grid because their CRS matches, or that a successful write implies a correct result.

---

## Operating principles

1. **Inspect before processing.** Establish dimensions, bands, data types, CRS, transform, NoData, masks, block layout, and file size before choosing an approach.
2. **Define the target grid explicitly.** CRS alone does not define raster alignment. Resolution, origin, extent, width, height, and pixel interpretation matter.
3. **Process only the data needed.** Read windows or spatial subsets; avoid loading whole rasters unless their size is demonstrably safe.
4. **Make NoData behavior explicit.** Distinguish valid zero values from invalid pixels, and distinguish NoData from alpha or mask bands.
5. **Choose resampling based on data meaning.** Continuous, categorical, and extensive variables require different methods.
6. **Bound memory and parallelism.** Account for worker count, block size, temporary arrays, GDAL caches, and storage throughput.
7. **Validate independently.** Check metadata, alignment, statistics, masks, representative values, and, where possible, compare against a small trusted reference.

---

## 1. Initial inspection and planning

### Inspect raster metadata

Use Rasterio for routine inspection:

```python
import rasterio

path = "input.tif"

with rasterio.open(path) as src:
    print("CRS:", src.crs)
    print("Size:", src.width, src.height)
    print("Bands:", src.count)
    print("Dtypes:", src.dtypes)
    print("NoData:", src.nodata)
    print("Transform:", src.transform)
    print("Bounds:", src.bounds)
    print("Block shapes:", src.block_shapes)
    print("Mask flags:", src.mask_flag_enums)
```

For additional GDAL diagnostics, use:

```bash
gdalinfo -json input.tif
```

Record or report, as relevant:

- CRS and coordinate units.
- Affine transform and pixel size.
- Width, height, band count, and data type.
- NoData value, internal mask, alpha band, or other validity convention.
- Compression, tiling, block size, overviews, and interleave.
- Approximate uncompressed memory requirement.
- Expected output extent, resolution, grid origin, and data type.

A rough estimate for an uncompressed array is:

```text
width × height × bands × bytes_per_value
```

Add extra allowance for masks, temporary arrays, intermediate results, and multiple workers. A `float32` array requires 4 bytes per value; a `float64` array requires 8.

### Decide on an execution strategy

Use the simplest strategy that safely fits the problem:

| Situation | Preferred approach |
|---|---|
| Small raster that safely fits in memory | Read whole array; use NumPy or SciPy |
| Large raster, local file | Rasterio block/window processing |
| Large raster, chunked multi-step computation | Dask with xarray/rioxarray or a carefully designed Dask array |
| Large raster requiring reprojection/resampling | GDAL warp or Rasterio `reproject`, usually to a defined output grid |
| Remote or cloud-hosted raster | Range-readable COG or cloud-native array format; read only needed windows |
| Repeated analysis over many tiles | Tile/window pipeline with explicit overlap where required |

Do not introduce Dask automatically. It adds scheduling, chunking, and graph complexity; it is useful when the workflow benefits from lazy, chunked computation.

---

## 2. Spatial correctness: CRS, transforms, and grid alignment

### CRS is not enough

Two rasters can have the same CRS and resolution but still be misaligned by a fraction of a pixel. For cell-by-cell operations, verify:

- CRS equivalence.
- Pixel size and orientation.
- Grid origin and affine transform.
- Width, height, and bounds.
- Pixel interpretation and resampling history.

For exact cell-wise operations, rasters generally need the same grid. If they do not, choose a target grid and resample one or more inputs to it before combining values.

### Define the target grid deliberately

Specify, rather than infer where possible:

- Target CRS.
- Target resolution.
- Target extent or bounds.
- Grid origin or alignment convention.
- Width and height.
- Output data type and NoData/mask policy.

When matching an existing raster, use its grid as the target. When creating a new grid, document how bounds are snapped to pixel boundaries. Small rounding differences can change dimensions or shift the grid.

An affine transform maps pixel coordinates to map coordinates. In Rasterio, `transform * (col, row)` refers to a pixel corner; the pixel center is generally offset by half a pixel in each dimension. Be consistent about whether calculations use pixel corners or centers.

### Reprojecting with an explicit destination grid

A robust pattern is to prepare a destination array and transform before calling `reproject`:

```python
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

source_path = "source.tif"
reference_path = "reference_grid.tif"
output_path = "reprojected.tif"

with rasterio.open(reference_path) as ref, rasterio.open(source_path) as src:
    profile = ref.profile.copy()
    profile.update(
        driver="GTiff",
        count=src.count,
        dtype=src.dtypes[0],
        nodata=src.nodata,
        compress="deflate",
        tiled=True,
        BIGTIFF="IF_SAFER",
    )

    with rasterio.open(output_path, "w", **profile) as dst:
        for band_index in range(1, src.count + 1):
            destination = np.full(
                (ref.height, ref.width),
                src.nodata if src.nodata is not None else 0,
                dtype=src.dtypes[band_index - 1],
            )

            reproject(
                source=rasterio.band(src, band_index),
                destination=destination,
                src_transform=src.transform,
                src_crs=src.crs,
                src_nodata=src.nodata,
                dst_transform=ref.transform,
                dst_crs=ref.crs,
                dst_nodata=src.nodata,
                resampling=Resampling.bilinear,
            )

            dst.write(destination, band_index)
```

This example assumes the output can be held in memory one band at a time. For very large destinations, use GDAL warp, a tiled/windowed strategy, or another approach that writes incrementally. Do not reuse an input NoData value blindly if it is not representable in the output type or collides with valid data.

### Choosing resampling

Choose resampling based on the meaning of the values:

- **Nearest neighbor:** classes, IDs, masks, labels, and values that must remain unchanged.
- **Bilinear:** continuous fields where local interpolation is appropriate.
- **Cubic:** some smooth continuous surfaces; may overshoot and create values outside the source range.
- **Average:** aggregation or downsampling of continuous values when averaging is meaningful.
- **Mode:** categorical aggregation when a majority class is meaningful.
- **Sum:** totals or counts when conservation is required and the workflow supports correct area/scale handling.

Resampling does not preserve every property of the source. For example, averaging a density raster is not equivalent to summing totals, and resampling geographic coordinates does not make a non-equal-area calculation area-correct.

---

## 3. Windowed processing with Rasterio

Windowed processing reads and writes portions of a raster without holding the whole dataset in memory.

### Process by source block windows

Rasterio can iterate using the storage blocks:

```python
import rasterio

with rasterio.open("input.tif") as src, rasterio.open("output.tif", "w", **profile) as dst:
    for _, window in src.block_windows(1):
        data = src.read(1, window=window, masked=True)

        # Compute an output with the same shape as this window.
        result = data * 2

        dst.write(result.filled(dst.nodata), 1, window=window)
```

Use block windows when the output shares the source grid. Reading aligned blocks is often more efficient than arbitrary tiny windows, particularly for tiled or striped files.

### Use fixed-size windows when needed

Fixed-size windows are useful when controlling memory or applying a particular tile scheme. Ensure that edge windows are clipped to the raster bounds and that output windows use the same offsets and dimensions.

A practical window should be large enough to avoid excessive I/O overhead but small enough to bound memory. Measure performance with representative data rather than choosing a size by habit.

### Mask and NoData handling

`masked=True` returns a masked array using the dataset’s mask/NoData semantics. When writing results:

- Preserve valid zero values.
- Decide whether invalidity should be represented by a NoData value, an internal mask, an alpha band, or a combination.
- Ensure the output data type can represent the chosen NoData value.
- Avoid filling a masked integer result with an out-of-range sentinel.
- Do not treat a numeric NoData value as valid data during calculations.

For more control, inspect the dataset mask:

```python
with rasterio.open("input.tif") as src:
    values = src.read(1)
    valid = src.read_masks(1) != 0
```

Raster masks conventionally use nonzero for valid pixels. Confirm the conventions of any external data source or nonstandard format before relying on this.

### Neighborhood operations need overlap

Filters, focal statistics, convolutions, and many terrain operations depend on neighboring pixels. If processing independent windows without overlap, tile edges will be wrong.

Use a **halo** (overlap) at least as wide as the operation’s dependency radius:

1. Expand each core window by the required number of pixels.
2. Read and compute on the expanded window.
3. Write only the result corresponding to the original core window.
4. Handle raster edges according to a documented boundary rule.

For operations with unbounded or data-dependent neighborhoods, a fixed halo may not be sufficient.

---

## 4. Building output datasets safely

### Start from an explicit profile

A Rasterio output profile typically includes:

- Driver.
- Width and height.
- Band count.
- Data type.
- CRS.
- Transform.
- NoData or mask policy.
- Tiling and compression options.

Do not copy a profile without reviewing it. A copied profile can carry inappropriate dimensions, band count, data type, interleave, or NoData settings.

Example:

```python
profile = {
    "driver": "GTiff",
    "width": width,
    "height": height,
    "count": band_count,
    "dtype": "float32",
    "crs": crs,
    "transform": transform,
    "nodata": -9999.0,
    "tiled": True,
    "blockxsize": 512,
    "blockysize": 512,
    "compress": "deflate",
    "predictor": 3,       # commonly appropriate for floating-point TIFFs
    "BIGTIFF": "IF_SAFER",
}
```

Choose compression and predictors based on data type and workload. Compression can reduce storage but increase CPU cost. Validate that block dimensions are acceptable for the chosen format and GDAL version.

### Create Cloud Optimized GeoTIFFs

A COG is a tiled GeoTIFF organized for efficient range-based reads and commonly includes overviews. It is useful for remote access, web mapping, and repeated partial reads.

A common workflow is:

1. Write a valid tiled GeoTIFF.
2. Build overviews at appropriate levels.
3. Convert or copy to COG using GDAL’s COG driver.
4. Validate the resulting file.

Example using Rasterio’s GDAL-backed copy utility:

```python
import rasterio
from rasterio.shutil import copy as rio_copy

rio_copy(
    "intermediate.tif",
    "output_cog.tif",
    driver="COG",
    compress="DEFLATE",
    blocksize=512,
    overview_resampling="AVERAGE",
)
```

For categorical rasters, use an overview method appropriate to classes, commonly nearest or mode where supported. Do not use average overviews for class codes.

Check tool and driver support in the installed GDAL version. For critical delivery, validate with a COG validator or `gdalinfo` and test a partial read from the final location.

### Overviews

Overviews are reduced-resolution representations that speed display and downsampled reads. Select their resampling method according to the raster’s semantics. Overviews are not a substitute for processing the full-resolution source when full-resolution accuracy is required.

---

## 5. Dask, xarray, and rioxarray

Use Dask when the computation can be expressed as chunked array operations and the workflow benefits from lazy evaluation or parallel execution. Use xarray/rioxarray when labeled dimensions, coordinates, and multi-dimensional datasets are useful.

### Practical rules

- Choose chunk sizes that fit comfortably in memory per task.
- Align chunks with storage blocks where practical to reduce repeated reads.
- Estimate memory per task, then multiply by concurrent tasks and workers.
- Avoid creating large intermediate arrays unnecessarily.
- Avoid calling `.compute()` or converting to NumPy on the entire dataset unless it safely fits in memory.
- Ensure each task’s output is independent or has a correct overlap strategy.
- Do not let many Dask workers simultaneously overwhelm a single disk or network source.

Example of opening a raster lazily with rioxarray:

```python
import rioxarray

data = rioxarray.open_rasterio(
    "input.tif",
    chunks={"x": 2048, "y": 2048},
    masked=True,
)

# Example elementwise calculation; this remains lazy until written/computed.
result = data * 1.5
```

Chunk dimension names and behavior may vary with library versions and file layout. Inspect `data.dims`, `data.chunks`, coordinates, and the resulting metadata before performing geospatial operations.

Writing chunked results may require compatible drivers and may trigger computation. For large outputs, ensure the write is chunked and monitor worker memory. Do not assume that a lazy input guarantees a lazy or bounded-memory output.

---

## 6. Parallelism and resource management

Parallelism can reduce runtime, but it can also multiply memory use, increase I/O contention, and cause unsafe concurrent writes.

### Apply parallelism carefully

- Prefer independent windows or files as work units.
- Avoid multiple processes writing to the same GeoTIFF simultaneously unless using a supported, coordinated mechanism.
- Open datasets within worker processes where appropriate; do not casually share open GDAL dataset handles across processes.
- Bound worker count and task concurrency.
- Include GDAL cache, NumPy arrays, serialization, and temporary files in memory estimates.
- Benchmark against a single-worker baseline.

GDAL configuration such as cache size and thread count is environment- and workload-dependent. Set it deliberately and document it. More threads do not guarantee faster processing, especially on network storage or CPU-limited workloads.

### Keep temporary storage under control

Some operations create temporary files or intermediate rasters. Plan for:

- Temporary directory capacity.
- Output and intermediate file sizes.
- Disk bandwidth.
- Cleanup on failure.
- Avoiding partial files being mistaken for final deliverables.

Write to a temporary path, validate, then rename or promote the output where filesystem semantics allow.

---

## 7. Common workflows

### Cell-wise arithmetic on aligned rasters

Before arithmetic, verify exact grid compatibility. If grids differ, align inputs to a chosen target grid first. Read corresponding windows from each source and combine only valid pixels.

Do not rely solely on matching shapes. Two arrays with identical dimensions can represent different locations.

### Zonal or regional summaries

For regional statistics, determine whether the operation requires:

- Rasterization of vector geometries to the raster grid.
- Exact area weighting or a center/majority rule.
- A specific boundary inclusion rule.
- A suitable projected or equal-area CRS for area-based quantities.

For large datasets, process spatial subsets and avoid repeatedly reading the full raster for each polygon. Record how pixels intersecting boundaries are counted.

### Rasterization

When converting vector data to a raster, explicitly specify:

- Target CRS and grid.
- Burn value or attribute.
- Pixel inclusion rule.
- Fill value and mask behavior.
- Handling of overlaps and feature order.

The chosen `all_touched` behavior can significantly change results along boundaries. Document and test it.

### Reclassification

Use explicit mappings or thresholds and define behavior for:

- Input NoData.
- Values outside all ranges.
- Floating-point comparisons.
- Output data type and category labels.

Test threshold boundary values directly, including exact equality cases.

### Statistics and histograms

For very large rasters, use block-wise accumulation rather than loading all values. Exclude invalid pixels using masks. Be cautious with approximate statistics, sampled statistics, and overviews: they may not equal statistics calculated over all valid full-resolution pixels.

---

## 8. Assumptions to state

Before implementing a workflow, identify assumptions such as:

- Input rasters are valid and readable.
- CRS definitions are present and trustworthy.
- NoData and mask conventions are known.
- Resampling is scientifically appropriate.
- Output extent and grid alignment have been chosen intentionally.
- Units and value meanings are understood.
- Inputs do not change during processing.
- Sufficient memory, temporary disk, and output storage are available.
- The installed versions of Rasterio, GDAL, NumPy, and optional libraries support the selected features.

If an assumption cannot be confirmed, report it and choose a conservative strategy or request clarification rather than silently guessing.

---

## 9. Common errors and their remedies

### Reading the entire raster unintentionally

**Symptom:** high memory use, swapping, process termination.

**Remedy:** inspect dimensions first; use block/window reads or chunked arrays. Check for accidental conversions such as `np.asarray()` or `.values` on a lazy dataset.

### Combining rasters that are not aligned

**Symptom:** shifted output, invalid arithmetic, or plausible but wrong results.

**Remedy:** compare CRS, transform, dimensions, bounds, and pixel size. Reproject or resample explicitly to a documented target grid.

### Treating NoData as a valid measurement

**Symptom:** extreme statistics, artifacts, or incorrect output values.

**Remedy:** use masks or explicit validity conditions. Verify how NoData is encoded in the source and output.

### Using the wrong resampling method

**Symptom:** fractional class IDs, missing categories, blurred edges, or nonconserved totals.

**Remedy:** use nearest or mode for categorical data; select a continuous method only when its interpolation meaning is appropriate. For totals and area-based quantities, reason about conservation and cell areas.

### Losing georeferencing in the output

**Symptom:** output opens at the wrong location or has incorrect dimensions.

**Remedy:** set CRS and transform from the intended target grid, not from an unrelated source. Check bounds and pixel size after writing.

### Incorrect edge handling in tiled calculations

**Symptom:** visible seams or incorrect values at tile boundaries.

**Remedy:** use halos for neighborhood operations and write only the core region.

### Writing a non-COG or an invalid COG

**Symptom:** slow remote access or failed COG validation.

**Remedy:** use a supported COG creation path, appropriate tiling and overviews, and validate the final artifact.

### Excessive parallelism

**Symptom:** slower processing, memory exhaustion, file-handle errors, or storage saturation.

**Remedy:** reduce worker count and task size; benchmark; avoid unsafe shared writes.

### Integer overflow or unintended type conversion

**Symptom:** wrapped values, truncated decimals, or unexpected output ranges.

**Remedy:** calculate in an appropriate working type, inspect expected ranges, and explicitly choose the output type. Test the conversion before processing the full dataset.

### Misleading statistics

**Symptom:** reported values disagree with expected results.

**Remedy:** determine whether statistics are full-resolution, sampled, cached, or based on overviews; recalculate from valid pixels when exact statistics are required.

---

## 10. Verification and quality control

Verification should be proportionate to the risk and scale of the result. At minimum, perform the checks below.

### Metadata checks

Reopen the output and confirm:

- Width and height.
- Band count and data type.
- CRS.
- Transform and bounds.
- NoData and mask behavior.
- Tiling, compression, and overview presence when required.

```python
import rasterio

with rasterio.open("output.tif") as dst:
    print(dst.profile)
    print(dst.bounds)
    print(dst.transform)
    print(dst.crs)
    print(dst.block_shapes)
    print(dst.overviews(1))
```

### Alignment checks

For cell-wise operations, compare the output grid with the intended reference grid:

- CRS.
- Transform.
- Width and height.
- Bounds.

Do not compare only nominal resolution. A grid can have the right pixel size and still be shifted.

### Value checks

- Read representative windows, including corners, edges, and interior areas.
- Check minimum, maximum, mean, and valid-pixel count while excluding invalid pixels.
- Confirm expected ranges and units.
- Check that valid zeros remain valid.
- Check class values against the allowed category set.
- Look for unexpected seams, stripes, edge artifacts, or NoData halos.

For a windowed calculation, test a small subset both with the production method and with a straightforward in-memory reference implementation. Their outputs should agree within a stated tolerance.

### Mask and NoData checks

- Compare valid-pixel counts where expected.
- Confirm that output masks correspond to the intended validity rules.
- Verify that the NoData sentinel does not occur as a valid result.
- Inspect edge cases around source coverage and reprojection boundaries.

### Numerical checks

For arithmetic or aggregation, use invariants where possible:

- Conservation of totals, where the method is expected to conserve them.
- Expected monotonicity or bounds.
- Known control points or reference pixels.
- Error tolerance for floating-point operations.
- Comparison with an independent implementation or trusted sample.

Floating-point results may differ slightly due to operation ordering, resampling, or precision. Define tolerance using the problem’s units and expected numerical accuracy, not a generic value alone.

### Delivery checks

- Confirm the file can be reopened.
- Confirm size is plausible.
- For COG delivery, run an appropriate validator and test range-based access if remote use is expected.
- Preserve logs, parameters, software versions, and processing notes for reproducibility.

A successful process exit code is not sufficient evidence of a correct raster.

---

## 11. Reproducibility and reporting

For each processing run, retain:

- Input paths or stable identifiers.
- Input metadata relevant to the operation.
- Target grid definition.
- Resampling and NoData rules.
- Data types and conversion policy.
- Window or chunk size.
- Parallelism and relevant GDAL/Dask settings.
- Software versions.
- Output metadata and validation results.
- Any assumptions, warnings, or deviations.

Prefer parameterized functions over hidden constants. Make output paths and processing choices explicit, and avoid silently overwriting inputs or existing deliverables.

---

## 12. Recommended implementation workflow

1. **Clarify the task.** Identify the desired result, units, acceptable accuracy, and delivery format.
2. **Inspect inputs.** Read metadata and estimate memory, storage, and runtime needs.
3. **Choose the grid.** Specify CRS, extent, resolution, alignment, dimensions, and pixel interpretation.
4. **Define value semantics.** Decide data type, resampling, masks, NoData, and boundary behavior.
5. **Select the processing model.** Choose in-memory, windowed, GDAL warp, Dask, or another approach based on the data and computation.
6. **Prototype on a representative subset.** Include edge cases, NoData, and boundaries.
7. **Verify the prototype.** Compare with a simple reference or known invariants.
8. **Scale up with bounded resources.** Use windows or chunks, measured concurrency, and planned temporary storage.
9. **Write safely.** Use an explicit profile and a temporary destination where practical.
10. **Reopen and validate.** Check metadata, alignment, masks, values, and format requirements.
11. **Report assumptions and outcomes.** State what was processed, how it was validated, and any remaining uncertainty.

The preferred result is not merely a raster file. It is a raster whose spatial grid, values, validity rules, performance characteristics, and verification status are all understood.