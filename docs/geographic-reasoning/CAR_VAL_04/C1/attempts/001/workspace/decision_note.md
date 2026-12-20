# Decision note — Centre County elevation map

**Decision: suitable as a county-scale descriptive elevation map; not certified for engineering, survey, or accuracy-critical use.** The supplied Centre County polygon (GEOID 42027) clips the single-band elevation raster in EPSG:4269. Boundary coverage is -78.37652° to -77.14416° longitude and 40.69156° to 41.25275° latitude (NAD83); projected polygon area is 2,891.9 km² (1,116.6 mi²).

**Validation:** The raster opens and has a declared CRS, one float32 band, 0.00027778° × 0.00027778° grid, and NoData −9999. Of 4,004,334 pixel-center cells rasterized inside the county, 4,004,334 contain valid finite elevation (100.000%); no NaN/Inf occurred among valid values. Native-cell elevations range 176.70–801.20; mean 451.95, median 440.53, standard deviation 116.48. Only the display is reprojected to UTM 18N at nominal 30 m; reported statistics use source-resolution cells.

**Limitations:** Vertical units and datum are absent from raster metadata. Values are plausible for metres in this region, but that is an inference; the legend says source values (likely metres). The illustrative hillshade assumes metres. No independent elevation reference or accuracy specification was provided, so vertical accuracy, datum correctness, and precision-analysis suitability are **not assessed**. Angular pixel spacing does not establish accuracy.

Source inputs were read-only. `analysis.py` records the processing and checks; `map_data.csv` contains metadata and terrain statistics.
