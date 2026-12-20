---
name: python-gis-raster-validation
description: Validate raster files and raster-processing results with Python, including grid/georeferencing, masks/nodata, values, and calibrated correctness claims.
---

# Python GIS raster processing validation

## Purpose and scope

Use this skill when a Python GIS agent needs to check raster inputs or processing outputs for structural integrity, spatial alignment, valid-data behavior, value semantics, or agreement with a reference. It applies broadly to common geospatial rasters, with Rasterio/GDAL and NumPy as the assumed ecosystem. The data, operation, acceptance criteria, CRS, and reference quality are task-specific; do not silently invent them.

Raster validation has levels. A file that opens can still be spatially misplaced; correct metadata can accompany wrong values; plausible values do not establish real-world accuracy. State exactly which levels were checked. Missing reference data prevents a reference-accuracy claim but does not prevent structural, descriptive, or invariant checks.

## Core concepts

- **Dataset structure:** dimensions (height/width), bands, per-band dtype and metadata, driver, block layout, tags, units, scale/offset and color interpretation. GDAL treats size as common across bands and records dataset georeferencing and coordinate system; inspect band-level properties too.
- **Georeferencing:** CRS says what coordinate system is used; a transform (often affine) maps pixel row/column positions into that CRS. These are distinct. A georeferenced grid is specified by CRS, transform, dimensions and often bounds. Compare the full affine transform, including rotation/shear, not just CRS, resolution, or bounds. Other sources may rely on GCPs or RPCs rather than a simple affine transform.
- **Nodata and masks:** nodata metadata, an explicit validity mask, alpha, or application-level rules may define invalid cells. Rasterio/GDAL valid-data masks use nonzero (usually 255) for valid; NumPy masked arrays conventionally mark invalid cells with `mask=True`. A sentinel can collide with a legitimate value. Per-band and dataset masks need not mean the same thing.
- **Grid and values:** cell-wise comparisons require corresponding cells on the same grid and compatible validity. Reprojection/resampling changes cell values and/or grid. Nearest-neighbor is generally appropriate when class labels must remain categories; continuous-valued fields may require an interpolating or aggregating method chosen for the variable and task. Do not prescribe one resampling method universally.
- **Accuracy versus correctness:** structural checks, invariants, comparison to an expected output, and independent ground-truth accuracy answer different questions. Ground truth must be appropriate in time, space, units, sampling design and independence.

## The geographic claim defines the test oracle

**Raster validity is a claim about a geographic measurement or transformation, not simply a file that opens or arrays that match.** Establish what the raster represents and the process or decision its pixels support before selecting tests.

1. **Define observable geographic meaning:** Is the raster elevation, land-cover category, population count, measured reflectance, modeled temperature, a mask or a derived index? Identify units, collection method, date, spatial resolution and uncertainty. An apparently valid numeric range cannot establish an accurate environmental measurement.
2. **Define spatial support and georeferencing:** Specify pixel footprint versus cell center, source and target CRS, vertical reference if relevant, coverage and known ground-control evidence. Subpixel misalignment can be consequential for sharp boundaries even when maps look similar.
3. **Derive invariants from the phenomenon:** A categorical warp must preserve permitted classes; a continuous-field transformation needs physically plausible values and a stated interpolation error model; an extensive quantity may require conservation over identical geographic support; a derivative should satisfy its specific mathematical and scientific constraints.
4. **Diagnose spatially structured failures:** If differences appear along water/land transitions, tile edges, steep slopes, acquisition swaths or missing regions, test source support and processing assumptions before treating them as mere numerical tolerance problems.
5. **Separate validity levels:** Report file integrity, technical grid validity, numerical consistency, geographic fit-for-purpose and independent real-world accuracy as distinct findings.

**Acceptance record:** geographic variable and process, source/target support and time, chosen invariants and reference evidence, meaningful error tolerance, spatial error distribution and unresolved uncertainty. Never approve a raster solely because a checksum or pixel-array comparison passes.

## Choose tests from the claim

First convert the substantive geographic question and the raster's observation process into explicit scientific claims and acceptance criteria; distinguish the actual geographic property, scale, time, reference system, and expected spatial behavior. If these are unknown, make only bounded structural/descriptive claims rather than inventing error thresholds or asserting scientific accuracy.

1. **File integrity:** open and read every band; identify missing/corrupt data and driver/read errors. Reopen a written deliverable.
2. **Structure and metadata:** inspect band count, shape, dtypes, CRS/georeferencing, bounds, nodata, masks, units and relevant metadata against the task contract. Missing metadata is a warning or limitation, not proof all descriptive checks are impossible.
3. **Grid correctness:** for raster algebra, pixel comparisons, mosaicking, or aligned stacks, establish common CRS, transform and dimensions first. If grids differ, explicitly warp to a defined destination grid. Validate output placement and extent, including known points/cells or a synthetic test.
4. **Pixel behavior:** examine validity coverage, NaN/Inf, value ranges, categories, all-constant/all-invalid output, unexpected clipping/casting/overflow, and domain-specific invariants. Summaries must use valid cells only and declare mask treatment.
5. **Numerical agreement:** compare only aligned, compatible valid cells. Use exact comparison where expected (e.g. certain integer/class-preserving operations); use task-justified absolute/relative tolerances for floating point. Report mismatch counts and useful error summaries, not just a single pass flag.
6. **Accuracy:** use suitable independent reference observations and metrics when real-world accuracy is claimed. Describe sampling, alignment, exclusions, temporal match, and uncertainty. A reference that shares processing or alignment errors may not be independent.

Passing one level never implies that later levels pass. A readable file and plausible image are not evidence of scientific correctness.

## Python implementation pattern

Use Rasterio for ordinary raster I/O and transforms, NumPy for masked value checks, and GDAL bindings/utilities when driver-specific behavior or detailed metadata is needed. Check installed library versions and consult matching docs for API/driver behavior.

```python
import numpy as np
import rasterio

with rasterio.open(path) as ds:
    print(ds.driver, ds.width, ds.height, ds.count)
    print(ds.crs, ds.transform, ds.bounds)
    print(ds.dtypes, ds.nodatavals, ds.mask_flag_enums)
    for band in range(1, ds.count + 1):
        # For large rasters iterate windows (e.g. ds.block_windows(band));
        # masked=True exposes validity without replacing invalid cells.
        arr = ds.read(band, masked=True)
        valid = ~np.ma.getmaskarray(arr)
        values = np.asarray(arr.data)[valid]
        finite = np.isfinite(values) if np.issubdtype(values.dtype, np.number) else np.ones(values.shape, bool)
        # Track valid count, nonfinite count, min/max and task-specific checks.
```

This is a teaching sketch, not a complete production validator: it reads a full band, and handling complex values, scale/offset, per-band validity, overflow, units, and operation-specific criteria requires deliberate choices. For large rasters, use windowed reads and accumulate counts/min/max/nonfinite counts per window; avoid storing all values. Test window aggregation against a full-array result on a small fixture. Reading with `out_shape` may resample; do not treat it as an unaltered pixel scan.

For a small reusable core, `raster_validation.py` accompanies this skill. `grid_matches(left, right, transform_atol=...)` compares CRS, width/height and all six affine terms; mappings use `crs`, `width`, `height`, and `transform` keys. Its tolerance is an absolute amount in CRS coordinate units and should be zero for exact-grid checks unless the task documents another policy. `summarize_array(data, valid_mask)` expects `valid_mask=True` for usable cells (opposite polarity from a NumPy masked-array `.mask`); it reports counts, nonfinite values and finite extrema. The helper does not infer nodata, scale/offset, units, or task-specific validity. For Rasterio, pass `~np.ma.getmaskarray(masked_array)` as `valid_mask` when appropriate.

For a quick exact-grid comparison, dimensions, CRS and all six affine coefficients must match under a documented precision policy. Only then compare values and masks. If a transformation is intended, define output CRS, transform, width/height and resampling explicitly (Rasterio `warp.reproject`); do not merely copy an input profile if grid/dtype/nodata changes. Reopen the output and verify the actual written metadata and data. A tiny synthetic raster with known values and origin is an excellent way to test orientation, pixel-center/corner conventions, off-by-one bounds, nodata propagation and resampling behavior.

### Useful implementation checks

- `read(masked=True)` provides a masked array; `read_masks()` provides valid-data mask values. Confirm polarity before combining masks. For cross-band logic decide whether a pixel is usable only if all required bands are valid or according to another explicit rule.
- Check both nodata metadata and actual masks. A valid zero (or other common sentinel) can be misclassified if nodata is inferred rather than specified. Inspect sidecar `.msk` files where applicable.
- Use a declared task-specific range or set of classes; do not flag negative values, zeros or outliers as invalid without domain evidence.
- Compare valid-pixel coverage and mask changes before/after processing. Nodata may expand during a warp; this may be expected near edges, but must fit the intended operation.
- Guard integer conversion and arithmetic: verify destination dtype can represent expected results; inspect clipping, wraparound, rounding and scale/offset interpretation.
- Use windowed/block reads for data larger than memory; a random sample can aid triage but cannot certify uninspected cells.

## Common mistakes and how to catch them

- **Only comparing CRS:** can miss shifted, rotated, differently sized grids. Compare dimensions and full transform as well.
- **Comparing arrays before alignment:** same shape does not mean same cells. Stop and establish a shared grid or warp intentionally.
- **Ignoring mask polarity / treating nodata as a value:** yields false statistics and mismatches. Inspect valid masks and compare only intended valid pixels.
- **Assuming one nodata number describes all bands:** inspect `nodatavals`, mask flags and format behavior per band.
- **Assuming nodata convention from a familiar format:** valid zero or alpha/mask semantics can be lost. Confirm with provenance/metadata and tests.
- **Using an inappropriate resampler:** interpolation can invent classes, while nearest-neighbor can be unsuitable for continuous aggregation. Select based on semantics and preserve the choice in the record.
- **Trusting stored min/max or overviews:** they may be stale, approximate, or use different validity rules. Recompute from pixels when needed.
- **Loading a huge raster in memory:** use block/window scans and bounded accumulators.
- **Using visual inspection as the only test:** rendering stretches and display interpolation can hide shifts and value errors. Use numerical and geospatial tests; visual review is supplementary.
- **Reporting “valid” without a criterion:** state tested properties, expected conditions, evidence, failures and untested accuracy claims.

### Geographic plausibility and recovery check

For failures, map where invalid values, coordinate shifts and residual errors occur rather than relying solely on a global mismatch count. Investigate whether spatial concentrations coincide with natural boundaries, source voids, raster seams, changed source vintages or different observation footprints. Compare known geographic locations and the original source raster before repairing masks, resampling or increasing tolerance. If a correct grid contains an implausible phenomenon, mark geographic validation as failed or unassessed even when the structural and numerical tests pass.

## Expected outcomes and reporting

Provide a concise but auditable result with: input/output identifiers; tool/library versions where relevant; intended criteria and assumptions; actual CRS/grid/shape/bands/dtypes/nodata/mask details; valid-data and value diagnostics; tests performed and observed results; failures and actionable fixes; and limitations. Distinguish **pass**, **fail**, **warning**, and **not assessed** per property. Never report “correct” merely because a file opens or metadata looks plausible. When no reference/ground truth or operation details were supplied, say which checks were still completed and which correctness claims remain unverified.

## Evidence and scope notes

The primary supporting sources are the official [Rasterio georeferencing](https://rasterio.readthedocs.io/en/stable/topics/georeferencing.html), [nodata masks](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [reprojection](https://rasterio.readthedocs.io/en/stable/topics/reproject.html), [windowed I/O](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html) documentation (read as Rasterio 1.4.4 docs), and the [GDAL 3.10 Raster Data Model](https://gdal.org/en/release-3.10/user/raster_data_model.html). They establish library/data-model semantics, not universal acceptance thresholds or validation of any particular dataset. The Python snippet above is illustrative. The accompanying helper was executed against nine self-authored cases (exact and shifted grids, transform rotation, dimensions, missing transforms, explicit tolerance, mask filtering, NaN/Inf, and empty valid data); all passed. A separate Rasterio 1.4.4 in-memory GeoTIFF check observed `read(masked=True)` mask=True at the nodata cell and `read_masks()` values 0 invalid / 255 valid. These are local checks, not independent test references or proof of universal correctness. No task-specific data, reference standard, or independently supplied validation cases were supplied.

## Decision rules and supporting evidence

### grid-check

When: A task compares pixels, performs raster algebra/mosaicking, or claims a warp/reprojection has an intended spatial placement.

Action: Identify which geographic property, spatial support and physical or categorical meaning the cellwise comparison is intended to preserve. Then inspect CRS, dimensions, full affine transform, bounds, resolution and alignment; require scientifically compatible variables and periods before comparing values. Require a common grid for cellwise comparisons; if resampling is necessary, choose it from value semantics (categorical versus continuous) and specify destination CRS/transform/shape and extent explicitly. Validate result metadata and landmarks/control points or known synthetic cells; use direct pixel comparison only after grid equivalence is established.

Limits: CRS equality alone does not prove identical grids. Equal bounds/resolution can still have a subpixel origin shift. Do not apply a generic coordinate tolerance or choose resampling absent task requirements; CRS transformations may be nonlinear, and source data may use GCP/RPC georeferencing rather than a simple affine.

Check: Compare declared expected CRS/grid to actual CRS, transform, shape and bounds. For exact-grid processing, test equality or a documented precision policy for all affine coefficients and dimensions; for warp output, check destination grid and sample known locations or use an independent reference warp. Verify resampling policy from data type/meaning.

Sources: [Georeferencing — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/georeferencing.html), [Reprojection — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/reproject.html)

### raster-integrity

When: A raster is supplied as input or generated as a deliverable, especially where pixel values or valid-data coverage affect downstream results.

Action: Check that the file opens and all bands can be read; inspect dimensions, band count, dtype, CRS/georeferencing, nodata, masks, scale/offset, units and relevant metadata. Read masked data or read_masks with documented mask polarity; compare masks/nodata against intended valid-data behavior. Scan values for NaN/Inf, unexpected ranges/classes, constant/all-invalid output, sentinel collisions, integer overflow or rounding, and operation-specific invariants. Use windows for large files and report coverage and extrema only over valid pixels.

Limits: A readable file and plausible ranges do not prove correct content. Nodata may be represented by metadata, a separate mask, alpha, or application convention; do not infer sentinel semantics from values alone. A single dataset mask can have multi-band behavior that differs from per-band validity. Statistics may be approximate/stale or omit invalid pixels. Scale/offset and units may affect interpreted values.

Check: Read each band and inspect masked arrays/mask flags and nodata metadata. Recompute valid pixel counts and value summaries from actual data; compare output against declared invariants and small hand-computed examples. Check sidecar mask files when relevant and re-open the written output.

Sources: [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.10/user/raster_data_model.html)

### validation-layer

When: A user asks whether a raster or processing result is valid/correct without specifying a single validation criterion.

Action: Decompose validation into file readability, dataset/band metadata, georeferencing/grid correctness, mask/nodata behavior, value invariants, and independent reference/ground-truth accuracy. Test each relevant layer separately. A missing truth/reference limits claims of actual accuracy but does not preclude structural, descriptive, and known-invariant checks. Report exactly which layers passed and which remain untested.

Limits: Passing lower-level checks does not imply higher-level correctness. Agreement with expected values does not establish spatial validity if georeferencing is wrong; no statistical accuracy claim without suitable independent samples and a stated metric/design.

Check: Map each check to one explicit property and expected criterion; inspect metadata and data separately, then run hand-computable test cases and any appropriate independent comparison. In the report, distinguish checked structural/processing properties from accuracy against the real world.

Sources: [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.10/user/raster_data_model.html)

### implementation-patterns

When: A raster validation task must be implemented in Python, particularly for large rasters or when masks/reprojection affect results.

Action: Use Rasterio for dataset/window APIs and NumPy for value diagnostics, or GDAL bindings/command-line inspection where driver-specific details matter. Open using context managers; inspect profile and per-band dtypes/nodatavals/mask flags/CRS/transform. Use read(masked=True) or read_masks with mask polarity handled explicitly. Iterate block_windows or bounded windows for full scans, accumulate counts/ranges/nonfinite counts without loading the full image. For transformed output use explicit CRS, transform, width/height and resampling in warp/reproject; reopen and validate the written file. Pin/record relevant library versions and options for reproducibility.

Limits: Windowed scans reduce memory but do not themselves provide an independent validation sample. Beware reading rescaled/out_shape arrays (which may resample), treating NumPy masked-array mask True as valid, comparing arrays with different masks, assuming one nodata value applies identically to all bands, or copying a source profile unchanged when output dimensions/grid/dtype/nodata change. Rasterio/GDAL APIs and driver behavior vary by version/format.

Check: Test helpers on a tiny in-memory or temporary raster covering multiple bands, nodata and mask cases, NaN/Inf, edge windows, and shifted transforms. Compare window-aggregated counts/ranges to a full-array calculation on that fixture; reopen any written output and inspect metadata and pixels. Consult documentation for installed versions.

Sources: [Windowed reading and writing — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html), [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [Reprojection — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/reproject.html)

### calibrated-report

When: Validation checks are complete or partially complete and the agent must report whether an input/output is acceptable.

Action: Report each checked property with its criterion and observed result: readability, metadata/grid, masks/valid coverage, value diagnostics, operation-specific tests, and reference accuracy if assessed. Use outcome labels that distinguish pass, fail, warning/not assessed. State assumptions (expected CRS, units, nodata behavior, tolerances, resampling, intended grid), actual evidence, failures and actionable next steps. If requirements or truth data are unavailable, say which descriptive checks still ran and that semantic/real-world correctness remains unverified.

Limits: Do not turn a checklist pass into an unqualified claim of correctness. A visual review is supplementary; absent ground truth precludes direct accuracy claims but not structural findings. Metadata alone cannot establish data provenance or intended meaning.

Check: Audit the final statement: every pass/fail names its criterion and observation; confidence is limited to tests actually performed; unstated CRS, masks, tolerances, and provenance are marked unknown rather than silently presumed.

Sources: [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.10/user/raster_data_model.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Executable checks are builder-authored cases for helper behavior, not independently supplied reference cases; no independent accuracy validation or comparative agent evaluation was available.
- Helper functions provide limited grid metadata comparison and array summaries; they do not parse raster files, infer nodata or units, implement reprojection, or establish scientific accuracy.
- Evidence reviewed is official Rasterio 1.4.4 and GDAL 3.10 documentation; API and driver behavior should be checked against installed versions and specific formats.
- No task-specific raster, reference dataset, acceptance standard, or validation tolerances were supplied; guidance intentionally leaves those to the future task.
