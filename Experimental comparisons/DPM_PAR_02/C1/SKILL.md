# Raster Alignment for Python GIS

## Purpose

Use this skill to align one or more raster datasets to a common spatial grid in Python. Raster alignment means matching the grid geometry—coordinate reference system (CRS), pixel size, grid origin, width, and height—so that corresponding pixel indices refer to the same ground locations.

Alignment is necessary before pixel-by-pixel comparison, arithmetic, stacking, classification comparison, or many machine-learning workflows. It does **not** mean merely making rasters look the same size or reprojecting them to the same CRS.

## Core concepts

A raster grid is defined by:

- **CRS**: the coordinate system in which the raster is located.
- **Transform**: the affine mapping from pixel coordinates to map coordinates. It encodes pixel size, rotation or skew, and grid origin.
- **Width and height**: the number of columns and rows.
- **Extent**: the spatial bounds covered by the grid.
- **Pixel interpretation**: whether values represent pixel areas or pixel points, as recorded by format metadata where available.
- **NoData and masks**: indicators for cells without valid observations.

Two rasters are on the same grid only when their CRS, transform, width, and height match. Matching CRS and resolution alone is not sufficient: rasters with different origins can have shifted cell boundaries.

A north-up raster commonly has a transform of the form:

```text
(x_origin, pixel_width, 0, y_origin, 0, -pixel_height)
```

The negative height reflects rows progressing downward while northing decreases. Do not assume every raster is north-up; inspect the transform.

## Choose the target grid

Prefer an existing, trusted raster as the **reference grid** when the analysis requires exact alignment with that dataset. Copy its CRS, transform, width, and height.

If no reference raster exists, define a grid explicitly:

1. Choose a suitable projected CRS for the analysis. Geographic coordinates in degrees are usually inappropriate for analyses requiring uniform ground distances or areas.
2. Choose a pixel size and grid origin.
3. Choose an extent and define how it maps to integer rows and columns.
4. Decide whether the output covers the full extent, the intersection of inputs, or a specific area of interest.
5. Record the choices so the grid can be recreated.

Do not derive each output grid independently from each input if the outputs must align. Small differences in bounds or rounding can produce different origins or dimensions.

## Select a resampling method

Resampling changes values when a source grid is mapped to a different grid. Choose it based on the meaning of the data:

| Data type or use | Common choice | Notes |
|---|---|---|
| Classes, labels, IDs, land-cover codes | `nearest` | Preserves original category values. |
| Continuous fields, such as elevation or temperature | `bilinear` | Smooth interpolation; changes values. |
| Continuous fields where a smoother result is desired | `cubic` | Uses a larger neighborhood and can overshoot. |
| Downsampling continuous data | `average` | Useful for aggregating values; not equivalent to ordinary interpolation. |
| Downsampling categorical data | `mode` | Selects the most frequent class where supported. |
| Counts or totals | Depends on meaning | Choose a method that preserves the intended quantity; interpolation may not. |

Nearest-neighbor resampling is often appropriate when values must remain unchanged, but it is not automatically appropriate for all data. Resampling is not a substitute for domain-specific aggregation.

Resampling may be unnecessary when the source already has the exact target grid. In that case, verify the grid and avoid rewriting the data merely to “align” it.

## Recommended workflow

1. Inspect every input: CRS, transform, dimensions, bounds, band count, dtype, nodata, masks, and resolution.
2. Identify the target grid and intended output coverage.
3. Choose a resampling method for each band or dataset.
4. Reproject or resample each input directly to the target grid.
5. Preserve or deliberately define nodata and mask behavior.
6. Check output metadata and valid-data coverage.
7. Validate pixel-level results against expectations before using the aligned data.

If the source and target grids have identical CRS, transform, width, and height, no reprojection is needed. If any of these differ, use a geospatial warp/reprojection operation rather than resizing an array.

## Rasterio implementation: align to a reference raster

This example writes a single-band source raster onto the exact grid of a single-band reference raster. Change the resampling method according to the data. For multi-band data, apply the operation to each band and set the output band count and dtype deliberately.

```python
from pathlib import Path

import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling


def align_single_band(
    source_path,
    reference_path,
    output_path,
    resampling=Resampling.nearest,
    dst_dtype=None,
    dst_nodata=None,
):
    """Warp a single-band raster onto the exact grid of a reference raster."""
    source_path = Path(source_path)
    reference_path = Path(reference_path)
    output_path = Path(output_path)

    if source_path.resolve() == output_path.resolve():
        raise ValueError("Output must not overwrite the source raster.")
    if reference_path.resolve() == output_path.resolve():
        raise ValueError("Output must not overwrite the reference raster.")

    with rasterio.open(source_path) as src, rasterio.open(reference_path) as ref:
        if src.count < 1 or ref.count < 1:
            raise ValueError("Source and reference must each contain at least one band.")
        if src.crs is None or ref.crs is None:
            raise ValueError("Source and reference must both have a defined CRS.")

        source = src.read(1, masked=True)

        # If not specified, retain the source dtype. Use a suitable floating
        # dtype explicitly if interpolation or source values require it.
        output_dtype = np.dtype(dst_dtype or src.dtypes[0])

        # Prefer the source nodata value when valid for the output dtype.
        # For a new nodata value, choose one that cannot be confused with valid data.
        if dst_nodata is None:
            dst_nodata = src.nodata

        if dst_nodata is not None:
            try:
                np.array(dst_nodata, dtype=output_dtype)
            except (TypeError, ValueError, OverflowError) as exc:
                raise ValueError(
                    f"nodata value {dst_nodata!r} is not representable "
                    f"by output dtype {output_dtype}"
                ) from exc

        fill_value = dst_nodata if dst_nodata is not None else 0
        destination = np.full(
            (ref.height, ref.width),
            fill_value,
            dtype=output_dtype,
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

        profile = ref.profile.copy()
        profile.update(
            driver="GTiff",
            count=1,
            dtype=output_dtype.name,
            nodata=dst_nodata,
            compress="deflate",
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with rasterio.open(output_path, "w", **profile) as dst:
            dst.write(destination, 1)

    return output_path
```

Example:

```python
from rasterio.warp import Resampling

align_single_band(
    source_path="input_classes.tif",
    reference_path="reference_grid.tif",
    output_path="aligned_classes.tif",
    resampling=Resampling.nearest,
)
```

For continuous data, a call such as `resampling=Resampling.bilinear` may be suitable. Consider using a floating-point output dtype if the chosen interpolation creates fractional values. Do not convert continuous values to an integer dtype without considering truncation or rounding.

### Important implementation notes

- `src_nodata` and `dst_nodata` are separate decisions. A source nodata value may not be suitable for the output dtype or may collide with valid values.
- If no unambiguous nodata value exists, use a dataset mask or an appropriate output format/workflow that preserves validity information. Do not silently treat a real value, such as zero, as nodata.
- A masked array, alpha band, internal mask, and explicit nodata metadata are not interchangeable in all workflows. Inspect how the source encodes invalid pixels. Test mask preservation when it matters.
- The example handles one band. For multiband rasters, warp each band with the appropriate resampling and nodata policy, and preserve or set band descriptions, color interpretation, scale, offset, tags, and masks as needed.
- If the reference grid is rotated or skewed, Rasterio can use its affine transform, but downstream tools must also support that grid. Do not replace the transform with a north-up transform unless that is intentional.
- Always write to a new file first. Validate it before replacing any existing deliverable.

## Creating a new target grid

When there is no reference raster, specify the grid explicitly rather than allowing each warp to choose a slightly different one. A target grid needs a CRS, transform, width, and height.

For north-up grids with resolution `(xres, yres)` and bounds `(left, bottom, right, top)`, dimensions should be calculated consistently:

```text
width  = number of columns covering the chosen x extent
height = number of rows covering the chosen y extent
```

If bounds do not fall exactly on pixel boundaries, decide whether to round outward (cover the full requested extent) or inward (cover only fully contained pixels). Snap bounds to a fixed grid origin when repeatable alignment across projects is required. Document the rounding rule and origin.

`rasterio.warp.calculate_default_transform` is useful for estimating a destination transform and dimensions for a reprojection. Its result is appropriate for deriving an individual warp, but independently calculating defaults for multiple inputs does not guarantee identical grids. Calculate the target grid once, then pass that same CRS, transform, width, and height to every warp.

GDAL `Warp` can also be used. For example, its options can specify a target CRS, target extent, and target resolution. Options such as target-aligned pixels can snap bounds to resolution multiples, but they do not by themselves guarantee alignment to an arbitrary reference raster’s origin and dimensions. When exact reference-grid matching is required, use the reference grid’s complete geometry or explicitly provide the equivalent target geometry.

## Common errors and how to avoid them

- **Matching CRS but not the grid:** Same CRS and resolution can still have different origins. Compare the full transform and dimensions.
- **Using array resizing:** Image-resize functions do not understand CRS, affine transforms, or nodata. Use a geospatial warp.
- **Using the wrong resampling method:** Interpolating class codes invents values; nearest-neighbor may be inappropriate for continuous aggregation. Choose based on data semantics.
- **Ignoring pixel size units:** A resolution of `10` means different things in meters and degrees. Check the CRS units.
- **Assuming bounds alone identify a grid:** Different width/height rounding can alter pixel size or origin. Verify the transform and dimensions.
- **Treating zero as nodata without evidence:** Zero may be a valid measurement or class. Inspect metadata and valid-data conventions.
- **Using an integer dtype for interpolated values:** Fractional results can be rounded, truncated, or lost. Choose an appropriate output dtype.
- **Misinterpreting nodata propagation:** Nodata handling can affect interpolation near edges and across invalid regions. Check output masks and boundary pixels.
- **Ignoring rotated grids or non-affine georeferencing:** GCP- or RPC-based datasets may require source-specific transformation options or an orthorectification workflow. Do not assume the affine transform alone fully describes geolocation.
- **Assuming reprojection preserves values:** Changing the grid can change values through resampling, even if the CRS is unchanged.
- **Aligning to the wrong extent:** The reference raster determines output coverage in the example. Confirm that this is the intended extent and that clipping is acceptable.
- **Dropping metadata:** Rewriting a raster can lose tags, band descriptions, scale/offset, color tables, masks, or overviews. Copy or recreate required metadata explicitly.

## Expected outcomes

A correctly aligned output should have the target CRS, transform, width, and height. It should overlay the reference grid cell-for-cell. Its values may differ from the source because of reprojection, resampling, nodata handling, or clipping to the target extent. Those differences should match the chosen method and data semantics.

An aligned output is not necessarily more accurate than its source. Alignment changes the sampling representation; it does not correct inaccurate georeferencing or improve source resolution.

## Verification

### 1. Check grid geometry

```python
import rasterio


def same_grid(path_a, path_b):
    with rasterio.open(path_a) as a, rasterio.open(path_b) as b:
        return (
            a.crs == b.crs
            and a.width == b.width
            and a.height == b.height
            and a.transform == b.transform
        )


if not same_grid("aligned.tif", "reference_grid.tif"):
    raise ValueError("Output does not exactly match the reference grid.")
```

Exact transform comparison is appropriate when the output was written using the reference transform. For independently specified grids, compare transform coefficients with an explicitly chosen numerical tolerance rather than relying on rounded printed values.

### 2. Check validity and value ranges

```python
import numpy as np
import rasterio

with rasterio.open("aligned.tif") as ds:
    data = ds.read(1, masked=True)
    valid = data.compressed()

    print("Shape:", data.shape)
    print("Valid pixels:", valid.size)
    if valid.size:
        print("Min/max:", valid.min(), valid.max())
```

Check that the output has a plausible number of valid pixels, expected value range, and expected class set or numeric behavior. Compare against the source and study area, accounting for changed grid, clipping, and resampling.

### 3. Check spatial coverage

Inspect bounds and compare them with the intended target extent. Confirm that the output has not lost needed coverage or introduced unexpected empty margins. When using a reference grid, output bounds should match the reference grid’s bounds.

### 4. Check visually and at sample locations

Plot the output and reference together, preferably with boundaries, known control features, or a hillshade where appropriate. Inspect edges and known locations. For a pixel-level test, verify that selected output pixel centers correspond to the expected map coordinates and that the same pixel index denotes the same location in every aligned raster.

A visual overlay is useful but does not replace checking CRS, transform, dimensions, and masks.

## Assumptions and limits

- The source georeferencing is correct and suitable for the intended analysis.
- The target grid is appropriate for the study area and analysis scale.
- The chosen resampling method matches the meaning of the raster values.
- All transformations required by the data are available in the installed GDAL/PROJ environment.
- Reprojection does not repair positional errors, datum mistakes, or inaccurate control points.
- Exact alignment guarantees matching grid geometry, not identical values or equivalent measurement quality.

## Operational checklist

Before delivery, confirm:

- [ ] Source and target CRS are known and valid.
- [ ] Target grid choice and coverage are intentional.
- [ ] Resampling is appropriate for every band.
- [ ] Output dtype, nodata, and masks are deliberate.
- [ ] Output CRS, transform, width, and height match the target.
- [ ] Valid-pixel counts, value ranges, and coverage are plausible.
- [ ] Visual and sample-location checks show no unexpected shift.
- [ ] Required metadata has been preserved or recreated.