# Python GIS Skill: Raster Alignment

## Purpose

Use this skill to place one or more rasters onto a consistent spatial grid with Python. It covers grid alignment, reprojection, resampling, nodata handling, and verification.

**Important distinction:** matching raster grids is not the same as proving that features in the rasters are spatially co-registered. A warp can make two files share the same grid while real-world features remain displaced.

## When to use this skill

Apply it when asked to:

- Align rasters before pixel-by-pixel comparison, stacking, or modeling.
- Reproject rasters into a common coordinate reference system (CRS).
- Match a raster’s resolution, origin, extent, dimensions, and pixel layout to a reference raster.
- Create a common grid for several rasters.
- Diagnose why nominally similar rasters do not overlay or compare correctly.

Do not treat alignment as a substitute for georeferencing or image registration. If the source georeferencing is wrong, correct it first.

---

## Core concepts

A raster grid is defined by more than its CRS and resolution. For exact grid matching, consider all of the following:

1. **CRS** — the coordinate reference system, including datum and units.
2. **Affine transform** — maps pixel/line coordinates to map coordinates. It includes pixel size, origin, and possibly rotation or shear.
3. **Width and height** — the number of columns and rows.
4. **Bounds and extent** — the area covered by the grid.
5. **Pixel origin and grid phase** — where the grid begins relative to other grids.
6. **Nodata and validity masks** — which values represent missing or invalid observations.

Two rasters can have the same CRS and nominal resolution but still be misaligned because their origins differ by a fraction of a pixel. For direct cell-by-cell operations, the CRS, transform, width, and height should match.

### Pixel coordinates and affine transforms

Rasterio’s affine transform maps pixel-corner coordinates to map coordinates. Pixel `(row=0, col=0)` occupies a cell whose center is offset from its upper-left corner by half a pixel in each direction. Do not confuse cell centers, cell corners, bounds, and transform origins.

Most north-up rasters have a transform with:

- Positive x pixel size.
- Negative y pixel size.
- Zero rotation terms.

Rotated or sheared rasters are valid, but should not be silently treated as north-up grids.

### Alignment versus co-registration

- **Grid alignment:** output rasters have identical grid geometry.
- **Georeferencing:** a raster is assigned a mapping from pixels to ground coordinates.
- **Co-registration:** corresponding real-world features occupy corresponding locations.

Reprojecting to a reference grid guarantees grid geometry, not feature-level co-registration. If features still appear shifted, investigate georeferencing, control points, sensor models, datum transformations, or image registration.

---

## Choose the target grid

### Use a reference raster when

- Comparing or stacking data with an existing raster.
- A downstream process requires exact cell-for-cell matching.
- The reference raster’s CRS, extent, resolution, and dimensions are authoritative.

The reference raster’s **complete grid definition** is the target: CRS, transform, width, and height. Matching only its CRS and pixel size is insufficient.

### Build a new common grid when

- No single raster should define the output extent.
- The output must cover a union or intersection of several rasters.
- A standard grid, tile scheme, or known pixel origin is required.

Specify the target CRS, resolution, origin, and extent policy explicitly. Round bounds to the chosen grid so dimensions are integer numbers of pixels. Document whether the target covers the union, intersection, or a user-specified area.

### Do not assume these are equivalent

- “Same resolution” and “same grid.”
- “Same bounds” and “same grid.”
- GDAL’s target-aligned-pixels option (`-tap`) and exact alignment to a particular reference raster.

Target-aligned pixels generally snap bounds to a resolution-based lattice. That lattice may not share the reference raster’s origin.

---

## Choose a resampling method

Resampling estimates values on the target grid. It can change pixel values; it is not merely a metadata operation.

| Data type or use | Typical method | Notes |
|---|---|---|
| Classes, labels, land-cover codes, IDs | Nearest neighbour | Preserves class values. Usually the safest choice for categorical data. |
| Continuous fields, such as temperature or elevation | Bilinear | Smooth interpolation using nearby pixels. |
| Continuous fields where smoother results are appropriate | Cubic | Smoother, but may overshoot or create values outside the local range. |
| Downsampling continuous data | Average, where appropriate | Can reduce aliasing; verify that averaging is meaningful for the variable. |
| Counts, modes, or categorical aggregation | Mode or a domain-specific aggregation | Select based on what a coarser cell is intended to represent. |

Choose resampling based on the meaning of the data, not just its visual appearance. Repeated reprojection can degrade data; whenever practical, warp from the original source directly to the final grid.

---

## Recommended workflow

1. **Inspect inputs.** Read CRS, transform, dimensions, bounds, dtype, nodata, band count, and masks.
2. **Check georeferencing.** Confirm that each source has a valid CRS and spatial transform. Do not guess missing metadata.
3. **Define the target grid.** Use a reference raster or explicitly define CRS, transform, dimensions, and extent.
4. **Choose resampling.** Select a method suitable for the data semantics.
5. **Define nodata behavior.** Decide how invalid source pixels and target pixels outside source coverage will be represented.
6. **Warp once.** Reproject and resample directly to the final grid.
7. **Write output metadata.** Ensure the saved file reports the intended CRS, transform, dimensions, dtype, and nodata value.
8. **Verify grid and data.** Check exact grid metadata, valid-data coverage, and representative pixel values.
9. **Assess feature registration separately.** Overlay or compare known features if spatial accuracy matters.

---

## Python implementation: warp to a reference raster

This Rasterio example writes each source band onto the exact grid of a reference raster. It assumes the source and reference have valid CRS metadata. Set `dst_nodata` deliberately when the target may include areas outside the source.

```python
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import reproject


def warp_to_reference(
    source_path,
    reference_path,
    output_path,
    *,
    resampling=Resampling.nearest,
    dst_nodata=None,
    output_dtype=None,
):
    """Warp a raster onto the exact CRS and grid of a reference raster."""

    with rasterio.open(source_path) as src, rasterio.open(reference_path) as ref:
        if src.crs is None:
            raise ValueError(f"Source raster has no CRS: {source_path}")
        if ref.crs is None:
            raise ValueError(f"Reference raster has no CRS: {reference_path}")

        # Use the source nodata by default. If neither source nor destination
        # nodata is defined, zero is used to initialize the output; this is
        # safe only when the reference grid is fully covered by valid source
        # data or when zero is an acceptable fill value.
        if dst_nodata is None:
            dst_nodata = src.nodata

        dtype = np.dtype(output_dtype or src.dtypes[0])
        fill_value = dst_nodata if dst_nodata is not None else 0

        profile = src.profile.copy()
        profile.update(
            driver="GTiff",
            crs=ref.crs,
            transform=ref.transform,
            width=ref.width,
            height=ref.height,
            dtype=dtype.name,
            count=src.count,
            nodata=dst_nodata,
        )

        # Remove incompatible creation options inherited from some inputs.
        profile.pop("photometric", None)

        with rasterio.open(output_path, "w", **profile) as dst:
            for band_index in range(1, src.count + 1):
                source = src.read(band_index)

                destination = np.full(
                    (ref.height, ref.width),
                    fill_value=fill_value,
                    dtype=dtype,
                )

                reproject(
                    source=source,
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

                dst.write(destination, band_index)

    return Path(output_path)
```

### Notes on the example

- For categorical rasters, keep `Resampling.nearest`.
- For continuous rasters, select an appropriate method such as `Resampling.bilinear` or `Resampling.average`.
- If the source has no nodata value but has an internal validity mask or alpha band, do not assume that all pixels are valid. Handle that mask explicitly or use a warp workflow that honors it.
- If the output includes areas outside the source, define a destination nodata value that cannot be confused with valid data. For integer data, confirm that the chosen value is representable and unused.
- If output dtype differs from source dtype, check for truncation, overflow, or loss of precision. In particular, continuous interpolation may require a floating-point output.
- Multiband rasters can have different nodata or mask behavior by band. Adapt the workflow if that applies.
- For production use, consider preserving or deliberately rebuilding dataset masks, color interpretation, band descriptions, tags, and other metadata. A copied profile does not guarantee that all ancillary metadata remains appropriate.

---

## GDAL alternative

GDAL can also warp directly to a reference grid. When exact dimensions and geotransform must match a reference, pass those target values explicitly rather than relying only on target resolution or aligned-pixel snapping.

Conceptually, use `gdal.Warp` with:

- The target CRS.
- The reference bounds.
- The reference width and height, or an explicitly specified target geotransform and dimensions.
- A resampling method appropriate to the data.
- Explicit source and destination nodata settings.

CLI `gdalwarp` is useful for batch workflows. Confirm the resulting transform and dimensions after writing; successful command execution alone does not prove exact grid matching.

---

## Aligning several rasters to a newly defined grid

For multiple inputs without an authoritative reference:

1. Choose the target CRS.
2. Transform each input’s extent into that CRS.
3. Choose a resolution appropriate to the data and analysis.
4. Choose a stable grid origin or snapping convention.
5. Compute the intended union or intersection of transformed extents.
6. Snap the selected bounds to the grid origin and resolution.
7. Derive integer width and height from the snapped bounds.
8. Warp every raster using the exact same target CRS, transform, width, and height.

Avoid independently calculating a “default” transform for each input: different resulting origins or dimensions can prevent pixel-by-pixel comparison. Rasterio’s `calculate_default_transform` is useful for choosing a destination grid for an individual reprojection, but it does not by itself establish a shared grid across several rasters.

---

## Common errors and remedies

### Same CRS and resolution, but pixels still do not match

**Cause:** Different origins, bounds, dimensions, or fractional-pixel offsets.

**Remedy:** Compare CRS, full affine transforms, width, and height. Warp each raster to one exact reference grid.

### Output has unexpected dimensions or extent

**Cause:** The warp inferred bounds or resolution, or a snapping option changed the extent.

**Remedy:** Define the target transform and dimensions explicitly. Inspect the written file, not just the requested parameters.

### Categorical values become invalid codes

**Cause:** Bilinear, cubic, or average resampling was used on class values.

**Remedy:** Recreate the output using nearest-neighbour or an explicitly chosen categorical aggregation.

### Borders contain zeros that look like real observations

**Cause:** Uncovered target pixels were initialized to zero while zero is a valid value.

**Remedy:** Use an explicit, safe nodata value or a validity mask. Verify the output’s valid-data footprint.

### Missing or incorrect CRS

**Cause:** Metadata was absent, assigned incorrectly, or confused with reprojection.

**Remedy:** Establish the correct source CRS before warping. Assigning a CRS label changes metadata; it does not transform coordinates.

### Source and destination nodata are confused

**Cause:** Source nodata was not excluded during interpolation, or output nodata was not recorded.

**Remedy:** Set source and destination nodata deliberately and check masks. Do not choose a nodata sentinel that may occur in valid data.

### Correct grid, but features remain offset

**Cause:** The input is misgeoreferenced or the rasters are not co-registered.

**Remedy:** Investigate control points, datum transformations, sensor models, or image registration. Do not repeatedly resample in an attempt to fix a spatial displacement.

### Values are clipped or changed unexpectedly

**Cause:** Output dtype cannot represent interpolated values, or integer conversion discarded fractions.

**Remedy:** Select an output dtype appropriate to the data and resampling method. Check value ranges and precision after writing.

### Alignment appears correct only in a viewer

**Cause:** Display reprojection or on-the-fly rendering hides differences in stored grids.

**Remedy:** Inspect the rasters’ stored metadata and compare grids programmatically.

---

## Verification

### Verify exact grid equality

For cell-by-cell operations, confirm that all aligned outputs match the reference in:

- CRS.
- Affine transform.
- Width and height.

```python
import rasterio


def assert_same_grid(raster_path, reference_path):
    with rasterio.open(raster_path) as ds, rasterio.open(reference_path) as ref:
        if ds.crs != ref.crs:
            raise AssertionError(f"CRS differs: {ds.crs} != {ref.crs}")
        if ds.transform != ref.transform:
            raise AssertionError(
                f"Transform differs: {ds.transform} != {ref.transform}"
            )
        if ds.width != ref.width or ds.height != ref.height:
            raise AssertionError(
                f"Shape differs: {(ds.height, ds.width)} != "
                f"{(ref.height, ref.width)}"
            )
```

Exact transform equality is appropriate when the files were generated from the same reference grid. If grids were computed independently, inspect numeric differences and tolerances carefully; do not accept a tolerance that permits meaningful subpixel shifts.

### Verify data and nodata

After writing, check:

- The output opens successfully.
- The valid-data mask is nonempty and has plausible coverage.
- Nodata is recorded as intended.
- Values fall within expected ranges.
- The output dtype is appropriate.
- Representative pixels agree with expected source values after accounting for the resampling method and reprojection.

For a same-CRS, same-resolution, integer-pixel shift with nearest-neighbour resampling, sample values can often be compared directly after accounting for the offset. For a reprojection or interpolating resampler, exact equality is generally not expected.

### Verify spatial correctness separately

Grid checks prove that files share a grid; they do not prove that the source features are correctly located. For spatial accuracy, inspect overlays, known control points, edges, or stable features at an appropriate scale. Quantify residual offsets when accuracy requirements matter.

---

## Assumptions and decision rules

- Source georeferencing and CRS metadata are correct unless explicitly identified otherwise.
- The target grid is intentional and appropriate for the analysis.
- Resampling is selected according to data meaning.
- Nodata and masks are treated as data validity information, not ordinary pixel values.
- Any output fill value is distinguishable from valid data, or coverage is known to be complete.
- A raster warp changes the sampling grid; it does not repair incorrect source coordinates or guarantee feature-level registration.

When uncertain, ask which raster should define the reference grid, what area the output should cover, how nodata should be represented, and whether the data are categorical or continuous.