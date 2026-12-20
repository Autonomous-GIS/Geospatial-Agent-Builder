# County developed-land share: methods

## Result definition

“Developed” is operationalized as pixels with land-cover codes **21, 22, 23, or 24** (developed open space; low-, medium-, and high-intensity development in the conventional NLCD code scheme). The indicator is mapped developed area divided by mapped county land area. The denominator includes every valid in-county pixel except code **11 (open water)**; it therefore includes wetlands and other non-water land-cover classes. This is a land-cover proxy, not parcel zoning, building footprint, or a complete measure of settlement/infrastructure.

## Inputs and processing

- `counties.geojson`: county polygons in EPSG:4326; selected Florida counties by name and state FIPS `12` (GEOIDs 12086, 12011, 12099). All three selected geometries were nonempty and valid.
- `landcover_fl.tif`: one-band UInt8 categorical raster, EPSG:5070, 30 m × 30 m, nodata 0. Its affine cell area is 900 m² (0.0009 km²). Raster tags contain no class legend, product/version, or acquisition date; class meanings and the selection above are inferred from the recognizable conventional NLCD code scheme, not confirmed by supplied metadata.
- County polygons were transformed to EPSG:5070. Raster cells were assigned by **pixel center** within each county (`all_touched=False`); this makes the edge rule consistent across counties. Counted only valid raster cells. No nodata/invalid cells occurred at in-county pixel centers in these three counties. The sampled class codes were consistent with the code scheme used here.
- Developed area = (counts of codes 21–24) × 900 m². Mapped land area = (all valid in-county cells minus code-11 cells) × 900 m². Share = developed area / mapped land area. Areas are converted to km². No resampling, geometry repair, or class recoding was performed.

## Interpretation and checks

The CSV reports the numerator, denominator, ratio and percent, pixel counts, and a Census `CENSUSAREA` land-area comparison. The Census value is a plausibility cross-check only—not the denominator—because it is a different source/support. Raster-derived land area is approximately 1.07% above that field for Miami-Dade, 0.50% below for Broward, and 0.31% below for Palm Beach. The computation checked CRS/units, known 900 m² pixel area, valid in-county coverage, recognized class codes, and that developed area does not exceed mapped land area.

**Limitations:** input land-cover date, product/version, authoritative legend, classification accuracy, and boundary vintage are not supplied. Consequently these are comparable **map-derived estimates conditional on the inferred code meanings**, not accuracy-adjusted estimates or a statement of current ground truth. The 30 m grid and center-inclusion rule introduce edge/mixed-pixel effects; code 21 includes developed open space while roads and small/fragmented development may be imperfectly represented. No accuracy assessment or confidence interval is available.
