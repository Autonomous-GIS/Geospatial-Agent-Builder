# Raster zonal statistics and boundary-cell treatment

> C2 research-supported, reusable GIScience knowledge. Specialty: raster zonal statistics and boundary-cell treatment. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
A zonal statistic summarizes a raster against a vector zone. For small or irregular polygons, center-in-cell and all-touched inclusion rules can produce different counts because edge cells partially overlap the zone. A categorical raster's numeric codes are classes and should not be averaged or bilinearly interpolated as continuous values.

## 2. Geographic reasoning
The best inclusion rule depends on the estimand: equal pixel-center sampling suits approximate class frequency; all-touched helps retain narrow features but can overstate border area; fractional overlap better represents areal quantity if a trustworthy algorithm and source raster allow it. Cell resolution sets a limit on geographic detail.

## 3. Method selection
Make geographic supports explicit: zone boundary, raster grid, valid-cell mask, class definition, denominator and pixel footprint area. For fractional area estimate, weight each class's valid cells by coverage fraction and cell area. Compare at least two justified rules and identify zones where cell size dominates results; do not present them as equally exact.

## 4. Tools and resources
rasterio `features.rasterize`, windows and masks, `rasterstats.zonal_stats(all_touched=...)`, `exactextract.exact_extract` for fractional intersections, geopandas for CRS alignment. Favor chunked processing when memory bounded.

## 5. Domain safeguards
Do not confuse NoData with an actual raster class, reproject categoricals using bilinear/cubic methods, use degree² as m² or ignore grid alignment. Edge double-counts may prevent sum-of-zones matching whole-area totals.

## 6. Adaptive verification and interpretation
Test a tiny synthetic raster with known partial-cell overlaps and a sliver polygon. Verify cell areas, boundaries and masks, class sums and denominators. Compare independent implementations and record where two sampling conventions differ.

## Research provenance
- Peer-reviewed: [Stehman & Foody (2019), categorical map accuracy](https://doi.org/10.1016/j.rse.2019.05.018)
- Peer-reviewed: [Zevenbergen & Thorne (1987), terrain cell gradients and resolution](https://doi.org/10.1002/esp.3290120107)
- GitHub implementation: [exactextract fractional-cell method](https://github.com/isciences/exactextract)
- GIS Stack Exchange practice discussion (non-authoritative): [How `all_touched` changes raster statistics](https://gis.stackexchange.com/questions/411410/how-rasterstats-function-works/411435)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
