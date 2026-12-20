from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE'])
text='''# Centre County tract road-length comparison — audit

## Deliverables

- `tract_road_method_comparison.csv` — one row for each of 41 Centre County census tracts (tract GEOID prefix `42027`), with three length estimates and their differences from the fractional/clipped baseline.
- This audit documents inputs, assumptions, processing, and checks.

## Inputs and scope

- `roads_pa.gpkg` (`roads` layer), `tracts_pa.gpkg` (`tracts` layer), and `counties.geojson`.
- Centre County was selected by county GEOID `42027`; tracts were selected by state/county FIPS `42`/`027`.
- Road eligibility: every provided feature with Census MTFCC beginning `S1` (11 classes in the county subset). This is a broad road/thoroughfare interpretation: besides primary, secondary, and local roads, it includes such classes as vehicular trails, alleys, private/internal roads, parking-related roads, and pedestrian walkways. No filtering by name, route type (`RTTYP`), public access, or operational status was applied. Therefore this is not a public-motor-vehicle-only estimate.
- Source vintage/date was not available in the provided files. No deduplication by geometry was performed; each source feature was counted once. The clipped county subset had 8,153 features and no repeated `LINEARID` values.

## Measurement and assignment methods

Roads were transformed from EPSG:4326 to **EPSG:26918 (UTM zone 18N; metres)**. County clipping and tract overlay were done in that projected CRS; lengths are planar 2D centerline lengths, converted to kilometres. Elevation is not included.

The three CSV method columns are:

1. **`road_km_fractional_clipped` (baseline):** intersect each county-clipped source line with tract polygons and allocate its length among the intersected tracts in proportion to the line length in each tract. Where a line lying on a shared tract boundary was returned in both polygons, the intersection weights are normalized to the source line's county-clipped length, avoiding double counting. This is the preferred measure of geographic length by tract.
2. **`road_km_midpoint_assignment`:** assign the entire county-clipped source feature to the tract containing its halfway-along-the-line point. If that point lies on a boundary, use the tract with the greatest overlap; ties are resolved by GEOID.
3. **`road_km_max_overlap_assignment`:** assign the entire county-clipped source feature to the one tract with the greatest intersected line length; ties are resolved by GEOID.

The latter two are whole-feature attribution alternatives, not measurements of the road length physically inside each tract. CSV delta fields are alternative minus baseline in kilometres; percentage fields are relative to baseline.

## Results and method effect

- County-clipped eligible road total: **6,696.684 km**.
- **6,582.460 km** from 7,931 features touched at least one tract polygon and were allocated among tracts. The fractional baseline and both whole-feature approaches conserve this matched-road total (minor last-decimal differences in the CSV are from rounding each value to four decimal places).
- **222 features totaling 114.223 km** did not intersect any Centre County tract polygon and were not assigned to a tract. They are excluded from all three tract estimates rather than being forced into a tract without spatial support.
- Before the boundary-overlap normalization, raw tract intersections totalled **6,772.535 km**, or **190.075 km more** than the matched source-line total. This is consistent with shared-boundary linework being represented in both adjacent tract polygons; the normalization prevents this excess from inflating the baseline.
- Although overall totals match, tract-level allocations differ substantially. Midpoint assignment differs from the baseline by more than 5% in **31 of 41** tracts; maximum-overlap assignment does so in **30 of 41**. Median absolute per-tract difference is **7.018 km** for midpoint and **6.572 km** for maximum overlap. The largest absolute midpoint change is **+82.646 km** in tract `42027011402` (+97.2%); the largest absolute maximum-overlap change is **+139.074 km** in `42027010500` (+17.4%). Maximum-overlap's largest percentage change is −56.4% in `42027011202`.

This shows that whole-feature assignment can preserve the countywide matched total yet materially shift road length between tracts. Use the fractional/clipped estimate when the question is length physically inside each tract. Whole-feature assignment may be useful for record-level reporting, but should not be interpreted as exact within-tract length.

## Quality checks and limitations

- The tract file contains 41 selected tracts; output has 41 unique GEOIDs and no missing values. All three method totals reconcile to the matched roads at the unrounded calculation precision.
- County-clipped line geometries were non-null, non-empty, valid, and had positive length. Source IDs had no duplicate `LINEARID`s in the county-clipped subset.
- There is a material spatial-coverage mismatch: the union of the supplied tract geometries and supplied county geometry has about **137.3 km² symmetric difference** in EPSG:26918. The 114.223 km of no-tract-intersection roads may reflect this boundary/vintage mismatch or linework outside the supplied tract coverage. The source files do not establish the cause. Consequently, the tract estimates describe road linework supported by the provided tract polygons, not a forced allocation of every road clipped to the county boundary. Confirm the boundary vintages and inspect unmatched roads before treating the omitted length as absent from Centre County.
- The broad MTFCC filter includes non-public and pedestrian/path-related features; the estimate will be higher than a deliberately restricted public-road inventory. Use an explicit MTFCC/access filter if that is the intended population.
- Lengths are geometry-based estimates, not routed travel distances, lane-kilometres, or a deduplicated estimate of unique pavement. Results inherit source geometry accuracy and projection effects; reporting to 0.0001 km in the CSV is for reproducibility, not a claim of that positional precision.
'''
(W/'audit.md').write_text(text)
print('wrote',W/'audit.md','bytes',(W/'audit.md').stat().st_size)
print('deliverables',[(p.name,p.stat().st_size) for p in [W/'tract_road_method_comparison.csv',W/'audit.md']])