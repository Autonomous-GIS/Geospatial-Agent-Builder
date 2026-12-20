# Python GIS Skill: Raster Extraction and Masking

## Purpose

Use this skill to extract raster values, clip rasters to vector boundaries, mask pixels, sample raster cells at points, and summarize raster values within zones using Python.

The primary tools are:

- **Rasterio** for raster reading, masking, sampling, reprojection, and writing.
- **GeoPandas** and **Shapely** for vector data and geometry operations.
- **NumPy** for array-level masks and calculations.
- **Rasterstats** or custom NumPy workflows for zonal statistics.

Choose the extraction method based on the question being asked. “Extract raster values” may mean sampling at points, clipping an image, selecting pixels inside polygons, or computing statistics by zone; these are different operations.

---

## Core concepts

### Raster grid

A raster is an array tied to a spatial grid. Important properties include:

- **CRS**: coordinate reference system of the grid.
- **Transform**: mapping between pixel row/column and map coordinates.
- **Dimensions**: number of rows and columns.
- **Resolution**: pixel size.
- **Band count and data type**.
- **NoData value**: value or mask indicating invalid pixels.

A raster’s transform and dimensions define its pixel grid. Do not assume two rasters align merely because they share a CRS or nominal resolution.

### Vector geometry and CRS

Vector geometries must be in the raster’s CRS before being used to mask or sample the raster. A CRS mismatch can produce an empty result, an exception, or incorrect spatial selection.

Reproject vector data with `GeoDataFrame.to_crs()`. Do not assign a CRS with `set_crs()` to “fix” coordinates unless the CRS is genuinely missing and the correct CRS is known. Assigning a CRS labels coordinates; it does not transform them.

### Pixel inclusion rules

When selecting pixels intersecting a geometry, the boundary rule matters:

- `all_touched=False` (Rasterio default): generally selects pixels whose centers fall inside the geometry.
- `all_touched=True`: selects every pixel touched by the geometry.

The choice affects results, especially for narrow features, small polygons, and coarse-resolution rasters. Document the chosen rule.

### NoData and masks

NoData values are not ordinary measurements. They must be excluded from statistics and should remain distinguishable from valid values.

Rasters may represent invalid cells using:

- A numeric NoData value.
- A GDAL mask band.
- A NumPy masked array.
- NaN values in floating-point data.

Use `masked=True` when reading where practical, and preserve or deliberately define NoData when writing outputs.

### Scale and offset

Some rasters store encoded values that require scale and offset metadata to interpret physical values. Check band metadata before analysis. Do not apply scale and offset automatically unless the task requires physical values; avoid applying them twice.

---

## Choose the appropriate method

| Task | Recommended method |
|---|---|
| Clip raster to one or more polygons and save the clipped raster | `rasterio.mask.mask()` |
| Create a Boolean pixel mask from geometries | `rasterio.features.geometry_mask()` |
| Burn vector values or IDs onto a raster grid | `rasterio.features.rasterize()` |
| Get raster values at point locations | `dataset.sample()` or row/column indexing |
| Summarize raster cells within polygons | `rasterstats.zonal_stats()` or a custom masked-array workflow |
| Extract values from many rasters on the same grid | Reuse geometries and alignment checks; consider windowed processing |
| Make rasters share a grid before comparison | Reproject/resample to a defined target grid, for example with `rasterio.warp` |

Do not use a raster clip when the desired result is only a table of point values. Do not use point sampling when the desired result is a polygon-wide statistic.

---

## Recommended workflow

1. **Clarify the extraction question**
   - Is the result a clipped raster, point-value table, pixel subset, or zonal statistic?
   - Should boundary-touching pixels be included?
   - How should NoData be handled?
   - Are output values raw stored values or scaled physical values?

2. **Inspect inputs**
   - Check paths, file readability, raster CRS, transform, dimensions, band count, NoData, and data type.
   - Check vector CRS, geometry types, feature count, and invalid or empty geometries.

3. **Align spatial references**
   - Reproject vector geometries to the raster CRS for raster extraction.
   - For raster-to-raster comparisons, align CRS, transform, resolution, and extent—not only CRS.

4. **Perform extraction**
   - Use the method appropriate to the task.
   - Record parameters such as band, `all_touched`, crop behavior, resampling method, and NoData policy.

5. **Write outputs deliberately**
   - Update raster metadata when dimensions, transform, band count, or data type change.
   - Preserve relevant CRS and NoData information.
   - Use clear output names and maintain provenance.

6. **Verify**
   - Confirm output dimensions, transform, CRS, data type, and NoData.
   - Check that valid pixels exist when expected.
   - Compare bounds and feature coverage.
   - Test representative values against a trusted source or an independent calculation.

---

## Common setup and inspection

```python
import geopandas as gpd
import rasterio

raster_path = "input.tif"
vector_path = "areas.gpkg"

with rasterio.open(raster_path) as src:
    print("CRS:", src.crs)
    print("Bounds:", src.bounds)
    print("Shape:", src.height, src.width)
    print("Bands:", src.count)
    print("Dtypes:", src.dtypes)
    print("NoData:", src.nodata)
    print("Transform:", src.transform)

gdf = gpd.read_file(vector_path)
print("Vector CRS:", gdf.crs)
print("Features:", len(gdf))
print("Geometry types:", gdf.geom_type.value_counts(dropna=False))
```

Before continuing, confirm that the raster CRS is defined and that the vector CRS is known. If either is missing, stop and resolve the CRS from reliable metadata or source documentation.

---

## Clip a raster to vector geometries

Use `rasterio.mask.mask()` to crop and mask a raster by one or more geometries.

```python
import geopandas as gpd
import rasterio
from rasterio.mask import mask

raster_path = "input.tif"
vector_path = "boundary.gpkg"
output_path = "clipped.tif"

with rasterio.open(raster_path) as src:
    gdf = gpd.read_file(vector_path)

    if gdf.crs is None:
        raise ValueError("Vector CRS is undefined.")
    if src.crs is None:
        raise ValueError("Raster CRS is undefined.")

    gdf = gdf.to_crs(src.crs)
    geometries = [
        geom.__geo_interface__
        for geom in gdf.geometry
        if geom is not None and not geom.is_empty
    ]
    if not geometries:
        raise ValueError("No non-empty geometries were provided.")

    clipped, clipped_transform = mask(
        src,
        geometries,
        crop=True,
        all_touched=False,
        filled=False,
    )

    # `filled=False` returns a masked array. Choose a valid output NoData
    # value appropriate for the raster data type and existing conventions.
    nodata = src.nodata
    if nodata is None:
        nodata = -9999  # Suitable only if this value cannot be valid data.

    # Fill masked cells before writing. For an existing NoData value, this
    # retains the source convention; otherwise use a carefully chosen value.
    output_array = clipped.filled(nodata)

    profile = src.profile.copy()
    profile.update(
        height=output_array.shape[1],
        width=output_array.shape[2],
        transform=clipped_transform,
        nodata=nodata,
    )

    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(output_array)
```

### Notes

- `crop=True` limits output dimensions to the geometry bounds. Use `crop=False` to retain the source grid dimensions while masking outside the geometries.
- `filled=False` retains masking in memory. When writing, choose and record a numeric NoData value if the source has none.
- A chosen NoData value must not collide with legitimate data values. For integer rasters, ensure it is representable by the data type. If no safe sentinel exists, consider writing a dataset mask or converting to a suitable output type.
- Multiple geometries are treated as a combined inclusion area. Use one call per feature or a per-feature workflow if each polygon needs its own clipped raster.
- Empty or non-overlapping geometries may raise an error when `crop=True`. Check spatial overlap before processing if this is possible.

---

## Create a mask without cropping

Use `geometry_mask()` when the output should retain the source raster grid or when a Boolean mask is needed for custom calculations.

```python
import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask

with rasterio.open("input.tif") as src:
    gdf = gpd.read_file("areas.gpkg").to_crs(src.crs)
    geometries = [
        geom.__geo_interface__
        for geom in gdf.geometry
        if geom is not None and not geom.is_empty
    ]

    outside = geometry_mask(
        geometries,
        out_shape=(src.height, src.width),
        transform=src.transform,
        all_touched=False,
        invert=False,
    )
    # With invert=False, True means outside the geometries.
    inside = ~outside

    band = src.read(1, masked=True)
    selected = np.ma.array(band, mask=np.ma.getmaskarray(band) | outside)
```

Use `invert=True` if a mask with `True` for pixels inside geometries is more convenient. Check the function’s polarity carefully: confusing inside and outside masks is a frequent source of incorrect results.

---

## Sample raster values at points

Use `dataset.sample()` for point values. Points must be in the raster CRS.

```python
import geopandas as gpd
import numpy as np
import rasterio

points = gpd.read_file("points.gpkg")

with rasterio.open("input.tif") as src:
    if points.crs is None or src.crs is None:
        raise ValueError("Both point and raster CRS must be defined.")

    points = points.to_crs(src.crs)
    coords = [(geom.x, geom.y) for geom in points.geometry]

    # indexes are 1-based band numbers.
    samples = np.array(list(src.sample(coords, indexes=1, masked=True)))
    values = samples[:, 0]

    points["raster_value"] = values.filled(np.nan)
    points["is_nodata"] = np.ma.getmaskarray(values)
```

### Point-sampling considerations

- `sample()` selects the cell containing each coordinate according to the raster grid; it does not interpolate.
- A point outside the raster extent typically yields a NoData-like sample. Verify such cases explicitly.
- Points exactly on pixel or raster boundaries can be sensitive to grid conventions. If boundary behavior matters, test representative coordinates.
- For bilinear or other interpolation, explicitly reproject or use a suitable interpolation workflow; do not assume `sample()` interpolates.
- If extracting multiple bands, request the desired band indexes and store values with unambiguous column names.

---

## Convert coordinates to pixel row and column

Use the inverse affine transform when direct indexing or diagnostic checks are needed.

```python
with rasterio.open("input.tif") as src:
    x, y = 500000, 4500000
    row, col = src.index(x, y)

    if 0 <= row < src.height and 0 <= col < src.width:
        value = src.read(1, masked=True)[row, col]
    else:
        value = None
```

Use Rasterio’s `index()` rather than manually calculating rows and columns. Manual calculations can mishandle rotated grids, pixel orientation, and edge conventions.

---

## Zonal statistics for polygons

For standard statistics by polygon, `rasterstats` provides a convenient workflow.

```python
import geopandas as gpd
import rasterio
from rasterstats import zonal_stats

zones = gpd.read_file("zones.gpkg")

with rasterio.open("input.tif") as src:
    zones = zones.to_crs(src.crs)

stats = zonal_stats(
    zones,
    "input.tif",
    band=1,
    stats=["count", "mean", "min", "max", "sum"],
    nodata=src.nodata,
    all_touched=False,
)

result = zones.join(gpd.GeoDataFrame(stats, index=zones.index))
```

### Zonal-statistics considerations

- Confirm that the library version supports the options used and that the raster band is specified correctly.
- If the raster uses an internal mask but has no numeric NoData value, verify that the chosen zonal-statistics tool respects that mask. A custom Rasterio/NumPy implementation may be needed.
- `count` should represent valid contributing cells, not merely the polygon’s nominal area.
- Small polygons may contain no cell centers when `all_touched=False`; `all_touched=True` can produce results but changes the inclusion rule.
- Overlapping polygons are typically summarized independently; their results are not mutually exclusive.
- For many zones or large rasters, use a scalable workflow and avoid loading the full raster repeatedly.

---

## Rasterize geometries onto a raster grid

Use rasterization when assigning zone IDs, classes, or another vector attribute to raster cells.

```python
import geopandas as gpd
import rasterio
from rasterio.features import rasterize

with rasterio.open("template.tif") as src:
    zones = gpd.read_file("zones.gpkg").to_crs(src.crs)

    shapes = [
        (geom.__geo_interface__, int(zone_id))
        for geom, zone_id in zip(zones.geometry, zones["zone_id"])
        if geom is not None and not geom.is_empty
    ]

    zone_grid = rasterize(
        shapes,
        out_shape=(src.height, src.width),
        transform=src.transform,
        fill=0,
        all_touched=False,
        dtype="int32",
    )
```

- Use a `fill` value that is distinguishable from valid zone IDs.
- Overlapping geometries can overwrite one another; the effective result depends on input order. Define and document a priority rule if overlaps exist.
- Rasterization burns values onto a specified grid; it does not reproject the raster or vectors automatically.

---

## Reprojecting and aligning rasters

For raster-to-raster comparison, extraction, or masking, both rasters should use a defined common grid. Specify:

- Target CRS.
- Target transform and resolution.
- Target width and height or target bounds.
- Resampling method appropriate to the data.

Typical resampling choices:

- **Nearest neighbor** for categorical classes, IDs, and masks.
- **Bilinear** or **cubic** for continuous surfaces when interpolation is appropriate.
- **Average** for some downsampling workflows where aggregation is intended.

Do not use bilinear or cubic resampling for category codes. Do not compare arrays by index unless their grids are confirmed to align.

Rasterio’s `calculate_default_transform()` and `reproject()` can create a reprojected raster. For repeated reads in a different CRS, `WarpedVRT` can provide an on-the-fly view. Keep the target-grid definition consistent across all inputs in an analysis.

---

## Large rasters and efficient processing

Avoid reading a very large raster fully into memory when only a small area or subset is needed.

- Use `mask(..., crop=True)` to limit reads to a geometry’s extent where appropriate.
- Use Rasterio block windows or `src.block_windows()` for tiled processing.
- Read only required bands and windows.
- For repeated polygon operations, group work by raster windows or use a purpose-built zonal-statistics workflow rather than reopening and rereading the full raster for every feature.
- Consider `WarpedVRT` when a source needs on-the-fly reprojection.
- Ensure output creation options and tiling/compression choices suit the raster size and intended use.

---

## Geometry preparation

Before extraction:

- Remove or handle null and empty geometries.
- Check for invalid polygons if masking fails or results are unexpected.
- Repair only when the repair operation is appropriate and preserves intended boundaries; record that geometries were changed.
- Confirm that geometry coordinates overlap the raster bounds after reprojection.

Example diagnostics:

```python
gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty].copy()
invalid = ~gdf.geometry.is_valid
print("Invalid geometries:", int(invalid.sum()))
```

A geometry repair can change geometry type or topology. Validate repaired output and, where needed, retain the original geometry for comparison.

---

## Error handling and common failures

### CRS mismatch

**Symptom:** Empty clips, no sampled values, unexpectedly broad or tiny outputs.

**Action:** Compare CRS values, then reproject vectors with `to_crs(src.crs)`. Confirm the transformed bounds overlap the raster bounds.

### Undefined CRS

**Symptom:** The software cannot determine how coordinates relate, or coordinates appear plausible but are misplaced.

**Action:** Stop and obtain the correct CRS from authoritative metadata. Do not guess based only on coordinate magnitude.

### No overlap

**Symptom:** `mask()` with `crop=True` raises an overlap-related error or returns an empty result.

**Action:** Check geometry bounds in raster CRS against raster bounds. Verify units, axis order, CRS, and input locations.

### NoData treated as data

**Symptom:** Statistics are implausibly low, high, or dominated by a sentinel value.

**Action:** Inspect `src.nodata` and dataset masks. Read as a masked array and exclude invalid cells from calculations.

### Wrong `all_touched` behavior

**Symptom:** Results differ near boundaries or small polygons have zero cells.

**Action:** Choose a pixel inclusion rule intentionally, document it, and compare both settings only when the task permits either interpretation.

### Wrong band

**Symptom:** Values are outside the expected range or appear to describe the wrong variable.

**Action:** Check band count, descriptions, units, tags, and the requested band index. Rasterio band indexes are 1-based.

### Incorrect output metadata

**Symptom:** Output appears shifted, has incorrect bounds, cannot be opened correctly, or has wrong NoData.

**Action:** Update the profile’s dimensions, transform, CRS-related metadata, count if changed, data type if changed, and NoData. Use the transform returned by `mask()` for cropped output.

### Integer NoData collision or overflow

**Symptom:** Valid values disappear or writing fails.

**Action:** Choose a representable sentinel that cannot occur as valid data, or use an explicit dataset mask / a suitable output type.

### Invalid or empty geometry

**Symptom:** Masking errors or unexpected shapes.

**Action:** Identify null, empty, and invalid geometries. Repair only with a deliberate, verified procedure.

---

## Verification checklist

Before accepting an extraction result, verify the following.

### Spatial correctness

- Raster and vector CRS are defined.
- Vector geometries were transformed to the raster CRS.
- Geometry and raster bounds overlap where expected.
- For clipped outputs, the output transform and bounds match the clipped region.
- For point samples, points outside the raster are identified.

### Array and metadata correctness

- Output dimensions and band count are expected.
- Data type can represent the output values and NoData.
- NoData and mask behavior are preserved or intentionally changed.
- Output CRS and transform are correct.
- The selected band and resampling method are correct.

### Value correctness

- Valid-cell counts are plausible.
- Minimum, maximum, and summary statistics are plausible for the source data.
- NoData sentinels are not included in statistics.
- Sample values at several known locations agree with direct inspection or an independent tool.
- For zonal statistics, test a small known polygon and inspect contributing cells.

### Reproducibility

Record the inputs and key choices:

- Input raster and vector identifiers.
- Raster band.
- Target CRS and grid, if reprojection occurred.
- `all_touched` setting.
- `crop` behavior.
- NoData policy.
- Resampling method.
- Statistics requested.
- Software/library versions when results must be reproducible.

---

## Expected outcomes

A correct workflow should produce one of the following, as requested:

- A clipped raster with valid spatial metadata and masked cells outside the selected geometries.
- A Boolean or masked array identifying selected raster cells.
- A table of point features with sampled raster values and explicit handling of NoData.
- A polygon table with statistics computed from valid raster cells under a documented pixel inclusion rule.
- A rasterized zone or class grid aligned exactly to a specified reference grid.

The output is not automatically correct merely because the code runs. Spatial reference, grid alignment, pixel inclusion, and NoData handling must all be checked.

---

## Practical decision rules

- **Use `mask()`** when the deliverable is a spatially clipped raster.
- **Use `geometry_mask()`** when custom array calculations are required on the original grid.
- **Use `sample()`** for values at points; reproject the points first and make NoData explicit.
- **Use zonal statistics** for polygon summaries; document the cell-selection rule and exclude invalid cells.
- **Use `rasterize()`** to transfer vector attributes onto a defined raster grid.
- **Reproject and align rasters explicitly** before pixelwise comparison or arithmetic.
- **Stop and investigate** when a CRS is unknown, an output is empty unexpectedly, or NoData semantics are unclear.