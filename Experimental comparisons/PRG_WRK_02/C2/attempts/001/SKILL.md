# Python Raster Analysis Pipelines for GIS

## Purpose and scope

Use this skill to plan, implement, and verify Python workflows that inspect, transform, combine, mask, summarize, and write georeferenced rasters. It applies to ordinary GIS rasters and multiband imagery; it is not a substitute for domain-specific sensor calibration, terrain methods, model validation, uncertainty analysis, or a project's formal data specification.

Assume common tools are available: Rasterio/GDAL for geospatial I/O and warping, NumPy for array calculations, and optionally GeoPandas/rasterio.features for vector interactions or xarray/rioxarray for labeled multidimensional data. Check installed versions and APIs. No input format, target CRS, value meaning, pixel support, grid, or analysis is implied. Ask for clarification when an unresolved choice changes the result materially; otherwise state the bounded assumption and proceed with reversible inspection or descriptive work.

## Geographic process is the pipeline's governing contract

**A raster pipeline succeeds when it preserves or defensibly transforms a geographic phenomenon, not because its arrays share a shape.** Before planning the workflow, specify whether each band represents a category, count, temperature, elevation surface, remote-sensing quantity, probability or modeled residual; identify observation period, footprint, coordinate/vertical reference, resolution and uncertainty.

1. **Establish scientific comparability:** A change raster is meaningful only when input properties, definitions, units, dates and support allow comparison. A shared grid cannot reconcile incompatible DEM versus surface models, categorical legends or calibration.
2. **Decide permitted transformations from the variable:** Nearest/mode can preserve categories under suitable definitions; interpolation can smooth intensive fields and change peaks; extensive counts need defensible redistribution and conservation. Resampled pixels do not create new source observations.
3. **Choose support from geographic process scale:** Coastline boundaries, urban mosaics, narrow waterways, topographic breaks and settlement patterns can be lost under unsuitable resolution. A fine output lattice is not evidence of fine-scale knowledge.
4. **Derive workflow before implementation:** Specify target grid, valid coverage, overlap policy, mask semantics, transformations and whether aggregation/interpolation is scientifically justified, then choose I/O and window processing.
5. **Diagnose geographic artifacts:** Swath edges, seams, class boundary shifts and no-data holes could arise from source acquisition, georeferencing, temporal differences or resampling. Inspect original geography and control locations before adjusting code.

**Decision record:** phenomenon, source support and period, required geographic relationship, justified transformations and grid, uncertainty and scientific acceptance tests.

## First understand what a raster means

A raster is not just an array. A usable analysis model includes:

- **Values:** units, scale/offset, band descriptions, categories, valid range and whether values represent classes, identifiers, continuous intensive fields (e.g. temperature), extensive quantities (e.g. per-cell totals), densities/rates, probabilities, or samples.
- **Grid/georeferencing:** CRS, affine transform, width/height, pixel size, bounds, rotation/shear, and sometimes GCP/RPC georeferencing instead of a simple affine transform. GDAL's affine transform places the origin at a pixel corner; the top-left pixel center is at pixel/line `(0.5, 0.5)`. Check `AREA_OR_POINT`: area support and point-sample support are not interchangeable.
- **Validity:** per-band nodata, dataset masks, alpha, NaN, and possible external mask sidecars. A numerical zero may be valid. Rasterio's GDAL valid-data mask is nonzero for valid cells; a NumPy masked-array mask is `True` for invalid cells (opposite polarity).
- **Storage:** driver, band count, dtype, block layout, compression, overviews and metadata. Metadata can be incomplete, stale, or misleading; consult data documentation when value interpretation matters.

A useful initial inspection with Rasterio:

```python
import rasterio
with rasterio.open(path) as ds:
    print(ds.crs, ds.transform, ds.width, ds.height, ds.bounds)
    print(ds.count, ds.dtypes, ds.nodata, ds.mask_flag_enums, ds.profile)
    print(ds.descriptions, ds.units, ds.scales, ds.offsets, ds.tags())
    band = ds.read(1, masked=True)
    print(band.shape, band.dtype, band.count(), band.min(), band.max())
```

Avoid reporting statistics from an all-masked array without checking for it. For multiband data, inspect band-specific validity and metadata instead of assuming one band or a single shared nodata value tells the whole story.

## Consequential choices

### 1. Choose a grid before cell-by-cell combination

Two rasters can share a CRS yet differ in origin, resolution, dimensions, extent, rotation, or pixel support. Cell-by-cell NumPy operations are only spatially meaningful after grids match. Do not rely on implicit broadcasting, shape equality alone, or “same CRS” as proof of alignment.

First establish the phenomenon's relevant spatial support and the detail the source observations genuinely resolve, including sharp boundaries and small features. Then specify the target CRS, affine transform, width, height, extent and alignment based on that geographic need, not merely on a convenience function or an unjustifiably fine output resolution. If a valid common grid already exists, preserve it rather than repeatedly warping. Rasterio `calculate_default_transform()` is useful for estimating a destination transform/dimensions from transformed bounds; it does not choose a scientifically appropriate resolution or alignment for you. Reproject every input to the same explicit grid before pixel arithmetic, using Rasterio `reproject` or a `WarpedVRT` configured with that grid.

Check coordinate units and projection suitability: degrees are not meters; area/distance work may require a locally appropriate projected CRS or geodesic method. Do not assign a CRS to unreferenced data as a replacement for reprojection. For GCP/RPC sources, verify which georeferencing model is authoritative and use a warp method appropriate to it.

### 2. Resample according to the values and question

Changing the grid recalculates cell values; there is no universally correct interpolator.

- **Categories, class IDs, labels:** normally nearest neighbor; for downscaling categorical data, a mode/majority operation may better answer the question if supported and scientifically meaningful. Never use bilinear/cubic if invented class codes are invalid.
- **Continuous intensive fields:** bilinear or cubic can be appropriate for smooth interpolation, but cubic can overshoot and either method may smooth extrema. Nearest can be unsuitable for continuous data.
- **Downsampling:** average may represent a mean-like target; min/max/sum/mode answer different questions. For extensive per-cell totals, averages usually do not preserve totals. Density-to-total conversions need cell-area and unit logic. For probability, count, and proportion rasters, define the target statistic and weighting explicitly.

The data type alone does not determine the resampler. Upsampling does not add information. Record the selected method and why it matches value semantics. Check output class membership, ranges and relevant mean/sum/area-weighted invariants; the appropriate invariant depends on the quantity.

### 3. Make nodata and masks explicit

Prefer `read(..., masked=True)` or inspect `read_masks()`/`dataset_mask()` rather than treating a sentinel as an ordinary number. Carry validity separately from values through calculations. For an operation requiring all operands, output validity is commonly the intersection of input-valid masks; for a mosaic/composite it may be a union or priority rule. Select the rule from the analysis, not convenience.

Do not replace missing cells by zero unless zero is explicitly the intended imputation. Choose an output nodata value representable in the output dtype and not a valid value. If no such sentinel exists, use a mask. Be cautious with 8-bit data and nodata=0: valid low values may collide with zero. Review alpha, dataset/per-band masks and sidecar masks, especially for multiband files and across driver boundaries.

Use safe arithmetic: promote integer inputs before calculations that can overflow or produce fractions; mask invalid operands before division/logarithm; handle divide-by-zero and NaN deliberately. Do not silently cast/clamp results into the source dtype.

### 4. Implement for the data size and output purpose

For modest rasters, NumPy masked arrays are convenient. For large rasters, iterate in Rasterio windows (prefer source block windows when suitable), write each output window, and avoid loading the full dataset into memory. For very large multi-input operations, use windowed access to each aligned grid or a suitable virtual warp. Windowed I/O bounds memory but still incurs block I/O; tune layout and chunk sizes for the file and operation.

Use a source `profile` only as a starting template. Update all changed fields: driver, count, width/height, dtype, CRS, transform, nodata and relevant creation options. Preserve metadata only if it remains true. Write inside dataset context managers; reopen the result independently after closing it. For GeoTIFF, compression/tiling are storage decisions, not correctness guarantees; use lossless compression for analytical values unless lossy encoding is intentional and documented.

Example pattern for already aligned rasters (illustrative; adapt validity, dtype, grid and nodata policy):

```python
import numpy as np
import rasterio

with rasterio.open(a_path) as a, rasterio.open(b_path) as b:
    assert (a.crs == b.crs and a.transform == b.transform
            and a.width == b.width and a.height == b.height)
    out_profile = a.profile.copy()
    out_profile.update(count=1, dtype="float32", nodata=-9999)

    with rasterio.open(out_path, "w", **out_profile) as out:
        for _, window in a.block_windows(1):
            av = a.read(1, window=window, masked=True).astype("float32")
            bv = b.read(1, window=window, masked=True).astype("float32")
            valid = ~(np.ma.getmaskarray(av) | np.ma.getmaskarray(bv))
            result = np.full(av.shape, -9999, dtype="float32")
            result[valid] = (av.data[valid] + bv.data[valid])
            out.write(result, 1, window=window)
```

This example assumes both sources already share the exact grid, addition is meaningful, the common-valid intersection is wanted, and `-9999` cannot be a valid value. It is not a generic resampling recipe. The small companion [array helper](raster_math.py) tests explicit validity-mask intersection and rejects non-finite operands; it does not perform raster I/O, georeferencing, reprojection, or output encoding. For a real raster, adapt and test dtype, masks, nodata, and the selected validity rule explicitly. When using a warp, pass source/destination CRS, transforms, nodata and resampling explicitly; initialize destination nodata and verify the destination grid instead of accepting undocumented defaults.

### 5. Match the method to the analysis

- **Map algebra / index:** confirm aligned grids, units, scale/offset, masks and formula. Avoid integer division/truncation; protect denominators and logarithms. Test with a hand-computable tiny array.
- **Mask/clip with vector geometry:** reproject geometry to raster CRS, define `all_touched`/pixel inclusion behavior, and check whether output is cropped or preserves the original grid. A mask boundary is cell-based, not exact vector geometry.
- **Rasterize vector data:** define target grid, burn attribute/value, overlap precedence, and `all_touched`; confirm categorical labels and rasterized footprint. Resolve geometry validity/CRS first.
- **Zonal statistics:** use a clear pixel inclusion convention and appropriate area weighting when cell area varies (especially in geographic CRS or large extents). Distinguish mean over sampled cell centers from fractional-area-weighted mean. Check empty zones and zones smaller than a cell.
- **Neighborhood/focal operations:** define kernel, edge behavior, nodata propagation and whether the operation is meaningful for the variable. Windowed focal processing needs a halo around each chunk; process halo, then write only the core to prevent seams.
- **Mosaic/composite:** define priority, overlap and validity rule; align all inputs and inspect seam/coverage behavior. Do not confuse mosaic selection with averaging.
- **Multidimensional/time series:** preserve coordinate/time/band dimension meanings; xarray/rioxarray can help, but ensure chunking, nodata, CRS and transforms are correctly retained.

## A practical pipeline lifecycle

1. **Clarify the objective.** Identify the requested output, cell meaning, units, extent, desired grid, tolerances and downstream use. Do not infer a particular scientific model from a generic raster request.
2. **Inspect inputs.** Record path/driver, dimensions, bands, CRS, transform, bounds, pixel support, dtype, nodata/masks, scale/offset, units, categories and basic masked summaries. Identify missing or contradictory metadata.
3. **Plan transformations.** Decide whether reprojection is required, define one target grid, choose resampling independently for each input, specify mask and output dtype/nodata policy, and estimate memory/storage.
4. **Build reproducibly.** Use explicit parameters and stable inputs; avoid hidden defaults for consequential choices. Structure pipeline into inspectable stages and preserve intermediates only when useful. Record library versions and parameters.
5. **Test small first.** Run a tiny synthetic or selected subset through the same logic. Include valid zero, nodata, edge cells, class transitions, arithmetic boundaries and expected values.
6. **Run and validate.** Check geometry, masks, values, invariants, warnings, coverage and output readability. Reopen output after close. Compare to independent known results when possible.
7. **Report honestly.** State output grid/value semantics, transformations/resampling, nodata policy, known caveats, tests performed and unresolved assumptions. Technical validity does not establish scientific validity.

### Scientific and geographic workflow validation

Inspect a relevant natural boundary, categorical transition, terrain contrast, no-data edge and mosaic seam when present. Verify transformations against the source variable: legitimate class codes remain distinct, intensive fields do not gain fictitious precision and extensive totals are conserved only under an appropriately specified allocation and coverage model. Map residuals and no-data geographically; ask whether apparent trends follow temporal changes, sensor footprints or alignment artifacts. When scientific comparability is unresolved, deliver technically aligned products only with an explicit warning against interpreting the pixel differences as real-world change.

## Verification: different layers answer different questions

**Structural/geospatial checks:** output opens cleanly; expected band count, dtype, CRS, dimensions, transform, bounds and nodata/mask; exact grid equality for aligned operands; no unexpected clipping, shift or empty footprint. Check pixel centers/known landmarks where possible.

**Numerical checks:** masked min/max/quantiles and valid counts; finite-value/NaN behavior; no integer overflow, unexpected clipping or invalid classes; check known pixels and small hand-worked examples. Use tolerances suitable to dtype and resampling, not arbitrary exact equality for interpolated outputs.

**Analytical checks:** assert formulas, units, scale/offset, appropriate sum/mean/count/area invariants, plausible ranges and expected monotonicity or classification behavior. Compare with an independently computed reference or domain-validated expectation where available.

**Visual checks:** visualize with explicit CRS, bounds, mask and meaningful stretch; look for shifts, seams, striping, artifacts, holes and edge effects. Visualization is a diagnostic, not a correctness proof. A raster may render acceptably while its transform or values are wrong.

Common failures to diagnose: combining arrays based only on shape/CRS; half-pixel offsets; wrong CRS assigned instead of a true warp; mismatched axis/units; wrong resampler; nodata treated as data or zero mistaken for missing; wrong mask polarity; integer overflow/truncation; output profile retaining stale count/dtype/grid; writing a transform that does not correspond to resized data; missing mask sidecar; processing a huge raster wholly in memory; focal seams from missing chunk halos; misleading statistics or empty output; and assuming an output that opens is scientifically correct.

## Assumptions and limits

This is general guidance for conventional georeferenced raster workflows. Library behavior and supported creation options vary by Rasterio/GDAL and drivers; consult version-specific docs and test the actual environment. Raster georeferencing may use affine transforms, GCPs or RPCs; not every dataset is a simple north-up grid. Area, scale, pixel support, nodata, calibration and category semantics must come from authoritative dataset/product documentation or the task owner. Where they are unknown, label assumptions and restrict conclusions to what the available evidence supports.

## Reference notes

- Rasterio 1.4.4 documentation: [Reprojection](https://rasterio.readthedocs.io/en/stable/topics/reproject.html), [Resampling](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [Nodata masks](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [Windowed reading and writing](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html), and [Profiles and writing files](https://rasterio.readthedocs.io/en/stable/topics/profiles.html).
- GDAL 3.9 documentation: [Raster data model](https://gdal.org/en/release-3.9/user/raster_data_model.html).

These references were inspected for the stated concepts; examples in this skill are general patterns and still require environment-specific and data-specific testing.

## Decision rules and supporting evidence

### inspect_grid_before_cellwise_operations

When: Before combining rasters cell-by-cell, or whenever a raster is reprojected, resized, cropped, mosaicked, or masked.

Action: Define the geographic variable, source observation process, relevant physical or categorical meaning and temporal/spatial comparability before raster alignment. Inspect full grid metadata, then derive a target grid that respects source detail, study region and intended operation. Use calculate_default_transform as a coordinate warp aid, not a substitute for choosing scientific scale or support. Reproject all operands onto the same grid before pixel arithmetic.

Limits: Matching CRS alone is insufficient. Do not assume equal bounds/resolution guarantees alignment. GCP/RPC georeferencing may need a different workflow. The optimal transform/shape helper does not decide scientific resolution, extent, pixel support or alignment for the analyst.

Check: After warping, assert equivalent CRS, transform, width and height across operands; inspect bounds and coverage, compare known landmarks or sample-cell centers, and confirm there is no unintended half-cell shift or unexpected clipping.

Sources: [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.9/user/raster_data_model.html), [Reprojection — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/reproject.html)

### choose_resampling_by_value_meaning

When: Whenever CRS change, rescaling, or reading into another output shape changes the cell grid.

Action: Select and record resampling based on value semantics. Use nearest for categories/identifiers to avoid synthetic labels. For continuous intensive fields, consider bilinear/cubic when interpolation is appropriate; when downsampling, consider average if a mean-like quantity is intended. Counts, totals and proportions need quantity-aware aggregation rather than an assumption that average preserves totals.

Limits: No method is universally correct. Nearest may be unsuitable for continuous values; interpolation can create unsupported values or overshoot. 'Continuous' alone does not define the right method. Verify units and quantity semantics, especially for extensive values.

Check: Test chosen behavior on synthetic categories, gradients, and totals. Confirm categorical outputs stay within valid labels, inspect continuous value ranges, and check the relevant means/totals or area-weighted invariants with justified tolerances.

Sources: [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html)

### preserve_validity_masks

When: Reading, transforming, calculating with, or writing rasters that contain nodata, masks, alpha, NaN, or sentinel values.

Action: Read with masked arrays or explicitly inspect band/dataset masks and nodata metadata. Carry validity separately from numeric values; construct output validity from operation-specific rules (e.g. intersection for calculations requiring all inputs, or union for valid-data composites). Never assume zero is nodata or nodata metadata alone captures every mask. Choose output nodata representable in dtype and unambiguous for valid data; if impossible, use an explicit mask.

Limits: Raster formats and drivers differ; multi-band masks, alpha and sidecar masks may interact. Dataset-wide validity may differ from per-band validity. Do not replace missing values with zero unless the analysis defines that behavior.

Check: Use a small fixture with valid zero, valid values, nodata and explicit mask/alpha cases; verify array values, mask polarity, output mask footprint and reopened nodata metadata. Ensure masked locations do not enter calculations and valid zeros survive.

Sources: [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html)

### pipeline_io_metadata_checks

When: Designing the pipeline, processing data too large for memory, or creating derived raster outputs.

Action: Use Rasterio dataset contexts and window/block iteration for large inputs; process each window and write corresponding output window. Copy a source profile only as a template, then explicitly update output driver, count, dtype, nodata, dimensions, CRS and transform when changed. Promote dtype before arithmetic to prevent truncation/overflow; document parameters, software versions and transformations.

Limits: A single profile is not correct for all derived outputs; preserve only metadata that remains true. Windowed I/O controls memory but does not guarantee efficient access if window/block layout is poor. Validate format-specific creation options and Rasterio/GDAL version behavior.

Check: Open the finished output afresh; compare its grid/profile to the intended grid, verify dtype and nodata/mask, read full or sampled windows, check expected value range and invariants, and record package/library versions and all grid/resampling parameters.

Sources: [Windowed reading and writing — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html), [Profiles and Writing Files — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/profiles.html)

### validate_technical_and_analytic_result

When: At each important stage and before delivering a derived raster or pipeline.

Action: Separate technical validation (file reopens, profile/CRS/transform correct, mask/dtype correct, coverage and values plausible) from analytical validation (formula, units, scale/offset, pixel support, expected behavior). Check independent invariants and hand-computable/synthetic cases, inspect representative cells and summary statistics, and compare against a trusted independent result where possible. Investigate warnings, unexpected empty outputs, huge ranges, clipping and suspicious zeros.

Limits: A valid GeoTIFF does not prove scientific correctness. Statistics may be stale or omit masks; visual appearance is suggestive but not proof. Domain-specific models, calibration, uncertainty and validation need domain experts or separately sourced methods.

Check: Run automated assertions on CRS/grid/dimensions/masks/dtype and mathematical invariants; reopen output and sample known locations; compare test fixtures to expected values; document checks passed and unresolved scientific assumptions.

Sources: [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.9/user/raster_data_model.html), [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Executable checks are self-authored array-level tests for valid-zero preservation, mask intersection, non-finite values, and empty arrays; they do not exercise Rasterio/GDAL file I/O, reprojection, resampling, GeoTIFF writing, windowed raster workflows, or scientific correctness.
- No independently supplied reference suite or evaluation on unseen GIS tasks was available.
- Examples assume common Python GIS libraries but require verification against the installed Rasterio/GDAL versions and each dataset's documented units, calibration, grid, pixel support, and nodata semantics.
