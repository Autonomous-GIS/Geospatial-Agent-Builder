# Raster Compatibility Assessment

## Purpose

Assess whether two or more raster datasets can be safely compared, combined, stacked, masked, or used together in a GIS analysis. Identify incompatibilities, distinguish harmless metadata differences from analysis-breaking differences, and recommend or perform the minimum necessary preprocessing.

A raster is **compatible** only relative to a task. Two rasters may share a CRS but still be unsuitable for pixel-by-pixel operations because their grids, masks, units, or meanings differ.

## When to Use This Skill

Use this skill when asked to:

- Check whether rasters align or can be combined.
- Prepare rasters for pixel-wise arithmetic, classification, change detection, modeling, mosaicking, or stacking.
- Diagnose mismatched dimensions, extents, resolutions, CRS, NoData, or band structures.
- Decide whether a raster should be reprojected, resampled, cropped, or otherwise normalized.

Do not assume that matching file dimensions or matching CRS alone establishes compatibility.

## Compatibility Dimensions

Assess these dimensions separately and state which are required for the intended operation.

1. **Coordinate reference system (CRS)**
   - Compare full CRS definitions, not just EPSG labels when definitions may differ.
   - Check whether each raster has a defined CRS.
   - A missing or incorrect CRS is not safely repaired by assigning a CRS unless the raster’s actual coordinate system is known. Reprojection changes coordinates; CRS assignment does not.

2. **Grid geometry**
   - Width and height.
   - Affine transform: origin, pixel size, rotation or shear.
   - Pixel alignment: whether pixel boundaries coincide.
   - For direct cell-by-cell operations, the rasters generally need the same CRS, dimensions, and affine transform, within a justified numerical tolerance.

3. **Spatial coverage**
   - Bounds and overlap.
   - Whether one raster fully covers another or only partially overlaps.
   - Whether the intended output extent is the intersection, union, or a chosen reference grid.

4. **Resolution**
   - Pixel dimensions in map units, including their signs and orientation.
   - Equal nominal resolution does not imply aligned grids.
   - A resolution comparison is meaningful only in the CRS units; geographic degrees are not uniform ground distances.

5. **Validity and NoData**
   - Explicit NoData value, internal mask, alpha band, and valid-data footprint.
   - NoData must not be treated as a real measurement.
   - Different NoData encodings can still be compatible if masks are handled correctly.

6. **Band structure and interpretation**
   - Band count, descriptions, color interpretation, and expected band order.
   - A single-band elevation raster is not semantically interchangeable with a single-band class raster.

7. **Data type, scale, and offset**
   - Storage dtype, scale, and offset may affect interpretation and precision.
   - Check whether values are raw encoded integers or physical values.
   - Ensure output dtype can represent the result without overflow or unintended rounding.

8. **Measurement meaning**
   - Units, variable, time period, vertical datum, classification scheme, and measurement method.
   - Metadata compatibility does not prove that the data represent the same phenomenon or temporal snapshot.

## Task-Specific Requirements

| Intended task | Typical requirements |
|---|---|
| Pixel-by-pixel arithmetic or comparison | Same CRS, dimensions, transform, and compatible valid-data masks; compatible units and meanings |
| Raster stack / model input | Common grid and extent, consistent band ordering, known units and NoData handling |
| Mosaic | Compatible CRS, band semantics, dtype, and resolution or an explicit target grid; define overlap precedence |
| Overlay or zonal analysis | CRS compatibility and valid geometry; exact grids may not be required |
| Visual comparison | Common display CRS and comparable stretch may suffice; this does not establish analytical compatibility |

## Recommended Assessment Workflow

1. **Clarify the operation.** Determine whether the user needs exact cell alignment, shared coverage, or only compatible coordinate systems.
2. **Inspect metadata for every input.** Record CRS, dimensions, transform, bounds, resolution, dtype, band count, NoData, masks, and relevant tags.
3. **Compare grid geometry.** Treat equality of CRS, transform, width, and height as the primary test for direct cell-by-cell compatibility.
4. **Compare coverage and valid-data footprints.** Distinguish spatial extent from the locations that contain valid observations.
5. **Check semantics.** Confirm units, variable names, dates, band order, scale/offset, and categorical versus continuous interpretation.
6. **Choose the least destructive remedy.** Prefer alignment to a deliberate reference grid. Avoid unnecessary reprojection or resampling.
7. **Verify the processed outputs.** Reopen them and confirm their metadata and masks, then perform content-level checks appropriate to the task.
8. **Report findings and assumptions.** Identify which conditions passed, failed, or could not be verified, and explain the proposed action.

## Python Metadata Inspection

Use Rasterio for common GeoTIFF and GDAL-supported raster formats. Open datasets in context managers so files are closed reliably.

```python
from pathlib import Path
import rasterio

def inspect_raster(path):
    path = Path(path)
    with rasterio.open(path) as ds:
        return {
            "path": str(path),
            "crs": ds.crs,
            "width": ds.width,
            "height": ds.height,
            "count": ds.count,
            "transform": ds.transform,
            "bounds": ds.bounds,
            "resolution": ds.res,
            "dtype": ds.dtypes,
            "nodata": ds.nodata,
            "descriptions": ds.descriptions,
            "colorinterp": ds.colorinterp,
            "scales": ds.scales,
            "offsets": ds.offsets,
            "mask_flags": ds.mask_flag_enums,
            "tags": ds.tags(),
        }

info = inspect_raster("input.tif")
print(info)
```

Also inspect per-band tags when band-specific units or meanings may be stored there:

```python
with rasterio.open("input.tif") as ds:
    for band in range(1, ds.count + 1):
        print(band, ds.tags(band))
```

Rasterio exposes metadata, but formats and producers may store important semantics in nonstandard tags. Confirm units and meanings from authoritative project documentation when they are not explicit.

## Grid Comparison

For direct pixel-by-pixel use, compare CRS, dimensions, and the complete affine transform. A transform contains more information than resolution and bounds; it captures pixel origin and any rotation or shear.

```python
import numpy as np
import rasterio

def compare_grids(path_a, path_b, transform_atol=1e-9):
    with rasterio.open(path_a) as a, rasterio.open(path_b) as b:
        same_crs = a.crs == b.crs
        same_shape = (a.width, a.height) == (b.width, b.height)
        same_transform = np.allclose(
            tuple(a.transform),
            tuple(b.transform),
            rtol=0,
            atol=transform_atol,
        )
        return {
            "same_crs": same_crs,
            "same_shape": same_shape,
            "same_transform": same_transform,
            "pixelwise_grid_compatible": (
                same_crs and same_shape and same_transform
            ),
            "a_transform": a.transform,
            "b_transform": b.transform,
            "a_bounds": a.bounds,
            "b_bounds": b.bounds,
        }
```

Choose transform tolerance with care. It is in coordinate units and should be small relative to the pixel size. Do not use a broad tolerance to conceal a real half-pixel shift. For strict workflows, require exact transform equality or document why a tolerance is justified.

CRS equality alone does not establish grid compatibility. Likewise, matching bounds and resolution can conceal different pixel origins.

## Coverage and Overlap

Check whether rasters overlap and whether one covers the other. Bounds provide an initial test, but rotated rasters and irregular valid-data masks require more careful footprint handling.

```python
def bounds_overlap(a_bounds, b_bounds):
    return not (
        a_bounds.right <= b_bounds.left
        or b_bounds.right <= a_bounds.left
        or a_bounds.top <= b_bounds.bottom
        or b_bounds.top <= a_bounds.bottom
    )
```

Use this simple bounds check only when the rasters use the same coordinate system and their bounds are axis-aligned. For different CRSs, transform geometries into a common CRS before comparing coverage. For accurate footprint or valid-data comparisons, use raster masks and vector geometry operations rather than bounds alone.

## Masks and NoData

Prefer masks over direct comparisons to a NoData number. A raster may use an internal mask or alpha band, and a valid sample may equal the numeric NoData value if metadata is wrong.

```python
with rasterio.open("input.tif") as ds:
    data = ds.read(1, masked=True)
    valid = ~data.mask
```

Before arithmetic:

- Read each input with its mask.
- Define whether output is valid only where **all** inputs are valid or where a particular subset is valid.
- Set output NoData and mask consistently.
- Avoid replacing NoData with zero unless zero is known to be a valid and intended value.
- Check for NaN and infinity separately when floating-point rasters are involved.

## Reprojection, Resampling, and Alignment

When grids differ, select a **target grid** explicitly. Common choices are a trusted reference raster, a documented analysis grid, or a grid derived from a chosen CRS, resolution, origin, and extent.

Use `rasterio.warp.reproject` or higher-level tools such as `rioxarray.reproject_match`. Reprojecting is not merely metadata editing: it maps data onto a new grid and may change values.

Resampling guidance:

- **Nearest neighbor:** categorical classes, IDs, masks, and labels. Preserves original class values.
- **Bilinear:** many continuous surfaces where smooth interpolation is appropriate.
- **Cubic:** some continuous imagery; can overshoot and create values outside the input range.
- **Average or sum:** suitable only when the aggregation matches the variable and scale, such as aggregating densities or totals with a clearly defined interpretation.
- For downsampling continuous data, consider an appropriate aggregation or anti-aliasing method.
- For upsampling, recognize that new pixels are interpolated, not new observations.

Do not select a resampling method solely because it is the default. The choice depends on whether values are categories, intensive measurements, extensive quantities, or something else.

Example: warp a single-band source to a reference raster’s grid.

```python
import rasterio
from rasterio.warp import reproject, Resampling

def warp_to_reference(source_path, reference_path, output_path, resampling):
    with rasterio.open(source_path) as src, rasterio.open(reference_path) as ref:
        profile = src.profile.copy()
        profile.update(
            crs=ref.crs,
            transform=ref.transform,
            width=ref.width,
            height=ref.height,
        )

        # Preserve source NoData when defined. For production workflows,
        # choose and validate an output dtype and NoData value explicitly.
        with rasterio.open(output_path, "w", **profile) as dst:
            for band in range(1, src.count + 1):
                reproject(
                    source=rasterio.band(src, band),
                    destination=rasterio.band(dst, band),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    src_nodata=src.nodata,
                    dst_transform=ref.transform,
                    dst_crs=ref.crs,
                    dst_nodata=src.nodata,
                    resampling=resampling,
                )

            # The profile comes from the source; copy relevant band metadata
            # where needed and verify the result after writing.
            dst.update_tags(**src.tags())
```

For a categorical raster, call with `Resampling.nearest`; for a continuous raster, choose an appropriate method such as `Resampling.bilinear` only when its assumptions fit the data.

### Implementation cautions

- If the source has no CRS, do not warp it until its CRS is known.
- Verify that the output dtype and NoData are representable and suitable.
- For multiband sources, confirm that all bands share the intended grid and that band-specific metadata is preserved as needed.
- The example uses the source profile; some drivers require profile cleanup or adjustments when changing dimensions, compression, tiling, or dtype.
- For robust production code, create and write the destination mask explicitly when the source uses masks that are not represented by `src.nodata`.
- For exact control over target extent, resolution, and alignment, construct the destination grid deliberately rather than relying on automatic defaults.

## Value and Semantic Compatibility

Even perfectly aligned rasters can be incompatible for analysis.

Check:

- Are values in the same units? For example, meters versus feet.
- Are scale and offset applied, or are stored values encoded integers?
- Do categorical codes have the same class definitions?
- Do temporal periods match the intended analysis?
- Are elevation rasters referenced to compatible vertical datums?
- Are bands in the same order and do they represent the same variables?
- Are values densities, totals, proportions, indices, or classes? These require different aggregation and arithmetic rules.

Do not infer semantics from dtype, filename, or appearance alone. If metadata is insufficient, report the uncertainty and request or consult authoritative documentation.

## Common Errors and How to Avoid Them

- **Only comparing CRS:** also compare transform, shape, coverage, masks, and semantics.
- **Confusing CRS assignment with reprojection:** assignment changes metadata only; reprojection changes coordinates and resamples data.
- **Assuming equal resolution means aligned pixels:** origins can differ, including by half a pixel.
- **Ignoring NoData or masks:** this can create false zeros, invalid arithmetic, or misleading statistics.
- **Using bilinear or cubic resampling on classes:** this invents values that have no categorical meaning.
- **Using nearest neighbor for every continuous surface:** this may produce blocky results or poor downsampling.
- **Mixing units or scale/offset conventions:** numerical operations may be wrong despite matching grids.
- **Using bounds as a complete footprint test:** bounds do not reveal internal gaps or valid-data masks.
- **Trusting filenames or metadata without validation:** metadata can be absent, stale, or incorrect.
- **Using an arbitrary transform tolerance:** a permissive tolerance can hide a meaningful grid shift.
- **Forcing a common grid without documenting it:** the chosen extent, origin, resolution, and resampling method affect results.

## Verification After Processing

After reprojection, resampling, cropping, or alignment:

1. Reopen every output and confirm CRS, width, height, transform, bounds, dtype, band count, and NoData or mask.
2. Compare output grid metadata against the intended reference grid.
3. Confirm that valid-data footprints and overlap are plausible.
4. Check for unexpected empty outputs, all-NoData bands, or implausible value ranges.
5. Compare statistics before and after processing where meaningful; account for expected changes caused by resampling.
6. For nearest-neighbor categorical outputs, verify that output class values are drawn from the expected class set.
7. For numerical products, inspect representative pixels or windows against independently calculated expectations.
8. Where possible, run tests on a small known fixture with known CRS, transform, masks, and expected values.

A successful metadata check establishes grid properties, not scientific validity. Validate both the geospatial structure and the meaning of the output.

## Expected Assessment Output

Provide a concise but reproducible report containing:

- Inputs examined and available metadata.
- Whether they are compatible for the requested operation.
- Each failed or uncertain compatibility dimension.
- Whether the mismatch is structural, semantic, or both.
- Recommended target grid and preprocessing, if needed.
- Resampling and mask policy, with rationale.
- Assumptions and unresolved questions.
- Verification checks performed and their results.

Use explicit conclusions such as:

- **Compatible for pixel-wise analysis:** required grid, mask, and semantic conditions are satisfied.
- **Grid-compatible, semantics unverified:** spatial structure matches, but units or meaning could not be confirmed.
- **Not directly compatible:** name the mismatch and the required normalization.
- **Insufficient information:** state what must be established before a safe decision can be made.

## Assumptions

- The intended operation determines the necessary level of compatibility.
- Raster metadata is informative but may be incomplete or incorrect.
- Any tolerance, target grid, resampling method, and NoData policy must be justified by the analysis.
- Reprojection and resampling can alter values and should be treated as analytical transformations, not cosmetic corrections.