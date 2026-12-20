# Raster Analysis Verification

## Purpose

Use this skill to verify the correctness, spatial alignment, data validity, and reproducibility of raster analyses performed with Python GIS tools. Apply it before accepting, publishing, or using a raster as input to another analysis.

Verification should test both **what the raster contains** and **where its cells are located**. Matching array shapes or plausible-looking maps alone are not sufficient evidence of correctness.

## When to use

Apply this guidance when:

- Reading, processing, comparing, mosaicking, clipping, or reprojecting rasters.
- Running raster algebra, classification, terrain analysis, or zonal statistics.
- Validating a derived raster against an input, reference, or expected result.
- Checking a raster written to disk or delivered by another workflow.
- Investigating unexpected values, offsets, nodata patterns, or visual artifacts.

## Core principles

1. **Verify spatial grids before comparing cell values.** Equal array dimensions do not imply equal locations.
2. **Make semantics explicit.** Record units, scale and offset, nodata, valid ranges, band meaning, and resampling choices.
3. **Separate data errors from alignment errors.** A value comparison is meaningful only after confirming compatible grids and masks.
4. **Use operation-specific expectations.** Reprojection and interpolation should not be tested as if they were exact cellwise arithmetic.
5. **Reopen and inspect written outputs.** Successful writing does not guarantee a correct or complete file.
6. **Report evidence and assumptions.** Distinguish verified facts from inferred or untested properties.

## Assumptions and limitations

- Examples use `rasterio` and `numpy`; install them in the active Python environment.
- A raster grid is described by its CRS, width, height, and affine transform.
- Nodata, masks, scale, and offset behavior can vary by driver and data source. Inspect the actual dataset rather than assuming defaults.
- Numerical tolerances depend on the operation, data type, units, and expected precision. The examples provide starting points, not universal thresholds.
- Verification can demonstrate consistency with specified expectations; it cannot establish that the source data or the chosen methodology is scientifically appropriate without independent evidence.

## Recommended verification workflow

### 1. State what the operation is supposed to do

Before processing, record:

- Input files, bands, and relevant metadata.
- Intended output CRS, grid, extent, resolution, and dimensions.
- Units, scale and offset, valid range, and nodata policy.
- Operation semantics and parameters.
- Resampling method, if applicable.
- Expected invariants and acceptable tolerances.

If these are unclear, resolve or document the ambiguity before treating a result as verified.

### 2. Inspect input and output metadata

Check at least:

- CRS.
- Width, height, band count, and data type.
- Affine transform and pixel size.
- Bounds and extent.
- Nodata value and mask behavior.
- Band descriptions, units, scale, offset, and tags where available.
- Driver and file readability.

```python
import rasterio

def describe_raster(path):
    with rasterio.open(path) as ds:
        return {
            "path": str(path),
            "driver": ds.driver,
            "crs": ds.crs,
            "width": ds.width,
            "height": ds.height,
            "count": ds.count,
            "dtypes": ds.dtypes,
            "transform": ds.transform,
            "bounds": ds.bounds,
            "nodata": ds.nodata,
            "descriptions": ds.descriptions,
            "units": ds.units,
            "scales": ds.scales,
            "offsets": ds.offsets,
        }

print(describe_raster("input.tif"))
```

Treat missing metadata as unknown, not as evidence that a property is absent or has a default value. A CRS should not be guessed from coordinates or assigned merely to make software accept a file.

### 3. Check grid compatibility before cellwise comparisons

For direct cell-by-cell comparison, verify that both rasters have the same CRS, dimensions, and transform. Compare all six affine coefficients, including origin, pixel size, and rotation or shear.

```python
import numpy as np
import rasterio

def same_grid(a, b, transform_atol=1e-9):
    """Return whether two open rasterio datasets share a compatible grid."""
    return (
        a.crs == b.crs
        and a.width == b.width
        and a.height == b.height
        and np.allclose(
            [a.transform.a, a.transform.b, a.transform.c,
             a.transform.d, a.transform.e, a.transform.f],
            [b.transform.a, b.transform.b, b.transform.c,
             b.transform.d, b.transform.e, b.transform.f],
            rtol=0,
            atol=transform_atol,
        )
    )

with rasterio.open("a.tif") as a, rasterio.open("b.tif") as b:
    if not same_grid(a, b):
        raise ValueError("Rasters do not share the same grid; align them first.")
```

Choose transform tolerance according to the coordinate units and source precision. Do not use a broad tolerance to conceal a real grid shift. If grids differ, reproject or resample explicitly to a documented target grid; do not compare same-index cells as though they represented the same location.

### 4. Inspect valid data and masks

Read data as masked arrays so that the dataset mask and nodata handling are respected. Also check for unexpected non-finite values, implausible ranges, and unexpected mask patterns.

```python
with rasterio.open("input.tif") as ds:
    band = ds.read(1, masked=True)

    valid = ~np.ma.getmaskarray(band)
    values = np.asarray(band.data)

    finite_valid = valid & np.isfinite(values)
    print({
        "valid_count": int(valid.sum()),
        "nonfinite_valid_count": int((valid & ~np.isfinite(values)).sum()),
        "minimum": float(values[finite_valid].min()) if finite_valid.any() else None,
        "maximum": float(values[finite_valid].max()) if finite_valid.any() else None,
    })
```

Confirm whether zero, negative values, NaN, or infinity are valid for the variable being analyzed. Do not automatically treat zero as nodata. For multiband rasters, verify band-specific masks and meanings.

### 5. Verify cellwise calculations

For operations such as addition, subtraction, ratios, or index calculations:

- Confirm inputs share a grid, or first align them to a specified target grid.
- Confirm units and scale/offset semantics.
- Define how nodata propagates.
- Check for divide-by-zero, overflow, and invalid values.
- Test a small set of cells against hand calculations or an independent implementation.
- Check expected bounds or algebraic invariants.

Example comparison for two already aligned single-band rasters:

```python
import numpy as np
import rasterio

def compare_aligned_rasters(path_a, path_b, rtol=1e-6, atol=1e-8):
    with rasterio.open(path_a) as a, rasterio.open(path_b) as b:
        if not same_grid(a, b):
            raise ValueError("Rasters are not aligned.")

        x = a.read(1, masked=True)
        y = b.read(1, masked=True)

    x_data = np.asarray(x.data, dtype=np.float64)
    y_data = np.asarray(y.data, dtype=np.float64)

    valid = (
        ~np.ma.getmaskarray(x)
        & ~np.ma.getmaskarray(y)
        & np.isfinite(x_data)
        & np.isfinite(y_data)
    )

    if not valid.any():
        raise ValueError("No shared finite, valid cells to compare.")

    delta = x_data[valid] - y_data[valid]
    equal = np.isclose(x_data[valid], y_data[valid], rtol=rtol, atol=atol)

    return {
        "valid_count": int(valid.sum()),
        "equal_fraction": float(equal.mean()),
        "bias": float(delta.mean()),
        "mae": float(np.abs(delta).mean()),
        "rmse": float(np.sqrt(np.mean(delta ** 2))),
        "max_abs_error": float(np.abs(delta).max()),
    }
```

Use absolute tolerance for values near zero and relative tolerance for values whose acceptable error scales with magnitude. Set tolerances based on data precision and the algorithm. Avoid relying on a single summary metric: a low mean error can conceal localized failures.

## Operation-specific verification

### Reprojection and resampling

A reprojection changes the grid and often changes cell values. Verify:

- The requested destination CRS, transform, resolution, dimensions, and extent.
- The resampling method is appropriate for the data.
- The output is not unexpectedly empty, shifted, or truncated.
- Output bounds and valid-data coverage are plausible.
- Known control points or independently calculated samples land in expected locations.
- Continuous values are within defensible ranges, allowing for interpolation.

Typical choices:

- **Categorical or class codes:** nearest neighbor; do not bilinearly interpolate class IDs.
- **Continuous fields:** bilinear or cubic may be suitable for interpolation.
- **Aggregation to larger cells:** average or another explicitly justified aggregation method may be more appropriate than interpolation.

The correct choice depends on the quantity and purpose. Check edge behavior and nodata handling: some methods can blend or expand valid values near masked boundaries.

### Clipping and masking

Verify:

- The clipping geometry is in the expected CRS and has valid geometry.
- The crop extent and transform reflect the intended area.
- Outside-area cells use the intended mask or nodata representation.
- The valid-cell count and bounds are plausible.
- Boundary-cell inclusion behavior is understood.

A raster clipped by a polygon may include cells based on center-point or all-touched rules. Record the policy if boundary cells affect results.

### Classification

Verify:

- Output values belong to the declared class-code set.
- No unexpected values or fractional class codes appear.
- Class counts and proportions are plausible.
- Nodata is not being counted as a class.
- A confusion matrix or other reference-based accuracy assessment is used when a validated reference dataset exists.

A class-frequency check detects invalid codes but does not prove thematic accuracy.

### Zonal statistics

Before trusting zonal results, confirm:

- Raster and zone CRS are handled correctly.
- The raster grid and zone geometry cover the intended area.
- The selected statistic and nodata policy are appropriate.
- The pixel-inclusion policy is recorded.
- Small zones and zones with no valid cells are identified.
- Results for selected zones are independently checked against extracted cells or a second implementation.

Different software may produce different boundary results because of pixel-inclusion rules, geometry handling, or nodata behavior. Compare like with like.

### Terrain and focal operations

For slope, aspect, neighborhood filters, and similar operations, verify:

- Horizontal and vertical units are compatible; apply an appropriate scale factor when required.
- The algorithm and neighborhood size are recorded.
- Edge and nodata behavior are understood.
- Output ranges and units match the algorithm’s definition.
- Selected cells are checked against a small reference calculation or trusted implementation.

Do not infer degrees versus radians, or percent slope versus degrees, from the numeric range alone.

## Validate output files

After writing, reopen the output and verify:

- The file can be opened and read.
- CRS, transform, dimensions, band count, dtype, and nodata match expectations.
- The valid-data mask and values are plausible.
- Compression or tiling has not changed data unexpectedly.
- The output is in the expected location and has nonzero size.

For a derived raster, compare the reopened output with the in-memory result where practical. Check representative cells and summary statistics, not only metadata.

## Useful invariants and tests

Use simple tests that have a known expected outcome:

- **Identity:** copying or a no-op transformation should preserve values and masks.
- **Constant raster:** resampling a constant field should remain approximately constant over valid interior cells.
- **Arithmetic:** adding zero or multiplying by one should preserve valid values.
- **Mask propagation:** output validity should follow the documented input-mask rule.
- **Class codes:** output codes should be a subset of the permitted class set.
- **Counts:** class counts should sum to the valid-cell count.
- **Bounds:** output dimensions, transform, and bounds should agree with the requested grid.
- **Spot checks:** calculate several selected cells independently, including boundaries and nodata-adjacent areas.

These checks are strongest when the test data are intentionally small and constructed to expose edge cases.

## Common errors and how to detect them

| Error | Typical symptom | Verification or prevention |
|---|---|---|
| Comparing arrays with shifted grids | Large or patterned differences despite similar maps | Check CRS, dimensions, and all affine coefficients first |
| Assigning rather than transforming a CRS | Coordinates appear in the wrong location | Distinguish CRS metadata assignment from actual reprojection; verify known locations |
| Using bilinear or cubic resampling on categories | Fractional or invalid class codes | Use nearest neighbor for class IDs and verify allowed codes |
| Mishandling nodata | Artificial zeros, halos, or biased statistics | Read masks explicitly; test nodata propagation and boundary behavior |
| Ignoring scale and offset | Values differ by a constant or factor | Inspect metadata and confirm whether values are stored raw or interpreted |
| Integer overflow or truncation | Wrapped, clipped, or quantized values | Promote to a suitable dtype before arithmetic; inspect output dtype and ranges |
| Treating same shape as same alignment | Misleading cellwise comparison | Compare full grid definitions |
| Guessing units or vertical scale | Plausible but incorrect terrain values | Check source units and algorithm parameters explicitly |
| Clipping in the wrong CRS | Empty, misplaced, or overly large output | Reproject geometry appropriately and inspect bounds |
| Using only visual inspection | Subtle shifts or nodata defects go unnoticed | Combine visual review with numerical, metadata, and invariant checks |
| Trusting successful file creation | Corrupt, incomplete, or semantically wrong output | Reopen output and validate metadata, masks, values, and samples |

## Reporting verification results

A verification report should state:

1. **Inputs and outputs:** paths, bands, and relevant metadata.
2. **Grid findings:** CRS, dimensions, transform, and whether grids were aligned.
3. **Data findings:** valid-cell counts, masks, ranges, non-finite values, and units if known.
4. **Checks performed:** operation-specific tests, invariants, and reference comparisons.
5. **Metrics and tolerances:** formulas, sample counts, and chosen thresholds.
6. **Exceptions:** warnings, unexplained differences, and limitations.
7. **Conclusion:** what passed, failed, or remains unverified.

Use precise conclusions. For example: “The output matches the expected grid and has no values outside the permitted class codes” is more defensible than “the raster is correct” unless independent accuracy evidence supports the broader claim.