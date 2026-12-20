---
name: raster-aggregation-reconciliation
description: Reusable guidance for Python GIS workflows that aggregate raster data across scales or reconcile raster estimates to authoritative totals, masks, zones, or other constraints.
---

# Raster Aggregation and Reconciliation

## Purpose

Use this skill when a GIS task needs to:

- Aggregate raster values to larger cells, administrative units, or other reporting areas.
- Reconcile a raster estimate to trusted totals, zonal controls, or overlapping constraints.
- Compare raster datasets that differ in grid, resolution, extent, CRS, masks, or units.
- Verify that aggregation or adjustment preserved the intended quantities.

The first responsibility is to determine what each pixel value *means*. The appropriate method depends on whether values represent totals, rates, densities, averages, categories, probabilities, or something else.

---

## Core concepts

### Aggregation

Aggregation combines finer-grained observations into coarser units. It changes the spatial support of the data, such as converting a 100 m raster to a 1 km raster.

### Reconciliation

Reconciliation adjusts an estimate so it agrees with trusted constraints, such as known population totals by district. It changes values while attempting to preserve a defensible spatial distribution.

### Grid alignment

A raster grid is defined by its CRS, affine transform, dimensions, pixel size, and origin. Two rasters with the same CRS and nominal resolution may still be misaligned because their origins differ. Pixelwise operations require matching grids.

### Extensive and intensive quantities

- **Extensive values** are additive across areas: population counts, crop production, emissions totals. Their sum should be preserved when aggregating or reallocating.
- **Intensive values** describe a rate, density, or measurement: temperature, population per km², percent impervious surface. Their average or area-weighted mean is generally meaningful; summing them usually is not.
- **Categories** have labels, not arithmetic meaning: land-cover class, soil type. Use categorical methods such as mode or class proportions.
- **Probabilities and proportions** generally need a defined denominator and may need to be aggregated as weighted averages or as numerator/denominator pairs.

Do not infer a value’s meaning from its numeric type alone. A floating-point raster may contain counts, and an integer raster may contain class codes.

---

## Workflow

### 1. Establish the data contract

Before processing, record or ask for:

- Value meaning and units.
- Whether values are totals per pixel, per-area densities, rates, categories, or proportions.
- Source and target CRS, resolution, extent, origin, and desired output grid.
- Whether NoData means “outside the study area,” “unknown,” or “zero.”
- Whether partial pixel coverage is expected.
- Whether source values are already calibrated or constrained.
- The authoritative control totals and their spatial units.
- Required output format, dtype, NoData value, and tolerance.

If an essential semantic assumption is unknown, state it explicitly and avoid silently choosing a method that could change totals.

### 2. Inspect inputs

Check metadata and data values before computing:

- CRS, affine transform, width, height, bounds, pixel size, dtype, and NoData.
- Valid-data count, range, unexpected negative values, and non-finite values.
- Whether raster masks and NoData metadata agree.
- Whether the raster is geographic (degrees) or projected (linear units).
- Whether the raster grid matches the target grid exactly.
- Whether values and controls use compatible units and time periods.

Use a target raster as the grid template when one is specified. Do not assume that equal resolution means equal alignment.

### 3. Choose a method based on value semantics

| Data meaning | Typical aggregation | Typical reconciliation |
|---|---|---|
| Per-pixel totals | Sum, with area-overlap allocation where needed | Proportional allocation of control totals; constrained optimization if necessary |
| Density or rate | Area-weighted mean; aggregate numerator and denominator when available | Adjust density only after defining the implied total and support |
| Continuous measurement | Area-weighted mean, or a measurement-specific statistic | Additive or multiplicative adjustment only if scientifically justified |
| Category | Mode, class counts, or class proportions | Usually reconcile class totals or proportions, not numeric class codes |
| Probability/proportion | Weighted mean with a valid denominator | Constrained probability adjustment, preserving bounds and normalization |

---

## Aggregation methods

### Aligned integer-factor aggregation

For grids with the same CRS and alignment where the target pixel size is an integer multiple of the source pixel size, block aggregation is straightforward:

- **Totals:** sum source pixels in each block.
- **Intensive values:** calculate a valid-data- and area-weighted mean.
- **Categories:** calculate mode or class counts. Define a tie-breaking rule for mode.

For extensive values, a simple sum assumes each source pixel’s value belongs wholly to the output block. This is suitable only when the block boundaries align.

Example for a single-band raster with square pixels and an integer aggregation factor:

```python
import numpy as np
from affine import Affine

def aggregate_aligned(array, factor, kind, weights=None):
    """
    Aggregate a 2D array whose dimensions are divisible by factor.

    kind:
      "sum"  - extensive values
      "mean" - intensive values; optionally area-weighted

    Returns a float64 array with NaN where no valid inputs exist.
    """
    if array.ndim != 2:
        raise ValueError("Expected a 2D single-band array.")
    if factor < 1:
        raise ValueError("factor must be at least 1")

    height, width = array.shape
    if height % factor or width % factor:
        raise ValueError("Array dimensions must be divisible by factor.")

    values = array.astype(np.float64, copy=False)
    blocks = values.reshape(
        height // factor, factor, width // factor, factor
    )
    valid = np.isfinite(blocks)

    if kind == "sum":
        result = np.where(valid, blocks, 0.0).sum(axis=(1, 3))
        result[~valid.any(axis=(1, 3))] = np.nan
        return result

    if kind == "mean":
        if weights is None:
            block_weights = np.ones_like(blocks, dtype=np.float64)
        else:
            weights = np.asarray(weights, dtype=np.float64)
            if weights.shape != array.shape:
                raise ValueError("weights must match array shape")
            block_weights = weights.reshape(
                height // factor, factor, width // factor, factor
            )

        usable = valid & np.isfinite(block_weights) & (block_weights > 0)
        numerator = np.where(usable, blocks * block_weights, 0.0).sum(
            axis=(1, 3)
        )
        denominator = np.where(usable, block_weights, 0.0).sum(
            axis=(1, 3)
        )

        result = np.full(numerator.shape, np.nan, dtype=np.float64)
        np.divide(numerator, denominator, out=result, where=denominator > 0)
        return result

    raise ValueError("kind must be 'sum' or 'mean'")
```

For a projected equal-area grid, equal pixel weights may be appropriate. For geographic grids or grids whose pixel area varies spatially, use pixel-area weights for means and densities. Do not use latitude/longitude degree values as if they were linear distance units.

To update a raster transform after aligned block aggregation:

```python
target_transform = source_transform * Affine.scale(factor, factor)
```

This is valid only when the output grid preserves the source origin and alignment.

### Non-aligned or unequal grids

When source and target cells do not share aligned boundaries, a simple reshape or sum is not sufficient.

For extensive quantities, allocate each source-cell total to target cells according to the area of overlap. If a source cell has total \(T_i\), distribute \(T_i\) to each intersecting target cell in proportion to the overlap area, under the assumption that the quantity is uniformly distributed within that source cell:

\[
T_{ij} = T_i \frac{A_{ij}}{A_i}
\]

where \(A_{ij}\) is the overlap area and \(A_i\) is the source-cell area. If only part of a source cell is covered by the target domain, decide whether to discard, retain, or separately report the uncovered portion.

For intensive values, use overlap-area-weighted averages:

\[
\bar{x}_j = \frac{\sum_i x_i A_{ij}}{\sum_i A_{ij}}
\]

The denominator must reflect valid overlap only. Track coverage separately if partial coverage matters.

`rasterio.warp.reproject` is useful for transforming and resampling rasters onto a chosen grid. Its interpolation resampling methods are not automatically mass-conserving. In particular:

- `nearest` is normally appropriate for categorical labels.
- `bilinear` or `cubic` is often appropriate for continuous surfaces when smooth interpolation is intended.
- `average` can provide an average-like resampling, but does not by itself guarantee conservation of extensive totals.
- Do not assume any resampling method correctly allocates per-pixel totals across arbitrary grids. For conservation, use explicit overlap weighting or another method designed for the quantity.

For large datasets, implement overlap calculations in chunks or use tools that support conservative remapping. Consider an equal-area analysis CRS when area is central to the calculation. For broad geographic extents, assess whether the chosen projection is suitable.

### NoData and coverage

NoData handling is part of the mathematical definition:

- Treat NoData as zero only when the data specification says it means zero.
- Exclude unknown or out-of-coverage cells from averages and report the resulting coverage.
- Do not allow masked pixels to become valid zeros during reprojection or writing.
- Consider a minimum valid-coverage threshold for each output cell.
- Preserve a separate coverage or valid-area raster when users need to distinguish full from partial support.

---

## Reconciliation methods

### Proportional zonal adjustment

A common task is to make raster values within each zone sum to a known control total while retaining their relative spatial pattern.

For zone \(z\), let \(x_i\) be the current estimate and \(C_z\) the trusted total. If the zone’s valid estimates have positive sum, apply:

\[
x'_i = x_i \frac{C_z}{\sum_{i \in z} x_i}
\]

This exactly matches the control total, subject to floating-point precision, and preserves within-zone proportions. It assumes the existing relative distribution is credible.

If the baseline sum is zero but the target is positive, proportional scaling is undefined. Use a separately justified fallback, such as a population-weight surface, building footprints, or uniform allocation by eligible pixel area. Do not silently invent a fallback.

Example for a zone raster aligned exactly with the value raster:

```python
import numpy as np

def reconcile_by_zone(values, zones, controls, weights=None):
    """
    Proportionally reconcile a 2D raster to zone totals.

    values: 2D baseline estimates; NaN denotes invalid cells.
    zones:  2D integer/string-like zone IDs on the identical grid.
    controls: mapping {zone_id: target_total}
    weights: optional nonnegative fallback allocation weights for zones
             whose baseline sum is zero. If omitted, such zones raise.
    """
    values = np.asarray(values, dtype=np.float64)
    zones = np.asarray(zones)

    if values.shape != zones.shape:
        raise ValueError("values and zones must have identical shapes")

    out = values.copy()
    valid = np.isfinite(values)

    if weights is not None:
        weights = np.asarray(weights, dtype=np.float64)
        if weights.shape != values.shape:
            raise ValueError("weights must match values shape")

    for zone_id, target in controls.items():
        target = float(target)
        if not np.isfinite(target) or target < 0:
            raise ValueError(f"Invalid target for zone {zone_id!r}")

        in_zone = (zones == zone_id) & valid
        if not in_zone.any():
            if target != 0:
                raise ValueError(f"Zone {zone_id!r} has target but no valid cells")
            continue

        baseline = values[in_zone]
        baseline_sum = baseline.sum(dtype=np.float64)

        if baseline_sum > 0:
            out[in_zone] = baseline * (target / baseline_sum)
        elif target == 0:
            out[in_zone] = 0.0
        elif weights is not None:
            fallback = weights[in_zone]
            usable = np.isfinite(fallback) & (fallback > 0)
            if not usable.any():
                raise ValueError(
                    f"Zone {zone_id!r} has positive target but no positive "
                    "fallback weights"
                )
            allocation = np.zeros_like(fallback)
            allocation[usable] = (
                target * fallback[usable] / fallback[usable].sum()
            )
            out[in_zone] = allocation
        else:
            raise ValueError(
                f"Zone {zone_id!r} has zero baseline and positive target; "
                "provide justified fallback weights"
            )

    return out
```

This function assumes all zones and values are already on the same grid, that controls refer to the same valid domain, and that the baseline represents nonnegative extensive values. Adapt it for missing zones, excluded cells, negative values, or partial-area membership rather than ignoring those cases.

### Additive adjustment

An additive adjustment distributes the residual \(C_z - \sum x_i\) among cells. It can be appropriate when absolute errors are expected to be similar, but it may create negative values. Use explicit weights for distributing the residual and enforce bounds when required.

### Multiplicative adjustment

A multiplicative factor is appropriate when errors are expected to be proportional. It preserves ratios and nonnegativity if inputs and controls are nonnegative. It cannot resolve a positive control from a zero baseline without a fallback distribution.

### Dasymetric or weighted allocation

When the baseline pattern is weak or zero, use a defensible ancillary weight surface, such as population, building area, suitable land, or modeled probability. Ensure weights:

- Are aligned to the output grid.
- Are nonnegative and valid over eligible cells.
- Represent the intended allocation process.
- Are zero outside eligible support.
- Have a documented fallback for zones with no positive weights.

A weighted allocation within each zone is:

\[
x'_i = C_z \frac{w_i}{\sum_{j \in z} w_j}
\]

### Multiple constraints

When a raster must satisfy several overlapping margins—for example, totals by district and by age group—one pass of sequential scaling will generally satisfy the last constraint better than earlier ones. Use an iterative or constrained method:

- Iterative proportional fitting / raking for compatible nonnegative margins.
- Constrained least squares or quadratic programming for explicit bounds or penalties.
- Integer optimization only when integer-valued results are genuinely required.

Define the objective, constraints, convergence tolerance, maximum iterations, bounds, and handling of structural zeros. Report whether the solver converged and the residual for every margin. Do not assume that a solution exists: incompatible controls can make constraints infeasible.

---

## Python implementation guidance

### Raster I/O and alignment

Use `rasterio` for raster metadata, windows, masks, reprojection, and writing. Use `numpy` for array calculations. `rioxarray`/`xarray` can help with labeled, chunked workflows; `dask` can support larger-than-memory processing. Use geospatial vector tools to construct zones only when needed, and verify that rasterized zones match the intended grid and inclusion rule.

For any pixelwise comparison or reconciliation:

1. Choose the authoritative output grid.
2. Reproject or resample each input to that grid using a method appropriate to its semantics.
3. Verify exact equality of output CRS, transform, dimensions, and pixel alignment.
4. Reconcile only on the intended common valid-data mask.

### Writing outputs

When writing a result, explicitly set and verify:

- CRS and affine transform.
- Width and height.
- Output dtype and NoData value.
- Compression and tiling as appropriate.
- Band descriptions, units, and tags where useful.
- Whether values are totals per pixel, densities, rates, or other units.

Use floating-point precision adequate to the calculation. Accumulate sums in `float64` where practical; convert to a storage dtype only after checking the effect on totals. Do not store fractional outputs in an integer dtype without an explicit rounding and residual-allocation policy.

### Performance and reproducibility

- Use windowed processing for rasters that do not fit in memory.
- Accumulate totals in `float64`.
- Avoid repeated reprojection of the same input; cache aligned intermediates with clear metadata.
- Record software versions, parameters, source files, target grid, masks, and control totals.
- Make random allocation or sampling deterministic with a recorded seed.
- Keep intermediate coverage, residual, or diagnostic rasters when they support auditability.

---

## Assumptions to state

Every workflow should document the relevant assumptions, including:

- Whether values are totals per pixel or densities per area.
- How a source cell’s value is distributed within the cell when boundaries do not align.
- Whether pixel areas are constant or variable.
- How NoData and incomplete coverage are treated.
- Whether controls and estimates use the same time period, population, units, and geography.
- Whether controls are exact or subject to uncertainty.
- Why proportional scaling, additive adjustment, or ancillary weighting is appropriate.
- How zero-baseline zones, empty zones, and structural zeros are handled.
- Whether output values may be fractional, negative, or outside an expected range.

If a key assumption is unsupported by the inputs, identify the limitation and, where possible, provide alternative scenarios.

---

## Common errors and how to avoid them

- **Summing a density raster:** Convert density to per-cell totals using cell area first, then aggregate.
- **Averaging counts:** Use sums or an explicit allocation model instead.
- **Using bilinear interpolation for counts:** Interpolation may alter totals. Use conservative area-overlap allocation when conservation is required.
- **Summing geographic pixels as if equal area:** Pixel areas vary with latitude. Use area weights or a suitable equal-area projection.
- **Ignoring grid origin:** Matching CRS and resolution do not prove alignment. Compare the affine transforms and dimensions.
- **Treating NoData as zero:** This can bias means, totals, and reconciliation. Respect masks and data semantics.
- **Reprojecting categories with bilinear interpolation:** This creates invalid class codes. Use nearest neighbor or a categorical aggregation method.
- **Applying controls to the wrong support:** Verify that zone rasterization, boundary conventions, masks, and control geography match.
- **Scaling a zero baseline to a positive total:** Multiplication cannot create a spatial pattern from zero. Supply and justify fallback weights.
- **Scaling multiple overlapping constraints only once:** Iteratively reconcile and test every constraint, or use a constrained solver.
- **Rounding before validation:** Rounding can break control totals. Validate floating-point results first; if integer outputs are required, allocate rounding residuals deterministically.
- **Writing the wrong transform or NoData value:** Reopen the output and verify its metadata and mask.
- **Comparing totals without area or coverage context:** Report the domain, valid coverage, units, and whether totals are partial.

---

## Verification and acceptance checks

Verification should test both numerical results and geospatial metadata.

### Metadata and alignment

- Reopen every output with the intended GIS library.
- Confirm CRS, transform, resolution, dimensions, bounds, dtype, and NoData.
- Confirm that all inputs used in pixelwise operations were aligned to the same grid.
- Confirm that output masks and valid-data counts are plausible.

### Numerical checks

- Compare pre- and post-aggregation totals for extensive quantities over the same covered domain.
- For non-aligned remapping, report both retained totals and uncovered or excluded totals.
- Check control residuals by zone and in aggregate:

\[
r_z = \sum_{i \in z} x'_i - C_z
\]

Report absolute and relative residuals, with a defined tolerance appropriate to data precision and scale.

- Confirm that means, proportions, probabilities, or class shares remain within valid bounds.
- Check minimum and maximum values for unexpected negatives, infinities, NaNs, or impossible values.
- For weighted means, verify that all weights are nonnegative and that valid coverage is sufficient.
- Compare the distribution before and after reconciliation. Large changes may be mathematically valid but indicate a questionable baseline, mask, or control.

### Spatial and semantic checks

- Inspect maps of the source, output, difference, valid coverage, and reconciliation factor or residual.
- Look for seams, edge artifacts, empty zones, unexpected discontinuities, and patterns aligned with tile boundaries.
- Verify a few zones or blocks by hand using independent calculations.
- Confirm that aggregated units and output band descriptions match the intended meaning.

A result is acceptable only when its method matches the value semantics, its georeferencing is correct, its conservation or control constraints pass within a declared tolerance, and its assumptions and coverage limitations are documented.