# Memory-Efficient Raster Analysis with Python

## Purpose

Use this skill to design, implement, and verify raster workflows that process large datasets without loading entire rasters into memory. Prefer bounded-memory, windowed processing; preserve spatial metadata and nodata semantics; and make output correctness testable.

The guidance applies primarily to Python workflows using Rasterio, NumPy, and GDAL. Add Dask or other distributed tools only when their benefits justify the extra complexity.

## Operating principles

1. **Inspect before processing.** Determine raster dimensions, band count, data type, CRS, transform, nodata, masks, and internal block layout.
2. **Keep memory bounded.** Process one tile or window at a time. Avoid full-raster reads and operations that silently materialize full arrays.
3. **Preserve spatial meaning.** Track CRS, affine transform, pixel alignment, nodata, masks, and resampling choices explicitly.
4. **Match work to storage.** Prefer windows aligned with source blocks when practical.
5. **Choose output types deliberately.** Avoid unnecessary precision and avoid overflow or truncation.
6. **Make assumptions explicit.** Especially for alignment, units, nodata, resampling, and edge behavior.
7. **Verify results independently.** Check metadata, valid-pixel counts, sample values, and expected numerical properties.

## 1. Inspect the input

Use metadata inspection before allocating arrays:

```python
import rasterio

with rasterio.open("input.tif") as src:
    print("shape:", src.height, src.width)
    print("bands:", src.count)
    print("dtypes:", src.dtypes)
    print("CRS:", src.crs)
    print("transform:", src.transform)
    print("bounds:", src.bounds)
    print("nodata:", src.nodata)
    print("block shapes:", src.block_shapes)
    print("tiled:", src.is_tiled)
```

Confirm:

- Whether the raster is single-band or multiband.
- Whether bands have the same data type and interpretation.
- Whether nodata is represented by a numeric sentinel, an internal mask, NaN, or a combination.
- Whether the dataset is tiled or striped, and what its block dimensions are.
- Whether inputs share the same grid: CRS, transform, width, and height.

Do not infer alignment merely because rasters have matching dimensions or CRS. The affine transform must also match.

## 2. Plan memory use

A rough lower bound for an array is:

```text
rows × columns × bands × bytes_per_value
```

For example, a 20,000 × 20,000 single-band `float32` array requires about 1.6 GB before accounting for masks, temporary arrays, and Python overhead. A calculation that reads several bands and creates intermediate arrays may require several times that amount.

Plan for all simultaneously live arrays, not just the input:

- Input values
- Other input bands
- Masks
- Converted floating-point copies
- Intermediate calculation arrays
- Output arrays
- Library and operating-system buffers

Prefer bounded windows sized to fit a chosen memory budget. For block-based formats, iterate over native blocks where possible:

```python
with rasterio.open("input.tif") as src:
    for _, window in src.block_windows(1):
        data = src.read(1, window=window)
        # Process and write this window before reading more.
```

Native blocks may be different sizes in different bands or inputs. If multiple rasters are read in the same loop, ensure each window refers to the same spatial region and verify that their grids align.

### Choosing a window size

- Prefer source block windows for efficient reads.
- If blocks are too large or full-width strips are impractical, use smaller explicit windows.
- Include space for masks and intermediate arrays when budgeting.
- Avoid creating many full-size temporary arrays inside each window.
- For algorithms that require neighboring cells, use halo pixels around each core window.

## 3. Read and write by window

Rasterio windows let a workflow access part of a dataset without loading the full raster.

A typical pattern:

```python
import rasterio

with rasterio.open("input.tif") as src:
    profile = src.profile.copy()

    profile.update(
        driver="GTiff",
        tiled=True,
        compress="deflate",
        BIGTIFF="IF_SAFER",
    )

    with rasterio.open("output.tif", "w", **profile) as dst:
        for _, window in src.block_windows(1):
            values = src.read(1, window=window)
            result = values  # Replace with a window-sized calculation.
            dst.write(result, 1, window=window)
```

Keep source and destination windows identical when the output uses the same grid. For a new output grid, define its dimensions and transform explicitly instead of reusing source windows blindly.

### Edge windows

The final block along a raster edge may be smaller than the nominal block size. Use the provided window dimensions; do not assume all windows have the same shape.

## 4. Handle nodata and masks correctly

Nodata is part of the analytical model, not just an output formatting detail.

### Common representations

- A numeric nodata value such as `-9999`
- A per-dataset or per-band validity mask
- NaN values in floating-point rasters
- Alpha masks
- A combination of these

A numeric nodata sentinel can also be a valid data value. Prefer the dataset mask when available, and document any additional value-based rules.

Read values and validity separately when appropriate:

```python
values = src.read(1, window=window)
valid = src.read_masks(1, window=window) > 0
```

`read_masks()` returns nonzero for valid pixels. It can be safer than checking `values != src.nodata`, particularly when masks or alpha bands are involved.

For floating-point data, comparisons to NaN require `numpy.isnan`; `value == np.nan` is always false.

### Writing validity

If the output uses a numeric nodata sentinel, ensure that:

- The output profile declares the same nodata value.
- Invalid output pixels are set to that value.
- The chosen sentinel cannot be confused with valid output values.

Alternatively, write a dataset mask when an explicit sentinel is unsuitable. Avoid writing a mask that contradicts the output values or nodata metadata.

## 5. Choose output data types deliberately

Select the output type based on the range and precision of the result:

- Integer input does not imply integer output. Ratios, indices, and interpolated values generally require floating point.
- `float32` is often adequate for many continuous geospatial analyses, but confirm required precision.
- Use `float64` only when the analysis requires its additional precision.
- Check integer range before casting; out-of-range conversion can wrap or truncate.
- Do not store fractional results in an integer type unless rounding or quantization is explicitly intended.

When converting integer values to floating point for arithmetic, cast before operations that could overflow in the integer type.

## 6. Example: windowed raster calculation

This example computes a normalized difference index from two aligned bands. It uses input masks, avoids division by zero, and writes a float output in windows.

```python
import numpy as np
import rasterio

red_path = "red.tif"
nir_path = "nir.tif"
out_path = "index.tif"
out_nodata = -9999.0

with rasterio.open(red_path) as red, rasterio.open(nir_path) as nir:
    if (
        red.crs != nir.crs
        or red.transform != nir.transform
        or red.width != nir.width
        or red.height != nir.height
    ):
        raise ValueError("Inputs must be on the same grid before windowed calculation.")

    profile = red.profile.copy()
    profile.update(
        count=1,
        dtype="float32",
        nodata=out_nodata,
        tiled=True,
        compress="deflate",
        BIGTIFF="IF_SAFER",
    )

    with rasterio.open(out_path, "w", **profile) as dst:
        for _, window in red.block_windows(1):
            r = red.read(1, window=window).astype(np.float32, copy=False)
            n = nir.read(1, window=window).astype(np.float32, copy=False)

            valid = (
                (red.read_masks(1, window=window) > 0)
                & (nir.read_masks(1, window=window) > 0)
                & ((n + r) != 0)
            )

            out = np.full(r.shape, out_nodata, dtype=np.float32)
            np.divide(n - r, n + r, out=out, where=valid)

            dst.write(out, 1, window=window)
```

Assumptions to confirm for this example:

- Both inputs are already aligned to exactly the same grid.
- The band values have compatible meaning and scaling.
- Pixels where the denominator is zero are invalid for this calculation.
- `float32` and the selected nodata sentinel are appropriate for the output.

If the output should carry an explicit mask rather than a numeric sentinel, write and verify that mask consistently.

## 7. Algorithms that need neighboring pixels

Focal filters, terrain derivatives, convolution, and many neighborhood operations need values outside the current output window. Processing each window independently without a border strategy creates seams or incorrect edge values.

Use a **halo**:

1. Define a core output window.
2. Expand it by the algorithm’s required neighborhood radius.
3. Read the expanded window.
4. Run the algorithm on the expanded data.
5. Crop the result back to the core window.
6. Write only the core result.

For a kernel with radius `r`, the halo is generally at least `r` pixels on each side. Handle dataset boundaries explicitly: padding, reflecting, wrapping, or treating missing neighbors as invalid all produce different results.

Verify focal outputs near tile boundaries against a single-window or small in-memory reference.

## 8. Combining rasters that are not aligned

Windowed pixelwise arithmetic is valid only when inputs refer to the same grid. If grids differ, choose a target grid and resample deliberately.

A target grid consists of:

- CRS
- Affine transform
- Width and height
- Pixel alignment and resolution

For reprojection, use Rasterio’s warp tools, such as `calculate_default_transform`, `reproject`, or `WarpedVRT`. A `WarpedVRT` can present a source raster through a chosen destination grid and support windowed reads.

Choose resampling based on data meaning:

- **Nearest neighbor:** categorical classes, IDs, and labels.
- **Bilinear or cubic:** continuous surfaces where interpolation is appropriate.
- **Average or other aggregation methods:** downsampling continuous values when aggregation is intended.
- **Mode:** some categorical downsampling workflows.

Resampling changes values and can change the distribution. Record the method and target-grid definition. Never use continuous interpolation for categories unless the intended semantics justify it.

For masks and nodata, verify how the warp operation treats source invalid pixels. Do not assume that the output validity is correct without checking it.

## 9. Aggregations and summaries

For a global statistic, avoid storing all pixels in memory. Accumulate partial results per window.

Examples:

- Count valid pixels and sum values to compute a mean.
- Accumulate histograms for a fixed, known set of bins.
- Track minimum and maximum over valid pixels.
- Use numerically stable online algorithms for variance when precision matters.

For a mean:

```text
total_sum += sum(valid_values)
total_count += count(valid_values)
mean = total_sum / total_count
```

Exclude invalid pixels consistently. For very large sums or values with a wide dynamic range, use an appropriate accumulator type and consider numerically stable methods.

For zonal statistics, avoid rasterizing or loading unnecessarily large intermediate arrays. Consider:

- Processing raster windows and intersecting candidate zones.
- Spatially indexing zones to limit per-window work.
- Using established zonal-statistics tools when their nodata, boundary, and all-touched semantics match the task.
- Documenting whether a pixel is included based on its center or any intersection.

Zonal results can differ depending on boundary rules, rasterization options, and coordinate systems. State and verify those choices.

## 10. Dask and parallel processing

Dask can help when the computation is naturally chunked, several operations can be fused, or data volume exceeds memory. It does not automatically make a workflow memory-efficient.

Use Dask when:

- The computation can be expressed as chunk-wise operations.
- Chunks are sized to fit comfortably in worker memory.
- Chunk boundaries and halos are handled correctly.
- The storage format supports efficient partial reads.

Avoid:

- Calling `.compute()` on a full-raster result.
- Making chunks much smaller than storage blocks without reason.
- Creating too many concurrent tasks or workers for available memory.
- Assuming every NumPy operation is lazy or chunk-safe.
- Running many workers that each read and materialize large chunks.

Start with a small representative test. Measure peak memory, task overhead, and I/O before scaling up. Parallel processing may increase memory usage and can reduce performance when storage is the bottleneck.

## 11. Output format and I/O considerations

For GeoTIFF outputs, consider:

- Tiling for efficient random or windowed access.
- Compression appropriate to data type and use.
- `BIGTIFF="IF_SAFER"` or `"YES"` when files may exceed classic TIFF limits.
- Internal overviews for faster display at small scales.
- Cloud Optimized GeoTIFF creation when range-readable delivery is required.

Compression, tiling, and overviews affect performance and file size, not the numerical meaning of the analysis. Confirm that the chosen options are supported by the installed GDAL build.

Write to a temporary path and rename to the final path only after successful completion when partial outputs would be misleading. Ensure the destination has enough disk space. Close all datasets before validating or renaming outputs.

## 12. Common errors and how to avoid them

| Error | Why it matters | Prevention |
|---|---|---|
| Reading the full raster into an array | Can exhaust RAM or trigger swapping | Read by windows or chunks |
| Assuming matching CRS means matching pixels | Grids may have different transforms or alignment | Compare CRS, transform, dimensions, and resolution |
| Comparing nodata by value only | Masks or NaN may carry validity; sentinel may be valid data | Inspect masks and nodata metadata |
| Using integer arithmetic for ratios or indices | Can overflow or truncate | Cast before calculation and choose an appropriate output type |
| Writing a profile with stale band count or dtype | Output metadata may not match written data | Update `count`, `dtype`, `nodata`, and grid deliberately |
| Ignoring smaller edge windows | Causes shape errors or incorrect writes | Use each provided window’s actual shape |
| Processing focal windows without halos | Creates seams and incorrect border results | Read overlap and write only the core region |
| Reprojecting without specifying a target grid | Results may not align with other rasters | Define target CRS, transform, dimensions, and resampling |
| Using bilinear interpolation for classes | Produces invalid intermediate class values | Use nearest neighbor or a suitable categorical method |
| Creating a mask that conflicts with nodata values | Consumers may interpret validity differently | Define one consistent validity model and verify it |
| Running too many workers | Each worker may hold multiple chunks in memory | Limit concurrency and measure peak memory |
| Treating a successful write as proof of correctness | Files can be complete but spatially wrong | Validate metadata and numerical properties independently |

## 13. Verification and quality control

### Validate metadata

Reopen the output and check:

- Width and height
- Band count
- CRS
- Transform and bounds
- Data type
- Nodata value and mask behavior
- Block layout and compression, if relevant

For a same-grid calculation, the output should normally preserve the intended grid exactly.

### Validate values

Use windowed checks rather than reading the full output:

- Count valid and invalid pixels.
- Compute minimum, maximum, mean, or a histogram over valid pixels.
- Check for unexpected NaNs or infinities.
- Confirm values fall within known or physically plausible ranges.
- Inspect representative windows, including raster edges and nodata boundaries.
- Compare selected pixels with hand-calculated results or a small trusted reference.

For deterministic arithmetic, compare against an in-memory calculation on a small subset. Use an appropriate tolerance for floating-point results, for example:

```python
np.allclose(actual, expected, rtol=1e-5, atol=1e-6)
```

Choose tolerances based on data precision and algorithm requirements rather than copying these values blindly.

### Validate spatial alignment

When comparing input and output pixels:

- Confirm the pixel grids match.
- Check that the output transform maps known pixel coordinates to expected locations.
- If reprojection occurred, test known locations or compare to a trusted warp using the same target grid and resampling method.

### Validate completion

- Ensure all expected windows were processed.
- Confirm the output opens successfully after all datasets are closed.
- Check that the file size is plausible and the output is not merely a partial file.
- For tiled outputs, inspect block layout and test reads from multiple locations.

## 14. Recommended workflow

1. Inspect every input’s metadata and validity representation.
2. Define the intended output grid, units, type, nodata policy, and resampling behavior.
3. Estimate memory for inputs, masks, and intermediates.
4. Select window or chunk dimensions that fit the memory budget and work well with storage blocks.
5. Implement the smallest correct window-level calculation.
6. Test it on a small subset with known expected results.
7. Process the full dataset, writing output incrementally.
8. Validate output metadata, masks, numerical summaries, and representative pixels.
9. Record key assumptions and processing choices for reproducibility.

## 15. Reporting results and assumptions

When delivering an analysis, summarize:

- Inputs and their grid compatibility
- Output CRS, transform, dimensions, and data type
- Nodata and mask handling
- Windowing or chunking approach
- Resampling and neighborhood-edge choices, if applicable
- Important assumptions about units and values
- Verification performed and any limitations

If a required detail is unknown—such as whether a nodata value is also a valid observation—flag the uncertainty instead of silently choosing a rule.