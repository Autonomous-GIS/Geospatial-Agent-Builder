---
name: python-raster-compatibility
description: Assess whether geospatial raster datasets are suitable for a stated joint operation, identify alignment and semantic risks, and plan/verify safe normalization with Python Rasterio/GDAL.
---

# Python GIS raster compatibility assessment

## Purpose and assumptions

Use this skill when a GIS agent must decide whether two or more raster datasets can be combined, compared, stacked, masked, mosaicked, or otherwise processed together. Compatibility is **operation-specific**, not a property established by a file opening successfully. Default tooling is Python with Rasterio/GDAL and NumPy. Ask for the operation, data meaning, and acceptable transformations when possible. If unavailable, give a bounded metadata assessment and say what remains unknown; do not silently choose a workflow or modify inputs.

This skill covers georeferenced rasters, especially affine-georeferenced datasets. Some imagery is georeferenced by GCPs, RPCs, or geolocation arrays rather than an affine transform; do not apply an affine-only test to those without first using their proper georeferencing model. A CRS and a pixel-to-world mapping are distinct parts of georeferencing. Metadata can be missing or wrong, and cannot establish scientific equivalence, acquisition timing, units, calibration, or pixel truth.

## Geographic-science diagnosis before raster alignment

A shared pixel grid is a **computational requirement for some operations, not evidence that two rasters describe the same geographic phenomenon**. Before reprojection, resampling or comparison, identify each dataset's observed property, physical meaning, spatial/temporal support and measurement process: categorical land-cover class versus continuous elevation, temperature versus count, remote-sensing reflectance versus modeled index, surface versus vertical datum, snapshot versus composite.

Define the geographic question and the operation's **meaning-preserving invariants**. For land-cover transition, require semantically comparable classification systems and dates and preserve discrete class identity; avoid bilinear mixtures of category codes. For elevation differences, verify common vertical reference, resolution, surface type and terrain changes before subtracting pixels. For extensive quantities such as population counts, assess mass/conservation implications of interpolation; do not assume a standard resampling kernel conserves total quantities. For a field with spatially uneven observation coverage, compare valid footprints and uncertainty—not just common bounds.

Diagnose mismatch causes in a scientific order: (1) different properties or classifications, (2) different dates or observation support, (3) horizontal/vertical reference and geolocation, (4) resolution, masks and footprint, (5) grid alignment and resampling implementation. Reproject only after deciding which geographic meaning must survive. An apparent sharp change at a tile seam, coastline or class boundary may reflect data acquisition, support or nodata handling rather than change in the world.

Record: intended phenomenon/change, source meaning and quality, comparable support and definitions, grid/transform decision, allowed resampling for each band type, uncertainty and before/after geographic checks. If semantic incompatibility is unresolved, return a bounded compatibility assessment rather than producing a deceptive common-grid output.

## Decide what “compatible” means

State the intended operation before judging:

- **Pixelwise arithmetic, subtraction/change detection, or aligned band stack:** need a common pixel grid (same interpreted CRS, transform/pixel alignment and dimensions for direct array indexing), sufficient common valid coverage, and compatible meanings, units/scaling, and band mapping. Different dtypes may be acceptable only after checking precision, overflow, signedness and output type.
- **Masking by geometry or raster:** the mask must be interpreted in the correct CRS and rasterized/resampled onto the intended grid. Define boundary convention and nodata propagation.
- **Mosaic:** grids may differ; choose a target CRS/grid and overlap precedence/blending policy, then warp. Confirm the required spatial footprint and overlap.
- **Visual comparison or separate summaries:** a shared grid may not be necessary; compatible CRS/extent/units may be enough depending on the question.

A common grid does not imply overlapping coverage; matching arrays do not imply matching measurements. Use “metadata/grid compatible for X” rather than an unqualified “compatible” when semantics are unverified.

## Inspect before processing

Use `rasterio.open(path)` in a context manager. Record at least:

- `crs`, `transform`, `width`, `height`, `bounds`, and whether transform is affine versus GCP/RPC/geolocation metadata;
- `count`, `dtypes`, per-band `nodatavals`, `mask_flag_enums`, `scales`, `offsets`, `units`, `descriptions`, `colorinterp`, and relevant tags;
- spatial footprint intersection/union in a common CRS, not merely bounds strings in different CRSs;
- provenance/metadata for variable meaning, units, temporal reference, vertical datum, and classification schemes when relevant.

A useful metadata summary is `src.profile` plus these per-band properties; profile alone does not describe all semantic or mask metadata. Check files with `gdalinfo` or Rasterio when drivers, sidecar files, or unusual georeferencing are involved. Unknown CRS is not a license to assign a guessed CRS. An authorized CRS assignment is different from reprojection and must be based on trustworthy provenance/control information.

## Grid comparison

For ordinary affine grids, compare **all** of:

1. CRS equivalence (prefer parsed CRS objects, not string spelling alone);
2. width and height;
3. all six affine coefficients (`a,b,c,d,e,f`), including origin, pixel scale and rotation/skew.

Direct elementwise operations normally require exact grid equality as represented, unless a documented numeric tolerance reflects metadata serialization precision. No universal tolerance exists: affine coefficients use CRS coordinate units, and a tolerance large enough to forgive a subpixel shift can hide a real misalignment. The reusable pure-Python helper `raster_grid.py` compares these invariants and requires explicit `atol` to relax transform equality. It is a grid check, not a complete compatibility verdict. Its result includes `valid_input`; an invalid tolerance fails closed rather than establishing compatibility. It expects CRS values already normalized to semantically comparable objects/values.

Equal CRS + resolution + dimensions is **not** enough: distinct origins can shift pixel boundaries. Equal bounds are not enough either. Conversely, different dimensions can still have overlapping footprints, so they may be usable after a planned crop/warp. Check footprint and valid-data overlap separately from grid equality.

## Normalize only when needed

If the geographic comparison is scientifically defensible and its operation requires a shared grid, select a target grid based on the physical observation scale, acceptable change in information, source accuracy and study-area extent: target CRS, transform, width/height, resolution, coverage and pixel origin. Do not select a finer grid merely to make the aligned product look more detailed. Often use a trusted reference raster as the target; otherwise specify the grid explicitly. Do not independently “calculate a default transform” for each input and assume outputs align. `rasterio.warp.reproject` maps destination pixel coordinates through CRS/transforms to the source; its source/destination transforms, CRS, nodata and resampling arguments must be explicit enough to reproduce the choice. `calculate_default_transform` is useful for a one-off CRS conversion, not by itself a guarantee of a shared grid across several rasters.

Choose resampling by data semantics and purpose, not convenience:

- **Categorical classes, IDs, bit flags, masks:** nearest neighbour preserves an existing class label; mode may be appropriate for aggregation/downsampling if majority-class semantics are intended. Do not interpolate class codes with bilinear/cubic.
- **Continuous intensive fields** (e.g. temperature or elevation): bilinear/cubic may be suitable for interpolation; average may suit some aggregation/downsampling questions. Verify whether smoothing, extrema, or conservation matter.
- **Extensive quantities, counts, probabilities, imagery, specialized products:** select a method from the quantity's meaning and downstream use. No method is universally correct. Resampling and reprojection recalculate values and can lose detail; document method, target grid and expected effects.

Define source and destination nodata/mask treatment; avoid using a valid value as nodata. Preserve or intentionally update dtype, scale/offset, units, band descriptions, color tables and metadata. Use floating output if interpolation or arithmetic needs it; check integer overflow, truncation and representable range before casting. For large rasters use windowed/block processing or GDAL warp rather than loading everything into memory.

## Validity, band schema and values

Rasterio/GDAL valid-data masks use nonzero (typically 255) for valid; NumPy masked-array masks use `True` for invalid. Invert only with care. Inspect per-band masks (`read_masks`) as well as nodata metadata: a dataset-wide mask may not express per-band validity. A declared nodata value may collide with valid observations, especially zero in low-bit-depth products; metadata may also be absent or inconsistent. Do not equate zero, NaN, and nodata unless the dataset semantics establish that. For joint arithmetic, combine validity masks explicitly, typically requiring all needed operands valid; retain individual masks if operation allows partial bands.

Check band order and meaning rather than matching only band count. Compare units and calibration: physical values may be encoded as `raw * scale + offset`; apply consistently before comparing and avoid applying twice. Dtype equality is not required for all operations, but check promotions, signed/unsigned mixing, integer division, precision, NaN/Inf handling, output nodata representability and overflow. Color interpretations/RGB layouts differ from scientific band stacks.

## Python implementation pattern

```python
import rasterio

with rasterio.open(path) as ds:
    info = {
        "crs": ds.crs,
        "transform": ds.transform,
        "width": ds.width, "height": ds.height,
        "bounds": ds.bounds,
        "count": ds.count, "dtypes": ds.dtypes,
        "nodatavals": ds.nodatavals,
        "scales": ds.scales, "offsets": ds.offsets,
        "units": ds.units, "descriptions": ds.descriptions,
        "mask_flags": ds.mask_flag_enums,
        "colorinterp": ds.colorinterp,
    }
    valid = ds.read_masks(1) != 0  # True means valid here
```

For a common target grid, use `rasterio.warp.reproject` (or `WarpedVRT` for virtual access) with explicit source/destination transform, CRS, dimensions, nodata and `Resampling`. For multiple bands, warp each with correct band-specific nodata/masks and compatible destination dtype. Reopen outputs after writing. Do not copy source profile blindly when count, dtype, nodata, dimensions or CRS changes; update them deliberately. Close datasets before subsequent validation/consumption.

For larger analyses, execute tiled/windowed operations and maintain masks in lockstep with data. Avoid `numpy.resize` as a geospatial resampler; it ignores coordinate reference and grid semantics. Do not confuse changing array shape with reprojection or spatial alignment.

### Geographic compatibility gate

Before declaring success, compare a few known geographic locations and relevant natural/administrative boundaries in the source and aligned layers. For categorical rasters check class vocabulary and plausible transitions; for continuous fields inspect extrema and systematic spatial bias; for extensive quantities check appropriate conservation on the same geographic support where the allocation method requires it. Inspect whether observed mismatches concentrate at coastlines, terrain breaks, sensor swaths, no-data boundaries or acquisition seams. A visually aligned pair of rasters may still differ in measurement type, vertical datum, period or coverage; report those limitations as failures of scientific comparability, not software alignment errors.

## Verification and expected outcomes

Report the intended operation, observed metadata, pass/fail/unknown checks, material assumptions, and any proposed transformation. “Compatible” means the stated minimum invariants were checked; it does not certify scientific correctness.

After alignment/warp, reopen outputs and verify:

- CRS, transform, width and height match the chosen target grid (compare the same invariants used before processing);
- requested coverage/bounds and valid-data footprint are present; overlap is nonempty if required;
- per-band count, dtype, nodata, masks, units/scales/offsets and descriptions are expected;
- valid-pixel counts and mask polarity are plausible; no nodata was converted into ordinary values;
- sample locations or small controlled synthetic cases behave as expected; categorical outputs contain permitted codes; continuous ranges and known landmarks are plausible;
- differences from source are consistent with the named resampling/warp, and output is reproducible from recorded parameters.

Visual overlays and control points can reveal wrong CRS/georeferencing, but a visually plausible overlay does not prove pixel-level registration or scientific validity. For high-consequence work, use known landmarks, independent reference data, provenance, and domain checks. A mismatch can be a valid result (e.g. different dates or partial footprints), not automatically a file defect.

## Common failure modes

- Matching CRS or pixel size alone and then performing indexwise math on shifted grids.
- Treating differing CRS text as proof of mismatch, or accepting equivalent CRS strings without parsing; using wrong/missing CRS metadata.
- Assuming bounds, extent, or shape uniquely determines cell alignment; ignoring rotated affine transforms.
- Reprojecting each input to its own auto-derived grid instead of one target grid.
- Interpolating categories, masks, or IDs; treating every continuous quantity with bilinear; overlooking value changes.
- Ignoring nodata masks, mask polarity, valid zeroes, scale/offset, units, band order, overflow or output nodata collisions.
- Assuming same grid means overlapping valid coverage or same phenomenon; ignoring time/vertical datum/measurement definitions.
- Using array resizing, silent clipping/casting, or a successful file open as evidence of compatibility.

## Sources and scope

The guidance follows Rasterio documentation for georeferencing, reprojection, resampling and masks, and GDAL `gdalwarp` documentation for target-grid controls and resampling options. These describe software behavior; semantic choice of target grid, resampler, units and validity policy remains analysis-specific. APIs evolve: check installed Rasterio/GDAL versions and signatures when implementing, particularly for masks, per-band nodata and warping options.

## Decision rules and supporting evidence

### operation-specific-compatibility

When: Before judging any pair/set of rasters for use together, identify the requested operation; if unspecified, state separately what metadata/grid evidence can establish and which operation remains unassessed.

Action: Define the geographic property, source observation and temporal/spatial support that must be comparable first; specify which transformations preserve its category, magnitude, units, total or reference. Then define operation-specific grid invariants: require a common grid for direct pixelwise operations, separately check valid coverage and band/value semantics, and reject alignment that changes scientific meaning without authorization. Permit different grids for operations such as mosaicking only after an explicit target-grid and overlap policy is selected. Avoid unqualified compatibility claims.

Limits: Rasterio documentation establishes georeferencing dimensions but does not certify domain compatibility. The operation-specific criteria are analysis requirements, and semantic similarity cannot be inferred from file metadata alone.

Check: Give the operation, checks needed for it, their results, and unresolved semantic assumptions. Confirm common valid footprint separately from grid equality.

Sources: [Untitled](https://rasterio.readthedocs.io/en/latest/_sources/topics/georeferencing.rst.txt)

### grid-match

When: Direct array indexing, pixelwise arithmetic, or a stack is planned, or a target grid must be selected for downstream processing.

Action: Compare interpreted CRS, dimensions, and the complete affine transform, including origin and rotation/skew; check footprint/valid overlap separately. If affine metadata is absent or GCP/RPC/geolocation is used, stop using the affine-only helper and follow appropriate georeferencing handling. Align to an explicit shared target grid when needed.

Limits: Use only documented tolerance in coordinate units, not a blanket pixel tolerance. CRS string equality is not semantic CRS equivalence. Metadata agreement cannot rule out inaccurate georeferencing.

Check: Check CRS equivalence, height/width, and six affine coefficients; after alignment reopen outputs and compare the same metadata against the declared target grid. Confirm extent and common valid-data footprint independently.

Sources: [Untitled](https://rasterio.readthedocs.io/en/latest/_sources/topics/georeferencing.rst.txt), [Untitled](https://rasterio.readthedocs.io/en/latest/_sources/topics/georeferencing.rst.txt)

### resampling-target-grid

When: Input grids/CRSs differ and operation requires common grid, or resolution change/reprojection is requested.

Action: Choose and record one target CRS, transform, dimensions, resolution and extent; provide explicit source/destination georeferencing, nodata and resampling to Rasterio/GDAL. Select nearest for label-preserving categorical reprojection; consider mode for intended categorical aggregation; select continuous interpolation/aggregation based on quantity semantics. Treat output values as recalculated, not lossless.

Limits: There is no universal best resampler or numeric tolerance. Derived default transforms do not guarantee that separate warps share identical grids. Avoid resampling unless required by the operation.

Check: Reopen outputs and assert CRS/transform/shape equal the declared target, verify coverage/mask and dtype/nodata, and inspect representative pixel values for semantic behavior (e.g. categorical values remain permitted labels).

Sources: [https://rasterio.readthedocs.io/en/latest/topics/resampling.html](https://rasterio.readthedocs.io/en/latest/topics/resampling.html), [https://rasterio.readthedocs.io/en/latest/topics/resampling.html](https://rasterio.readthedocs.io/en/latest/topics/resampling.html), [gdalwarp — GDAL documentation](https://gdal.org/en/stable/programs/gdalwarp.html)

### mask-and-values

When: Rasters are used jointly in calculations, band stacks, masking, or conversion to an output format.

Action: Inspect band-specific masks/nodata and mask flags, scale/offset, units, descriptions/order, and dtypes. Build an explicit common valid mask for required operands; distinguish Rasterio valid-mask polarity from NumPy masked arrays. Confirm nodata is not a valid observation and that scale/offset, type promotion and output nodata are deliberate.

Limits: A nodata tag or common dtype does not establish valid observations or equivalent units. Mask semantics may vary by band and file driver; review the actual dataset and installed library behavior.

Check: Read masks per band, inspect valid counts and sample flagged values, then verify calculated outputs preserve intended valid pixels, value range, units/scales and representable dtype.

Sources: [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html), [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html)

### evidence-validation

When: A compatibility assessment is based on metadata alone, or CRS/georeferencing/semantics are missing, unusual, or high consequence.

Action: Separate observed metadata from inferences and assumptions; qualify the conclusion to the operation and grid. Treat absent CRS as unknown rather than guessed, and recognize non-affine georeferencing models. Request provenance/control points or inspect independent reference data where coordinate truth or scientific validity matters.

Limits: Opening a raster or matching metadata does not prove correct CRS, registration, measurements, units, acquisition time or meaning. Visual plausibility is supporting evidence only.

Check: Label each conclusion as observed, inferred, or unresolved; for critical work validate against independent landmarks/reference/provenance and recheck alignment after transformation.

Sources: [Untitled](https://rasterio.readthedocs.io/en/latest/_sources/topics/georeferencing.rst.txt), [Untitled](https://rasterio.readthedocs.io/en/latest/_sources/topics/georeferencing.rst.txt)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The grid helper is intentionally narrow: it compares only CRS equality, dimensions, and affine coefficients. Normalize CRS inputs using Rasterio for semantic equivalence; it does not inspect actual raster files, coverage, masks, units, or georeferencing truth.
- The executable cases are self-authored invariant tests, not independent reference data or real-world raster warp integration tests. No independently supplied test suite or baseline comparison was available.
- Semantic choices (resampling, nodata policy, units, acceptable tolerances, and scientific suitability) remain task-specific and should be validated against provenance/domain evidence.
