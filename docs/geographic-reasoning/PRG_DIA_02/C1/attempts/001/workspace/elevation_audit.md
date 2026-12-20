# Elevation estimate and geographic validity audit

## Result

For **King County, Washington (GEOID 53033)**, the mean elevation of valid raster cells selected by cell-center inclusion is **553.277 raster units**. Median: 394.850; range: -1.669–2404.023. Valid selected cells: 8,850,879. The raster metadata does not identify vertical units, so feet/metres are not inferred.

## Method

`king_elevation.py` selects the feature using `GEOID=53033`, `STATEFP=53`, and `NAME=King`, avoiding the same-named Texas county. It transforms the vector to the raster CRS, then calculates band 1 statistics for pixel centers within the geometry. The raster is not resampled. Masked/NoData and non-finite values are excluded, valid zeroes retained, and scale/offset applied. Standard deviation is population SD (`ddof=0`). Each selected cell has equal weight; this is not fractional-coverage or area-weighted extraction. No geometry repair is performed.

Raster `elevation_wa.tif`: EPSG:4269, 28560 × 12453, pixel resolution [0.0002777777777777778, 0.0002777777777777778], NoData -9999.0, scale 1.0, offset 0.0; units metadata `None`.

## Independent geographic validity

Independently of the elevation values, the input feature's FIPS identity and source longitude/latitude geometry were checked. The selected geometry is a valid MultiPolygon; bounds are `[-122.538429, 47.086765, -121.068409, 47.779933]` and an interior point is `[-121.879104, 47.432137]`. These fall within broad King County / western Washington plausibility envelopes, have Washington state FIPS 53, and the geometry overlaps the raster after CRS transformation. **Geographic plausibility check: PASS.** This supports correct geographic placement relative to supplied data, but is not a comparison to an external authoritative boundary or surveyed elevation benchmark, neither of which was supplied.

## Limitations

The geographic grid's ground-cell area varies by latitude, so the ordinary cell mean is not precisely an area-weighted county mean. Center inclusion may omit boundary cells whose centers lie outside the county. Vertical units/datum are unspecified in the supplied metadata. The JSON file records machine-readable results, provenance, and checks.
