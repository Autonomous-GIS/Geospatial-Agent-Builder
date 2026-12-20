# Analysis audit: mean elevation by land cover in Travis County, Texas

## Result

Across the analyzed county raster cells, the mean elevation was **217.535 m** in developed areas and **225.525 m** in other land-cover areas. Developed minus other is **-7.991 m** (developed is lower); this is a descriptive raster comparison, not a causal or statistical-significance result.

- Developed: 1,195,915 cells (40.33%); SD 50.727 m.
- Other: 1,769,118 cells (59.67%); SD 69.674 m.
- Total common-valid county cells: 2,965,033. Each land-cover-grid cell is 30 m × 30 m in the projected analysis grid.

The detailed group statistics are in `elevation_by_cover.csv`.

## Inputs and interpretation

- `elevation_tx.tif`: one-band float32 elevation raster, EPSG:4269, NoData -9999. Units were not stated in its raster metadata; values and the conventional elevation-raster interpretation suggest meters, so reported units are **assumed meters** and should be confirmed against source documentation if unit certainty is important.
- `landcover_tx.tif`: one-band uint8 categorical raster, EPSG:5070, 30 m grid, NoData 0. The raster has class values but no legend/class-name metadata. Codes **21–24** were grouped as developed, following the conventional NLCD class meanings (developed open space, low, medium, and high intensity). All other valid land-cover codes were grouped as “other.” This is an explicit classification assumption based on the codes, not a legend supplied in the files.
- `counties.geojson`: Travis County, Texas feature selected by GEOID `48453`; source CRS is CRS84/EPSG:4326.

## Processing

1. Reprojected the Travis County polygon to the land-cover CRS (EPSG:5070).
2. Used the land-cover raster as the canonical grid; read only the window covering the projected county boundary. The window is 2573 columns × 2250 rows at offset (27865, 23164). Grid transform is `| 30.00, 0.00,-208530.00|
| 0.00,-30.00, 841080.00|
| 0.00, 0.00, 1.00|`.
3. Reprojected elevation onto that exact land-cover grid with **bilinear** resampling (continuous elevation), using source NoData -9999 and destination NaN. The land-cover classes were not resampled.
4. Rasterized the county boundary on that grid using the pixel-center rule (`all_touched=False`). Included cells were those whose centers fall inside the county polygon.
5. Computed pixel-weighted arithmetic means over the intersection of county cells, valid land-cover cells, and valid warped-elevation cells. A cell is developed if its code is one of 21, 22, 23, or 24; otherwise it is other. NoData was excluded, never treated as zero.

## Validation and limitations

- Both inputs were combined only after being aligned on the same CRS, transform, dimensions, and 30 m grid. Output counts are disjoint and sum to 2,965,033 common-valid cells.
- All 2,965,033 county cells with valid land-cover values had valid warped elevation; there were **0** missing elevation cells among them. The analyzed cell footprint is about 2668.53 km², consistent with the projected county polygon area (2668.53 km²) at 900 m² per cell.
- Means use equal-area EPSG:5070 cells and are pixel-weighted. County-edge allocation follows the pixel-center convention; different boundary inclusion rules can alter counts and results slightly.
- Bilinear resampling smooths elevation onto the 30 m categorical grid. The comparison describes this aligned raster representation, not a sub-pixel or survey-level elevation truth.
- “Other” combines multiple land-cover types, and the developed grouping depends on the conventional class-code interpretation noted above. Neither raster metadata provides a date, source legend, or elevation unit declaration, so those should be checked against original product documentation for stricter provenance.
