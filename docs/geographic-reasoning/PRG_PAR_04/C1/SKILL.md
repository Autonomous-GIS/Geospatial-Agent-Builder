# Raster Resampling for Python GIS Agents

## Purpose

Use this skill to choose, implement, and verify raster resampling operations in Python. It covers changing pixel size, aligning a raster to another grid, and warping between coordinate reference systems (CRSs).

The core rule is:

> Choose the target grid first, then choose a resampling method that matches the meaning of the raster values.

Resampling changes how values are represented on a grid. It does not add information, correct bad georeferencing, or make incompatible datasets semantically compatible.

## When to use this skill

Apply this guidance when a task asks to:

- Change raster resolution or dimensions.
- Align one raster with another.
- Reproject a raster.
- Combine rasters that have different grids.
- Aggregate raster values to coarser cells.
- Create raster pyramids or overviews.

Before resampling, determine whether the task is actually a reprojection, an aggregation, a grid-alignment operation, or merely a display-level overview. These are related but not interchangeable operations.

## Essential concepts

### Raster grid

A raster grid is defined by:

- CRS.
- Width and height in pixels.
- Affine transform, which maps pixel coordinates to map coordinates.
- Pixel alignment and extent.
- Pixel interpretation, such as area or point, where relevant.

Two rasters are grid-aligned only if their CRS, transform, width, and height describe the same grid. Matching CRS and resolution alone is not sufficient: grids can be offset by a fraction of a pixel.

For a north-up raster, pixel width is usually positive and pixel height is usually negative in the affine transform. Use the transform, not just the reported resolution, when checking alignment.

### Resampling versus reprojection

- **Resampling** estimates values on a different grid.
- **Reprojection** transforms coordinates into a different CRS and normally also resamples.
- **Raster aggregation** summarizes multiple source cells into a coarser cell according to a defined statistic or physical model.
- **Overviews** are lower-resolution representations stored with a raster for faster display. They do not replace the source data.

In Rasterio, `rasterio.warp.reproject()` can perform both coordinate transformation and resampling. It is also usable when the source and destination CRS are the same.

### Resampling cannot restore information

Upsampling produces more pixels, not more measured detail. Downsampling can discard detail. Select a method based on the data’s meaning and the direction of resolution change.

## Choose a resampling method

| Data and task | Usually appropriate | Notes |
|---|---|---|
| Classes, land cover, IDs, masks, labels | `nearest` | Preserves existing class codes; does not create new classes. |
| Classes when a dominant class per output cell is desired | `mode` | Behavior depends on available GDAL support and tie handling. Define how ties and nodata should be treated. |
| Smooth, continuous measurements; modest resampling | `bilinear` | Uses neighboring values; smooths the result and can alter extrema. |
| Continuous data where a smoother interpolant is useful | `cubic` or `cubic_spline` | Can overshoot or create values outside the source range. Use cautiously for bounded quantities. |
| Continuous data being reduced to a coarser grid | `average` | Averages contributing values; often useful for intensive quantities, but is not automatically a physically correct area-weighted aggregate. |
| Downsampling where preserving extremes is the goal | `min` or `max` | Select only when the output statistic has a clear meaning. |
| Coarsening where a median or quartile is required | `med`, `q1`, `q3` | Availability and behavior can depend on the GDAL version. |
| Extensive quantities that should be summed | `sum`, only when appropriate | Do not assume this preserves totals across arbitrary reprojections, partial coverage, or area changes. Check units and cell-area effects. |
| Display-only reduction | Often `average` for imagery, `nearest` for classes | Consider building overviews rather than rewriting the raster. |

Rasterio exposes resampling algorithms through `rasterio.enums.Resampling`. The available algorithms and exact behavior can vary with Rasterio/GDAL versions. Check the installed version and enum members before relying on less common methods.

### Intensive versus extensive values

Before aggregating, identify what a cell value represents:

- **Intensive value:** a value per location or per unit area, such as temperature or elevation. An average may be suitable, subject to the data’s spatial meaning.
- **Extensive value:** a total over a cell, such as population count or volume. Summing may be appropriate only when source and target cells represent compatible areas and partial-cell coverage is handled correctly.

A simple `average` or `sum` does not automatically account for geographic cell-area variation, area overlap, or partial coverage. For area-sensitive aggregation, use an explicitly area-weighted method and an appropriate equal-area or geodesic approach.

## Workflow

1. **Inspect the source.** Record its CRS, bounds, transform, dimensions, band count, dtype, nodata value, masks, units, and whether values are continuous or categorical.
2. **Define the target grid explicitly.** Decide the target CRS, extent, resolution, transform, width, and height. If aligning to another raster, use that raster’s grid exactly.
3. **Choose a method based on value semantics and operation.** Do not use a continuous interpolator on class codes.
4. **Choose output dtype and nodata.** Make sure the output type can represent both results and the nodata sentinel.
5. **Warp once to the final grid where possible.** Repeated resampling compounds loss and can introduce extra artifacts.
6. **Run the operation and verify it.** Check metadata, masks, value ranges, and alignment—not just visual appearance.

## Python implementation with Rasterio

Install or import Rasterio and NumPy. The example below writes a raster to a fully specified target grid. The caller must choose a target transform, width, height, CRS, resampling method, output dtype, and nodata value.

```python
from pathlib import Path

import rasterio
from rasterio.enums import Resampling
from rasterio.warp import reproject


def resample_to_grid(
    src_path,
    dst_path,
    *,
    dst_crs,
    dst_transform,
    dst_width,
    dst_height,
    resampling,
    dst_dtype,
    dst_nodata,
):
    """Warp every source band onto an explicitly specified destination grid."""
    dst_path = Path(dst_path)

    with rasterio.open(src_path) as src:
        if src.crs is None:
            raise ValueError("Source raster has no CRS; do not guess its CRS.")

        profile = src.profile.copy()
        profile.update(
            driver="GTiff",
            crs=dst_crs,
            transform=dst_transform,
            width=dst_width,
            height=dst_height,
            dtype=dst_dtype,
            nodata=dst_nodata,
        )

        # Optional creation settings for a tiled GeoTIFF.
        profile.update(tiled=True, compress="deflate")

        with rasterio.open(dst_path, "w", **profile) as dst:
            for band_index in range(1, src.count + 1):
                reproject(
                    source=rasterio.band(src, band_index),
                    destination=rasterio.band(dst, band_index),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    src_nodata=src.nodata,
                    dst_transform=dst_transform,
                    dst_crs=dst_crs,
                    dst_nodata=dst_nodata,
                    resampling=resampling,
                    init_dest_nodata=True,
                )

    return dst_path


# Example: use an explicitly chosen target grid.
# For class data, prefer nearest or a justified mode operation.
# dst_crs = "EPSG:32610"
# dst_transform = ...
# output = resample_to_grid(
#     "input.tif",
#     "output.tif",
#     dst_crs=dst_crs,
#     dst_transform=dst_transform,
#     dst_width=...,
#     dst_height=...,
#     resampling=Resampling.nearest,
#     dst_dtype="uint16",
#     dst_nodata=0,
# )
```

### Important implementation notes

- The sample uses `src.nodata` as the source nodata value. If the source relies on an internal mask, alpha band, or external mask instead of a nodata value, inspect and handle that explicitly; do not assume the sample preserves every mask convention.
- Choose `dst_nodata` deliberately. A nodata value must be representable in `dst_dtype` and must not collide with valid data. For floating-point data, `NaN` may be appropriate if the downstream software supports it. For integer data, choose an unused integer sentinel or use a mask-aware workflow.
- If the source has multiple bands with different nodata semantics, process bands separately or use a strategy that preserves each band’s validity rules.
- Do not blindly copy every source creation option into the destination profile. Some options are driver-specific or incompatible with changed dtype, dimensions, or layout.
- For categorical rasters, an integer output type and nearest-neighbor resampling are common choices. For continuous rasters, select an output dtype and precision appropriate to the data.
- If the target CRS is unchanged, provide the desired target grid explicitly. Do not change only the resolution while leaving width, height, bounds, and alignment ambiguous.

## Creating a target grid

### Align to a reference raster

When the goal is pixelwise comparison, calculation, or stacking, the most reliable target grid is usually the reference raster’s exact grid:

```python
with rasterio.open("reference.tif") as ref:
    target_crs = ref.crs
    target_transform = ref.transform
    target_width = ref.width
    target_height = ref.height
```

Use all four values together. Matching only the reference resolution or bounds can produce a shifted grid.

### Reproject with a calculated grid

For a straightforward reprojection where an automatically calculated output grid is acceptable:

```python
from rasterio.warp import calculate_default_transform

with rasterio.open("input.tif") as src:
    dst_crs = "EPSG:3857"
    dst_transform, dst_width, dst_height = calculate_default_transform(
        src.crs,
        dst_crs,
        src.width,
        src.height,
        *src.bounds,
    )
```

This estimates a destination grid for the source extent. It is not a substitute for a reference grid when exact alignment is required. If a specific output resolution or extent is required, define and verify the destination grid explicitly. Resolution units are map units of the destination CRS, so a numeric resolution has different meaning in degrees and meters.

### Snapping bounds to a grid

For mosaics and repeatable processing, define an origin or anchor and snap bounds to whole pixel increments. Otherwise, independently calculated grids can differ slightly in extent or alignment. Record the snapping rule so later processing uses the same grid.

## Nodata, masks, and data types

- Nodata is not a valid data value. Interpolating it as though it were valid can contaminate output cells near gaps.
- Set `src_nodata` and `dst_nodata` correctly, or preserve masks through an explicit mask-aware workflow.
- Check for valid values that equal the chosen nodata sentinel. A collision silently loses data.
- Integer outputs cannot store fractional interpolated results without rounding or truncation. Use a suitable floating-point dtype for continuous interpolation unless integer encoding is intentional.
- Resampling can change the distribution, extrema, and number of valid cells. This may be expected, but should be checked.
- Be cautious with scale and offset metadata. Determine whether values are stored as raw integers with scale/offset or as already scaled physical values. Resample consistently with the intended value representation and preserve or update metadata appropriately.
- Nodata handling at raster edges can affect interpolation. Verify edge behavior, especially when the source is partially masked or the target extends beyond the source footprint.

## Common errors and how to avoid them

### Using the wrong method for the data

Using bilinear or cubic interpolation on class codes can invent invalid classes. Using nearest neighbor on continuous data can produce blocky output. Choose a method from the data’s meaning, not solely from its appearance.

### Treating resolution as the whole grid

Two rasters with the same CRS and pixel size may still be shifted. For cell-by-cell operations, compare CRS, transform, width, and height.

### Misunderstanding resolution units

A resolution of `10` means different things in a projected CRS whose units are meters than in a geographic CRS whose units are degrees. Confirm the CRS and units before choosing a resolution.

### Unintended extent changes

A calculated reprojection grid may not match a requested extent or reference grid. Set the destination grid explicitly when extent or alignment matters.

### Nodata contamination

If nodata is not declared correctly, it may be interpolated as a real value. If the output nodata sentinel is also a valid value, valid cells may be mistaken for missing data.

### Integer truncation or overflow

Interpolated floating-point values written to an integer dtype can be rounded, truncated, or otherwise quantized. Narrow integer types can overflow. Choose and test the output dtype.

### Assuming `average` or `sum` is physically correct

These methods operate on raster values; they do not automatically solve area weighting, partial-cell coverage, or unit interpretation. Confirm what each cell represents and whether the chosen statistic answers the analytical question.

### Repeated resampling

Resampling a raster repeatedly can blur or otherwise alter values at each step. Prefer warping the original source directly to the final target grid.

### Trusting visual appearance alone

A map can look plausible while being misaligned, shifted, clipped, or filled with an incorrect nodata value. Verify metadata and numeric properties.

## Verification checklist

After writing the result, reopen it and confirm:

### Grid and CRS

- CRS equals the requested destination CRS.
- Width and height equal the target dimensions.
- Transform equals the intended target transform, within appropriate numeric precision.
- Bounds and resolution are consistent with the transform and dimensions.
- For a reference-grid operation, the output is exactly aligned with the reference grid.

### Data and validity

- Band count and band order are correct.
- Output dtype and nodata value are correct.
- Valid-data mask has plausible coverage; no unexpected all-nodata or all-valid output.
- Values are finite where expected.
- Categorical output contains only valid class codes plus nodata.
- Continuous output has plausible range and has not acquired unexpected extreme values.
- Output units, descriptions, scale, offset, and other relevant metadata remain correct.

Example metadata checks:

```python
import numpy as np
import rasterio

with rasterio.open("output.tif") as ds:
    print("CRS:", ds.crs)
    print("Shape:", ds.width, ds.height)
    print("Transform:", ds.transform)
    print("Bounds:", ds.bounds)
    print("Resolution:", ds.res)
    print("Dtype:", ds.dtypes)
    print("Nodata:", ds.nodata)

    band = ds.read(1, masked=True)
    valid = band.compressed()

    if valid.size == 0:
        raise ValueError("Output has no valid pixels.")

    print("Valid pixels:", valid.size)
    print("Minimum / maximum:", np.min(valid), np.max(valid))
```

### Analytical checks

Use checks suited to the data and task:

- Compare expected categorical codes before and after.
- Compare valid-pixel counts or coverage against the source footprint.
- For continuous data, compare summary statistics and inspect histograms.
- For sums or area-sensitive products, verify totals with an appropriate physical calculation; simple equality is not always expected.
- Compare against known control locations, independently computed aggregates, or trusted reference data.
- Inspect edge areas and nodata boundaries for artifacts.
- Use a visual overlay or difference raster as a supplementary check, not the sole verification method.

A round-trip warp is not a reliable correctness test by itself: resampling is often lossy, so transforming back need not reproduce the original values.

## Assumptions and decision rules

- The source CRS and georeferencing are correct. If not, resolve them before resampling.
- The target grid and the meaning of the values are known or can be specified by the task.
- The selected method is available in the installed Rasterio/GDAL environment.
- For exact pixelwise comparisons, an explicit reference grid is available or a documented grid-snapping rule has been chosen.
- If these assumptions are not met, ask for clarification or report the ambiguity rather than silently guessing the CRS, extent, resolution, nodata convention, or aggregation meaning.

## Expected outcomes

A successful operation produces a raster on the requested grid with:

- Correct CRS, transform, extent, dimensions, and pixel alignment.
- A resampling method appropriate to the data and task.
- Correct nodata and mask behavior.
- A suitable data type and preserved relevant metadata.
- Values that pass the task-specific numeric and spatial checks.

Do not describe the result as “more accurate” merely because it has finer pixels. Resampling changes the grid representation; its validity depends on the source data, the chosen method, and the purpose of the output.