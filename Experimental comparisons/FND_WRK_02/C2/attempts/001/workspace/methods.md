# Centre County tract joint screen

## Result

**14 of 41** Centre County census tracts are strictly above both tract medians for estimated poverty and developed-land share.

- Estimated poverty-rate median: **8.660613%** (40 tracts with defined rates; one zero poverty-universe denominator).
- Developed-land-share median: **0.36865672** (fraction; 41 tracts).
- Selected GEOIDs: 42027010300, 42027011101, 42027011301, 42027011302, 42027011401, 42027011503, 42027011504, 42027012000, 42027012100, 42027012300, 42027012400, 42027012500, 42027012600, 42027012800.

This is a relative, descriptive threshold screen—not a causal finding, probability, legal determination, or siting recommendation.

## Inputs and provenance

All were supplied locally and treated as read-only.

- `acs_pa.csv`: estimates `below_poverty_est` and `poverty_universe_est`; no ACS vintage/period, margin of error, or citation is encoded in the file. Joined one-to-one by GEOID.
- `tracts_pa.gpkg`: census tract boundaries, source CRS EPSG:4326. Selected state 42/county 027 (Centre County), 41 tracts. Output geometries use EPSG:5070.
- `landcover_pa.tif`: one-band uint8 categorical raster; EPSG:5070, 30 m, nodata 0. No date/source legend metadata is embedded. The standard class coding represented in the input was interpreted as developed classes 21–24 and open water 11; this interpretation cannot be independently verified from the supplied raster metadata.

## Definitions and method

1. Estimated poverty is compared as a **rate**, `100 × below_poverty_est / poverty_universe_est`, not as a raw count. The county threshold is the ordinary unweighted median across tracts with a positive denominator. A zero denominator is missing/indeterminate, never zero; GEOID 42027011202 is consequently unclassifiable on poverty.
2. Developed-land share is `count(classes 21,22,23,24) / count(valid non-water land-cover pixels)`. Water class 11 and nodata 0 are excluded from the denominator. All other valid mapped classes are counted as land. Since cells have equal 30 m area, pixel counts are area-proportional.
3. Census polygons were reprojected to the raster CRS (EPSG:5070). Original grid and resolution were kept; no resampling. Zonal selection uses pixel centers within each tract (`all_touched=False`). Developed share median is across all 41 tract shares.
4. Both criteria use strict `>`; equal-to-median does not qualify. All tracts are retained in both deliverables with raw estimates, derived measures, benchmark medians, flags, and status. The joint flag is false for the zero-denominator tract, and its separate status marks the reason as indeterminate.

## Checks and limitations

- Verified 41 unique tract GEOIDs, valid source geometries, one-to-one GEOID merge, expected EPSG:5070 raster CRS/resolution/nodata, valid class codes observed in the county, and positive non-water land pixel counts. Reopened both exports and checked feature/row counts, unique IDs, CRS, median thresholds, and selected flag.
- Boundary sensitivity: using `all_touched=True` changes the developed-share median to 0.38367463 but leaves the same 14 tracts jointly selected. Including open-water pixels in the developed-share denominator also leaves the median-ranked joint selection unchanged for this dataset. These are scenario checks, not probabilistic uncertainty estimates.
- Census tract raster summaries are approximate and depend on 30 m pixel-center assignment; edge pixels and mixed land cover may affect values. ACS vintage/uncertainty and land-cover date/legend were not supplied; temporal alignment and classification accuracy are unverified. The medians describe only this county's tracts and the supplied estimates/layer.

## Files

- `tract_joint_screen.csv`: attributes only; one row per tract.
- `tract_joint_screen.gpkg`: matching tract polygons and attributes, EPSG:5070, layer `tract_joint_screen`.
