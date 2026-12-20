# Raster Overlay Analysis in Python

## Purpose

Use this skill to plan, implement, and verify raster overlay workflows in Python. It covers combining raster layers on a common grid for suitability analysis, Boolean rules, weighted scores, thresholds, change detection, and categorical cross-tabulation.

The core rule is:

> **Do not combine raster values until the rasters represent the same locations on the same grid and their validity masks have been handled deliberately.**

## When to use this skill

Apply this guidance when an analysis combines two or more raster layers using operations such as:

- Addition, subtraction, multiplication, division, or weighted sums
- Logical conditions or thresholding
- Reclassification and suitability scoring
- Pixel-by-pixel comparison or change detection
- Categorical cross-tabulation
- Rasterizing vector inputs for use in an overlay

For neighborhood or focal operations, terrain derivatives, or zonal summaries, first ensure the raster inputs meet the same grid, CRS, and NoData requirements described here.

## Core concepts

### A raster is values plus a grid

A raster’s grid is defined by more than its coordinate reference system. Important properties include:

- CRS
- Width and height
- Affine transform: pixel size, orientation, and origin
- Extent and pixel alignment
- Band count and data type
- NoData value and/or validity mask

Two rasters can share a CRS and nominal resolution but still be shifted relative to each other. Pixel-by-pixel arithmetic on such rasters is not a valid spatial overlay.

### Establish one analysis grid

Choose a canonical grid before combining layers. Common choices are:

- An authoritative raster whose resolution, extent, and alignment suit the analysis
- A deliberately constructed grid based on a target CRS, resolution, origin, and extent

Warp every input to that grid. Use the same CRS, transform, width, and height for every aligned result.

A template raster is often safer than independently asking each raster to calculate its own output grid. Independently generated grids can differ by a fraction of a pixel or by an entire row or column.

### CRS and units matter

- A matching CRS does not guarantee matching grids.
- Reprojection changes coordinates, and resampling may change values.
- Distance and area calculations require suitable projected units or geodesic methods.
- For area-sensitive work, consider an appropriate equal-area CRS. Pixel areas in a geographic CRS generally vary across the raster.

### Resampling is a modeling choice

Choose resampling based on the meaning of the data:

| Data type or intent | Typical method | Notes |
|---|---|---|
| Categorical classes, IDs, masks | Nearest neighbor | Does not invent new class codes. |
| Continuous measurements | Bilinear or cubic | Smooths or interpolates values; may be unsuitable for extremes or strict conservation. |
| Counts, totals, or area-weighted quantities | Method appropriate to the quantity, often an explicit aggregation or conservation workflow | Bilinear interpolation is not automatically appropriate for totals. |
| Downsampling continuous data | Average may be suitable | Confirm that averaging matches the variable’s meaning. |

Do not use bilinear or cubic resampling on nominal class codes: interpolated values can create nonexistent categories.

### NoData is not zero

NoData means “no valid observation,” not “a measured value of zero.” Before overlaying, decide whether the output should:

1. Be valid only where **all** inputs are valid
2. Use any available input and apply a missing-data policy
3. Renormalize weights over the inputs available at each pixel
4. Treat missing values as zero because that is explicitly justified by the analysis

Do not make this choice implicitly.

### Separate values from validity

Keep a validity mask for each layer. Use masks or an unambiguous NoData value. Avoid sentinel values that could be legitimate data, such as using `0` as NoData when zero is a valid measurement or class.

## Recommended workflow

1. **Inspect inputs.** Record CRS, transform, dimensions, bounds, resolution, dtype, band, units, NoData, mask behavior, and value range.
2. **Define the analysis meaning.** Specify what each input represents, its units, valid range, and whether it is categorical or continuous.
3. **Choose the target grid.** Set the analysis CRS, pixel size, alignment, and extent.
4. **Reproject and resample inputs.** Use the target grid exactly and an appropriate resampling method.
5. **Build validity masks.** Account for NoData, dataset masks, alpha masks, and any domain-specific invalid values.
6. **Normalize or reclassify if needed.** Make scoring directions, ranges, and units explicit.
7. **Apply the overlay rule.** Use explicit masks and output data types.
8. **Write output metadata.** Preserve the target grid and use a suitable dtype and NoData representation.
9. **Verify the result.** Check alignment, masks, ranges, sample calculations, and spatial patterns.

## Python implementation guidance

Common libraries include:

- **Rasterio** for reading, warping, masking, rasterizing, and writing rasters
- **NumPy** for array operations and masks
- **GeoPandas** and **Shapely** for vector inputs and geometry handling
- **PyProj** for CRS transformations and coordinate reference system details
- **SciPy** or **xarray** where the analysis needs additional array or multidimensional functionality

Use the same environment and compatible GDAL/Rasterio versions for processing and verification, especially for resampling, masks, and file-format behavior.

### Inspect raster metadata

```python
import rasterio

with rasterio.open("input.tif") as src:
    print("CRS:", src.crs)
    print("Transform:", src.transform)
    print("Shape:", src.height, src.width)
    print("Bounds:", src.bounds)
    print("Resolution:", src.res)
    print("Dtype:", src.dtypes)
    print("NoData:", src.nodata)
    print("Mask flags:", src.mask_flag_enums)
```

Do not rely on `src.nodata` alone: a raster may use an internal mask or alpha band. Inspect masks and confirm which values are actually valid.

### Warp a continuous band to a template grid

The following example uses a masked read, converts invalid source cells to `NaN`, and warps a continuous band to a template raster. It assumes the source has a defined CRS and that `NaN` is not a meaningful measurement.

```python
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

def warp_continuous_to_template(
    source_path,
    template_path,
    band=1,
    resampling=Resampling.bilinear,
):
    with rasterio.open(template_path) as template:
        if template.crs is None:
            raise ValueError("Template raster has no CRS.")

        dst = np.full(
            (template.height, template.width),
            np.nan,
            dtype=np.float32,
        )

        template_transform = template.transform
        template_crs = template.crs
        template_shape = (template.height, template.width)

    with rasterio.open(source_path) as src:
        if src.crs is None:
            raise ValueError(f"{source_path} has no CRS.")
        if not 1 <= band <= src.count:
            raise ValueError(f"Band {band} does not exist in {source_path}.")

        # The masked read preserves dataset masking. Filling with NaN gives
        # the warp an explicit invalid-value representation.
        src_data = src.read(band, masked=True).astype("float32").filled(np.nan)

        reproject(
            source=src_data,
            destination=dst,
            src_transform=src.transform,
            src_crs=src.crs,
            src_nodata=np.nan,
            dst_transform=template_transform,
            dst_crs=template_crs,
            dst_nodata=np.nan,
            resampling=resampling,
        )

    assert dst.shape == template_shape
    return dst
```

For categorical data, use nearest-neighbor resampling and an integer output type with a NoData value that cannot be a valid category. If inputs rely on masks without a suitable NoData value, explicitly account for validity during the warp rather than assuming a direct band warp will honor every mask representation.

For large rasters, avoid reading whole bands into memory. Use Rasterio windowed reads and writes, or a chunked workflow such as Dask with a grid explicitly shared across inputs.

### Check grid alignment

```python
import rasterio

def same_grid(path_a, path_b):
    with rasterio.open(path_a) as a, rasterio.open(path_b) as b:
        return (
            a.crs == b.crs
            and a.transform == b.transform
            and a.width == b.width
            and a.height == b.height
        )
```

Use exact grid properties, not only CRS and resolution. If transforms are generated through different code paths, inspect whether any apparent differences are floating-point noise or a real grid shift before deciding on a tolerance.

## Common overlay patterns

### Weighted sum

A weighted sum is meaningful only after inputs have been converted to compatible score scales and directions. For example, a layer where larger values are worse may need to be reversed before combining it with layers where larger values are better.

For normalized weights \(w_i\) and standardized scores \(x_i\):

\[
S = \sum_i w_i x_i,\quad \sum_i w_i = 1
\]

Example using a **strict all-inputs-valid** policy:

```python
import numpy as np

# Each array must already be on the same grid and on a compatible score scale.
layers = [score_a, score_b, score_c]
weights = np.array([0.5, 0.3, 0.2], dtype=np.float64)

if len(layers) != len(weights):
    raise ValueError("Each layer must have one weight.")
if not np.all(np.isfinite(weights)) or np.any(weights < 0):
    raise ValueError("Weights must be finite and non-negative.")
if not np.isclose(weights.sum(), 1.0):
    raise ValueError("Weights must sum to 1.")

stack = np.stack([np.asarray(x, dtype=np.float32) for x in layers])
valid = np.isfinite(stack)
valid_all = valid.all(axis=0)

weighted = np.where(valid, stack, 0.0) * weights[:, None, None]
result = weighted.sum(axis=0, dtype=np.float32)
result[~valid_all] = np.nan
```

This example treats non-finite values as invalid. If a layer uses a numeric NoData sentinel, convert it to a mask before applying this logic.

**Alternative: renormalize over available inputs.** This changes the meaning of the score because different pixels may be based on different subsets of criteria. Apply only when that policy is intended and document it:

```python
weighted_values = np.where(valid, stack, 0.0) * weights[:, None, None]
available_weight = (valid * weights[:, None, None]).sum(axis=0)

renormalized = np.full(stack.shape[1:], np.nan, dtype=np.float32)
has_weight = available_weight > 0
renormalized[has_weight] = (
    weighted_values.sum(axis=0)[has_weight] / available_weight[has_weight]
)
```

### Boolean rules and thresholds

Make comparison rules explicit, including whether boundaries are inclusive.

```python
valid = np.isfinite(slope) & np.isfinite(distance)
eligible = valid & (slope <= 15) & (distance >= 500)
```

If the output must distinguish “false” from “unknown,” do not encode both as zero. Use a separate validity mask or a distinct NoData value.

### Reclassification

Map categories or value ranges to meaningful scores using an explicit lookup table or documented intervals. Check that every valid input value is handled and that intervals do not unintentionally overlap or leave gaps.

```python
# Example for categorical integer input; adapt NoData handling to the source.
lookup = {1: 0.0, 2: 0.5, 3: 1.0}

reclassified = np.full(classes.shape, np.nan, dtype=np.float32)
for class_code, score in lookup.items():
    reclassified[classes == class_code] = score
```

Check for valid source classes not present in `lookup`; those should be reported rather than silently treated as a valid score.

### Change detection

Subtract only aligned values with compatible units, band definitions, dates, and validity rules. Interpret the sign and units of the difference. A change raster can be calculated as:

```python
valid = np.isfinite(later) & np.isfinite(earlier)
change = np.full(later.shape, np.nan, dtype=np.float32)
change[valid] = later[valid] - earlier[valid]
```

Small differences may reflect measurement uncertainty or resampling, not real change. Consider thresholds or uncertainty analysis where appropriate.

### Categorical cross-tabulation

Use aligned category rasters and restrict counts to pixels valid in both. Count combinations of class codes, not interpolated or reclassified values, unless that is the stated analysis. For area totals, account for pixel area and the CRS rather than assuming every pixel represents the same ground area.

## Writing outputs

Preserve the target grid and explicitly set output dtype, NoData, and compression. For example, for a floating-point output aligned to a template:

```python
import numpy as np
import rasterio

with rasterio.open("template.tif") as template:
    profile = template.profile.copy()

profile.update(
    driver="GTiff",
    count=1,
    dtype="float32",
    nodata=np.nan,
    compress="deflate",
    tiled=True,
)

with rasterio.open("overlay.tif", "w", **profile) as dst:
    dst.write(result.astype("float32"), 1)
```

Confirm that the chosen NoData representation is supported by the output driver and that downstream software recognizes it. For integer outputs, choose an unused value within the dtype range, or use a valid-data mask.

## Rasterizing vector inputs

When converting vector data to a raster for overlay:

- Reproject geometries to the target grid CRS first.
- Match the target transform, width, and height.
- Choose `all_touched` deliberately. The default center-of-pixel rule and `all_touched=True` can produce different results, especially for narrow features or coarse grids.
- Define how overlapping features are resolved.
- Choose a burn value and NoData policy explicitly.
- Verify that features outside the target extent are handled as expected.

Rasterization is not a neutral conversion: grid size, alignment, and pixel inclusion rules affect results.

## Assumptions to state

Document these decisions with every analysis, especially when results will guide decisions:

- Target CRS, grid origin, pixel size, extent, and alignment
- Input bands and their units, meaning, and validity rules
- Resampling method for each input and why it is appropriate
- NoData propagation or missing-data policy
- Standardization, reclassification ranges, directionality, and weights
- Whether weights are fixed or renormalized per pixel
- Threshold inclusivity and output class definitions
- Area calculation method and any equal-area assumptions
- Output dtype and NoData representation

## Common errors and how to prevent them

| Error | Why it matters | Prevention |
|---|---|---|
| Combining rasters based only on matching CRS | Grids may have different origins, dimensions, or pixel alignment. | Warp to a single template grid and compare transform, shape, and CRS. |
| Using the wrong resampling method | Can invent class codes or distort continuous values, totals, or extremes. | Choose from data meaning and analysis purpose, not convenience. |
| Treating NoData as zero | Creates false low values, false absences, or biased scores. | Build masks and state the missing-data policy. |
| Using an ambiguous sentinel | A valid observation may be mistaken for missing data. | Use a distinct sentinel or an explicit mask. |
| Combining unstandardized criteria | Values with larger numeric ranges can dominate a weighted score. | Convert criteria to documented, comparable scales first. |
| Assuming larger is always better | A high value may represent greater cost, hazard, or distance. | Define and verify each criterion’s direction. |
| Using different extents or pixel sizes | Array operations may fail or, worse, combine unrelated locations. | Use one grid definition for all overlay inputs. |
| Using bilinear resampling for class codes | Produces values that are not valid classes. | Use nearest-neighbor for nominal categories. |
| Ignoring masks or alpha bands | Invalid cells can enter calculations as apparently valid values. | Inspect mask flags, read masked data, and test known invalid areas. |
| Silently clipping or overflowing output values | Integer casts can truncate scores or wrap values. | Choose dtype after considering the result range; test before writing. |
| Forgetting units or CRS suitability for area | Area and distance interpretations may be wrong. | Use suitable projected/equal-area methods and document units. |
| Misinterpreting a valid zero as missing | Changes analysis and can erase true zero values. | Keep validity separate from values whenever possible. |

## Verification and quality assurance

Verify both the spatial setup and the numerical result.

### 1. Verify the output grid

Reopen the output and compare its CRS, transform, width, and height with the intended template. Confirm the output bounds and pixel size are plausible.

### 2. Verify masks and coverage

- Count valid and invalid cells in every input and in the output.
- Confirm that output coverage matches the chosen NoData policy.
- Inspect known masked or out-of-coverage areas.
- Check for unexpected holes, strips, or edge effects after warping.

For a strict all-inputs-valid overlay, output validity should equal the intersection of input validity masks.

### 3. Check value ranges and distributions

- Compare output minimum, maximum, percentiles, and class counts with expected ranges.
- Check for infinities, unexpected NaNs, and unexpected integer values.
- For weighted scores, confirm the range implied by the standardized inputs and weights.
- For categorical outputs, confirm that all valid output codes are allowed codes.

### 4. Test a small known example

Create or select a small raster region with known values and masks. Compute expected outputs by hand and compare them with the implementation. Include boundary cases for thresholds and NoData.

### 5. Independently recompute samples

For several pixels at known row/column positions:

1. Read each input value and validity state.
2. Apply the stated overlay rule by hand or in a small independent calculation.
3. Compare with the output value, allowing only appropriate floating-point tolerance.

### 6. Inspect spatial patterns

Plot inputs and output using consistent extents and color scales. Look for:

- Half-pixel shifts or displaced boundaries
- Unexpected bands, seams, or checkerboard artifacts
- Implausible values near raster edges
- Holes caused by mismatched coverage
- NoData being rendered as a real low or high value

Visual review is useful but does not replace grid and numerical checks.

### 7. Record reproducibility details

Save the processing parameters, input identifiers, software versions, target-grid definition, resampling methods, and NoData policy alongside the output. This makes the overlay auditable and repeatable.