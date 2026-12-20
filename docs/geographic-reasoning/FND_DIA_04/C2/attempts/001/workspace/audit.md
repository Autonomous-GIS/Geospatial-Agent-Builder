# Travis County low-elevation developed-land estimate — audit

## Result

Estimated mapped developed land below the county's lower (25th-percentile) elevation is **about 217.93 km² (21793 ha; 53,852 acres)**, using the unweighted mean of two independent grid-support calculations. The calculations returned **217.873 km²** and **217.989 km²**. Their absolute difference is **0.116 km²** (0.053% of method A). This is a screening estimate, not a surveyed parcel or hazard-area total.

The empirical Q1 cutoffs were 171.097 (A) and 171.088 (B) in raw elevation values. The raster metadata do **not** state vertical units; values are plausibly metres for central Texas, but that is unverified. Since this is a rank-based county-relative cutoff, unit scale does not change the bottom-quarter ranking if values are a consistent positive linear scale; it does matter for using an absolute elevation threshold.

## Inputs and observed metadata

- `counties.geojson`: 442 features, EPSG:4326; selected feature NAME=Travis, STATEFP=48, GEOID=48453. Boundary area in NAD83 / Conus Albers (EPSG:5070): 2668.530 km².
- `landcover_tx.tif`: one uint8 band, EPSG:5070, 30 m grid, NoData 0, tags only `AREA_OR_POINT=Area`; no year, product name or class legend supplied. Travis rasterized center-in-polygon area is 2668.530 km² on this grid.
- `elevation_tx.tif`: one float32 band, EPSG:4269, 1 arc-second grid, NoData -9999, no vertical unit, datum, acquisition year, surface type (bare-earth versus surface), or product legend in metadata. County grid-center support area with ellipsoidal cell-area weights is 2668.862 km².
- Both rasters cover the county; all rasterized county cells in these runs had valid elevation and land-cover values. The class map includes codes 11, 21–24, 31, 41–43, 52, 71, 81–82, 90 and 95. Product-specific legend/provenance was absent.

## Definitions and assumptions

1. “Lower elevation quartile” means the bottom 25% of valid county area by elevation, using each method's empirical 25th-percentile threshold. The target is area classified as developed whose cell elevation is **strictly below** that threshold.
2. Treat codes **21, 22, 23 and 24** as developed, following the familiar NLCD-style code convention. This is a documented analytical assumption, **not independently confirmed by the supplied raster legend**. Code 21 (developed open space) is included. If this is a different classification scheme, the area must be recalculated from its legend.
3. County inclusion uses pixel-center-in-polygon (`all_touched=False`). No partial-cell clipping was applied. Boundary support is therefore grid-dependent.
4. The elevation layer's numeric values are treated as a continuous elevation surface for ranking. Bilinear interpolation and nearest-neighbour categorical sampling are explicit transformations. No attempt was made to infer floodplain, inundation, stream proximity, or causation.

## Two calculations

**A — equal-area land-cover grid.** Used native 30 m EPSG:5070 class cells, rasterized Travis county with center inclusion, warped elevation to that grid with bilinear interpolation, and calculated the empirical Q1 from valid county elevations (all equal-area cells weighted equally). Developed area below Q1 is the count of codes 21–24 cells below the cutoff times 900 m². Q1=171.097; county support=2668.530 km²; low-quarter represented area=667.131 km²; result=217.873 km² (53,838 acres). Valid elevation cells=2,965,033; joint-valid cells=2,965,033.

**B — native elevation grid.** Kept the EPSG:4269 1-arc-second elevation grid, calculated Q1 from native elevations using ellipsoidal (GRS80) pixel-footprint area weights, warped class codes to the elevation grid with nearest neighbour, and summed ellipsoidal cell areas for developed cells below Q1. Q1=171.088; county support=2668.862 km²; low-quarter represented area=667.216 km²; result=217.989 km² (53,866 acres). Valid elevation cells=3,244,684; joint-valid cells=3,244,684.

The mean is a simple summary of the two estimates, not a statistically weighted pooled estimator.

## Discrepancy and interpretation

The small 0.053% difference is consistent with different grid supports and sampling: A uses an equal-area 30 m class grid with bilinearly resampled elevations; B uses a 1-arc-second geographic elevation grid, ellipsoidal area weights, and nearest-neighbour class assignment. Pixel-center county masks, boundary cells, resampling and the two empirical elevation samples can change which narrow transition cells are counted. The cutoffs differ by 0.0090 raw elevation units, so the cutoffs are effectively concordant at the precision warranted by these data. Counts must not be compared directly because cell sizes differ. The all-elevation developed totals are 1076.32 and 1076.05 km², also close, supporting (but not proving) that the target-area agreement is not an arithmetic coincidence.

## Planning significance and limits

About 218 km² (53,852 acres) of mapped developed cover lies in the county's bottom elevation quartile—roughly 32.7% of that low-quarter land area and 20.3% of mapped developed area. This can prioritize more detailed screening of assets and growth areas for drainage, flood, heat, access or infrastructure vulnerability. **Low relative elevation is not a flood-risk determination**: flood exposure depends on hydrology, rainfall, drainage, channel connectivity, barriers, groundwater, and event probabilities, none of which was modeled. No parcel, building, population, or infrastructure inventory was supplied.

## Validation and reproducibility

- Input CRS, raster dimensions, resolutions, NoData and tags inspected; county geometry intersects both grids.
- A's 30 m equal-area center-cell footprint is 2668.530 km² versus county polygon area 2668.530 km² (difference -0.001 km²); B cell-area support is 2668.862 km².
- In both methods, below-Q1 cell/area support is approximately one quarter by construction; target developed counts are no greater than joint-valid counts. NoData 0 was excluded; all observed class identifiers were retained as categorical values.
- Method A: class/elevation paired validity count equals valid county-cell count. Method B: joint validity count equals valid elevation count; warped class codes used nearest-neighbour, preserving categorical labels.
- Processing versions: Python 3.11.17, Rasterio 1.4.4, GDAL 3.12.3, GeoPandas 1.2.0, PyProj 3.7.2.
- Reproducible deliverables: `low_elevation_development.csv`, `diagnostic_comparison.csv`, and this audit. Source rasters were not modified.

## Unresolved evidence / caution

The source products' dates, land-cover legend/accuracy and elevation vertical units/datum/surface definition are not provided. Thus the number is conditional on the code-to-developed mapping and on the input surfaces representing comparable periods. Raster overlap cannot establish causal terrain effects, source positional/thematic accuracy, or flood risk. Confirm the source legend and metadata before using this estimate as a regulatory or engineering quantity.
