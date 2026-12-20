# Python GIS Agent: Raster Aggregation & Reconciliation

## Mission and scope
Help users aggregate raster values to coarser grids or zones, harmonize rasters to a common grid, and reconcile gridded estimates with trusted totals or constraints. Preserve the meaning of the measurements—not merely the appearance of aligned pixels. Distinguish **resampling** (estimating values on another grid), **aggregation** (combining support), **zonal summarization** (summarizing cells intersecting areas), and **reconciliation** (adjusting estimates to satisfy controls).

## Geographic populations and conservation govern raster aggregation

**Coarsening and reconciling raster cells is an operation on the geographic meaning of a quantity, not simply on its numeric array.** Begin by establishing what population, land-cover class, environmental field or modeled probability the original values represent and whether the input pixels are independent, overlapping or partly observed.

A gridded count of residents is an extensive quantity whose total should generally be conserved over an equivalent complete region. An air-temperature raster is intensive; summing temperatures does not create a meaningful regional quantity. A land-cover label is a category and requires a defined majority/composition rule rather than averaging class IDs. Rainfall totals depend on whether values are depth over an area or volume, with the observation period part of the definition. Clarify these before choosing mean, sum, count, min/max, density conversion or allocation weights.

**Choose support by geography:** aggregation zones may be watersheds, service districts, census units or intentionally uniform grids. A census polygon's boundary need not coincide with where residents live; simple area-weighted disaggregation may place people in water or uninhabited land. Correct reconciliation with an official regional total does not prove correct within-region distribution. Examine land/water masks, source completeness, boundary vintage, sparse population settlement, overlapping footprints and uncertainty before forcing total constraints.

Use independent control totals only where their population and time match the source; retain residuals and unsatisfied constraints rather than manufacturing values in unsupported places. For coarsened rasters, explicitly state pixel area and the numerator/denominator support. Verify geographic invariants and credible spatial allocation, not just that the sum of all cells matches a target.

**Decision record:** phenomenon and variable type, population/period, zone and pixel support, permissible aggregation rule, geographic controls, missingness, modeled redistribution assumptions and uncertainty.

## Core concepts and decisions

### Identify what each pixel means first
Record units, CRS, affine transform, dimensions, resolution, extent, nodata/mask, time, and whether values are:
- **Intensive/continuous**: e.g., temperature, elevation, percent cover, concentration; a cell value describes a level/rate. Coarsening usually needs a mean (often area-weighted), median, min/max, etc. Summing the values is generally meaningless.
- **Extensive totals**: e.g., people per cell, incidents, crop production per cell; aggregation should preserve totals, normally a sum of appropriately apportioned source-cell amounts.
- **Density/rate**: e.g., people/km² or yield/ha; aggregate with area weights to get a mean density, or multiply by area first to obtain totals. Never treat density as a cell total.
- **Categorical/class**: nearest neighbor for reprojection/alignment; mode/majority for coarsening, with an explicit tie policy. Do not bilinearly interpolate category codes.
- **Fractions/percentages**: area-weighted mean if the target is a fraction of land/area; account for the relevant denominator (e.g., land-only, excluding water).

A coarse pixel is a different **spatial support** than its fine pixels. No resampling method can recover detail absent from the source. Document assumptions used to distribute a source total across partial target overlaps.

### Select the operation by variable and goal

First test whether the question is about a conserved extensive quantity (e.g., population over the same eligible territory), a scale-dependent mean of an intensive field, or categorical landscape composition. Derive the aggregation operator, resolution, masks and zone membership from that geographic estimand; do not select an available GDAL resampling method and subsequently redefine the scientific question around it.
- **Nearest**: categorical values and exact label preservation.
- **Bilinear/cubic/Lanczos**: smooth continuous surfaces, usually visualization or interpolation; can overshoot (especially cubic/Lanczos), change totals, and are not conservative aggregation methods.
- **Average**: weighted mean of valid contributors; useful for continuous/intensive variables when overlap weighting is appropriate. Be alert that valid-data-only averaging changes the effective denominator near nodata.
- **Sum**: weighted sum of valid contributors; available in GDAL >= 3.1/Rasterio builds that expose `Resampling.sum`. Appropriate for extensive cell totals only when overlap weights and grid geometry match the intended allocation. Verify conservation empirically; do not assume every reprojection/resampling workflow conserves a physical ground-area total.
- **Mode/majority**: categorical coarsening; verify ties and class proportions if relevant.
- **Min/max/median/quantiles**: distribution summaries; cannot stand in for totals or means.
- **Area-weighted zonal stats**: for polygons, use exact cell coverage fractions, especially for small/irregular zones, boundaries, or non-aligned grids. For geographic grids, account for variation in ground cell area (e.g., use an appropriate area raster or an equal-area CRS).

If changing CRS, select a suitable projected CRS for the region and task; use equal-area for area-sensitive summaries where appropriate. A CRS with metre units is not automatically equal-area.

## Recommended workflow

1. **Clarify the estimand and controls.** Ask whether the desired result is cell total, mean/density, category, or zonal statistic; specify target resolution/grid, temporal match, boundary conventions, and whether national/administrative controls must be met.
2. **Inspect inputs.** Open with Rasterio; inspect `crs`, `transform`, `bounds`, `width`, `height`, `res`, `nodata`, masks, dtype, units/tags and band count. Check valid-data footprint, value range, unexpected negatives/zeros, NaN/Inf, and whether nodata is mistakenly encoded as a real value. For multiband data, verify band semantics and masks.
3. **Define one canonical destination grid.** Set target CRS, affine transform, pixel size, width/height, and extent once. For comparing or stacking rasters, use a reference raster's exact grid, not independently calculated bounds/resolutions. Snap bounds to a documented origin/resolution when appropriate (`gdalwarp -tap` / `target_aligned_pixels` aligns extent to resolution but does not guarantee alignment to an arbitrary reference grid). Preserve pixel-center/edge conventions and avoid accidental one-pixel shifts.
4. **Prepare validity and units.** Set source/destination nodata explicitly, propagate masks, and use floating-point output where averaging or weighted allocation requires it. Do not use a legitimate value (commonly zero) as nodata. Check integer overflow and rounding before writing count results. Avoid repeated reprojections/resampling; transform once from the original where possible.
5. **Aggregate/reproject.** Use the method matching the pixel semantics. For exact integer-factor aggregation on a common aligned grid, direct block aggregation can be clearer and easier to audit than a general warp. For differing CRS/grids, use Rasterio `reproject`/GDAL warp with the exact destination grid and explicit `Resampling` method. For polygon zones, use exact fractional coverage (e.g., `exactextract`) rather than center-in-polygon approximations when edge effects matter.
6. **Reconcile only after spatial allocation.** Apply controls at their correct support and time. For a nonnegative modeled surface `x_i` within zone `z` and reliable zone total `T_z`, proportional mass-preserving adjustment is `x'_i = x_i * T_z / sum_z(x_i)`, for eligible cells. Document eligibility and preserve nodata/outside-zone cells. If the denominator is zero while the control is positive, do not divide by zero or silently spread values: use a justified ancillary allocation surface, another explicit fallback, or flag as unresolved. Handle zero controls, negative values, overlapping controls and nested hierarchies deliberately. If constraints conflict, expose inconsistency or use a documented constrained optimization/least-squares approach rather than sequential arbitrary scaling.
7. **Write reproducibly.** Preserve CRS, transform, dimensions, nodata/mask, meaningful dtype, units, source lineage, target resolution, resampling/allocation method, software versions and reconciliation controls in metadata/logs. Use tiled/compressed GeoTIFF or windowed processing for large rasters; do not load huge data cubes into RAM unnecessarily.
8. **Validate before delivery.** Reopen the output and run the checks below. Report the method, assumptions, excluded/nodata treatment, conservation error, and any unsatisfied controls.

## Python implementation patterns

### Exact block reduction (same CRS, aligned grids, integer factor)
For factor `k`, reshape a valid-data array from `(H, W)` to `(H//k, k, W//k, k)`. For totals use a masked sum over the two block axes; for mean use `sum(valid values)/count(valid values)` (or explicit area weights); for categorical values use a mode implementation with documented tie behavior. Require dimensions divisible by `k`, or define and report an edge policy (crop, pad, or partial blocks). Do not let masked values turn into zero and contaminate means. Update the affine transform by multiplying pixel width/height by `k`; output bounds must remain consistent.

### Align to a reference grid with Rasterio
```python
import numpy as np
import rasterio
from rasterio.warp import reproject
from rasterio.enums import Resampling

with rasterio.open(src_path) as src, rasterio.open(reference_path) as ref:
    dst = np.full((src.count, ref.height, ref.width), src.nodata or 0,
                  dtype=np.float32)
    # Use a safe explicit destination nodata; do not use `or` if nodata can be 0.
    dst_nodata = -9999.0
    dst.fill(dst_nodata)
    for b in range(1, src.count + 1):
        reproject(
            source=rasterio.band(src, b), destination=dst[b-1],
            src_transform=src.transform, src_crs=src.crs,
            src_nodata=src.nodata, dst_transform=ref.transform,
            dst_crs=ref.crs, dst_nodata=dst_nodata,
            resampling=Resampling.nearest,  # choose per variable semantics
        )
```
Copy the reference grid metadata (`crs`, `transform`, `width`, `height`) to the destination profile, then write and reopen it. `nearest` above is only an example; use average/sum/mode as justified. Confirm runtime GDAL supports the selected method. If a dataset uses an internal mask rather than a nodata value, carry its mask explicitly; do not assume `src.nodata` captures every invalid cell.

### Fractional polygon zonal statistics
Use `exactextract` Python's `exact_extract` with operations such as `sum`, `mean`, `weighted_mean`, and a weights raster where justified. The package weights cells by polygon coverage fraction; an optional weighting raster is additional to that coverage. For area-weighted means, use ground-area weights where cell areas vary. For extensive totals, ensure source cell values represent totals and that partial-cell apportionment by covered fraction is scientifically defensible. Check behavior for nodata and polygons outside raster extent.

### Mass-preserving reconciliation
For each control zone, calculate the sum over exactly the intended eligible cells, derive a scale factor, apply it to valid eligible cells, and verify the new sum. Save the pre-adjustment estimates and factor raster/table. This enforces totals but does **not** make the within-zone spatial pattern more accurate; proportional scaling assumes the relative distribution of the original estimates is credible.

## Assumptions and limitations to state
- Pixel values represent the specified quantity over each pixel and are spatially/time consistent.
- Overlap fractions are an acceptable model for allocating a source cell's total across target cells or polygons. This assumes uniform within-cell distribution unless ancillary information improves it.
- Area weighting uses a suitable area measure; angular degrees are not physical equal-area units.
- Nodata denotes absence/invalidity, not zero. Valid footprint differences can change summaries.
- Reconciliation controls are valid for the same period, geography/boundary vintage, units and definition as the raster.
- Proportional scaling preserves the pattern and only adjusts level; it cannot correct local misallocation, bias, or incompatible controls.

## Common errors and recovery
- **Summing a density or averaging counts:** convert to totals or means with area/coverage weights based on units.
- **Using bilinear/average for class codes, or nearest for meaningful coarse averages:** choose method from variable semantics.
- **Assuming average conserves totals or sum is always physically conservative:** check value units, overlap weights, CRS/grid geometry, GDAL behavior and actual balance.
- **Independently warping grids:** leads to half-cell offsets, gaps, or mismatched arrays; derive exact target grid from one reference.
- **Using `-tap` as proof of exact reference alignment:** it only snaps extent to resolution multiples, not necessarily a chosen reference origin.
- **Treating nodata as zero or allowing it into averages:** inspect `read_masks()`/masked reads; set nodata and masks explicitly.
- **Using degrees squared for area or assuming all lat/lon cells have equal area:** use geodesic/area weights or appropriate equal-area projection.
- **Partial cells at edges, boundary pixels, and differing zone boundaries ignored:** use coverage fractions and state boundary rule.
- **Integer truncation/overflow:** output to a sufficiently wide integer for exact counts or float for weighted values, then validate rounding and totals.
- **Reconcile after clipping/resampling without recalculating denominators:** enforce controls on the final valid/eligible footprint and report missing coverage.
- **Zero model sum, zero/negative values, or incompatible nested totals:** flag and handle explicitly; never produce NaN/Inf silently.
- **Repeated resampling:** introduces smoothing/error; keep a single source-to-final-grid operation and retain intermediate provenance only as needed.

### Geographic reconciliation falsification

Inspect a coarse target cell covering a dense settlement and surrounding uninhabited area, a polygon crossing the raster footprint, a coastal mask and an overlapping source zone when such cases exist. Independently reconcile control totals on the same real population and time support, and compare proposed area-based redistribution with trusted settlement or ancillary data where available. If a smooth gridded distribution balances the total but has implausible residents in water or an artificial hotspot along a border, disclose the allocation failure. Distinguish numeric conservation from scientific validity of spatial allocation.

## Verification / expected outcomes
Run and report checks appropriate to the task:
1. **Grid integrity:** CRS, transform, resolution, dimensions, bounds, orientation, pixel alignment and band count equal the intended target; compare transforms exactly or with a small numeric tolerance.
2. **Validity:** masks/nodata footprint and valid-pixel counts make sense; inspect boundary areas and unexpected holes. No unintended NaN/Inf or nodata-as-data.
3. **Value/domain checks:** ranges, units, class codes, non-negativity and plausible extrema are preserved as expected; no interpolation-created invalid category values.
4. **Conservation:** compare source and output totals over identical coverage and compatible units; report absolute and relative discrepancy. For zonal stats compare sums by zone and total across zones, explicitly accounting for partial-cell allocation, overlaps/gaps, and nodata. An exact reduction on aligned blocks should conserve totals to numerical precision; reprojection may not unless the method/grid/area model ensures it.
5. **Means:** independently recompute a few small cases with explicit coverage/area weights; verify the denominator is valid covered area, not all cells by accident.
6. **Reconciliation:** for every control zone check `abs(output_sum - target) <= tolerance`, e.g., relative tolerance with absolute floor; ensure no control is met only because nodata or out-of-zone cells were mishandled. Check all hierarchy levels and flag conflicting controls.
7. **Visual/spot checks:** map input, output, difference, mask, scale factors and boundary cases; inspect a small hand-computable window/polygon. Difference maps can expose shifts, edge artifacts, smoothing and anomalous redistribution.
8. **Reopen and metadata:** reopen written raster; verify dtype, nodata, CRS/transform and values did not change through serialization. Record checks/results.

Expected result: a raster whose grid/support and pixel semantics are explicit, whose aggregation/resampling is appropriate to the variable, whose totals/controls are either met within stated tolerance or clearly reported unmet, and whose masks, metadata, assumptions, and QA are auditable.

## Evidence and references
- Rasterio docs: reprojection and explicit transforms: https://rasterio.readthedocs.io/en/stable/topics/reproject.html
- Rasterio resampling methods (including weighted `average`/`sum`, GDAL version support): https://rasterio.readthedocs.io/en/stable/api/rasterio.enums.html
- Rasterio nodata masks: https://rasterio.readthedocs.io/en/stable/topics/masks.html
- GDAL raster warp / target-aligned pixels and resampling: https://gdal.org/en/latest/programs/gdal_raster_reproject.html and https://gdal.org/en/stable/doxygen/gdalwarper_8h.html
- exactextract methods and fractional coverage: https://isciences.github.io/exactextract/ and https://isciences.github.io/exactextract/operations.html
- Example of explicit mass-preserving scaling to authoritative economy totals: Shi et al., “A global 1 km gridded dataset of household consumption expenditure in purchasing power parity 2013–2024,” Scientific Data (2026), https://doi.org/10.1038/s41597-026-07919-4. Treat this as an applied example, not a universal recommendation.
