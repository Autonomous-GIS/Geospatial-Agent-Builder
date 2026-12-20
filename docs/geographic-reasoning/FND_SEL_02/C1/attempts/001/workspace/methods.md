# County developed-land comparison: methods

**Measure.** Developed land is the mapped area in land-cover codes 21, 22, 23, and 24 (developed open space; low-, medium-, and high-intensity development in the standard NLCD code scheme). The supplied raster has no descriptive/year metadata beyond its filename, CRS, and raster properties, so its exact product/version and observation date cannot be confirmed; results should not be interpreted as a dated estimate.

**Geography and denominator.** Selected Florida county polygons by `STATEFP=12` and county name from `counties.geojson`. The denominator is each polygon's supplied `CENSUSAREA` field, treated as land area in square miles and converted to km² (1 mi² = 2.589988110336 km²); thus the share is developed raster area divided by county land area, not total county area including water.

**Calculation.** The land-cover raster is categorical, 30 m, in EPSG:5070 (an equal-area CRS; 900 m² per cell). County geometries were reprojected to that CRS. Cells were assigned to a county using pixel-center inclusion (`all_touched=False`); valid cells with codes 21–24 were counted, and count × 900 m² gives developed area. Nodata was excluded. The share was calculated from unrounded areas. Output areas are rounded to 0.1 km² and shares to 0.1 percentage point.

**Limitations.** This is a raster-class estimate, not a measure of building footprints or total impervious surface. Pixel classification, 30 m resolution, county-edge inclusion, the unknown raster vintage, and the supplied county-area attribute limit precision and temporal interpretation. Water is excluded from the land-area denominator via `CENSUSAREA`; the raster numerator includes only developed classes.
