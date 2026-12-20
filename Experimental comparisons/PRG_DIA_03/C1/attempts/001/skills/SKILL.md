---
name: raster-processing-validation
description: Validate Python-based GIS raster workflows, outputs, alignment, values, masks, and delivery formats.
---

# Raster Processing Validation

## Purpose

Use this skill to determine whether a raster-processing result is structurally readable, spatially correct, numerically plausible, and consistent with its processing specification. Validation should test both the output file and the assumptions used to create it.

A successful validation is evidence that the tested requirements passed. It does **not** prove that the source data, algorithm, or interpretation is scientifically correct unless those are checked independently.

## When to use this skill

Apply this skill after operations such as:

- Reprojection or resampling
- Clipping, masking, mosaicking, or tiling
- Raster algebra, classification, or normalization
- Format conversion or compression
- Creation of overviews or Cloud Optimized GeoTIFFs (COGs)
- Any workflow where outputs must match an expected grid, data type, range, or nodata policy

## Core validation principles

1. **Validate against an explicit contract.** Record expected CRS, grid, dimensions, bands, data type, nodata behavior, value range, and processing method where known.
2. **Separate metadata checks from value checks.** A file can have plausible metadata but incorrect pixels; it can also have correct values on the wrong grid.
3. **Never compare pixel arrays until grids are known to match.** Equal array shapes do not imply equal geospatial locations.
4. **Treat nodata and masks as part of the result.** Compare valid-data masks as well as valid pixel values.
5. **Choose tolerances from the algorithm and units.** Do not use a universal floating-point tolerance.
6. **Make checks reproducible.** Record the inputs, expectations, software versions where relevant, checks performed, thresholds, and results.

## Key concepts

### Raster grid

A raster grid is defined by its dimensions, CRS, and affine transform. The transform maps pixel coordinates to map coordinates. For a north-up raster, the transform commonly encodes the upper-left corner, pixel width, and negative pixel height.

Two rasters are directly pixel-comparable only when their CRS, dimensions, and pixel grids match. Matching bounds alone is insufficient: rasters can have different pixel origins or resolutions while sharing similar extents.

### CRS

A CRS describes how raster coordinates relate to the Earth. Compare CRS definitions semantically rather than comparing their text representations; equivalent CRSs may have different WKT or authority-code strings.

A matching CRS does not establish that a reprojection was performed correctly. Also check expected bounds, resolution, control locations, or sampled values where possible.

### Nodata, masks, and valid data

Nodata is a convention used to indicate pixels that should not be interpreted as data. Validity may also be represented through a GDAL mask band or alpha band. These representations can differ between formats and libraries.

Distinguish:

- A numeric nodata value stored in pixels
- A per-dataset or per-band validity mask
- NaN values in floating-point data
- An alpha band, which may describe opacity rather than data validity

Do not assume that zero means nodata. Do not assume that a nodata metadata value is sufficient to explain every invalid pixel.

### Resampling

Resampling changes values when a raster is mapped to a different grid.

- **Nearest neighbor:** usually appropriate for categorical classes and identifiers.
- **Bilinear:** often used for continuous surfaces; blends neighboring cells.
- **Cubic:** smooths continuous data and can overshoot the source range.
- **Average:** often useful for aggregating continuous data to coarser grids, but is not equivalent to every form of statistical aggregation.

A resampled output should generally not be compared pixel-for-pixel with the source. Validate its grid, bounds, valid-data footprint, expected value behavior, and selected locations or summary statistics instead.

## Recommended validation workflow

### 1. Define the output contract

Before inspecting the output, establish what should be true. Use the processing specification, source metadata, parameters, and intended use.

Example contract:

```python
expected = {
    "crs": "EPSG:32610",
    "width": 1000,
    "height": 800,
    "count": 1,
    "dtypes": ["float32"],
    "nodata": -9999.0,
    "resolution": (10.0, 10.0),
    "value_range": (0.0, 1.0),
    "categorical": False,
}
```

The contract may allow ranges or tolerances rather than exact values. If a requirement is unknown, report it as **not tested** or **undetermined** instead of inventing an expectation.

### 2. Check file readability and metadata

Open the dataset and inspect:

- Driver and file format
- Band count and dimensions
- CRS
- Transform and bounds
- Data types and nodata values
- Mask flags and alpha bands
- Resolution and pixel orientation
- Readability of every band

Rasterio is a convenient default:

```python
import rasterio

with rasterio.open("output.tif") as ds:
    print("driver:", ds.driver)
    print("shape:", ds.height, ds.width)
    print("bands:", ds.count)
    print("crs:", ds.crs)
    print("transform:", ds.transform)
    print("bounds:", ds.bounds)
    print("dtypes:", ds.dtypes)
    print("nodata:", ds.nodata)
    print("mask flags:", ds.mask_flag_enums)

    # Force a read to catch some truncated or inaccessible data errors.
    for band in range(1, ds.count + 1):
        ds.read(band, window=((0, min(ds.height, 16)),
                              (0, min(ds.width, 16))))
```

For a more complete integrity check, read the full raster or iterate over blocks. Opening a file alone may not reveal corruption in later blocks.

### 3. Check CRS and grid expectations

Use `pyproj.CRS` for semantic CRS comparison:

```python
from pyproj import CRS

actual = CRS.from_user_input(ds.crs)
expected_crs = CRS.from_user_input("EPSG:32610")

if actual != expected_crs:
    raise ValueError(f"CRS mismatch: {actual} != {expected_crs}")
```

Check dimensions and transform separately. For an expected north-up grid, compare pixel sizes and origin with a tolerance expressed in map units:

```python
import math

def close(a, b, atol=1e-9):
    return math.isclose(a, b, rel_tol=0.0, abs_tol=atol)

with rasterio.open("output.tif") as ds:
    t = ds.transform

    # North-up assumption: no rotation or shear.
    if not close(t.b, 0.0) or not close(t.d, 0.0):
        raise ValueError("Expected a north-up grid, but transform is rotated/sheared")

    pixel_width = t.a
    pixel_height = abs(t.e)

    if not close(pixel_width, 10.0, atol=1e-8):
        raise ValueError(f"Unexpected pixel width: {pixel_width}")
    if not close(pixel_height, 10.0, atol=1e-8):
        raise ValueError(f"Unexpected pixel height: {pixel_height}")
```

If rotated grids are permitted, compare the full affine transform rather than assuming `b` and `d` are zero.

For strict alignment against a reference raster, compare CRS, dimensions, and all affine coefficients. Choose an affine tolerance based on coordinate units and how the grid was generated; exact equality is appropriate only when the same transform should have been copied exactly.

```python
import numpy as np
import rasterio
from pyproj import CRS

def assert_same_grid(path_a, path_b, transform_atol=1e-9):
    with rasterio.open(path_a) as a, rasterio.open(path_b) as b:
        if CRS.from_user_input(a.crs) != CRS.from_user_input(b.crs):
            raise AssertionError("CRS differs")
        if (a.width, a.height) != (b.width, b.height):
            raise AssertionError("Raster dimensions differ")

        ta = np.asarray(tuple(a.transform), dtype=float)
        tb = np.asarray(tuple(b.transform), dtype=float)
        if not np.allclose(ta, tb, rtol=0.0, atol=transform_atol):
            raise AssertionError(f"Transforms differ: {a.transform} vs {b.transform}")
```

Do not use this strict-grid check for rasters intentionally created on different grids. In that case, validate the expected grid independently and compare values only after a documented reprojection or sampling step.

### 4. Check nodata and valid-data masks

Inspect both metadata and actual masks. Rasterio’s `read_masks()` returns a byte mask in which nonzero pixels are valid.

```python
import numpy as np
import rasterio

with rasterio.open("output.tif") as ds:
    for band in range(1, ds.count + 1):
        mask = ds.read_masks(band)
        valid_count = int(np.count_nonzero(mask))
        invalid_count = int(mask.size - valid_count)
        print(band, "valid:", valid_count, "invalid:", invalid_count)

        values = ds.read(band)
        if np.issubdtype(values.dtype, np.floating):
            nan_count = int(np.count_nonzero(np.isnan(values)))
            print(band, "NaN values:", nan_count)
```

Expected results depend on the processing contract. For example, a clip operation may be expected to create invalid pixels outside a polygon, while a reprojection may produce new invalid edge pixels. Check that:

- The valid-data footprint is plausible.
- The mask does not unexpectedly become all-valid or all-invalid.
- Nodata metadata agrees with the intended representation.
- NaNs are handled intentionally for floating-point products.
- Per-band masks are appropriate for multiband data.

### 5. Check data types, ranges, and summaries

For each band, calculate statistics over valid pixels only. Use block-wise processing for large rasters.

```python
import numpy as np
import rasterio

def valid_band_stats(ds, band=1):
    n = 0
    minimum = np.inf
    maximum = -np.inf
    total = 0.0
    total_sq = 0.0

    for _, window in ds.block_windows(band):
        values = ds.read(band, window=window)
        valid = ds.read_masks(band, window=window) != 0

        if np.issubdtype(values.dtype, np.floating):
            valid &= np.isfinite(values)

        x = values[valid].astype(np.float64)
        if x.size == 0:
            continue

        n += x.size
        minimum = min(minimum, float(x.min()))
        maximum = max(maximum, float(x.max()))
        total += float(x.sum())
        total_sq += float(np.dot(x, x))

    if n == 0:
        return {"count": 0, "min": None, "max": None, "mean": None, "std": None}

    mean = total / n
    variance = max(0.0, total_sq / n - mean * mean)
    return {
        "count": n,
        "min": minimum,
        "max": maximum,
        "mean": mean,
        "std": variance ** 0.5,
    }
```

Check results against known constraints, not arbitrary “reasonable-looking” values. Examples:

- A normalized index may be expected within `[-1, 1]`, subject to documented handling of zero denominators and numerical noise.
- A class raster may be expected to contain only a specified set of integer codes.
- An elevation surface may be checked against a plausible range and against source statistics.
- A probability raster may be expected to lie in `[0, 1]`.

For floating-point products, allow a small documented tolerance at range boundaries if arithmetic can produce rounding artifacts. Do not silently clamp values to fit expected ranges; report the observations.

### 6. Compare output with a reference

Only compare pixels directly after confirming that the rasters share the same grid and compatible band semantics. Compare validity masks first, then values only where both pixels are valid.

```python
import numpy as np
import rasterio

def compare_aligned(path_a, path_b, band=1, atol=1e-6, rtol=1e-6):
    with rasterio.open(path_a) as a, rasterio.open(path_b) as b:
        # Enforce direct pixel comparability before reading arrays.
        if a.crs != b.crs:
            raise ValueError("CRSs differ")
        if (a.width, a.height) != (b.width, b.height):
            raise ValueError("Dimensions differ")
        if not np.allclose(
            np.asarray(tuple(a.transform)),
            np.asarray(tuple(b.transform)),
            rtol=0.0,
            atol=1e-9,
        ):
            raise ValueError("Transforms differ")

        av = a.read(band)
        bv = b.read(band)
        am = a.read_masks(band) != 0
        bm = b.read_masks(band) != 0

        mask_mismatch = am ^ bm
        jointly_valid = am & bm

        if np.issubdtype(av.dtype, np.floating):
            jointly_valid &= np.isfinite(av) & np.isfinite(bv)

        differences = np.zeros(av.shape, dtype=bool)
        differences[jointly_valid] = ~np.isclose(
            av[jointly_valid],
            bv[jointly_valid],
            atol=atol,
            rtol=rtol,
        )

        n_valid = int(jointly_valid.sum())
        n_diff = int(differences.sum())

        return {
            "mask_mismatch_pixels": int(mask_mismatch.sum()),
            "jointly_valid_pixels": n_valid,
            "different_valid_pixels": n_diff,
            "fraction_different": (n_diff / n_valid) if n_valid else None,
            "max_abs_difference": (
                float(np.max(np.abs(
                    av[jointly_valid].astype(np.float64)
                    - bv[jointly_valid].astype(np.float64)
                )))
                if n_valid else None
            ),
        }
```

For categorical data, require exact equality on jointly valid pixels unless a conversion or remapping is expected. For continuous data, set tolerances based on the algorithm, output precision, and units. Report mask differences separately; do not hide them by excluding all mismatched pixels.

For large rasters, perform the comparison window-by-window rather than loading full arrays. Keep accumulators for valid count, mismatched masks, differing values, and error summaries.

### 7. Validate operation-specific behavior

#### Reprojection and resampling

Check:

- Target CRS and expected output grid
- Bounds and resolution against the target-grid specification
- Valid-data footprint and edge behavior
- Resampling method appropriate to the data
- Representative values against independently sampled or transformed locations

Do not expect exact equality with the source after reprojection. Beware that output bounds and dimensions can differ depending on how the target grid was specified.

#### Clipping and masking

Check:

- Output grid policy: preserved source grid, cropped grid, or an explicitly defined target grid
- Mask footprint against the clipping geometry
- Whether pixels are masked by center inclusion, all-touched behavior, or another rule
- Whether nodata outside the clip is represented as expected
- Whether the geometry and raster CRS were reconciled correctly

Boundary pixels can vary with the rasterization rule. Treat that behavior as part of the contract.

#### Raster algebra

Check:

- Input grids and band correspondence
- Output dtype and nodata propagation
- Division-by-zero and invalid-operation behavior
- Expected range, units, and formulas on selected test pixels

Use small hand-computable examples or sampled pixels to test the expression. Confirm that invalid input pixels do not become plausible-looking numeric outputs.

#### Mosaicking

Check:

- Output grid, bounds, and resolution
- Overlap precedence or blending rule
- Gaps and nodata behavior
- Consistency of band count, dtype, scale, offset, and units across inputs

Test overlap areas explicitly; a correct-looking mosaic can still apply the wrong source precedence.

#### Format conversion and COG delivery

Check:

- Pixel values, masks, CRS, transform, and dtype are preserved as intended
- Compression and tiling settings are compatible with the delivery requirements
- Overviews exist at expected levels when required
- The file is readable through the intended access pattern

For COG-specific validation, use a recognized COG validator or GDAL tooling in addition to Rasterio checks. A tiled GeoTIFF with overviews is not automatically a valid COG.

### 8. Use independent tools when appropriate

Independent inspection can expose assumptions or interoperability issues:

- `gdalinfo -json output.tif` for GDAL metadata and raster summaries
- A COG validator for COG layout requirements
- QGIS or another independent GIS client for visual and interoperability checks
- GDAL checksums or block reads for file-level diagnostics

Visual inspection is useful for identifying obvious shifts, seams, unexpected blank areas, or artifacts. It is not a substitute for numerical and spatial checks.

## Common errors and how to address them

| Error | Why it matters | Recommended response |
|---|---|---|
| Comparing arrays with different transforms | Same array index may refer to a different location | Require matching grids or reproject to a declared comparison grid |
| Comparing bounds only | Different origins or resolutions can share similar bounds | Compare CRS, dimensions, and affine transform |
| Comparing CRS strings literally | Equivalent CRS definitions can have different text | Compare parsed CRS objects |
| Treating zero as nodata by default | Zero may be valid data | Use declared nodata and masks; verify the dataset’s conventions |
| Ignoring masks during statistics | Invalid pixels can distort ranges and summaries | Compute statistics on valid pixels only |
| Comparing floating-point data with exact equality | Rounding and resampling introduce small differences | Use justified absolute and relative tolerances |
| Using a loose tolerance without explanation | Real defects may be accepted | Choose tolerances from units, algorithm, and dtype |
| Assuming a successful open means the file is intact | Corruption may occur in blocks not yet read | Read all blocks for integrity-sensitive workflows |
| Applying nearest neighbor to continuous data, or interpolation to classes | Can distort values or create invalid classes | Select resampling based on data semantics |
| Treating metadata statistics as authoritative | Stored statistics can be stale or generated over different masks | Recompute statistics from valid pixels |
| Ignoring scale and offset metadata | Stored values may not equal physical values | Inspect `scales` and `offsets`; state whether checks use raw or interpreted values |
| Assuming band nodata is uniform | Bands may have different validity conventions | Inspect masks and nodata per band |
| Using `ds.bounds` as the complete grid definition | Bounds omit pixel origin and orientation details | Inspect the full affine transform and dimensions |

## Implementation guidance

### Handle large datasets efficiently

- Use `block_windows()` or bounded windows to avoid loading large rasters into memory.
- Accumulate counts, sums, extrema, and mismatch totals incrementally.
- Avoid copying arrays unnecessarily; cast only the values needed for safe arithmetic.
- For comparisons, stream both datasets over the same windows after verifying their grids.
- Log progress and include the total pixel count checked.

### Handle numeric data deliberately

- Read stored raster values as stored. Rasterio generally does not automatically apply scale and offset to `read()` results.
- If the contract refers to physical values, apply the band’s scale and offset explicitly and document that choice.
- Use `float64` for summary accumulation to reduce accumulation error.
- Treat NaN and positive/negative infinity as invalid when the product specification requires finite values.
- For integer rasters, check whether a cast could overflow or truncate values.

### Keep assumptions explicit

For every check, document assumptions such as:

- Whether all bands are expected to share a grid
- Whether nodata is numeric, mask-based, alpha-based, or mixed
- Whether values are raw or scale/offset-adjusted
- Whether the raster is categorical or continuous
- Whether rotated or sheared grids are allowed
- Whether bounds or dimensions are exact requirements or approximate
- Which resampling and boundary rules were used

## Expected validation outcomes

Report each check with one of these statuses:

- **PASS** — The check was performed and met its stated requirement.
- **FAIL** — The check was performed and violated a requirement.
- **WARN** — The result may be acceptable, but needs review or an assumption was unresolved.
- **NOT TESTED** — The check could not be performed or no expectation was supplied.

A useful report includes:

- Input and output paths or identifiers
- Software and library versions where reproducibility matters
- Expected requirements and their source
- Checks performed and thresholds used
- Observed metadata and summary statistics
- Pixel counts, mask differences, and comparison error metrics
- Failures, warnings, and limitations

Example:

```text
Overall: WARN

PASS  Output opens and all blocks are readable.
PASS  CRS matches EPSG:32610.
PASS  Dimensions and transform match the target grid.
PASS  Valid values are within the declared range [0, 1].
WARN  12 boundary pixels differ from the reference mask; review clip rasterization rule.
NOT TESTED  Independent ground-control comparison was not supplied.
```

## Final verification checklist

Before accepting a raster output, confirm:

- [ ] The file opens and required bands can be read.
- [ ] Driver, dimensions, band count, and data types meet the contract.
- [ ] CRS comparison is semantic, not merely textual.
- [ ] Transform, resolution, origin, orientation, and bounds are appropriate.
- [ ] Nodata metadata and masks behave as expected.
- [ ] Valid-pixel counts and value ranges are plausible.
- [ ] Pixel comparisons are performed only on matching grids.
- [ ] Comparison tolerances are justified and recorded.
- [ ] Operation-specific behavior has been tested, including boundaries or overlaps where relevant.
- [ ] Large files have been read sufficiently to test integrity.
- [ ] The validation report distinguishes pass, fail, warning, and untested checks.

## Assumptions and limitations

This skill assumes Python workflows using common geospatial libraries such as Rasterio, NumPy, and PyProj. Some checks may require GDAL utilities or a separate COG validator. Validation thresholds must come from the task specification, data units, algorithm, or an independently established reference. Without such expectations, checks can identify anomalies but cannot determine every defect.