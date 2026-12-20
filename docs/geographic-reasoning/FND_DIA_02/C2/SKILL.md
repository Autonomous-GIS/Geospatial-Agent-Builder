# Python GIS Raster Overlay Analysis

## Purpose and scope

Use this skill to design, implement, check, and explain cellwise raster combinations in Python. It covers continuous arithmetic, Boolean criteria, categorical rules/reclassification, and weighted combinations; it does **not** assume every “overlay” is a weighted suitability model. The caller has supplied no particular data, domain, grid, weights, software version, or missing-data convention. Treat all of these as inputs to clarify or explicitly bounded assumptions—not as facts to invent. Ask a focused question when an unspecified choice changes the substantive answer; otherwise state the assumption and show its consequences.

Typical tools: Rasterio/GDAL for geospatial metadata, masks, warping, and I/O; NumPy for array algebra; optionally xarray/rioxarray for labeled multidimensional data. Check installed Rasterio/GDAL versions and API support. This guidance is not domain certification.

## Geographic process decides the raster overlay model

**Cellwise combinations are not geographic reasoning by themselves.** Two pixels can occupy the same lattice while describing incompatible real-world quantities, scales, dates or populations. Start with the phenomenon and intended scientific relationship before choosing arithmetic, Boolean rules or weighted suitability scores.

1. **Name the physical/social process and output:** A temperature difference across dates, land-cover transition, flood exposure, population-weighted accessibility and planning suitability each require a distinct meaning of combination.
2. **Check observation compatibility:** Distinguish extensive totals (population counts), intensive measured fields (temperature), categories (land cover), ordinal ratings and model probabilities. Dates, source footprints, calibration, class legends and spatial/temporal support must be comparable before cell-to-cell difference or overlay.
3. **Derive permitted operations:** Subtracting compatible temperatures can describe a change under stated temporal assumptions; subtracting category codes is meaningless. Summing population counts can be valid under compatible nonoverlapping universes; a weighted suitability score assumes criteria can compensate, which may violate hard hazards or regulations.
4. **Choose geographic target support:** CRS, resolution, origin and extent should protect the real spatial relationships and source precision. Resampling finer than the observation scale creates no new terrain, vegetation or population information.
5. **Treat missingness as geography:** A masked water body, clouded satellite cell or absent census estimate has different meaning from true zero. State how no-data and partial coverage propagate instead of forcing a seamless result.
6. **Test false spatial patterns:** Apparent transition belts may follow mismatched classification methods, raster edges, seasonality, misregistration or actual processes. Diagnose sources before interpreting output pixels.

**Decision record:** phenomenon, variables/units, temporal and spatial support, valid combination and its assumptions, grid choice, mask/coverage model, uncertainty and scientifically meaningful checks.

## 1. Decide what the overlay means

Before coding, express the rule for a cell in plain language and mathematics or a truth/rule table. “Overlay,” “combine,” and even “suitability” do not uniquely identify an operation.

- **Arithmetic:** e.g. difference, ratio, sum, or index. Check units, scale, sign, denominator-zero behavior, and dtype. A sum of unlike units is not meaningful just because arrays can be added.
- **Boolean/constraint:** thresholds and AND/OR logic, with explicit inclusive/exclusive boundaries and treatment of unknown cells. Keep Boolean validity separate from missingness; missing is not automatically false.
- **Categorical/rule-based:** use an explicit lookup or ordered rule table; state class priority and unknown/unmatched-code behavior. Do not interpolate category identifiers as numeric measurements.
- **Weighted linear combination:** only when criteria are on comparable, deliberately transformed scales and compensability is appropriate. Define direction (benefit/cost), ranges/normalization, weights, and whether/why weights sum to one. Do not invent domain weights. Weighted sum lets a high score on one criterion compensate for a low score on another; use hard constraints or rule tables instead if that is not intended.
- **Zonal/spatial summary:** if the question is about zones or neighborhoods rather than cellwise combination, choose that aggregation explicitly; do not confuse it with ordinary raster algebra.

Keep source values, any rescaled/reclassified layers, and final output conceptually distinct. Hand-calculate a few cells before running the full analysis, including thresholds and missing-value cases.

## 2. Establish one analysis grid

A raster is not just a 2-D array. Cell location is defined by CRS, affine/georeferencing transform, dimensions, extent, and pixel interpretation. Equal shapes do **not** imply that cells overlap geographically. A half-cell origin shift can make direct array arithmetic wrong while shapes match.

Choose a target grid deliberately: CRS, origin/alignment, resolution, width/height, extent (intersection, union, or specified AOI), and pixel support. Prefer a supplied authoritative grid if suitable; otherwise explain the objective behind the choice. For area/length or distance interpretations, use an appropriate projected CRS where necessary and check units/distortion. Do not change CRS metadata without transforming coordinates.

If every source's grid truly matches, use it directly. Otherwise reproject/resample each source to the *same exact* target grid. Rasterio's `warp.reproject` accepts explicit source and destination CRS/transforms; `calculate_default_transform` is useful to estimate a reprojection's extent/resolution, but independently estimated defaults are not a substitute for the shared analysis grid. A practical pattern is:

```python
# Sketch: inputs have ordinary affine georeferencing; target is an open Rasterio dataset.
# Explicitly allocate output with target.height/width and use target.crs/transform.
from rasterio.warp import reproject, Resampling
import numpy as np

dst = np.full((target.height, target.width), np.nan, dtype="float32")
reproject(
    source=rasterio.band(src, 1), destination=dst,
    src_transform=src.transform, src_crs=src.crs,
    dst_transform=target.transform, dst_crs=target.crs,
    src_nodata=src.nodata, dst_nodata=np.nan,
    resampling=Resampling.nearest,  # choose per source semantics; not a universal default
)
```

This sketch is not a complete mask-preservation policy for every dataset. A source may use a GDAL mask/alpha band rather than a numeric NoData sentinel; inspect `read_masks()`/`read(masked=True)` and pass/use the correct validity information during warping. For GCP/RPC/geolocation-array, rotated, or unusual inputs, supply the correct georeferencing model rather than assuming an ordinary affine transform. Choose extent and pixel alignment carefully at AOI boundaries.

## 3. Select resampling per layer

Resampling recalculates samples when the grid changes; no interpolation method is universally correct. Choose based on source data meaning **and** what a target cell is meant to represent.

- Nominal/ordinal categories and identifiers: nearest neighbor preserves an existing category; mode can be appropriate for aggregation to a dominant class if that meaning is intended. Check resulting codes.
- Continuous measurements/surfaces: bilinear or cubic can be reasonable interpolation choices; average may suit aggregation if the target represents an area mean. Consider extremes, conserved quantities, support, and whether interpolation is scientifically justified.
- Avoid bilinear/cubic for class codes. They can create nonexistent categories; cubic can overshoot. Nearest can be poor for some continuous applications. Average is not an automatic “best” downsampling choice.

Record the method separately for each input. Compare value ranges, class domains, and representative locations before/after warp. Do not claim a resampled value is an observed measurement at the new resolution.

## 4. Define validity/NoData propagation

NoData is not zero, false, or a category unless the data specification says so. Rasterio's GDAL valid-data mask is nonzero for valid cells; `numpy.ma` has the inverse convention (`True` in `.mask` means invalid). A numeric sentinel can collide with legitimate values; some rasters express validity using masks/alpha instead. Inspect metadata and masks rather than guessing from a value histogram alone.

Choose and state a validity policy. Common choices include:

- **Complete case/intersection:** result valid only if every required input is valid. This is the natural default for a multi-criterion score when all criteria are required.
- **Partial/union coverage:** evaluate where some inputs are available only if the method defines what missing contributors mean.
- **Renormalized weighted score:** if intended, renormalize by the weights of available criteria and report it; scores then have potentially different contributing criteria and may not be directly comparable.

Never silently fill missing with zero, propagate only the first source's NoData, or assume calculator defaults implement the chosen policy. A Boolean “false” is a valid result, distinct from unknown/masked.

For simple array work, the helper `raster_overlay.py` beside this file provides a tested complete-case weighted sum; it accepts explicit validity masks and excludes nonfinite values. It does not align rasters, normalize criteria, select weights, or write geospatial files.

## 5. Python implementation pattern

1. Inspect every source before processing: band, CRS, transform, dimensions/bounds, data type, NoData, masks/alpha, units, scale/offset, category table, and value meaning. Verify bands and units are the intended ones.
2. Decide cellwise semantics, target grid, resampling per layer, and missing-data policy.
3. Prepare all inputs on that exact grid. Do not rely on NumPy broadcasting or matching shapes as spatial alignment.
4. Read with `masked=True` or explicit masks. Convert continuous arithmetic to an adequate floating working dtype *before* arithmetic; integer operations may overflow or truncate. Check division by zero and invalid log/square-root domains.
5. Apply an explicit equation/rule and validity mask. Use conditional logic/lookup tables for classes; use a floating result for scores unless an explicit classification follows.
6. Write output using target georeferencing. Derive a Rasterio profile from the target, then explicitly set output `count`, `dtype`, `nodata`/mask strategy, dimensions, CRS, transform, and suitable GeoTIFF creation options. Do not blindly copy the first input profile when the output grid or type changed. If a numeric NoData value is unsafe, write a dataset mask or another supported representation instead of stealing a valid data value.
7. For large datasets, process matching Rasterio windows/blocks and write each result window. Ensure every source is read for the same destination window/grid, including any warp needed, and preserve identical mask logic. Test tiled code against an in-memory reference on a manageable area.

A basic aligned-array operation may look like:

```python
# Preconditions: a and b have identical spatial grid, not just equal shape.
# `masked=True` yields masked arrays; float conversion prevents integer arithmetic issues.
a = src_a.read(1, masked=True).astype("float64")
b = src_b.read(1, masked=True).astype("float64")
valid = ~(np.ma.getmaskarray(a) | np.ma.getmaskarray(b))
out = np.full(a.shape, np.nan, dtype="float64")
out[valid] = a.data[valid] - b.data[valid]  # illustrative operation only
```

For multi-layer weighted scores, use the helper or equivalent explicit validity logic. The equation `score = sum(weight_i * criterion_i)` only has the intended interpretation if criterion transformations/units and weights were justified. Choose output precision and storage type from the expected range; do not cast before checking range/rounding.

### Geographic falsification of overlay conclusions

Inspect a known natural boundary, an acquisition seam, a mixed land-cover cell, an area outside one source footprint and a high-gradient location if present. Test whether plausible differences are produced by date mismatch, geolocation shifts, incompatible classification dictionaries, inappropriate resampling or the intended geographic process. For additive totals check conservation on equivalent support; for categories check allowed transitions; for intensive measurements check physically plausible values. A matching CRS/transform and a successful NumPy expression do not establish substantive compatibility.

## 6. Validate results, not just file creation

Perform technical and analytical checks at multiple levels:

**Inputs and grid**
- Record source identifiers, band, CRS, transforms, width/height, bounds, data types, NoData/mask and relevant scale/offset/unit metadata.
- Assert all prepared arrays/rasters share the declared grid: same CRS, transform, dimensions and pixel alignment. Compare pixel-center coordinates or known landmarks; inspect AOI edges.

**Operation and values**
- Compare hand-computed cells with the output, especially at class/threshold boundaries, negative values, zero denominators, and each missing-data combination.
- Check valid output values are finite; check score range, units, expected class codes, and theoretical invariants (e.g., a Boolean output contains only false/true among valid cells; difference of identical aligned inputs is zero).
- Inspect histograms/unique values and unexpected discontinuities. A map view is useful for gross errors but is not proof of correctness.

**Masks and extent**
- Compare output validity against the chosen Boolean combination of input masks; count valid/masked cells and measure coverage. Check edge cells and ensure zeros/false are distinguishable from NoData.
- Reopen the written file and verify CRS, transform, shape, dtype, band count, NoData or mask, and valid-data range. Check output values equal the reference calculation on selected cells. For block processing compare with in-memory output on a sample.

**Domain and reporting**
- Domain plausibility and independent validation require meaningful reference data/expert constraints; internal consistency checks alone do not establish them. Preserve uncertainty and assumptions.
- Report the operation/rule, grid and extent, resampling per input, NoData policy, preprocessing/weights/thresholds, output units/type/range/classes, valid coverage, software versions, and checks performed. Distinguish checks actually run from checks recommended but unavailable.

## Common failure modes

| Failure | Why it fails | Safer response |
|---|---|---|
| Same shape treated as same alignment | Cell indices may represent different locations | Compare CRS, transform, bounds and dimensions; warp to one exact target grid |
| Reprojecting all layers to defaults separately | Extents/resolutions/origins may diverge | Define one target grid and explicitly use it for every source |
| Continuous interpolation on class codes | Invalid fractional classes appear | Use nearest or justified category aggregation; check allowed codes |
| NoData replaced by zero | Missing areas become real low/zero values | Carry masks; make missingness policy explicit |
| Wrong dtype or copied metadata | Overflow/truncation or misleading georeferencing/NoData | Cast before arithmetic; write metadata for output and reopen/inspect |
| Weights chosen because they sum to one | Normalized weights are not evidence of domain validity | Ask for/justify weights and criterion transformations; expose assumptions |
| Result accepted because it renders | A visually plausible map can be misaligned or semantically wrong | Test cells, grid, masks, ranges, invariants, and independent data where available |

## Evidence and limits

Core implementation guidance is based on inspected official Rasterio 1.4.4 documentation for reprojection, resampling, masks, and windowed I/O, plus GDAL raster calculation documentation. Calculator flags and resampling support vary by GDAL/Rasterio version; inspect the installed version. The array helper is independently tested with self-authored edge cases, not an externally supplied benchmark. No project-specific data or independent expert validation was available, so choices about target grid, criteria, weights, thresholds, and domain correctness remain task-specific.

## Decision rules and supporting evidence

### grid-target

When: Before any cellwise operation, whenever inputs do not demonstrably share a CRS, affine transform, dimensions, and pixel alignment—or when the requested AOI/analysis grid differs.

Action: Define the geographic phenomenon, observation support and intended physical/social combination first, ensuring that source variables, dates, units and populations are scientifically compatible. Then choose one explicit analysis grid (CRS, transform/origin, resolution, width/height and extent); reproject/resample each source to that exact target grid, rather than relying on matching array shapes or independently calculated defaults. Preserve an already aligned grid when it fits the analysis; otherwise explain why target grid and extent were selected.

Limits: Reprojection is not merely changing CRS metadata. Target extent/resolution and pixel support are analytical choices. Handle rotated grids, GCP/RPC sources, antimeridian or unusual georeferencing with appropriate GDAL/Rasterio options; do not assume north-up affine inputs.

Check: Compare CRS, transform, width, height, and bounds of every prepared input; verify the output grid matches the selected template exactly. Check selected pixel-center coordinates or known landmarks and ensure the extent/AOI policy is reflected in boundary cells.

Sources: [Reprojection — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/reproject.html)

### resample-by-support

When: When a layer must be resampled to the analysis grid, or up/downsampled as part of the overlay.

Action: Match the resampling and resolution to each source's real observation scale and quantity meaning before considering a named interpolation algorithm or destination lattice. Then select resampling by the layer's meaning and target-cell interpretation. For nominal/ordinal class codes or IDs, use a category-preserving method such as nearest; consider mode when target cells represent dominant classes and that statistic is justified. For continuous surfaces, consider bilinear/cubic for interpolation or average for aggregation when its support/statistical meaning is appropriate. Record the choice for each layer and validate the result.

Limits: No method is universally correct; interpolation changes values. Avoid bilinear/cubic for categorical codes. Average is not a generic substitute for a scientifically chosen aggregation and can hide extremes; cubic may overshoot. Confirm method support in installed Rasterio/GDAL versions.

Check: Check output unique values against allowed category codes for class rasters; for continuous rasters compare representative cells/ranges and aggregates against source values under the chosen support interpretation. Inspect boundary and NoData behavior; state that resampling altered samples.

Sources: [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html)

### validity-policy

When: For every overlay involving NoData, masks, NaN/infinite values, AOI masks, or unequal input coverage.

Action: Read/use each band's validity mask explicitly and declare how it propagates. For a complete-case sum/weighted overlay, output is valid only where every required criterion is valid (intersection). Use union/partial-coverage or weight renormalization only when the task meaning permits it and document how missing contributors affect comparability. Never silently turn NoData into zero or a category.

Limits: GDAL valid-data masks use nonzero for valid; NumPy masked-array masks have inverse sense (True means invalid). A numeric sentinel may also collide with valid data. GDAL calculator's NoData options are version-specific; do not assume defaults implement the desired policy.

Check: For each input and output, count valid/masked cells and inspect masks at edges and known missing regions. Compute expected validity algebraically (e.g. all inputs valid), compare cellwise, and reopen the output to confirm NoData/mask metadata and no accidental sentinel collisions.

Sources: [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [gdal raster calc — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_calc.html)

### explicit-overlay-meaning

When: Before implementing any raster overlay, especially if user says only 'combine', 'suitability', or 'overlay' without specifying cellwise logic.

Action: Translate the request into a per-cell equation, Boolean expression, category lookup or ordered decision rule; ask if missing domain choices (criteria direction, thresholds, weights, normalization, class priority) materially affect the answer. Keep raw measurements, transformations/reclassification, and final score distinguishable. For weighted sum, require commensurate/rescaled criteria and defensible weights; do not invent them.

Limits: Arithmetic combinations are not inherently meaningful: preserve units or explain normalization. Weighted linear combination assumes compensability; it is not equivalent to Boolean constraints or categorical rule tables. A plausible-looking raster does not establish domain validity.

Check: Hand-calculate representative cells, including every threshold boundary, rule priority, and missing-data combination. Check dimensional meaning, class/value domain, score range, weight assumptions, and equivalence between declared rule and code.

Sources: [gdal raster calc — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_calc.html)

### safe-implementation

When: When implementing cellwise combination in Python, especially for large rasters or integer/categorical inputs.

Action: Use Rasterio datasets and NumPy; cast numeric data to an adequate explicit working dtype before arithmetic, apply masks deliberately, and derive output metadata from the chosen target grid while explicitly updating dtype, band count, compression/tiling, and NoData/mask. For data larger than memory, process matching Rasterio windows/blocks, preserving the same transform and mask logic for every input.

Limits: Do not copy a source profile blindly if dimensions, transform, CRS, dtype, count, or NoData semantics changed. Use NumPy masked arrays with awareness that their mask is inverse. Avoid integer overflow, truncation, NaN-to-integer conversion, division-by-zero, and using output fill values as valid data. Check installed Rasterio/GDAL API support.

Check: Run small synthetic tests and compare with hand-computed answers; test dtype limits and masks. Reopen output and assert dimensions, CRS, transform, type, nodata/mask, finite valid values, expected ranges/classes and summary counts; compare windowed processing to in-memory processing on a manageable subset.

Sources: [Windowed reading and writing — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html), [gdal raster calc — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_calc.html)

### report-interpret-verify

When: After an overlay completes or when presenting a raster result to another analyst/user.

Action: Report the requested question, cellwise operator/rules, grid/CRS/resolution/extent, per-layer resampling, NoData policy and valid coverage, preprocessing/reclassification/weights, output units/type/range/classes, software versions, and validation actually performed. Separate technical checks (grid/mask/code) from domain plausibility or independent validation; disclose unresolved assumptions.

Limits: Do not state an analysis is correct merely because it opens, renders, or has expected colors. Do not claim independent validation where only self-authored tests or internal consistency checks were run.

Check: Use an auditable QA record: metadata equality, cellwise reference examples, mask/coverage counts, allowed category/range checks, and application-specific independent control data where available. Clearly label unavailable independent checking.

Sources: [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- General reusable guidance only; no project-specific raster inputs, CRS/grid, domain rules, weights, thresholds, or application-specific NoData semantics were supplied.
- The Rasterio reprojection example is a bounded sketch for ordinary affine-georeferenced rasters; masks/alpha, GCP/RPC/geolocation, unusual transforms, and target-grid design need case-specific handling.
- The included weighted_sum helper assumes all arrays already occupy the identical spatial grid, applies complete-case validity, uses zero as an invalid-cell placeholder returned alongside a validity mask, and does not perform warping, criterion normalization, or write raster files.
- Only builder-authored checks of the helper passed; no independently supplied reference suite, independent GIS review, or project-data validation was available. Passing checks do not establish broad scientific correctness.
