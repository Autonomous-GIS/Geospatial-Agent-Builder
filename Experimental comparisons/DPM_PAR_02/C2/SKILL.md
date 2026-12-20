# Python GIS raster alignment

## Purpose and scope

Use this skill when a raster must be reprojected or resampled onto a deliberate pixel grid so it overlays or can be compared cell-by-cell with another raster. Alignment means sharing the same spatial reference **and** grid: CRS, affine transform/origin, pixel size/rotation, dimensions, and therefore bounds. Matching CRS and nominal resolution alone is not enough. It does not repair inaccurate source georeferencing, orthorectify imagery, or determine the scientifically correct projection/resolution without task context.

Assume georeferenced rasters and Python GIS software such as Rasterio/GDAL. First establish the objective and inspect input metadata; do not invent an undocumented target CRS, resolution, origin, extent, data meaning, or nodata convention. Preserve a supplied reference raster exactly. If no reference exists, first define the geographic phenomenon, observation scale and intended change-of-support assumptions. Then choose the destination grid according to regional measurement distortion, source accuracy and actual analysis support (CRS, justified resolution, origin, extent union/intersection), and document what geographic information can be lost or generalized.

## Geographic validity precedes raster alignment

**Matching pixel geometry does not establish that two rasters describe the same phenomenon.** Start with the geographic question and the processes and supports captured by the source products.

1. **Identify observed quantities and support:** Are the pixels categorical land-cover classes, elevation, temperature, remote-sensing reflectance, event counts or model predictions? Determine source acquisition dates, measurement units, physical reference, footprint and resolution. Two arrays at identical coordinates can still be scientifically incomparable.
2. **Define legitimate transformations:** Categorical codes cannot be interpolated as numerical gradients; continuous intensive fields can be resampled under stated smoothing assumptions; extensive totals need an allocation/conservation method suited to their meaning. Do not claim finer environmental detail simply by selecting smaller output pixels.
3. **Choose geographic support:** Select extent as union, intersection or defined study area based on the question, and select CRS/resolution/origin based on regional distortion, observed feature scale and source precision. A reference grid is a computational target; it is not proof that the sources share observation support.
4. **Diagnose spatial disagreement before warping:** Apparent boundaries or differences can reflect coastline masks, void filling, land-cover definitions, temporal mismatch, vertical datum, terrain, acquisition seams or georeferencing error. Investigate these possibilities before adjusting interpolation parameters.
5. **Validate geography and computation separately:** Check grid equality where required, then compare independently known locations, valid coverage and expected change in the physical/categorical variable. An aligned output with invalid value semantics must not be accepted as a successful scientific comparison.

**Decision record:** geographic question, observed variable and period for every raster, supported comparison, chosen grid, resampling and nodata rationale, and changes in meaning/uncertainty introduced by the transformation.

## Concepts and decisions

- **Reprojection/warping** transforms coordinates from a source georeferencing model to a destination model and samples source values onto destination pixels. It is not a metadata relabel. CRS is the coordinate system; the affine transform maps pixel coordinates to map coordinates; width/height and transform determine grid coverage. Affine GeoTIFFs are common, but some inputs use GCPs, RPCs, or geolocation arrays; select the matching georeferencing model.
- **Grid choice:** If a template raster is supplied, use its CRS, transform, width, height and bounds verbatim. A common lattice or “target aligned pixels” option snaps bounds relative to resolution; it is not necessarily the same as an arbitrary template's origin, dimensions, or extent. For a one-off reprojection, Rasterio `calculate_default_transform()` can estimate destination transform/dimensions. Those estimates do not guarantee alignment with another raster. When making a new analytical grid, decide the extent explicitly (union for coverage, intersection for common coverage, or task-defined AOI) and derive transform and dimensions together.
- **Resampling:** Any change of grid entails estimating values; there is no universally correct interpolator. Use nearest for labels/classes and exact-value preservation. Mode may be appropriate when aggregating categories if available. Bilinear or cubic are often reasonable for continuous fields where smooth interpolation is desired. Average/statistical aggregators can fit some downsampling tasks; confirm what a cell value represents and whether the statistic preserves the intended quantity. Interpolation can alter values, create values absent from source, or smooth extremes. Upsampling creates no new measured detail. Select methods per band when a dataset mixes categorical and continuous bands.
- **Nodata and masks:** Inspect per-band nodata, `read_masks()`, alpha and valid-data footprint. A valid-data mask is distinct from numeric cell values; zero can be valid. Pass source invalidity correctly, initialize destination invalid cells, and choose a destination sentinel only if it cannot collide with legitimate values. Prefer a mask/alpha representation when no safe sentinel exists. Do not assume metadata nodata captures an internal/sidecar mask, or that bands share nodata rules. Explicit masks/alpha and multiband peculiarities require deliberate handling beyond the simple example below.
- **Resolution/units:** Resolution is in destination CRS units. Degree pixels are not a fixed ground distance. Avoid selecting a geographic CRS for metric calculations without justification; projected CRS distortions and units matter. Resolution should reflect source information and the intended scale, not merely the finest input.

## Python implementation pattern (Rasterio)

This pattern warps a single-band source to an exact template grid. It deliberately requires an explicit destination nodata value and assumes the source's invalid pixels are correctly represented by its nodata metadata. It is an illustrative executable pattern, not a universal mask/alpha or multiband solution; check the installed Rasterio/GDAL API and data type support.

```python
import numpy as np
import rasterio
from rasterio.warp import reproject
from rasterio.enums import Resampling

def align_one_band(src_path, template_path, dst_path, *, dst_nodata,
                   resampling=Resampling.nearest):
    with rasterio.open(src_path) as src, rasterio.open(template_path) as ref:
        if src.crs is None or ref.crs is None:
            raise ValueError("Source and template must have known CRS")
        if src.count != 1:
            raise ValueError("This example is single-band; handle bands explicitly")
        dtype = np.dtype(src.dtypes[0])
        # A nodata sentinel must be representable by the stored dtype.
        if dtype.kind in "iu":
            info = np.iinfo(dtype)
            value = float(dst_nodata)
            if not np.isfinite(value) or not value.is_integer() or not info.min <= value <= info.max:
                raise ValueError("dst_nodata is not representable by the integer dtype")
        elif dtype.kind == "f":
            cast_value = np.asarray(dst_nodata, dtype=dtype).item()
            if np.isinf(cast_value):
                raise ValueError("dst_nodata overflows the floating dtype")
        else:
            raise ValueError("This example requires a numeric raster dtype")

        profile = ref.profile.copy()
        profile.update(
            driver="GTiff", count=1, dtype=src.dtypes[0],
            nodata=dst_nodata,
        )
        # Initialize explicitly so uncovered pixels cannot contain stale values.
        destination = np.full(
            (ref.height, ref.width), dst_nodata, dtype=src.dtypes[0]
        )
        reproject(
            source=rasterio.band(src, 1),
            destination=destination,
            src_transform=src.transform,
            src_crs=src.crs,
            src_nodata=src.nodata,
            dst_transform=ref.transform,
            dst_crs=ref.crs,
            dst_nodata=dst_nodata,
            resampling=resampling,
            init_dest_nodata=True,
        )
        with rasterio.open(dst_path, "w", **profile) as dst:
            dst.write(destination, 1)
```

> The sentinel must also not be a valid measurement. If no safe sentinel exists, adapt the implementation to write a valid-data mask/alpha. The example does not preserve all source tags, color interpretation, scales/offsets, per-band nodata, overviews, or sidecar masks. Do not copy metadata blindly when it would misdescribe warped values.

For small NumPy-based workflows and reproducible synthetic checks, the accompanying [`raster_align.py`](raster_align.py) provides `warp_array_to_grid`: it takes explicit CRS/transforms/shape and returns one warped array. It does not handle file profiles, masks/alpha or multiband metadata, and is not a substitute for the dataset workflow above. Its self-authored checks cover identity alignment, nodata propagation, uncovered destination cells, and average downsampling; they are API behavior checks, not independent geospatial accuracy validation.

For multiple bands, allocate/write one destination array per band and choose resampling/nodata semantics per band; ensure output dtype can represent resampled values and nodata. When output must match a reference, use `ref.transform`, `ref.crs`, `ref.width`, `ref.height` directly. When producing a standalone destination, use `calculate_default_transform(src.crs, dst_crs, src.width, src.height, *src.bounds)` and its returned transform/width/height as a starting estimate, then review the extent/resolution. Alternatively use GDAL's Python warp APIs or CLI; pin parameters explicitly and confirm the syntax for the installed GDAL release.

### Common mistakes and expected outcomes

- **Only set CRS metadata:** moves no pixels; can make data appear in a false location. Correct action: establish the real source CRS and run a warp.
- **Rely on defaults for output grid:** different inputs can end with different origins/extents. Expected outcome with template: same CRS, transform, dimensions, bounds across outputs.
- **Use resolution alone:** two grids can be shifted by a fraction of a cell. Compare transforms/origins too.
- **Use `-tap`/aligned bounds as a substitute for a template:** lattice snapping is not necessarily the template grid. Pass the actual target grid where exact matching matters.
- **Use bilinear/cubic on class codes:** invents invalid categories. Use nearest or an appropriate categorical aggregation.
- **Assume nearest is best for every continuous raster:** may be blocky or unsuitable for downscaling; choose based on semantics and use.
- **Ignore nodata/masks or use zero as nodata casually:** may contaminate edge interpolation or erase valid zeros. Inspect actual masks and test edge/known pixels.
- **Assume a successful file write proves alignment:** it proves only that a file was produced. Reopen and test metadata and pixels.
- **Confuse alignment with accuracy:** warping puts pixels on a chosen grid; it cannot improve incorrect source positions or prove geodetic accuracy.

### Geographic evidence and recovery

Inspect natural/coastal boundaries, categorical transitions, source no-data edges and a few independent known coordinates before declaring alignment successful. For a continuous field, check whether resampling smooths physically important maxima/minima; for categorical data, confirm that nonexistent classes were not created; for quantities representing totals, check conservation under the stated allocation model. If an apparent difference follows raster acquisition dates, footprints, vertical references or class dictionaries, do not repair it by changing pixel size or warping repeatedly: label it as a source-comparability problem.

## Verification and reporting

1. Reopen the output; ensure it is readable and has expected band count, dtype, CRS, nodata/mask and dimensions.
2. For a template match, assert CRS equivalence and identical affine transform, width and height (bounds should agree too). Remember affine transforms may include rotation; compare the whole transform, not only pixel size. For independently derived grids, check that origin, resolution, bounds and dimensions jointly represent the documented grid.
3. Check coverage: output bounds/valid mask should overlap the transformed source footprint as expected; inspect edges and all-nodata outputs. Distinguish requested rectangular extent from valid-data footprint.
4. Check pixel semantics: categorical codes remain in the allowed domain; continuous values fall in plausible range; nodata has not contaminated valid pixels. Compare sampled areas or unchanged regions against source-aware expectations. Do not require identical values after an interpolating resample.
5. Where location matters, transform known coordinates/control points independently and inspect a GIS overlay. Visual inspection detects gross shifts but cannot prove subpixel accuracy.
6. Report target grid, resampling method, nodata/mask treatment, source georeferencing assumptions, validation performed, and unresolved uncertainties. Do not claim positional accuracy unsupported by source metadata/control points.

## Evidence and limits

This guidance is based on inspected official Rasterio documentation for [reprojection](https://rasterio.readthedocs.io/en/latest/topics/reproject.html), [resampling](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), and [nodata masks](https://rasterio.readthedocs.io/en/latest/topics/masks.html), and current GDAL [`gdal raster reproject`](https://gdal.org/en/stable/programs/gdal_raster_reproject.html) documentation. The GDAL page describes the newer `gdal raster` command, not every legacy `gdalwarp`/Python-binding version; confirm installed-version options. Documentation supports software semantics, not the choice of scientifically correct grid for an unspecified project. This build did not execute the Rasterio example against supplied datasets or run independent validation cases.

## Decision rules and supporting evidence

### choose-explicit-reference-grid

When: A reference/template raster is supplied, or several rasters must occupy identical pixels for pixelwise comparison, stacking, or map algebra.

Action: First confirm that input quantities, periods, classifications and observation supports are scientifically compatible for the intended pixelwise analysis. Use the designated reference dataset's CRS, affine transform, width and height as a computational target; warp other inputs with their category/continuity semantics preserved. Never imply that identical grids make incompatible phenomena comparable. If no template exists, determine the analysis CRS, resolution, origin/alignment, and union/intersection extent from the task, then calculate dimensions and transform together and record the choice.

Limits: Matching CRS and cell size alone does not prove matching grid origin/extent. A pixel-aligned extent option may snap to a resolution lattice but does not by itself guarantee an arbitrary template origin or exact dimensions. A default estimated output grid is appropriate for standalone reprojection, not necessarily multi-raster pixel matching.

Check: Reopen outputs and compare CRS, affine transform, dimensions and bounds against the template; use exact equality when copied from one template file, accounting only for representation precision where needed. Confirm transformed coverage and intended extent.

Sources: [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=warp), [gdal raster reproject — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_reproject.html)

### warp-not-relabel

When: Source and desired destination CRS, georeferencing, or pixel grid differ.

Action: Use coordinate-aware raster warping/resampling (e.g., rasterio.warp.reproject or GDAL warp), supplying source and destination CRS plus source and destination transforms. If only a CRS tag is missing or wrong, establish the correct source CRS from authoritative metadata/control points before warping; only assign metadata when the existing coordinates truly are in that CRS.

Limits: Never treat setting an output CRS tag as reprojection. If source CRS or georeferencing is unknown or contradictory, stop short of asserting a correct warp; seek metadata/control points or report a qualified limitation. GCP/RPC/geolocation-based inputs require their appropriate georeferencing model, not blindly an affine transform.

Check: Inspect source and output CRS/transforms, transform known points or corners independently, check expected geographic footprint in a GIS/map, and verify no metadata-only relabeling occurred.

Sources: [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=warp)

### resampling-match-semantics

When: A warp changes grid spacing or projection, so output pixel values must be estimated from source pixels.

Action: Choose resampling by data meaning and downstream objective: nearest (or mode when aggregating categories and available) preserves class labels; bilinear/cubic can suit continuous surfaces when smooth interpolation is acceptable; average/sum/statistical methods can suit aggregation when the quantity's meaning supports them. Consider whether resolution increases/decreases and avoid suggesting upsampling creates information.

Limits: No method is universally correct; cubic/bilinear can create values not present in source and categorical values must not be interpolated. Average/sum do not automatically preserve totals or physical meaning under all reprojection/area conditions. Check GDAL version support for selected methods.

Check: Check that categorical output class codes remain in the valid domain; for continuous data compare expected range/statistics and representative source/destination neighborhoods. Record method and whether aggregation was up/downsampling.

Sources: [https://rasterio.readthedocs.io/en/stable/topics/resampling.html](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [https://rasterio.readthedocs.io/en/stable/topics/resampling.html](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [gdal raster reproject — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_reproject.html)

### preserve-nodata-mask

When: Inputs contain nodata metadata, masks/alpha bands, or values near boundaries/outside overlap; output may use a nodata sentinel.

Action: Inspect each band's nodata, mask flags, alpha, and valid-data footprint before warping. Pass source nodata/mask information correctly and explicitly initialize/mark destination invalid cells; choose destination nodata only if it cannot collide with valid values, otherwise preserve a mask/alpha representation. Keep per-band behavior and dtypes in mind.

Limits: Nodata values and mask bands are not interchangeable in every file or library. Zero can be valid; an incorrect sentinel can erase data. Multiband datasets may differ in nodata conventions. Do not overwrite a valid-data mask with assumptions from nodata metadata alone.

Check: Reopen output; inspect nodata and mask flags, read masks and masked data, test known valid zeros/invalid regions and edge pixels, and compare valid-data footprint with expected warped source coverage.

Sources: [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html), [gdal raster reproject — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_reproject.html)

### explicit-api-output-grid

When: Implementing a reprojection/resampling in Python, especially to match a template raster exactly.

Action: Use Rasterio's reproject with explicit src_crs/src_transform and dst_crs/dst_transform and destination array shaped (bands, template.height, template.width), or use template profile as destination metadata and write each warped band. When no fixed template is needed, use calculate_default_transform to estimate transform and dimensions. Inspect function signatures, mask/nodata support, and resampling availability in installed versions before execution; explicitly set destination nodata/initialization and write a fresh output.

Limits: calculate_default_transform estimates standalone output geometry; its defaults are not a promise of alignment to a separate raster. Copying a profile requires updating dimensions/transform only when independently determining grid. Handle band count, dtype, color interpretation, scale/offset, compression and auxiliary masks deliberately; examples should be adapted rather than blindly copied.

Check: After writing, close and reopen the output; compare grid properties to target, inspect data type/nodata/mask and read all bands, and run a small known-grid test for the installed environment before processing large inputs.

Sources: [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=warp), [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=warp), [gdal raster reproject — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_reproject.html)

### validate-grid-and-pixels

When: Any raster has been warped/aligned, and before delivering or chaining the output into analysis.

Action: Verify both structure and content: compare CRS, affine transform, dimensions, bounds and pixel origin against target; check warped source footprint/overlap and nodata masks; inspect dtype, band count and value range/domain; compare unchanged pixels where grid permits and use known coordinates/control points or a visual overlay. Report residual limitations in source georeferencing and any value changes from resampling.

Limits: A valid file and matching CRS are insufficient evidence of pixel alignment. Visual inspection can catch gross shifts but not prove subpixel positional accuracy; do not assert accuracy that the source/control data cannot establish. Accept expected changes due to resampling and reprojection.

Check: Automate assertions for target CRS/transform/width/height, reopen and read outputs, count valid vs masked cells, test class-domain or continuous-range invariants, inspect expected overlap, and use a GIS overlay/control points when positional reliability matters.

Sources: [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=warp), [https://rasterio.readthedocs.io/en/stable/topics/resampling.html](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Validation consists of four self-authored synthetic checks of the array-based Rasterio helper; no independently supplied reference suite or real-world raster dataset was available.
- The file-based example assumes simple affine georeferencing and nodata encoded in source metadata; masks/alpha, GCP/RPC, multiband-specific semantics, and production metadata preservation require task-specific adaptation.
- No external reviewer or unseen-task evaluation establishes semantic correctness or improvement over a baseline.
- GDAL/Rasterio APIs and supported resampling algorithms vary by installed version; verify versions and test on representative input before production use.
