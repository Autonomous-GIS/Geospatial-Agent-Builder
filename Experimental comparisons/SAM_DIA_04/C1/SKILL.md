# Python GIS Skill: Raster Aggregation and Reconciliation

## Purpose

Use this skill to plan, implement, and validate raster aggregation and reconciliation workflows in Python. It applies to continuous, categorical, count, rate, density, and classified rasters, including workflows that combine data from different resolutions, grids, dates, or sources.

The goal is not merely to produce a raster with fewer cells. The goal is to preserve the meaning of the data, make assumptions explicit, and demonstrate that the output is spatially and numerically defensible.

## When to use this skill

Apply this skill when asked to:

- Aggregate raster cells to a coarser resolution.
- Summarize raster values by larger grid cells, zones, or administrative areas.
- Compare or reconcile two rasters that describe the same quantity.
- Align rasters with different CRS, resolutions, transforms, extents, or nodata conventions.
- Allocate totals or differences across space.
- Validate whether aggregation or reconciliation preserved expected totals or distributions.

Do not assume that “resample,” “aggregate,” and “reconcile” are interchangeable:

- **Resampling** changes a raster’s grid and estimates values on the new grid.
- **Aggregation** summarizes source values into larger spatial units.
- **Reconciliation** compares or adjusts datasets so that their values, totals, or spatial allocations are consistent under a defined rule.

## Core principles

1. **Define the quantity before choosing an operation.** A mean, sum, mode, and area-weighted mean answer different questions.
2. **Define the target grid explicitly.** CRS, transform, resolution, dimensions, alignment, and extent all matter.
3. **Treat nodata as missing, not as zero.** A true zero is a valid observation unless the data specification says otherwise.
4. **Match methods to data semantics.** Continuous values, counts, categories, rates, and densities require different treatment.
5. **Check units and spatial support.** Comparing values at different scales or in different units can produce misleading results.
6. **Make every adjustment auditable.** Keep original inputs, record parameters, and report conservation and residual checks.
7. **Do not force agreement without justification.** Reconciliation can hide data errors if its constraints and assumptions are not defensible.

## Key concepts

### Grid identity and alignment

Two rasters are aligned only when their spatial grids agree—not merely when they share a CRS or nominal resolution. Check:

- Coordinate reference system.
- Pixel size and orientation.
- Affine transform, including origin and rotation.
- Width and height.
- Extent and pixel alignment.
- Pixel interpretation and nodata/mask behavior.

A half-cell shift can make cell-by-cell comparison invalid even when CRS and resolution match.

### Pixel values and spatial support

A pixel value may represent:

- A total over the pixel, such as population count.
- A density or rate per unit area.
- An intensive measurement, such as temperature.
- A category or class.
- A probability or proportion.
- A sample at or near the pixel center rather than an area-wide value.

Aggregation must respect this interpretation. In particular, a total per source cell is not the same as a per-area density.

### Extensive and intensive quantities

- **Extensive quantities** scale with area or count, such as population totals or volume. Their totals are generally summed when moving to coarser cells.
- **Intensive quantities** do not scale directly with area, such as temperature or concentration. They are generally averaged, often with area or valid-coverage weights.
- **Rates and densities** require special care. A coarser rate is usually calculated from aggregated numerator and denominator, not by summing rates.

For example, a population-weighted rate is:

\[
R_{\text{target}} =
\frac{\sum_i R_i \, P_i}{\sum_i P_i}
\]

where \(R_i\) is a rate and \(P_i\) is the relevant denominator or weight. Do not use a plain mean unless it matches the intended estimand.

### NoData, masks, and partial coverage

Nodata means “not observed” or “not applicable”; it is not necessarily zero. For each output cell, decide whether to:

- Exclude nodata source cells and summarize the valid observations.
- Require complete source coverage.
- Track valid coverage and suppress outputs below a coverage threshold.
- Treat a value as zero only when the data specification warrants it.

An output sum over partial coverage is not automatically a complete-area total. Preserve or report coverage information when it matters.

### Area and coordinate systems

In a geographic CRS, cell area varies by latitude. A simple unweighted average of geographic-grid cells may not be an area-weighted average. For area-sensitive operations:

- Use an appropriate projected CRS, or
- Calculate geodesic or ellipsoidal cell areas, or
- Use a method that explicitly accounts for pixel-area variation.

Do not assume that a pixel’s width and height in degrees correspond to a constant ground area.

## Method selection

| Data and objective | Typical method | Important qualification |
|---|---|---|
| Total per source cell, aggregate aligned larger cells | Sum | Valid only if source-cell values are totals for non-overlapping areas. |
| Continuous intensive measurement | Mean | Use area/coverage weighting when source support or cell area varies. |
| Rate or proportion | Recompute from aggregated components | A mean of rates may be inappropriate. |
| Categorical classes | Mode/majority | Define tie-breaking and nodata rules. |
| Continuous data displayed on a new grid | Bilinear or cubic interpolation | Interpolation is not conservation-preserving aggregation. |
| Downsample continuous data | Average or area-weighted average | Verify the implementation and target-grid alignment. |
| Downsample categorical data | Nearest or mode | Nearest preserves a source class; mode summarizes contributing classes. |
| Compare two rasters | Align to a declared target grid, then calculate residuals | Matching CRS alone is insufficient. |
| Reconcile totals to a known constraint | Constrained scaling or allocation | Preserve provenance and report adjustments. |

The appropriate method depends on the meaning of the values and the intended output. Ask for clarification if either is unknown.

## Recommended workflow

### 1. Inspect inputs

For each dataset, record:

- CRS, transform, bounds, dimensions, resolution, and band count.
- Data type, nodata value, masks, and valid-data fraction.
- Units, variable definition, temporal period, and pixel-value interpretation.
- Whether values are totals, per-area values, rates, categories, or samples.
- Known accuracy, coverage, and lineage limitations.

Use metadata inspection before reading large rasters into memory. For large datasets, use windowed or chunked processing.

### 2. Define the target support

Specify the output:

- CRS and grid origin.
- Resolution and alignment.
- Extent and dimensions.
- Pixel interpretation.
- Nodata and valid-coverage rules.
- Aggregation or resampling method.
- Treatment of partial boundary cells.

For comparisons, use one common target grid. Do not independently resample each input to vaguely similar resolutions.

### 3. Choose an operation consistent with the data

Determine whether the task requires:

- Exact aggregation of aligned source cells.
- Reprojection or resampling to a new grid.
- Area-weighted aggregation across non-aligned cells.
- Zonal summarization.
- Temporal aggregation.
- Reconciliation to an external total or constraint.

If the source grid and target grid are aligned by an integer factor, direct block aggregation is often clearer and more predictable than generic resampling.

### 4. Process with explicit nodata and units handling

Track valid counts or valid area when summarizing. Avoid silent conversions between integer and floating-point data. Preserve or document units and any scale factors.

### 5. Validate before delivery

Check spatial metadata, nodata behavior, output range, expected totals, coverage, residual patterns, and reproducibility. See **Verification and quality control**.

## Implementation guidance

### Inspecting raster metadata with Rasterio

```python
import rasterio

with rasterio.open("input.tif") as src:
    print("CRS:", src.crs)
    print("Transform:", src.transform)
    print("Bounds:", src.bounds)
    print("Resolution:", src.res)
    print("Shape:", src.height, src.width)
    print("Dtype:", src.dtypes)
    print("NoData:", src.nodata)
```

For multiband files, inspect each band’s meaning and nodata behavior. A dataset-level nodata value may not describe all bands correctly.

### Integer-factor aggregation of an aligned raster

The following example aggregates complete, aligned blocks. It supports a sum or valid-cell mean, excludes masked and non-finite values, and rejects dimensions that cannot be divided evenly. It assumes the source grid is unrotated and that the selected statistic is appropriate for the variable.

```python
import numpy as np
import rasterio
from affine import Affine

def aggregate_aligned_blocks(src_path, dst_path, factor, statistic="mean"):
    """
    Aggregate a single-band raster by an integer block factor.

    statistic:
        "sum"  - sum valid source-cell values in each block
        "mean" - mean of valid source-cell values in each block

    This is exact block aggregation only when the source and target grids
    are aligned and each target cell contains factor x factor source cells.
    """
    if factor < 1:
        raise ValueError("factor must be a positive integer")
    if statistic not in {"sum", "mean"}:
        raise ValueError("statistic must be 'sum' or 'mean'")

    output_nodata = -9999.0

    with rasterio.open(src_path) as src:
        if src.count != 1:
            raise ValueError("This example expects a single-band raster")
        if src.transform.b != 0 or src.transform.d != 0:
            raise ValueError("Rotated grids are not supported by this block reshape")

        if src.height % factor or src.width % factor:
            raise ValueError(
                "Raster dimensions must be divisible by factor. "
                "Choose an explicit crop/pad policy instead of silently dropping cells."
            )

        masked = src.read(1, masked=True).astype("float64")
        data = np.asarray(masked.data)
        valid = ~np.ma.getmaskarray(masked) & np.isfinite(data)

        out_height = src.height // factor
        out_width = src.width // factor

        values = data.reshape(out_height, factor, out_width, factor)
        valid_blocks = valid.reshape(out_height, factor, out_width, factor)

        counts = valid_blocks.sum(axis=(1, 3))
        sums = np.where(valid_blocks, values, 0.0).sum(axis=(1, 3))

        out = np.full((out_height, out_width), output_nodata, dtype="float32")
        has_data = counts > 0

        if statistic == "sum":
            result = sums
        else:
            result = np.divide(
                sums,
                counts,
                out=np.zeros_like(sums, dtype="float64"),
                where=has_data,
            )

        out[has_data] = result[has_data].astype("float32")

        profile = src.profile.copy()
        profile.update(
            height=out_height,
            width=out_width,
            transform=src.transform * Affine.scale(factor, factor),
            dtype="float32",
            nodata=output_nodata,
            count=1,
            compress="deflate",
        )

        with rasterio.open(dst_path, "w", **profile) as dst:
            dst.write(out, 1)
```

Notes:

- This code does not decide whether sum or mean is scientifically correct.
- A block with no valid source cells becomes nodata.
- A block with partial coverage is summarized over valid cells only. If that is not acceptable, add a valid-count or coverage-threshold rule.
- For large rasters, use windows or chunked processing rather than loading a full band into memory.
- If dimensions are not divisible by the factor, explicitly choose whether to crop, pad, or create partial boundary cells, and document the resulting extent and coverage.

### Reprojecting to a defined target grid

For differing CRS or non-aligned grids, define the target CRS, transform, width, and height. Use `rasterio.warp.reproject` or higher-level libraries such as `rioxarray` with the target grid specified.

Conceptual example:

```python
from rasterio.warp import reproject, Resampling

reproject(
    source=source_array,
    destination=destination_array,
    src_transform=src_transform,
    src_crs=src_crs,
    dst_transform=target_transform,
    dst_crs=target_crs,
    resampling=Resampling.average,
    src_nodata=src_nodata,
    dst_nodata=dst_nodata,
)
```

Important qualifications:

- `Resampling.average` can be useful for continuous downsampling, but it is not a universal area-conservation guarantee.
- Bilinear and cubic methods interpolate values and are generally unsuitable for categorical data or conserved totals.
- Nearest-neighbor resampling is often suitable for class codes but does not summarize all source cells contributing to a larger target cell.
- For totals, ordinary interpolation or averaging can change totals. Use aligned sums, area-overlap weighting, or another method designed for the quantity.
- For precise zonal or area-weighted summaries, consider `exactextract`, `rasterstats`, or a custom overlap-weighted method. Verify whether fractional cell coverage and pixel area are handled as required.

### Categorical mode aggregation

For categorical rasters, do not calculate arithmetic means of class codes. Use a mode/majority rule over valid source cells. Define a deterministic tie policy, for example:

- Lowest class code wins.
- A designated priority class wins.
- Ties become a separate “mixed” category.
- Ties are marked nodata.

Record this policy because different tie rules can produce different outputs.

### Zonal summaries

For summaries by polygons:

- Use an appropriate CRS and define whether polygon boundaries include all touched cells or only cell centers.
- Consider fractional pixel coverage for boundary-sensitive or small polygons.
- Specify how nodata and partial coverage affect the statistic.
- Keep the chosen rasterization or extraction rule consistent across datasets.

The sum of zonal results need not equal the raster-wide sum if zones overlap, omit area, or use different boundary rules.

## Reconciliation methods

### Compare before adjusting

Once two datasets are on a common grid and have compatible units and support, calculate a residual:

\[
D_i = A_i - B_i
\]

Also inspect relative differences where denominators are meaningful:

\[
D^{rel}_i = \frac{A_i - B_i}{B_i}
\]

Avoid interpreting relative differences where \(B_i\) is zero or near zero. Report absolute residuals, valid comparison area, and any excluded cells.

### Common reconciliation strategies

#### Leave values unchanged and report differences

Use this when sources are independent estimates or when there is no defensible rule for choosing a preferred value. Report totals, residual summaries, and spatial patterns.

#### Apply a documented global scale factor

If a raster contains allocations that should sum to a known total, a global factor may be appropriate:

\[
s = \frac{T_{\text{known}}}{\sum_i x_i},
\qquad
x'_i = s x_i
\]

Use only when proportional scaling is justified. Check for zero or negative totals, incompatible coverage, and whether all cells should be scaled uniformly.

#### Reconcile within zones

When authoritative totals are available by zone, scale or allocate values within each zone. Check that:

- Each zone has valid source coverage.
- The source total is positive where scaling is required.
- Zone boundaries and raster support are consistent.
- The final zone totals equal their constraints within a stated tolerance.

Zones with a zero source total but a positive constraint require an explicit allocation rule; simple scaling cannot solve that case.

#### Allocate differences or constrained totals

Use weighted or dasymetric allocation when additional evidence supports where values belong, such as land use, buildings, or population distribution. State the allocation weights, constraints, and any zero-weight fallback. Do not treat an allocation model as new observed data.

### Reconciliation diagnostics

For each reconciliation, report:

- Input and output totals over a clearly defined valid footprint.
- Residual totals and spatial residual summaries.
- Adjustments applied and their rationale.
- Cells or zones with missing values, zero denominators, or exceptional behavior.
- Whether constraints were met and the numerical tolerance used.

## Verification and quality control

### Spatial checks

Confirm that:

- Output CRS, transform, dimensions, and bounds match the target specification.
- The target grid is aligned as intended.
- Pixel size and orientation are correct.
- Output masks and nodata values are sensible.
- No unintended crop, shift, rotation, or extent change occurred.

### Numerical checks

For a sum aggregation of complete, aligned cells with no exclusions:

\[
\sum \text{output} \approx \sum \text{input}
\]

The totals should match within floating-point tolerance. If they do not, investigate nodata handling, dropped boundary cells, data-type overflow, scale factors, and grid alignment.

For means:

- Verify each output value is based on the intended valid cells or weights.
- Check that results lie within the valid source range for a simple arithmetic mean.
- Compare valid counts or coverage per output cell.

For categorical outputs:

- Confirm all output codes belong to the expected class set.
- Verify the documented tie rule.
- Compare category counts or areas before and after aggregation where appropriate.

For reconciliation:

- Calculate residuals after the adjustment.
- Confirm required totals or zone constraints.
- Report cells or zones where the constraints could not be met.
- Check that the adjustment did not create impossible values, such as negative counts or proportions outside \([0,1]\).

### Visual checks

Inspect maps of:

- Source and output rasters.
- Valid-data and coverage masks.
- Difference or residual rasters.
- Relative differences, where defined.
- Reconciliation adjustment factors.

Look for edge artifacts, striping, shifts, unexpected holes, block patterns, and values concentrated at boundaries. Visual checks complement—but do not replace—numerical checks.

### Reproducibility checks

Record:

- Input filenames and, where practical, checksums or source versions.
- Software and library versions.
- Target-grid specification.
- Methods, nodata rules, thresholds, and tie policies.
- Processing parameters and validation results.

## Common errors and their remedies

- **Summing a rate or density:** Sum totals or numerators and denominators separately, then recompute the rate.
- **Averaging counts:** Use sums when each cell holds a total and the target represents the combined area.
- **Treating nodata as zero:** Use masks and decide explicitly how missing coverage affects the output.
- **Using nearest neighbor for continuous downsampling:** Select a method consistent with the variable and aggregation goal.
- **Using bilinear or cubic resampling for category codes:** Use nearest or a categorical summary such as mode.
- **Assuming matching CRS means aligned grids:** Compare transforms, dimensions, bounds, and pixel origins.
- **Ignoring geographic cell-area variation:** Use area-aware weights or an appropriate projected CRS.
- **Silently cropping incomplete blocks:** Reject, document, or explicitly handle partial edge cells.
- **Ignoring integer overflow or truncation:** Use a suitable output data type and verify ranges.
- **Comparing different units, periods, or definitions:** Normalize only with a documented and justified conversion.
- **Forcing totals to match without an allocation rationale:** Preserve unadjusted data and report the discrepancy, or document a defensible constraint method.
- **Comparing zones with inconsistent boundary rules:** Apply and report a consistent rasterization or fractional-coverage policy.
- **Treating visualization as verification:** Confirm spatial metadata and numerical properties programmatically.

## Expected outcomes

A successful workflow produces:

- A raster or summary table on an explicitly defined spatial support.
- Values whose aggregation rule matches their meaning and units.
- Transparent treatment of nodata, partial coverage, and boundary cells.
- Reconciled values only where the adjustment is justified and documented.
- Validation evidence showing that spatial alignment, totals, constraints, and output ranges are correct.

If key properties of the data are unknown—especially whether values are totals, rates, densities, or categories—ask for clarification or preserve the data unchanged until the interpretation is established.