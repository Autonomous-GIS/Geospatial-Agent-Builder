# Centre County elevation resampling comparison

## Result
Both methods were warped directly from the original elevation raster onto one common, county-covering grid: **EPSG:26918**, 100 m square cells, 1049 columns × 623 rows, origin-aligned to 100 m multiples. Grid bounds are easting 214900–319800 m and northing 4508600–4570900 m. The county mask includes cells whose centers fall within the supplied Centre County (GEOID 42027) polygon. There are 289,188 county-center cells.

| Method | Valid cells | Coverage | Mean | SD | Min | P05 | Median | P95 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| nearest | 289,188 | 100.0000% | 451.941 | 116.474 | 177.158 | 276.593 | 440.480 | 651.009 | 800.823 |
| bilinear | 289,188 | 100.0000% | 451.936 | 116.182 | 177.881 | 277.104 | 440.531 | 650.537 | 799.566 |

Statistics are in **unspecified (source metadata)**; the source GeoTIFF has no declared vertical units, so values are not labeled as meters or feet. Both methods have 289,188 common valid cells; on that paired footprint bilinear − nearest has mean -0.005, MAE 1.785, RMSE 2.687, and maximum absolute difference 28.282 in source units. For a smooth continuous terrain surface at 100 m, bilinear is the practical choice here; retain nearest when preserving a sampled source value matters. This is a use-based choice, not evidence of greater accuracy.

## Method and caveats
The input is a one-band float32 raster in EPSG:4269 with -9999 nodata and no unit metadata. Nearest preserves a source sample; bilinear interpolates a local smooth surface and can alter extrema. NoData is passed explicitly; coverage is valid output cells divided by county-center cells, not a fractional-area measure. UTM 18N and a globally 100 m-aligned grid are declared analysis choices because no exact grid origin/CRS was specified. A 100 m output grid is resampled information, not evidence of 100 m source accuracy. Acquisition date, source lineage and vertical datum are unavailable. The common transform/dimensions and CSV numerical bounds/coverage were checked, and a controlled 2×2 nearest/bilinear test passed; no output raster was retained and no independent elevation reference or accuracy assessment was available.
