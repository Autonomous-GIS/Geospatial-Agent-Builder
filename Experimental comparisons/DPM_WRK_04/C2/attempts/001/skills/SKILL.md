# Python GIS: raster extraction and masking

## Purpose and scope

Use this guidance to choose, implement, and verify Python workflows that extract raster values or mask/clip rasters using vector features or raster masks. Typical tools are Rasterio, GeoPandas, NumPy, Shapely, and (where suitable) xarray/rioxarray. Inspect installed versions and API signatures: exact behavior and keyword availability can vary. This is not a general GIS or remote-sensing interpretation guide.

The objective is the requested result, not a particular package call. Clarify or state assumptions about feature type, band(s), raw versus summarized values, pixel inclusion, output grid, nodata, and whether the output is a table, array, or georeferenced raster. If task ambiguity changes the result, ask rather than silently deciding.

## Geographic observation support determines raster extraction

A raster value is not automatically a ground-truth measurement at every geometric coordinate. The geographic problem determines whether a point sample, a pixel-level overlay, a polygon-clipped footprint or a physically meaningful zonal summary is needed. First establish the sensed or modeled phenomenon, source resolution, pixel support, date, positional uncertainty and valid coverage.

A station point extracted from a coarse satellite grid represents the cell's recorded or modeled quantity, not necessarily the value measured at the station inlet. A raster class along a narrow road may be mixed, and polygon boundaries smaller than a pixel cannot justify subpixel precision without a model. A geocoded point on a river bank, near a cliff or beside a land-cover boundary can change classification under ordinary positional error. Choose center inclusion, all_touched or fractional coverage from the actual observation and analysis unit—not simply to maximize the number of included cells.

Before coding, decide whether output should preserve **raw cell observations, modeled area totals, sampled point estimates or a masked georeferenced layer**, and what exclusion/outside status means. Keep NoData, out-of-footprint, masked land/water and valid zeros distinct; do not interpret an empty extract as zero environmental presence. Retain source grid and provenance unless a scientifically justified transformation is needed.

**Decision record:** geographic phenomenon, point/zone meaning, pixel and temporal support, positional accuracy, inclusion/overlap rule, missing-data geography, requested output and uncertainty.

## Key concepts and method choice

- **Point sampling:** For coordinates and values from one or more bands, use `rasterio.sample.sample_gen` / `DatasetReader.sample`. Coordinates must be in the raster's coordinate reference system (CRS); specify band indexes. It returns pixel values, not bilinear interpolation. For continuous interpolation, choose and document an explicit interpolation/resampling method instead. Preserve source feature IDs and point order when joining values back to a table. Detect outside-extent coordinates; `masked=True` handles samples outside raster extent, but valid-in-bounds nodata still needs its own handling.
- **Vector geometry mask / clip:** Use `rasterio.mask.mask(src, shapes, crop=...)` for an array masked by vector geometries. With `crop=True`, save the returned transform and dimensions as well as the array; retaining the source transform misplaces the cropped output. `crop=False` keeps the original grid and masks cells outside the shape. A clipped raster is not a zonal summary.
- **Zonal extraction:** If the request is values associated with polygons/lines, or per-feature statistics, define which cells belong to each feature and whether overlaps count once per feature or once globally. Rasterize geometries on the source grid or use a suitable zonal-statistics implementation. Aggregate only with explicitly requested statistics and nodata rules; don't presume mean or another statistic.
- **Raster mask / pixel selection:** `rasterio.features.geometry_mask` and `rasterize` can make an explicit grid-aligned selection. Rasterio's common default includes cells whose centers fall within a polygon (and line cells selected by Bresenham); `all_touched=True` includes every touched cell and can increase counts, especially for narrow/small features. Choose the rule based on task semantics and use the same rule for extraction and verification. Rasterization order matters when assigning competing values: later shapes overwrite earlier ones.
- **AOI extent vs exact geometry:** A bounding-window/extent crop is not equivalent to masking by the exact polygon boundary. Choose whether the output should retain all cells in an extent or set cells outside an exact geometry to nodata/masked.

## Spatial compatibility and grid decisions

1. Inspect raster CRS, affine transform, width/height, bounds, resolution, band count, dtype, nodata, and masks. Inspect vector CRS, geometry types, empty/invalid geometries, bounds, and stable IDs.
2. Compare CRS before overlay or sampling. Reproject vector geometries to raster CRS (e.g., `gdf.to_crs(src.crs)`) only when their current CRS is known. `set_crs` assigns/declares CRS metadata; it does not transform coordinates. Never repair unknown CRS by guessing from coordinate magnitudes without evidence.
3. Check spatial overlap after reprojection. No overlap should be reported as such, not silently treated as a successful empty extraction. Repair or explicitly filter null/empty geometries; validate invalid geometries if the selected library operation fails or gives unexpected results.
4. Prefer operating on the source grid when the task only needs a mask or sample. Reprojecting/resampling is a separate data transformation: define destination CRS, transform, resolution, dimensions, nodata, and resampling. Nearest neighbor is generally appropriate for categorical classes/IDs; continuous values may use bilinear/cubic or other scientifically appropriate interpolation, but this changes values. Do not resample merely to make geometries fit—the vector can usually be transformed instead.
5. Rotated/sheared rasters and non-affine georeferencing require using dataset-aware transforms/warp tools rather than assuming north-up pixel arithmetic. For edge cases (dateline, projection boundaries, very large geometries), check projection behavior and segment interpretation.

## Nodata, masks, and bands

- Distinguish **outside raster extent**, **outside geometry**, **source nodata**, and **valid numeric values**. Do not treat `0` as nodata unless metadata or task-specific evidence says so. Sentinel values may be legitimate data; inspect `src.nodata`, per-band masks, and `read(masked=True)`/mask flags.
- Rasterio masks and NumPy masked-array masks have conventions that can be easy to invert. Use the API's returned masked array deliberately and test which boolean means valid versus invalid. When writing, preserve nodata/mask semantics in a way the output format can represent; avoid choosing a new sentinel that collides with data or cannot fit the dtype.
- Multiband data: explicitly select/read bands and retain their order, descriptions, dtype, and relevant metadata. A point sample is typically one value per selected band. Don't assume all bands share nodata or units.
- For zone statistics, exclude invalid/masked values before computing summaries; state behavior for a zone with no valid pixels (e.g., null/NaN rather than a fabricated zero). Be aware that a polygon may have no pixel centers under the selected inclusion rule.

## Implementation patterns

### Sample points

```python
import rasterio

with rasterio.open(raster_path) as src:
    points_in_raster_crs = points.to_crs(src.crs)  # only if source CRS is known
    xy = [(geom.x, geom.y) for geom in points_in_raster_crs.geometry]
    samples = list(src.sample(xy, indexes=[1, 2], masked=True))
```

Keep IDs aligned with the same point sequence, detect empty geometries before accessing coordinates, and check `src.index(x, y)` / bounds or the returned mask for outside locations. Check the output for source nodata as well as out-of-bounds masked values. `sample` reads pixel values; it does not return bilinear interpolations.

### Mask and crop by vector geometry

```python
import rasterio
from rasterio.mask import mask

with rasterio.open(raster_path) as src:
    # geometries must already be expressed in src.crs
    clipped, clipped_transform = mask(src, geometries, crop=True,
                                      all_touched=False, filled=False)
    profile = src.profile.copy()
    profile.update(height=clipped.shape[-2], width=clipped.shape[-1],
                   transform=clipped_transform)
    # Decide output nodata/mask and file-writing approach for this dtype/driver.
```

`filled=False` returns masked data in Rasterio versions supporting that argument; confirm the installed API. If writing a masked array, do not assume copying `profile` alone preserves its mask: write a representable nodata value or an explicit dataset mask as appropriate. With `filled=True` (default in many versions), inspect/set the fill nodata deliberately. Cropping to a non-overlapping geometry may raise an exception; handle it as a clear no-overlap condition. For an empty geometry list, do not call blindly.

### Rasterizing a mask

```python
from rasterio.features import geometry_mask

inside = geometry_mask(geometries, out_shape=(src.height, src.width),
                       transform=src.transform, invert=True,
                       all_touched=False)
```

This produces a Boolean array on the raster grid. Confirm `invert` means the selected/inside pixels are `True` in the installed version; test a known pixel. Always use the exact transform and shape of the grid being masked. If using rasterize for per-feature labels, assign stable values and decide overlap/overwrite behavior.

These are patterns, not complete production functions: add input checks, band selection, no-overlap handling, valid nodata strategy, output profile updates, atomic output/cleanup as needed, and metadata checks appropriate to the task. Avoid loading huge rasters wholly into RAM; use windows, block reads, or a suitable lazy/chunked approach while keeping the same grid and semantics.

## Common failures and expected outcomes

- **Wrong/missing CRS or swapped x/y:** samples all nodata or geometries appear elsewhere. Expected: transformed coordinates/bounds overlap the raster; a known location selects a plausible row/column.
- **Assigning rather than reprojecting CRS:** coordinates remain unchanged but are misinterpreted. Expected: CRS metadata and actual coordinates correspond to the same location.
- **Using crop output with the original transform:** output shifted/misaligned. Expected: returned crop transform, shape, CRS and bounds describe the crop.
- **Silent pixel-rule change (`all_touched`):** edge counts/statistics differ. Expected: documented inclusion rule and reproducible cell set.
- **Treating nodata/zero as ordinary data (or vice versa):** poisoned statistics or lost valid zeros. Expected: valid-cell counts are plausible and nodata is excluded only by authoritative metadata/defined policy.
- **Filling masked cells with zero:** ambiguity between outside and real zero. Expected: output represents outside/missing cells as nodata/mask, not an ordinary value unless requested.
- **No overlap, empty/invalid geometry, wrong band indexes, or crop result with zero valid cells:** fail loudly or return an explicitly documented empty result; don't present it as success with meaningful values.
- **Reprojecting categorical data with interpolating resampling:** invented class codes. Expected: class labels preserved with a discrete resampling method, usually nearest-neighbor.

A successful point extraction yields one row/result per input feature (including explicit missing/outside status) and the requested band fields. A successful clipped raster has the intended pixel selection, correct output dimensions/transform/CRS, and preserved values inside the selection. A successful zonal result has feature identity, stated inclusion/statistic/nodata rules, and a valid-cell count or equivalent audit trail.

### Geography-specific counterexamples

Inspect a point within a pixel of a sharp boundary, a narrow feature intersecting few pixels, a polygon overlapping source NoData and a source footprint edge when present. Test how classification or coverage changes with plausible positional error and center versus touched/fractional rules. Verify that sampled pixel values do not acquire invented point-scale precision and that missing or outside geography is not converted to zero. State whether the output describes true observations, interpolation or geometric cell assignments.

## Verification: never trust plausible-looking output alone

1. **Metadata invariants:** Reopen written rasters. Compare CRS, band count/dtypes, nodata/mask flags, dimensions, transform, and bounds to expected values. For an uncropped mask, grid transform and dimensions should match source; for crop, transform and size must match returned crop. Confirm vector output preserves IDs and feature count as required.
2. **Tiny deterministic test:** Construct or select a small raster with unique known cell values, known affine transform, one nodata cell, and geometries/points covering interior, boundary, outside, and nodata cases. Independently enumerate expected pixels/values under chosen inclusion semantics. Test both `all_touched` settings if edge semantics matter.
3. **Value checks:** Sample a known pixel center and compare with direct `src.read` indexing; verify each selected band. Check masked/out-of-bounds cases separately from valid numeric zero and nodata. For zone summaries, independently compute expected valid count and statistic from a small extracted array.
4. **Spatial checks:** Compare output bounds to AOI/source intersection and inspect an overlay/plot when visual judgment is useful. Visual appearance supplements but does not replace numerical checks. Confirm the geometry and raster are truly in the same CRS.
5. **Counts and invariants:** Report selected-cell and valid-cell counts where useful. Masking must not alter values of retained cells; outside cells must be masked/filled per policy. No geometry should produce values for a zone unless its pixel inclusion test selects cells.
6. **Round-trip checks:** Reopen outputs using the intended reader; verify mask/nodata survives serialization and the saved transform places known cell centers correctly. Record assumptions, library versions, band mapping, pixel rule, resampling and no-data policy.

## Assumptions and limits

Assume common Rasterio/GeoPandas APIs, but verify against installed software. The examples omit application-specific file paths, IDs, geometry sanitation, error policy, and complete output-writing code. There is no universal choice for all-touched, interpolation, target resolution, overlap handling, or nodata; derive these from the analysis question or state defensible assumptions. No numerical result is scientifically validated merely because code runs or the file opens.

## Evidence reviewed

The implementation guidance is grounded primarily in official Rasterio documentation for point sampling, masking/cropping, rasterization inclusion behavior, and reprojection, and GeoPandas documentation for `to_crs`. Exact API semantics can evolve; check installed-version documentation. This build includes no independent project-specific test data or independent agent comparison.

## Decision rules and supporting evidence

### choose-extraction-by-output

When: When the task says extract but has not clarified whether it needs point values, polygon/line zone values or statistics, or a clipped raster.

Action: First specify the geographic observation process, measurement support and whether the question calls for point-specific information or full area coverage; choose extraction only where source pixel scale and location accuracy justify the interpretation. Match method to output: rasterio.sample for point-coordinate pixel values; rasterio.mask.mask for a raster array clipped/masked by vector geometries; rasterization or a zonal-statistics implementation to associate cells with feature zones. State pixel inclusion and whether raw cells or summaries are needed; do not conflate them.

Limits: Point sampling returns values from containing raster pixels, not interpolation or a polygon statistic. Geometry masking does not calculate zonal summaries. Specify bands and handle outside-extent coordinates explicitly.

Check: Confirm output dimensions/schema and test a tiny raster with known values and a geometry or coordinate whose selected cells can be enumerated.

Sources: [rasterio 1.5.1 documentation](https://rasterio.readthedocs.io/en/latest/api/rasterio.sample.html), [Masking a raster using a shapefile](https://rasterio.readthedocs.io/en/latest/topics/masking-by-shapefile.html)

### check-crs-and-grid

When: Before sampling points, applying vector masks, rasterizing geometries, or reprojecting raster values.

Action: Read raster CRS/transform/shape/bounds and vector CRS/bounds. Transform vector coordinates to the raster CRS when the vector CRS is known; do not merely relabel coordinates. Check spatial overlap. Preserve the existing raster grid if only vector overlay is required; if raster reprojection is required, explicitly establish destination CRS, grid, resampling and nodata handling.

Limits: Do not guess missing CRS. Reprojection/resampling alters raster grid and may alter values. Complex projection boundaries, dateline-crossing geometries, and non-affine georeferencing need additional care.

Check: After coordinate transformation, verify bounds overlap the raster and that known reference coordinates map to plausible pixels. After any warp, reopen and inspect destination CRS, affine transform, resolution/dimensions and expected resampling behavior.

Sources: [GeoPandas 1.1.2.dev104+g3a911eb2c.d20260617 documentation](https://geopandas.readthedocs.io/en/latest/docs/reference/api/geopandas.GeoDataFrame.to_crs.html), [Reprojection — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html)

### interpret-nodata-masks

When: When sampling or masking values, applying statistics, or writing a masked raster.

Action: Inspect nodata metadata and raster masks; keep outside geometry/extent separate from source nodata and valid values. Treat NumPy masked-array True as invalid and GDAL valid-data mask nonzero as valid. Never assume zero is nodata without evidence, and choose output fill/mask representation that does not collide with valid data.

Limits: Mask values may be per-band and file formats/drivers differ in nodata and mask persistence. Outside extent behavior for sampling differs from valid in-bounds nodata. Resolve each deliberately.

Check: Use a small raster containing valid zero and a separate nodata cell; verify masked-array and GDAL mask polarity, valid counts, and mask/nodata behavior after reopening written output.

Sources: [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html)

### preserve-output-grid-metadata

When: When creating a clipped/masked raster, sampling table, or rasterized selection.

Action: For cropped arrays, update dimensions and transform from the masking result while preserving correct CRS, band count/order, dtype, nodata or mask semantics. For a non-cropped mask, retain source grid metadata. Reopen output and verify metadata and representative values. Keep stable feature identifiers in tabular results.

Limits: Do not assume copying the source profile alone updates crop dimensions/transform or serializes a NumPy masked-array mask. Choose explicit nodata or dataset mask writing based on output driver and dtype.

Check: Reopen output and compare CRS, transform, bounds, dimensions, bands, dtype, nodata/mask flags and known retained cell values to expected source/crop information.

Sources: [Masking a raster using a shapefile](https://rasterio.readthedocs.io/en/latest/topics/masking-by-shapefile.html), [Masking a raster using a shapefile](https://rasterio.readthedocs.io/en/latest/topics/masking-by-shapefile.html)

### choose-pixel-inclusion

When: When a polygon or line is rasterized or used to select pixels near geometry boundaries.

Action: Choose center-based inclusion or all-touched based on the requested spatial semantics, state the choice, and keep it identical in extraction and verification. For overlapping per-feature labels, define order/priority because later rasterized shapes overwrite earlier values.

Limits: The two policies can select different cells, with large relative differences for narrow/small features; no one rule is universally correct.

Check: Use a tiny grid and boundary-crossing geometry to enumerate selected cells independently under the stated rule; include a small feature where center and all-touched yield different results.

Sources: [Untitled](https://rasterio.readthedocs.io/en/latest/_sources/topics/features.rst.txt), [Untitled](https://rasterio.readthedocs.io/en/latest/_sources/topics/features.rst.txt)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance; no executable helper or passing code checks were supplied, and no independently supplied reference suite was available.
- Documentation inspected reflects Rasterio 1.4.4–1.6.0 development/current docs and GeoPandas development docs; users must verify API signatures and behaviors against installed versions.
- No project-specific input datasets, CRS, output schema, or pixel-inclusion requirement were supplied, so none is assumed.
- Publication is not a claim of semantic validation or universal correctness.
