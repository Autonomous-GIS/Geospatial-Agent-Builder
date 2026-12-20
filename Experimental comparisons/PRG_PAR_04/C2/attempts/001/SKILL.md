# Python GIS Raster Resampling

## Capability and boundaries

Use this skill to change the sampling grid of a georeferenced raster in Python, including reprojection, while preserving spatial meaning and validating the result. Typical inputs are Rasterio-readable rasters; Rasterio delegates warping to GDAL. The method is not a substitute for decisions about class definitions, measurement units, area weighting, or scientific aggregation.

Do not begin by choosing an interpolation method. First establish the destination grid and data semantics. If CRS, extent, resolution, alignment, nodata policy, or categorical/continuous meaning are unspecified and consequential, ask; in unattended work, state a bounded assumption and avoid presenting it as user intent. Resampling changes a raster's cell grid and requires recalculating values; there is no universally correct interpolation method. [Rasterio resampling guide](https://rasterio.readthedocs.io/en/stable/topics/resampling.html)

## Geographic measurement determines whether and how to resample

Raster resampling changes the **spatial support of an observed or modeled quantity**. The correct method cannot be selected just from whether an array is integer or floating point: determine what real geographic process or entity each cell represents, how it was sampled, and what inference a new grid must preserve.

Identify continuous intensive phenomena (temperature, ground elevation), nominal categories (land cover, soil codes), extensive counts (people, events), and modeled probabilities or uncertainty. A mean of elevation may be useful when changing resolution, while a maximum is needed to preserve extreme topography for a specific hazard question; bilinear interpolation of nominal land-cover IDs invents categories. Downsampling population totals through averages can violate mass conservation; large output cells cannot automatically inherit valid subpixel exposure patterns.

Define target cell footprint and resolution from source accuracy, relevant geographic feature scale, grid-edge behavior and intended analysis—not from a convenient plotting size. At water–land boundaries, narrow corridors, slope breaks and small settlements, selection and interpolation rules can alter meaningful geography. Preserve NoData/clouded/outside footprints distinctly from valid zeros. For cross-time comparisons, establish compatible sensor processing, dates and category definitions before asking for aligned grids.

**Required decision:** phenomenon and value semantics, source acquisition and support, geographic feature/area scale, target grid rationale, method and expected physical/statistical invariants, coverage policy, and limitations on finer-scale interpretation.

## Concepts and consequential choices

### 1. Define the destination grid

A raster grid is more than a nominal pixel size: it includes CRS, affine transform (origin, pixel vectors/alignment), width and height, and resulting bounds. Same resolution does not imply same alignment or extent. A “match this raster” request means match its CRS, transform, width, and height—not just its resolution.

Separate:
- **Resampling:** changing cell values because the grid changes, possibly with unchanged CRS.
- **Reprojection:** mapping pixels between coordinate reference systems, with a destination transform/grid. Reprojection normally entails resampling too.
- **Upsampling/downsampling:** smaller/larger output cells. Upsampling does not create new measured information; downsampling combines or selects source information.

If a reference raster is supplied, use its grid exactly. If only a target CRS is specified, `rasterio.warp.calculate_default_transform()` can propose a transform and dimensions, but that is not a promise to align with another grid. When user requires a chosen extent/resolution, calculate dimensions and transform consistently; if snapping/alignment is required, explicitly snap to a shared grid. Verify bounds because dimensions and extent interact with pixel size. For CRS changes use `rasterio.warp.reproject`; for unchanged CRS, `read(out_shape=...)` can resample an array, but update the affine transform to describe its new shape.

### 2. Select a method from value meaning and purpose

Choose per band where semantics differ; always set the method explicitly rather than relying on a default.

| Data/use | Starting choice | Important caveat |
|---|---|---|
| Categories, land-cover codes, IDs, bitmasks, or values that must remain source samples | `nearest` | Does not create new codes; may alias or bias class proportions when downsampling. For categorical aggregation consider `mode` only if supported and majority is the intended rule. |
| Smooth continuous field, local interpolation | `bilinear` | Smooths and may alter extrema; unsuitable if values are categories or if preserving totals is required. |
| Continuous image where smoother interpolation is desired | `cubic` | May overshoot or undershoot source range; inspect output. |
| Downsampling where the target should represent a local mean | `average` | Not automatically area-conservative; projection, partial cells, and nodata coverage matter. |
| Purpose-specific aggregation | `sum`, `min`, `max`, `med`, etc. when available | Confirm installed GDAL/Rasterio support and that the statistic answers the question. Do not assume sum has meaningful units or area conservation. |

Bilinear/cubic can be better suited to continuous data than nearest; specialized statistics such as average may preserve a numerical property relevant to the task. Method names and availability depend on Rasterio/GDAL version. Check the installed API. [Rasterio resampling guide](https://rasterio.readthedocs.io/en/stable/topics/resampling.html)

### 3. Treat invalid data deliberately

Before warping, inspect `src.nodata`, `src.nodatavals`, `src.mask_flag_enums`, `src.read_masks()`, alpha bands, and any `.msk` sidecar/internal mask. Rasterio/GDAL valid-data masks use nonzero (usually 255) for valid, whereas NumPy masked arrays mark invalid pixels with `True`. An explicit mask or alpha can take precedence over nodata metadata. A dataset-wide mask may not encode each band's validity.

Pass source and destination nodata deliberately; choose an output nodata representable in the output dtype and not equal to a valid value. Do not turn missing cells into zero unless zero is genuinely meaningful. Do not infer sentinel meanings solely because a value is common. If validity is expressed by a mask/alpha rather than nodata, preserve/reproject that validity explicitly or use a workflow verified to honor it; do not assume copying numeric nodata parameters handles every mask configuration. Partial coverage and edge behavior can vary by warp settings/version. [Rasterio masks guide](https://rasterio.readthedocs.io/en/latest/topics/masks.html)

## Rasterio implementation pattern

The following is an **illustrative pattern**, not an executed helper. It assumes a georeferenced source, a reference raster defining the exact destination grid, common source dtype and band count, and a meaningful source nodata value. Inspect masks/metadata first; adapt output nodata, per-band behavior, data type and mask handling to the actual file. Use a temporary output and reopen it for verification before replacing any production file.

```python
import rasterio
from rasterio.warp import reproject
from rasterio.enums import Resampling

src_path = "source.tif"
ref_path = "reference_grid.tif"
out_path = "resampled.tif"
method = Resampling.bilinear  # choose from band semantics, not by habit

with rasterio.open(src_path) as src, rasterio.open(ref_path) as ref:
    if src.crs is None or ref.crs is None:
        raise ValueError("Source and reference CRS must be known")

    # Example assumes one shared numeric nodata policy is appropriate.
    dst_nodata = src.nodata
    profile = src.profile.copy()
    profile.update(
        driver="GTiff",
        crs=ref.crs,
        transform=ref.transform,
        width=ref.width,
        height=ref.height,
        count=src.count,
        dtype=src.dtypes[0],
        nodata=dst_nodata,
    )

    with rasterio.open(out_path, "w", **profile) as dst:
        for band in range(1, src.count + 1):
            reproject(
                source=rasterio.band(src, band),
                destination=rasterio.band(dst, band),
                src_transform=src.transform,
                src_crs=src.crs,
                src_nodata=src.nodatavals[band - 1],
                dst_transform=ref.transform,
                dst_crs=ref.crs,
                dst_nodata=dst_nodata,
                resampling=method,
            )
```

If the source has per-band nodata values, per-band masks, mixed dtypes, scale/offset metadata, color interpretations, or a separate alpha/mask, adapt rather than silently flattening those differences. When CRS changes but no reference grid exists, calculate a proposed grid and warp explicitly:

```python
from rasterio.warp import calculate_default_transform, reproject

transform, width, height = calculate_default_transform(
    src.crs, target_crs, src.width, src.height, *src.bounds
)
# Use transform, width, height, target_crs in destination profile and reproject.
```

For an exact target resolution with a chosen extent, build the destination transform/dimensions together; do not change only metadata after resampling. When processing a large raster, use windowed/block-aware workflows or GDAL warping options rather than loading all pixels into memory. Keep output CRS/transform coherent with the data; update profile fields when writing. Rasterio's `reproject()` is the geospatial warp primitive, and `calculate_default_transform()` returns a proposed transform and dimensions. [Rasterio reprojection guide](https://rasterio.readthedocs.io/en/latest/topics/reproject.html)

## Expected outcomes and common errors

- Grid geometry matches the requested target exactly (within a stated numerical tolerance); output covers the intended footprint.
- Categorical values remain valid category codes with nearest/mode-like choices; continuous outputs are plausible for their interpolation/aggregation rule.
- Invalid source regions do not become valid measurements; destination coverage and edge masks are sensible.
- Reprojection can change apparent pixel dimensions and values because coordinates and sampling change; this is expected, not proof of an error.

Frequent failure modes:
1. Matching pixel size but not transform/origin, creating shifted grids that cannot be cellwise compared.
2. Treating resampling as reprojection—or changing CRS metadata without transforming pixels.
3. Using bilinear/cubic on classes, IDs, or masks, inventing invalid codes.
4. Using nearest for continuous downsampling without considering aliasing or required summary statistic.
5. Assuming average preserves area totals, especially in geographic/unequal-area coordinates.
6. Allowing nodata sentinels to enter interpolation, assigning a colliding nodata value, or ignoring an explicit mask/alpha.
7. Copying an incompatible profile/dtype, forgetting to update width/height/transform, or trusting a successful write without reopening the file.
8. Repeatedly resampling already resampled data; whenever possible warp once from the original source to the final grid.

### Geographic-scale falsification after resampling

Inspect a sharp natural boundary, a mixed pixel along a shore or settlement edge, a narrow physical feature, and a NoData edge when present. Determine whether differences in apparent land-cover extent, elevation extrema or population totals arise from interpolation, aggregation, source error or an actual geographic pattern. Test mass conservation only for appropriately modeled extensive variables; check allowed class codes for nominal data and plausible physical ranges for continuous surfaces. If output resolution exceeds source observational detail, describe it as regridded information, not a new fine-scale measurement.

## Verification checklist

1. **Geometry:** reopen output independently and compare CRS, width, height, affine transform, bounds, and alignment to the requested target/reference. Check all six affine terms when rotation/shear is possible, not only pixel width/height.
2. **Metadata and validity:** compare band count, dtype, nodata values, mask flags/masks, alpha handling, units/scales/tags as relevant. Check valid-pixel coverage and no-data borders.
3. **Values:** for categorical data, confirm every valid output value belongs to an allowed code set; compare class frequencies if aggregation may alter them. For continuous data, inspect min/max, distribution, known points, and possible overshoot; compare to the intended aggregation/interpolation rather than expecting equality.
4. **Controlled test:** make a tiny synthetic grid with known values, a class boundary, and nodata edge; verify output values, placement, and valid footprint for the selected method. Test boundary cases such as output partly outside source and mismatched CRS.
5. **Visual diagnostics:** inspect source/output side by side and overlay boundaries or known points if useful. Visual plausibility is supplementary, not a substitute for numerical geometry and mask checks.
6. **Report:** state target grid, method per band, nodata/mask policy, software versions, checks performed, expected value changes, and unresolved assumptions. A successful write or attractive image does not establish analytical accuracy.

## Sources and checked status

Core claims were checked against official Rasterio documentation on [resampling](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [reprojection](https://rasterio.readthedocs.io/en/latest/topics/reproject.html), and [nodata masks](https://rasterio.readthedocs.io/en/latest/topics/masks.html). The implementation snippet is illustrative and has not been executed in this build; validate package signatures and edge behavior against the installed Rasterio/GDAL version. No independent benchmark or comparative agent evaluation was available.

## Decision rules and supporting evidence

### define-grid-before-warp

When: Before resampling, whenever the request specifies a CRS, reference raster, resolution, extent, or output dimensions—or leaves any of these materially ambiguous.

Action: Separate the desired destination grid from the interpolation method. For exact matching, use a reference raster's CRS, transform, width, and height. If only CRS conversion and no exact grid is specified, calculate a proposed default transform/dimensions and state that this is a choice, not a user requirement. Reproject when CRS differs; change transform/dimensions consistently even when CRS is unchanged.

Limits: Nominal pixel size alone does not ensure alignment or exact footprint. Do not treat calculate_default_transform as a guarantee of matching another raster. For rotated/sheared grids or unusual georeferencing (GCP/RPC), follow appropriate georeferencing workflows and inspect support/version.

Check: Reopen output and compare CRS, affine transform, dimensions, bounds, and pixel-grid alignment to requested values/reference raster; include tolerance appropriate to coordinate units.

Sources: [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=reproject), [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html)

### match-resampling-to-data

When: Whenever cell values are recalculated because output dimensions, resolution, or CRS/grid changes.

Action: Determine the measured geographic quantity, physical source footprint, process scale and invariant needed by the question before choosing the resampler. For example, preserving a land-cover class differs from conserving population totals or estimating terrain extremes. Choose explicitly from data meaning and purpose: nearest for classes, IDs, masks, or preserving original samples; bilinear for smooth continuous fields when local interpolation is appropriate; cubic only when smoother interpolation and potential overshoot are acceptable; average when downsampling to represent a local mean; mode for categorical majority only where supported and the majority definition serves the task. Consider sum/min/max/median only when their statistic answers the analytical question and implementation supports it.

Limits: No method is universally correct. Never interpolate class labels as continuous numbers. Average is not automatically area-conservative, especially with unequal-area projections, irregular grids, or partial/nodata coverage. Upsampling creates no source information; cubic can exceed source range. Confirm API support and dtype behavior for method/version.

Check: Check categorical outputs contain only allowed codes and compare class proportions/confusion implications; for continuous data inspect range, extrema, smoothness and representative known locations. Compare downsampled stats to intended statistic, not just visual appearance.

Sources: [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html)

### honor-validity-masks

When: Source has nodata metadata, masked or alpha bands, a .msk/internal mask, partial coverage, or undocumented suspicious sentinel values.

Action: Inspect per-band masks, dataset mask, nodata and alpha semantics before warping. Pass source/destination nodata deliberately for the operation, preserve or recreate a validity mask where required, and ensure invalid cells do not contribute to interpolation. Pick an output nodata representable in output dtype and not colliding with valid data; document any mask policy change.

Limits: Dataset-wide mask may not represent every band's validity; an explicit mask can take precedence over nodata metadata. Do not infer nodata from a common value without evidence, and do not convert masked pixels to zero unless zero is truly valid/intended. Exact edge behavior depends on GDAL method/options and library version.

Check: Inspect source and output mask arrays/mask flags and nodata values; construct a small nodata-border case or compare valid coverage to ensure sentinel values were not treated as measurements and no-data footprint is plausible.

Sources: [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html), [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html)

### explicit-warp-and-output-profile

When: Implementing a raster warp/resampling with Rasterio, especially writing a new GeoTIFF.

Action: Use rasterio.warp.reproject with explicit src/dst CRS, transforms, dimensions, resampling, and nodata policy. For reference-grid matching, initialize destination from reference profile/geometry rather than deriving only resolution. For changed CRS without target grid, calculate_default_transform is an available proposal. Update profile width/height/transform/CRS/dtype/nodata/count consistently; write bandwise as needed, and reopen output to verify.

Limits: Rasterio's convenience defaults may not match domain requirements. Do not blindly copy source block/compression/profile options that are invalid for changed dtype or output driver. Check installed Rasterio/GDAL API and method support. Multiband bands may require distinct validity rules; handle color interpretation, scales/offsets, units, tags, and descriptions deliberately.

Check: Reopen the file and assert expected dimensions, CRS, transform, band count, dtype, nodata, and valid mask; sample pixels and retain provenance for grid, method, and software versions.

Sources: [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=reproject), [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=reproject)

### validate-geometry-values-and-artifacts

When: After producing any resampled raster, and before treating a successful write as a successful analytical result.

Action: Validate spatial invariants and value semantics independently: reopen the file; compare target grid geometry; verify valid coverage, nodata/mask behavior, allowed category codes or continuous range/distribution; inspect known locations or small synthetic inputs; visualize as a diagnostic when useful. Report method, target grid, expected limits, anomalies, and what was not checked.

Limits: A visually plausible image does not prove alignment or value correctness. Pixel-by-pixel equality is not expected after interpolation. Do not claim accuracy improvement or conservation without an appropriate reference and metric; use domain-specific validation for analytical products.

Check: Use assertions for exact target CRS/transform/dimensions and values/masks on controlled fixtures; check output range/classes and compare output samples/coverage to expected outcomes; document any remaining unknowns.

Sources: [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=reproject)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual skill: the illustrative Rasterio warp snippet was not executed in this build, and there are no passing executable checks or independently supplied reference tests.
- Rasterio/GDAL API support and nodata/mask behavior vary by installed version and file; verify the target environment and actual source metadata.
- Method selection remains dependent on domain semantics, units, grid geometry, and whether a statistical/area-conserving operation is required; no universal accuracy guarantee is provided.
- No unseen-task evaluation or independent semantic review was performed.
