# Analysis audit: Travis County elevation by land cover

## Result

The mean elevation for cells classified as **developed** is **217.535 source units** (n=1,195,915); for **other** valid land-cover classes it is **225.525 source units** (n=1,769,118). Developed minus other is **-7.991 source units**; thus the developed-cell mean is lower. These are cell-weighted mean raster values, not population-weighted estimates.

The elevation raster does not declare a measurement unit, so the CSV intentionally says “source_units.” No unit conversion or unverified unit label is applied.

## Inputs and definitions

- `elevation_tx.tif`: one-band Float32 elevation surface; EPSG:4269; resolution 0.000277777778°; NoData -9999.0; no units/date metadata observed.
- `landcover_tx.tif`: one-band UInt8 categorical raster; EPSG:5070; 30 m grid; NoData 0.0; no date or class legend observed.
- `counties.geojson`: county boundaries, source CRS EPSG:4326; selected feature GEOID **48453** (Travis County).
- “Developed” is codes 21–24, following the standard NLCD developed class-code convention. The supplied land-cover file has no legend identifying its scheme, so this interpretation is an explicit assumption, not verified source metadata. Observed county codes and counts: 11 (67,605), 21 (224,166), 22 (498,682), 23 (395,017), 24 (78,050), 31 (14,966), 41 (54,312), 42 (606,696), 43 (7,521), 52 (396,955), 71 (255,594), 81 (199,283), 82 (120,992), 90 (44,596), 95 (598).
- “Other” pools every other valid nonzero class (including water, forest, agriculture, wetlands, etc.); code 0 is raster NoData, not a class.
- The unit of comparison is a target-grid cell whose center falls within the county polygon, whose land-cover value is valid, and whose elevation sample is valid. Mean is the unweighted arithmetic mean over these cells. Since the target grid is 30 m in an equal-area projected CRS, cells have equal nominal area.

## Processing choices

1. Used the land-cover raster's native EPSG:5070 30 m grid as target, preserving category codes and exact target alignment; no land-cover resampling was performed.
2. Transformed the Travis County polygon from EPSG:4326 into EPSG:5070. Read a target-grid bounding window (row 23164, column 27865, 2250 rows × 2573 columns) and included cells by center (`all_touched=False`).
3. Reprojected the continuous elevation raster directly into this exact target-grid window using bilinear resampling. This makes elevation values interpolated samples on the land-cover lattice, not original same-grid observations. Elevation source NoData -9999 was excluded; destination non-finite values were invalid.
4. Applied complete-case validity: county cell AND valid nonzero land-cover AND finite reprojected elevation. No missing values were replaced with zero. **2,965,033** cell centers fell inside the county; all **2,965,033** had valid land cover and all **2,965,033** had valid elevation, so no county land-cover cells were lost to missing inputs.
5. Computed summary statistics in Float64 accumulation from the Float32 elevation samples. Source code values were assigned to developed/other by the definition above.

## Validation performed

- Confirmed source metadata and selected the county by GEOID 48453; the target array and reprojected elevation arrays share the same dimensions and affine transform by construction.
- Verified the county subset contains the expected observed code set shown above, and that complete-case cells partition exactly into the two groups; group counts sum to 2,965,033.
- Checked all output elevations are finite and no county cells were excluded by input NoData. Six representative cells (three per group) were selected and checked for group membership and finite value during execution; see below.
- Checked `elevation_by_cover.csv` is generated from these statistics. No independent elevation reference, land-cover legend, date metadata, or domain expert validation was supplied; technical checks do not establish thematic correctness.

Representative selected cells (row/column relative to target window):

| Group | Row | Column | Code | Elevation (source units) |
|---|---:|---:|---:|---:|
| Developed | 2 | 652 | 21 | 340.408508 |
| Developed | 1118 | 1609 | 24 | 191.719116 |
| Developed | 2249 | 1458 | 22 | 177.600845 |
| Other | 0 | 710 | 42 | 351.717560 |
| Other | 1023 | 630 | 42 | 264.118744 |
| Other | 2247 | 1457 | 81 | 179.123352 |


## Limitations

- The meaning of codes 21–24 is not documented in the supplied raster; if the land-cover scheme differs from the standard NLCD coding, the grouping could be wrong. “Other” is heterogeneous and includes water, not merely undeveloped terrestrial cover.
- Elevation units and acquisition dates are absent from metadata. Consequently, absolute values and temporal comparability cannot be independently verified; report values only in source units.
- Bilinear reprojection smooths/interpolates the elevation surface. County boundary inclusion uses cell centers, so boundary cells are discretized. Results describe raster-cell means under these choices, not exact continuous-area or individual-location means.
- No inference about causation, statistical significance, or why means differ is supported by this comparison.

## Reproducibility

Generated with Python 3.11.17, Rasterio 1.4.4, GeoPandas 1.2.0, NumPy 2.4.6. Output: `elevation_by_cover.csv`.
