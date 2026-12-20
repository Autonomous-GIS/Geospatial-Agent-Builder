# Python GIS Raster Analysis Verification

## Purpose and scope

Use this capability to verify whether raster inputs, processing assumptions, and outputs are spatially and numerically defensible. It applies to raster inspection, reprojection/resampling, map algebra, classification, zonal or neighborhood workflows, and output QA. It is verification guidance, not a substitute for domain validation, data provenance review, legal survey standards, or scientific model review. The task's contract and authoritative data documentation take precedence over generic defaults.

Assume Python and commonly used geospatial tools may be available, but do not assume Rasterio/GDAL versions, a particular file format, CRS, band meaning, operation, or complete metadata. The snippets below are patterns, not a universal pipeline; confirm installed APIs and version behavior. Rasterio is a convenient GDAL-backed interface; GDAL Python bindings may be needed for driver-specific inspection, while xarray/rioxarray can help with labeled multidimensional data. Do not switch stack without preserving grid, mask, and band semantics.

## Geographic validity precedes technical raster checks

**A raster can pass all metadata, grid, mask and arithmetic checks while misrepresenting the physical or social geography under study.** State the underlying phenomenon, its observation process and the scientific claim the output must support before designing verification.

For elevation, distinguish bare-earth terrain from building/vegetation surfaces, vertical datums and physically meaningful landforms. For land cover, confirm the class ontology, mixed-pixel support and reference season. For population or other extensive rasters, determine the eligible population, ground area and expected conservation. For temperature or concentration, use valid physical units, temporal windows and source coverage. A grid-aligned difference between two incompatible observations is not evidence of actual geographic change.

Derive checks from real-world relationships: known boundaries and control locations, source footprint changes, physical range and conservation, narrow features at resolution limits, plausible landscape transitions, and independent reference evidence where available. Keep structural and numerical correctness distinct from scientific comparability, thematic accuracy and representativeness. If a scientific premise is unsupported, report technical checks as passed but the geographic conclusion as unverified.

**Decision record:** process/variable, spatial and temporal support, source provenance, intended interpretation, geographic invariants, reference evidence, uncertainty and which conclusions each verification layer supports.

## Core verification model

A raster result is more than an array. Verify four coupled things:

1. **Values and meaning**: band identity, units, scale/offset, dtype, categorical versus continuous interpretation, and the mathematical operation.
2. **Validity**: which cells are real observations versus nodata, masked, NaN/Inf, or outside coverage, and how validity propagates.
3. **Grid/georeferencing**: CRS plus the mapping from pixel coordinates to ground coordinates, dimensions, cell vectors, origin, and extent.
4. **Processing contract**: required output grid, resampling, footprint, dtype, tolerances, edge treatment, and expected invariants.

A matching array shape, successful file open, matching histogram, or plausible map is not by itself proof of correctness.

## Decision guide

### 1. Inspect inputs before deciding what can be verified

Open each dataset and record at minimum: driver, dimensions, band count, per-band dtype, CRS, georeferencing model and transform, bounds, nodata values, masks, scales/offsets, units/descriptions/tags, and overview or color-table details when relevant. Inspect actual values with valid-cell counts, min/max/quantiles, unique values or a sample appropriate to file size. Check for NaN/Inf and integer extremes. Compare the metadata to the task specification and provider documentation rather than treating tags as automatically true.

CRS and pixel-to-ground transformation are separate. An affine transform is common, but GCP- or RPC-georeferenced sources need the corresponding model; do not assume an affine transform fully describes them. If units, band semantics, scale/offset, or CRS are missing or suspect, report what descriptive checks remain possible and exactly which interpretation is unresolved. Missing metadata does not automatically invalidate all descriptive analysis; it limits claims that rely on that metadata.

```python
import rasterio

with rasterio.open(path) as ds:
    print(ds.driver, ds.width, ds.height, ds.count)
    print(ds.crs, ds.transform, ds.bounds)
    print(ds.dtypes, ds.nodatavals, ds.scales, ds.offsets)
    print(ds.descriptions, ds.units, ds.tags())
    for band in range(1, ds.count + 1):
        a = ds.read(band, masked=True)
        valid = ~a.mask
        print(band, int(valid.sum()), int((~valid).sum()))
        if valid.any():
            print(float(a.min()), float(a.max()))
```

Be careful: ordinary `read()` returns stored samples, not necessarily physical values after applying scale/offset. Establish whether the analysis expects stored values or decoded values; apply documented scale/offset once, after masking, in an adequate calculation dtype. Check for both dataset and per-band metadata and for band-specific masks.

### 2. Decide whether grids are compatible before pixelwise operations

For cell-by-cell arithmetic, matching width/height is necessary but not sufficient. Compare CRS equivalence, dimensions, full affine coefficients (including rotation/shear where present), cell vectors, and origin/alignment. Compare bounds as a useful diagnostic, but bounds alone do not prove equal pixel registration. If spatial grids differ, either stop and explain why direct pixelwise comparison is invalid, or define a target CRS, transform, dimensions, extent and resolution from the task requirements and warp inputs to that grid.

Resampling changes values. Choose it from data semantics and analytical objective rather than convenience: nearest-neighbor commonly preserves categorical codes; bilinear/cubic may suit some continuous surfaces; average or another aggregation may suit some downsampling questions. These are choices, not universal rules. For class proportions, totals, extremes, probabilities, labels, and conservation-sensitive quantities, explicitly determine the quantity-preserving method. Record the chosen method, target grid, nodata behavior and why. Never silently resample simply to make arrays the same shape.

After reprojection, inspect the destination's CRS, transform, dimensions, extent and valid footprint. Test a known coordinate/pixel mapping; on small synthetic rasters, verify expected interpolation and boundaries. The original and warped values should not be expected to match exactly when interpolation occurred.

### 3. Handle masks and nodata as first-class data

Rasterio/GDAL valid-data masks use nonzero (typically 255) for valid cells; NumPy masked arrays invert that convention, with `True` meaning invalid. Keep the distinction explicit. A `.msk` mask can override nodata metadata in Rasterio. Nodata may be a numeric sentinel, a mask, NaN, alpha/coverage convention, or a combination. A sentinel value can also be a legitimate value: e.g. zero is valid unless the source/task semantics establish otherwise.

Read with `masked=True` or inspect band masks. For multi-input operations, define validity propagation explicitly (often intersection for operations requiring all operands, but unions or other rules can be right for mosaics or partial coverage). Do not assume all bands share the same mask. Treat NaN/Inf separately where relevant. For statistics and comparisons, report the number of valid cells and compare only corresponding valid cells unless the specification says otherwise. Check the output mask as well as output values; avoid writing an ambiguous nodata sentinel that collides with valid data.

### 4. Verify operation semantics, numeric behavior, and units

Translate the request into an explicit rule before judging output. State input bands, equations, operand order, scale/offset, units, thresholds, classification code mapping, validity rules, dtype, rounding/casting, overflow expectations, and neighborhood/edge behavior. Confirm that units are compatible (for example, do not add values in incompatible units without conversion). Promote narrow integer inputs before arithmetic where overflow is possible; validate representable output range before casting. For floating outputs, choose tolerances based on algorithm, dtype and accumulated error rather than a universal fixed epsilon.

For simple map algebra, make tiny hand-checkable arrays and calculate expected results independently. Include valid zero, negative values if permitted, nodata in each operand, threshold equality, dtype boundaries, and NaN/Inf when relevant. For focal filters, terrain derivatives, interpolation, or other neighborhood algorithms, verify window/kernel definition, edge handling, mask policy, units and cell size; a few center cells do not validate borders. For classifications, check code values and class counts/confusion against an independently derived sample; do not treat a color palette as the class definition.

### 5. Validate the written result independently

Close the writer and reopen the output. Check that it is readable; metadata matches the required output contract (CRS, transform, dimensions, bounds, band count/dtype, nodata/mask and units); and the valid footprint is expected. Validate values with more than one kind of check:

- Exact values at selected cells mapped by coordinates, not guessed row/column indices.
- Independent recomputation on a synthetic example, sampled windows or full valid arrays where feasible.
- Invariants and ranges (e.g. class domain, nonnegative quantity, expected monotonicity or conservation only when mathematically justified).
- Valid/invalid counts, summary statistics and spatial pattern comparisons on the same validity footprint.
- A map/overlay/difference image to find shifts, seams, holes and boundary artifacts. Visualization is supplemental, not a substitute for numerical checks.

Report what was actually checked, the comparison mask, tolerances, discrepancies, and unresolved requirements. Do not declare a pass based solely on plausible display, matching extrema, or successful file creation. For large rasters, use block/window iteration and aggregate counts/errors without loading everything; verify edge windows and at least a few coordinate-selected locations. Keep comparisons deterministic and record source/output versions and parameters for repeatability.

## Practical verification patterns

Rasterio windows support scalable inspection. For a full raster comparison on aligned grids, read both with masks, form the agreed joint-valid mask, and compute error metrics only there. Report valid-cell count alongside maximum/mean absolute error and, where meaningful, relative error; avoid relative error near zero. For exact integer/class output compare exact codes, not floating tolerances. For float outputs, record max absolute error, an appropriate quantile/RMSE and tolerance rationale. For a claimed reprojected output, compare against a fresh independent warp only when the same target grid and resampling semantics are specified; identical code paths are not independent validation.

A coordinate sample should use the dataset transform or appropriate geolocation model to map map coordinates to pixel indices, observe center-versus-corner convention, and check that the coordinate lies inside the raster. A plotted pixel array without CRS-correct extent can conceal shifts or inversion. When plotting, use correct extent, axis orientation, nodata transparency, and matching color scale for comparisons.

### Optional tested numerical helper

`raster_verify.py` contains `compare_valid_arrays(reference, output, valid, *, atol=0.0, rtol=0.0)` for already aligned in-memory arrays. It requires the caller to establish grid compatibility and provide an explicit joint-valid mask; it deliberately does not guess nodata, CRS, units, or resampling. It returns error metrics and a boolean tolerance result, or a small `{"error": ...}` object for incompatible shapes, empty validity, negative tolerance, or non-finite values marked valid. Its comparison tolerance is `abs(output-reference) <= atol + rtol*abs(reference)`. It uses NumPy and converts selected values to float64, so it is not an exact arithmetic oracle for all 64-bit integer values or a replacement for integer-code comparison. Do not pass unmasked nodata values as valid. Test cases live in `raster_verify_cases.json`; they are builder-authored examples, not independent GIS benchmark evidence.

### Geographic falsification examples

Inspect a land–water boundary, a high-gradient terrain feature, a changed source footprint, and a region with missing/uncertain observations as relevant. If a difference raster shows change exactly along tile seams, classification edges or mismatched vintages, trace source and transformation causes before declaring environmental change. Verify computational invariants only where scientifically appropriate: conservation for additive counts on equivalent coverage, domain correctness for classes, and physical plausibility for measured fields. Correct pixel arithmetic does not certify geographic inference.

## Common failure modes and expected diagnosis

- **Same shape assumed aligned** → compare transforms/CRS; identify half-cell shifts or different resolutions.
- **CRS copied or guessed** → verify metadata against source provenance; distinguish assigning a CRS from actually reprojecting coordinates.
- **Nodata treated as data or valid zero discarded** → inspect per-band masks and metadata; report mask precedence and counts.
- **Wrong resampler** → assess category/continuous semantics and analytical quantity; quantify class changes or smoothing.
- **Scaled integer interpreted as physical units, or scale applied twice** → inspect scales/offsets and source docs; check physical-value sample calculations.
- **Overflow/truncation/rounding** → inspect input/output dtype and range; recalculate in wider dtype and compare before casting.
- **Only min/max or image inspected** → test values and masks at representative spatial locations, plus independent invariants.
- **Nodata footprint changes after warp or crop** → compare valid-cell masks, coverage, edge treatment and target extent.
- **Neighborhood output differs at borders** → inspect padding, kernel, edge/mask behavior and pixel size; separately test interior and edge.

## Evidence and assumptions

This skill's implementation examples follow Rasterio's documented interfaces and concepts; check the installed Rasterio/GDAL version and driver behavior before relying on exact API or interpolation details. The cited Rasterio documentation establishes mask conventions, separation of CRS and georeferencing, and that resampling entails recalculating values without one universally correct interpolation. The additional decision checks (independent recomputation, error metrics, units, dtype, and task-contract review) are general verification practice; they do not prove domain-specific correctness. No independent benchmark or user-supplied validation cases were available in this build. Treat this as an evidence-informed verification guide, not an independently validated raster QA framework.

## Source notes

- Rasterio, **Georeferencing**: https://rasterio.readthedocs.io/en/stable/topics/georeferencing.html
- Rasterio 1.4.4, **Nodata Masks**: https://rasterio.readthedocs.io/en/stable/topics/masks.html
- Rasterio, **Resampling**: https://rasterio.readthedocs.io/en/latest/topics/resampling.html

## Decision rules and supporting evidence

### inspect-georef-separately

When: Before trusting values in a raster or comparing datasets, especially when CRS or alignment assumptions are implicit.

Action: Inspect CRS and georeferencing model separately from array dimensions; record transform, bounds, shape, band dtype, nodata/mask, units/tags, and band semantics. Confirm affine is actually applicable; investigate GCP/RPC georeferencing if present. Missing or ambiguous metadata becomes an explicit limitation, not an inferred value.

Limits: Metadata can be incorrect or incomplete; matching CRS alone does not establish identical grids, and no metadata inspection establishes provenance or physical units by itself.

Check: Reopen the source with Rasterio/GDAL and independently log CRS, transform or other georeferencing model, bounds, shape, bands, dtypes, nodata, masks and tags. Compare against the task specification and report unknown semantics.

Sources: [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/georeferencing.rst.txt), [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/georeferencing.rst.txt)

### grid-pixelwise-compatibility

When: Any pixelwise arithmetic, comparison, stacking, or cell-by-cell validation across rasters.

Action: Require compatible CRS, dimensions, pixel vectors, and pixel origin/alignment (full affine transforms or equivalent grid definition), not shape equality alone. If grids differ and the task requires a common grid, explicitly define target grid/extent/resolution and reproject/resample before computation; choose resampling from data semantics and state it.

Limits: There is no universally correct interpolation. Nearest usually preserves existing category codes, while continuous surfaces may call for bilinear/cubic; downsampling may call for an aggregation consistent with the desired quantity. Do not resample merely to silence a mismatch.

Check: Compare CRS and full affine coefficients, width/height, bounds and pixel centers; verify a known coordinate-to-row/column mapping. After warp, reopen destination and check declared CRS, transform, dimensions, extent, resampling choice, and expected values on a hand-checkable synthetic raster.

Sources: [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/georeferencing.rst.txt), [Resampling — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/resampling.html), [Resampling — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/resampling.html)

### honor-validity-mask

When: Reading, computing, summarizing, or comparing cells where nodata, dataset masks, NaN/Inf, alpha, or coverage conventions may occur.

Action: Use each band's authoritative mask and nodata metadata; distinguish GDAL valid-data mask (nonzero valid) from NumPy masked-array mask (True invalid). Exclude invalid cells from statistics and comparisons, combine operand-validity masks according to operation semantics, and keep valid zero distinct from missing where a mask permits it.

Limits: Nodata metadata and explicit masks may conflict; Rasterio may prioritize a .msk mask. Do not infer all-zero cells are missing or assume all bands share identical validity. Missing metadata or footprint rules require a stated assumption.

Check: Count valid and invalid cells per band using read_masks/read(masked=True); test sentinel values, mask edges, NaN/Inf and valid zero. Confirm comparison cell counts and intersection mask; check no nodata sentinel enters output statistics.

Sources: [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html)

### verify-cellwise-operation

When: The requested analysis performs pixelwise arithmetic, classification, scaling, thresholding, or neighborhood operations.

Action: Establish the real-world quantity, its geographic support, measurement process and legitimate physical/statistical relationships before verifying raster mathematics. Write the operation as explicit mathematical semantics before inspecting output: input band(s), scale/offset and units, validity propagation, calculation order, boundary behavior, dtype, rounding, and expected range. Recompute hand-checkable cells or an independent reference array; promote integer input to an adequate floating or wider type before arithmetic when needed, and only cast after validating range and rounding policy.

Limits: A numeric match alone does not establish correct units, scientific assumptions, or classification meaning. Neighborhood algorithms need their own kernel, edge, and mask policy; do not treat a cellwise check as sufficient.

Check: Use tiny arrays with known answers, include nodata/mask and boundary cases, compare independent calculations over valid cells, report absolute/relative error and dtype/range. Verify physical units and scale/offset against provider metadata or task contract.

Sources: [Resampling — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/resampling.html)

### independent-output-validation

When: After writing, transforming, or receiving a raster claimed to be an analysis result.

Action: Reopen the output independently, confirm readable structure and output grid/CRS, per-band dtype/nodata/mask, and compare footprint and values with expected requirements. Use multiple independent checks: exact cell checks, recomputation, invariant/range checks, valid-cell summaries and spatial plots; inspect processing history and compare against task contract. Report checks and tolerances explicitly.

Limits: A file reopening, matching histogram, or plausible visualization is insufficient alone. Comparisons must account for resampling, floating error and validity masks. A visually correct output may still carry wrong CRS, units or per-cell indexing.

Check: Open the written output through Rasterio/GDAL after closing writer; test metadata and valid footprint, compute independent numerical metrics and compare selected pixel values using coordinate transform. Make plots with correct extent/CRS only as a supplemental pattern check.

Sources: [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/georeferencing.rst.txt), [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independently supplied reference suite or unseen-task evaluation was available; helper tests are builder-authored and verify only the numerical array-comparison helper.
- Rasterio/GDAL behavior can vary by installed version and driver; check runtime versions and authoritative task/data documentation.
- The helper does not assess CRS, georeferencing, alignment, physical units, domain assumptions, or correct resampling; these require explicit task-specific validation.
