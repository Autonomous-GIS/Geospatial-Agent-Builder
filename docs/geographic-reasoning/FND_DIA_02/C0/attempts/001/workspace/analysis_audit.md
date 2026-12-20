# Elevation by land-cover group — analysis audit

## Result
Within the rasterized Travis County boundary, mean elevation is **217.534532** for developed pixels and **225.525490** for other valid land-cover pixels, a developed-minus-other difference of **-7.990952 raster units** (developed lower). The rasters do not declare a measurement unit in their metadata; the values are reported as raster units, not asserted as a verified physical unit.

## Inputs and selection
- `elevation_tx.tif`: single-band float32 elevation raster, EPSG:4269, 1-arc-second grid, NoData = -9999.
- `landcover_tx.tif`: single-band uint8 land-cover raster, EPSG:5070, 30 m grid, NoData = 0.
- `counties.geojson`: selected feature with `STATEFP=48` and `NAME=Travis` (GEOID 48453; geometry is CRS84).
- Developed = standard NLCD developed class codes 21, 22, 23, and 24 (open space through high intensity). Other = every non-NoData land-cover code except those developed codes. The classification is based on the supplied code values; the raster itself has no descriptive class metadata.

## Method
1. Reprojected the selected county geometry from CRS84 into the land-cover raster CRS. A land-cover pixel was included if its center falls within the county polygon (`all_touched=False`).
2. Used the 30 m land-cover grid as the analysis grid. Reprojected elevation to this grid by bilinear interpolation (sampling to land-cover pixel centers); excluded elevation NoData and land-cover NoData pixels.
3. Calculated the unweighted arithmetic mean, median, and population standard deviation across included pixels. Both groups use the same equal-area EPSG:5070 grid, so equal pixel weighting is appropriate. Area is pixel count × 900 m².

## Results file
`elevation_by_cover.csv` contains per-group summary statistics, valid pixel counts, and represented area. Counts: 1,195,915 developed pixels and 1,769,118 other-cover pixels. Total analyzed: 2,965,033 pixels (2668.530 km²).

## Interpretation and caveats
The mean for developed land is lower in this raster-based comparison; this is a descriptive association, not evidence that development caused elevation differences. The result depends on the developed-code definition, the land-cover grid and year (not specified in raster metadata), pixel-center boundary rule, and bilinear elevation resampling. Elevation metadata do not identify vertical units or datum, so the numeric comparison is valid in the raster's common units; physical units should be confirmed from source documentation before labeling values as meters or feet. Boundary pixels are assigned by their centers and the county outline's coordinate precision.
