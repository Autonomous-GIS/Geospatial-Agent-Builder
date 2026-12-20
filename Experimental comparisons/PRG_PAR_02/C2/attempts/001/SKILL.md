# Python GIS raster alignment

## Purpose and scope

Use this skill to place one or more raster datasets on a well-defined common pixel lattice for comparison, raster algebra, mosaicking, or delivery. Alignment means matching spatial grid geometry; it does **not** make source measurements, dates, units, resolutions, or geolocation accuracy equivalent. Assume Python with Rasterio/GDAL available, but check installed versions and signatures. This is general guidance, not project-specific CRS or accuracy advice.

Do not silently invent a CRS, datum transformation, nodata value, class meaning, or target grid. If georeferencing is missing or contradictory, report the uncertainty and request authoritative metadata/control points or use an explicitly justified georeferencing model.

## Geographic comparability before raster alignment

**Placing rasters on the same grid only matches coordinate representations; it does not make the observations scientifically comparable.** Establish the intended geographic relationship and variable semantics *before* selecting a reference lattice or warp.

1. **Define the phenomenon and operation:** Is the goal to compare land cover across years, combine elevation with a landslide predictor, overlay population with hazards, mosaic satellite tiles or supply a common visualization? Each imposes distinct assumptions on sampling support, resolution, and conservation.
2. **Check scientific equivalence:** A DEM and DSM have different physical surfaces; two land-cover products can have incompatible class vocabularies; apparent change between satellite images may be seasonal, calibration-related or true conversion. A common CRS cannot resolve those differences.
3. **Define physical spatial support:** Choose resolution and extent based on source sensing footprint, positional accuracy and the smallest meaningful geographic feature. Finer output pixels cannot create measured microtopography or settlement detail that the source did not provide.
4. **Derive transformation by quantity:** Use class-preserving categorical resampling, suitably defined continuous interpolation, or mass-conserving disaggregation for extensive totals when justified. Record whether destination values are observed, smoothed, generalized or modeled.
5. **Respect geography at edges and datums:** Acquisition voids, shorelines, cloud masks, vertical references, antimeridian footprint and overlapping tiles are substantive limits, not just array shape problems.
6. **Test geographic meaning after warping:** Map unexpected seams, displaced riverbanks, artificial class transitions, source footprint gaps and loss of extrema where relevant; investigate sources before modifying grid parameters.

**Required decision record:** geographic question, variables and periods, source support/uncertainty, target spatial scale and extent, resampling assumptions, expected physical invariants and unresolved comparability limits.

## Concepts that matter

- A raster grid is more than CRS and nominal resolution: it includes CRS, affine transform (six coefficients, including rotation/shear), width, height, extent, and valid-data footprint. Equal pixel sizes with different origins describe shifted grids.
- In the common GDAL affine model, pixel/line coordinates start at the **upper-left corner** of the upper-left pixel; its center is at `(0.5, 0.5)`. A north-up transform usually has negative y pixel size. Do not introduce a half-pixel correction by intuition.
- Reprojection maps destination pixels back to source coordinates and samples or aggregates source values. It changes the grid and often values. Resampling within the same CRS can still be required for a shifted origin or different pixel size.
- Bounds are not the data mask. Nodata, alpha, internal/external masks, and partial source coverage determine valid pixels. Zero can be valid data.
- A “same CRS” check does not prove pixelwise compatibility; matching grid metadata does not prove positional accuracy or scientific comparability.

## Decision workflow

### 1. Inspect before changing anything

For every input, inventory CRS, transform, width/height, bounds, band count, dtype, per-band nodata, masks/alpha, scale/offset, units, band descriptions, and any GCP/RPC/geolocation metadata. Confirm that the declared CRS is plausible from provenance; coordinate magnitudes alone are not sufficient evidence. Determine whether data are continuous, categorical, flags/IDs, counts, or another semantic type.

For a pixelwise task, compare the full grid geometry and masks. If CRS and lattice already agree, do not resample merely for convenience. If only a known integer-cell offset differs, a window/array offset may avoid interpolation, but account for it explicitly. If source has non-affine georeferencing (GCP/RPC/geolocation arrays), use the corresponding transformer inputs; do not pretend an affine-only warp is equivalent.

### 2. Choose the destination grid for the objective

- To match an existing product or analysis grid, use a trusted reference raster's CRS, transform, width and height verbatim. This fixes both pixel size and alignment anchor.
- To create a new grid, state the destination CRS, resolution in destination units, coverage/extent, and alignment anchor. Snap bounds to that anchor and derive integer dimensions consistently. Transform coverage into the destination CRS with care around projection curvature, poles, and the antimeridian.
- `calculate_default_transform()` is useful for estimating a single reprojection's output transform and shape. It is not a decision about a common grid: separately estimated outputs can have different origins/dimensions.
- Avoid blindly copying numeric pixel size between CRSs: units and ground scale may differ. Resolution should match the task and source information content, not an arbitrary “finest wins” rule. Document any coverage clipped or padded by the target extent.

### 3. Choose resampling by value meaning and scale change

Select separately per band; never apply one rule to a stack with heterogeneous semantics without checking.

| Data / intent | Usually consider | Main caution |
|---|---|---|
| Class codes, IDs, bit flags, exact sample preservation | nearest | Does not represent majority composition when aggregating |
| Categorical aggregation where majority class is desired | mode | Ties and class mixtures need a declared policy |
| Continuous field, modest interpolation/upsampling | bilinear | Produces interpolated values, not original observations |
| Smooth continuous display or a justified smooth field | cubic/Lanczos | Can overshoot, ring, or create extrema |
| Continuous downsampling where a weighted mean is meaningful | average | Mean is not automatically conservation of totals or area-weighted truth |
| Counts/totals or min/max constraints | purpose-specific sum/conservative method, min/max | Units, cell-area change, partial coverage, and conservation must be handled explicitly |

Nearest is the safe default for preserving discrete codes, but not automatically best for every analysis. Check GDAL/Rasterio version support before using newer algorithms such as sum or quantiles. Resampling cannot repair coarse source data or unsupported physical assumptions.

### 4. Preserve validity correctly

Establish which validity representation is authoritative. Make nodata explicit when it is correctly known; do not set zero as nodata if zero is in-domain. Handle per-band masks separately when needed. Rasterio/GDAL may prioritize an external/internal mask or alpha over nodata in mask reads, so inspect `mask_flag_enums`, `read_masks()`, `dataset_mask()`, alpha bands, and sidecar files rather than trusting a single nodata property.

For complex masks, do not assume a data warp has propagated every mask in the intended manner. Warp a validity mask explicitly (often nearest for Boolean validity), combine it with destination coverage, or use a documented mask-aware warp path. Test nodata boundaries: interpolation near invalid cells can produce artifacts or unexpectedly valid pixels. Preserve a useful output mask/nodata representation and describe it.

## Rasterio implementation pattern

This example aligns a conventional affine-georeferenced raster to a reference grid. It assumes a single known nodata value shared by bands and a simple dataset whose validity is adequately represented by that nodata value. It is a starting pattern, **not** a universal mask/RPC/GCP recipe.

```python
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

source_path = "source.tif"
reference_path = "reference.tif"
output_path = "aligned.tif"
resampling = Resampling.nearest  # choose per data semantics

with rasterio.open(reference_path) as ref, rasterio.open(source_path) as src:
    if ref.crs is None or src.crs is None:
        raise ValueError("Both source and reference need authoritative CRS metadata")
    if src.transform is None or ref.transform is None:
        raise ValueError("Affine transforms are required by this example")

    # Choose output dtype/nodata deliberately. Keep source dtype only when it can
    # represent the resampled values and chosen nodata without overflow/collision.
    out_dtype = src.dtypes[0]
    dst_nodata = src.nodata
    if dst_nodata is None:
        # Better to define a mask or select a safe sentinel after checking the
        # value domain; this example refuses to invent one.
        raise ValueError("Define a valid output nodata or implement mask handling")

    profile = src.profile.copy()
    profile.update(
        driver="GTiff",
        crs=ref.crs,
        transform=ref.transform,
        width=ref.width,
        height=ref.height,
        dtype=out_dtype,
        nodata=dst_nodata,
    )

    with rasterio.open(output_path, "w", **profile) as dst:
        for band in range(1, src.count + 1):
            destination = np.full(
                (ref.height, ref.width), dst_nodata, dtype=out_dtype
            )
            reproject(
                source=rasterio.band(src, band),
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
            dst.write(destination, band)

# Reopen and validate; successful writing is not sufficient proof.
with rasterio.open(output_path) as out, rasterio.open(reference_path) as ref:
    assert out.crs == ref.crs
    assert out.transform == ref.transform
    assert (out.width, out.height) == (ref.width, ref.height)
```

Practical implementation notes:

- `raster_grid.py` beside this skill provides `same_grid(a, b, transform_atol=...)` for checking the CRS, dimensions, and six Affine coefficients before deciding to warp. It fails closed on missing/invalid metadata. The default absolute transform tolerance is illustrative; select an appropriate tolerance for coordinate units/magnitude, and compare masks separately.

- `rasterio.band(src, band)` avoids loading an entire input array. For large datasets, GDAL/Rasterio process windows internally; use windowed IO or a VRT/warp pipeline if destination materialization is too large.
- Confirm all bands share the assumptions in this example. Per-band dtype/nodata or masks need per-band handling. For continuous bilinear/cubic resampling, use a floating output dtype if fractional interpolation values matter; integer output truncates/rounds or otherwise cannot preserve them. Preserve band descriptions, units, scale/offset, color interpretation, tags, and meaningful metadata deliberately; copying the whole profile can carry inappropriate creation options from the source.
- If source nodata is absent or wrong, correct it from evidence, not visual guesswork. For floating rasters, NaN and mask behavior should be verified in the actual file/driver/version.
- When matching the reference, `ref.transform`, `ref.width`, and `ref.height` are the grid definition. Do not derive a new transform from rounded bounds/resolution if exact pixel-for-pixel matching is required.
- For explicit target grids rather than references, build a Rasterio `Affine` transform and integer shape from the chosen anchor/resolution/extent, then pass those exact values to `reproject`.
- Consider writing to a temporary path and atomically replacing the destination after successful validation, especially for reproducible pipelines.

### Geographic validity gate after grid matching

Check one known location/landmark, a source footprint edge, a sharp categorical or terrain boundary, and a masked region where present. Compare output with original source meaning and valid coverage, not just target transform equality. If a class boundary shifts or a continuous maximum disappears due to resampling, quantify the effect at the process scale. If the sources describe different years, vertical datums or measurement definitions, flag that a successful alignment does not validate a change map or cellwise scientific comparison.

## Verification and expected outcomes

A correct alignment should satisfy **both** spatial and value checks:

1. Reopen output after closing the writer. Verify CRS, transform, width, height, bounds, band count, dtype, and nodata/mask representation. For exact reference-grid alignment, assert transform and dimensions equal the reference rather than comparing only printed bounds.
2. Check overlap and valid-data coverage. Compare source/output masks at edges and nodata transitions; confirm areas outside source coverage are invalid, and valid zeroes remain valid where expected.
3. For categorical data, exclude invalid pixels and assert output codes are a subset of the allowed source classes. For continuous data, inspect min/max, quantiles, edge behavior, and differences; cubic-like methods can overshoot.
4. Use known landmarks or stable control locations where available. Compare world coordinates of corresponding pixel centers, not just raster extents. Visualize checkerboard/edge overlays or a difference image when useful; visual similarity alone is not a quantitative check.
5. For an identity warp on the same grid with nearest resampling and matching nodata semantics, valid pixels should be unchanged. For actual resampling, compare expected sampled values or task-relevant statistics over common valid coverage; only enforce mean/total conservation if that property is mathematically expected for the data and projection.
6. Report target-grid definition, method by band, nodata/mask treatment, coverage lost/added, software versions, validation performed, and unresolved source uncertainty.

Common failure patterns: same CRS mistaken for same grid; half-pixel “fixes” added without evidence; independently calculated default output grids assumed identical; transformed bounds treated as exact footprints; categorical values interpolated into nonexistent classes; nodata sentinel colliding with real values; mask sidecars ignored; output transform copied but width/height changed; source profile copied with incompatible dtype/driver settings; output metadata checked but spatial values never checked.

## Evidence and limitations

The guidance follows the official GDAL raster data model's affine corner convention; official Rasterio/GDAL warp documentation for destination transforms, grids, nodata and resampling; and Rasterio mask documentation for mask representations and precedence. Library docs describe mechanics, not universal scientific choices. The method-selection advice is conditional on value semantics and analytical goals. No package-level integration test or independent evaluation is claimed for this prose; test the installed stack and representative inputs before operational use.

## Decision rules and supporting evidence

### grid-compare-before-warp

When: Before aligning rasters for pixelwise comparison, mosaicking, or joint analysis.

Action: Determine which geographic phenomena, observation periods, spatial supports and physical or categorical quantities must become comparable before testing whether grids coincide. Then compare CRS, full affine transform (including rotation/shear), dimensions, bounds, and mask; if grid definitions match within a deliberately chosen numeric tolerance and represent same pixel lattice, avoid resampling. Matching CRS or resolution alone is not enough. If metadata says no CRS or georeferencing is ambiguous (e.g. affine and GCPs conflict), pause and resolve from authoritative metadata/control points rather than guessing.

Limits: Affine equality is not evidence that source observations are accurately geolocated or scientifically comparable. Distinct grids may be deliberately compatible under a known integer pixel offset, but only if operation accounts for it explicitly.

Check: Reopen datasets and compare normalized CRS representations, all six affine coefficients, dimensions and bounds; map selected pixel centers to world coordinates and confirm expected overlap and lattice offset.

Sources: [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.10/user/raster_data_model.html)

### choose-explicit-grid

When: Whenever a source must be resampled/reprojected or multiple sources must share a defined pixel lattice.

Action: Derive the desired target grid from the real phenomenon and necessary source-supported scale, not just a convenient reference raster or function output; preserve independent source uncertainty and coverage. Then use a trusted reference raster's CRS, transform, width and height when matching an established grid is the goal. Otherwise define target CRS, extent, resolution, and anchor from the analytical requirement; snap bounds to that anchor and calculate dimensions consistently. Treat calculate_default_transform as a convenient suggested per-raster output, not a shared-grid decision. Transform bounds/footprints carefully when projection curvature or antimeridian may make simple corner bounds inadequate.

Limits: Do not choose a target resolution by blindly copying numeric source pixel size across different CRSs; units and ground scale may differ. A reference grid may be inappropriate if projection distortions, temporal coverage, or resolution undermine the task.

Check: Record the grid definition before processing. Reopen result and assert CRS/transform/width/height match reference exactly or explicit target within numeric precision; check its footprint encloses intended area and overlaps source coverage.

Sources: [gdal raster reproject — GDAL documentation](https://gdal.org/en/latest/programs/gdal_raster_reproject.html), [Reprojection — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html)

### resampling-by-semantics

When: When grid mismatch requires interpolation, aggregation, or reprojection, choose the method independently per band based on what values mean and whether target pixels are finer or coarser.

Action: Use nearest for class codes, IDs, bit flags, and exact sample selection; mode is an alternative for categorical aggregation when majority class is intended. For continuous intensive fields, bilinear is a conservative smooth default for modest interpolation; cubic can sharpen but may overshoot, while average is useful for downsampling when the weighted mean over contributing pixels is the intended value. For totals/extensive values use a sum/conservative-area workflow only when units and conservation semantics justify it. Never apply one algorithm blindly to a multiband stack with differing semantics.

Limits: No interpolation method is universally best. Average does not guarantee conservation of totals; bilinear/cubic create values not observed, and categorical mode can tie. Reprojecting across different cell areas, nonlinear projections, or partial coverage changes the aggregation interpretation. Confirm GDAL/Rasterio versions before using newer methods.

Check: Assert categorical output values are from the allowed class set (with nodata excluded); inspect continuous differences and extrema for plausible behavior; if means/totals should be preserved, compare area-weighted statistics on valid common coverage within justified tolerances.

Sources: [gdal raster reproject — GDAL documentation](https://gdal.org/en/latest/programs/gdal_raster_reproject.html), [rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/api/rasterio.enums.html)

### preserve-validity

When: When resampling data with nodata, alpha, internal/external masks, or incomplete footprint.

Action: Determine the authoritative per-band or dataset mask and nodata semantics before warping; use explicit src_nodata/dst_nodata or a mask-aware workflow, and preserve output validity mask semantics. Do not use a plausible numeric sentinel (especially zero) unless metadata and value domain establish it is unambiguously invalid. Inspect edge/nodata boundaries for interpolation artifacts; if validity is critical, warp a separate validity mask with nearest or use explicitly documented mask propagation.

Limits: Rasterio's mask precedence and GDAL warp behavior can depend on source representation, per-band nodata and library versions. A dataset-wide mask may not represent every band's validity. Values adjacent to nodata can still contaminate interpolated values depending on configuration/algorithm.

Check: Reopen and compare output masks against expected source overlap, verify valid zero-valued pixels remain valid where appropriate, sample borders/nodata transitions, and inspect nodata value and masks for all bands.

Sources: [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html), [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html)

### warp-and-verify

When: After deciding that a raster needs grid alignment and before delivering outputs.

Action: Use Rasterio reproject with the full source georeferencing and an explicit destination CRS/transform/dimensions. Allocate destination arrays with deliberate dtype and nodata initialization; set source/destination nodata and resampling per band. For matching a reference, use its transform, width, height, CRS verbatim. Write profile metadata with appropriate output dtype/count/compression, but do not blindly copy incompatible source options; close/reopen and validate output.

Limits: Rasterio arguments and GDAL warp support vary by version; confirm local signatures and behavior, especially masks, multiple nodata values, RPC/GCP/geolocation inputs, and newer resampling algorithms. Affine-only template is not suitable if source is georeferenced only by RPC/GCP without appropriate transformer options.

Check: Check output file reopened successfully; exact grid metadata matches target; inspect masks/nodata and dtype; compare a stable known source point/location or reference raster, run categorical/continuous value checks, and report excluded/out-of-coverage regions.

Sources: [Reprojection — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html), [Reprojection — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The eight automated checks are builder-authored unit cases for same_grid; they are not independent reference answers and do not validate all conceptual resampling, mask, CRS-transformation, or geolocation guidance.
- One synthetic Rasterio 1.4.4 categorical warp was executed and checked for reference-grid metadata, class preservation, and nodata coverage; it is not broad integration or cross-version validation.
- Resampling choices remain conditional on data semantics, destination projection, scale change, and analytical purpose; consult source metadata and domain requirements.
- No independently supplied test suite or unseen-task evaluation was available. Verify behavior against the installed Rasterio/GDAL versions and representative project data.
