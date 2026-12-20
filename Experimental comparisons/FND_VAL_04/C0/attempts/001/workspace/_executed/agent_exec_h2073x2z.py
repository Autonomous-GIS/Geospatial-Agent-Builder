import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
text='''# King County road-length inventory — validation and methods

## Recommended reporting measure

Report **23,043.49 km (14,318.56 mi)** as the **county-clipped unique supplied road-linework length**. This is the planar length of the topological union of the supplied road geometries clipped to King County, measured in EPSG:32610 (WGS 84 / UTM zone 10N). It counts coincident linework once, so it is the most defensible measure of the physical footprint of the supplied network. The independently calculated WGS 84 ellipsoidal length is **23,051.08 km (14,323.28 mi)**, only **0.033%** higher.

The files include every supplied road feature, without filtering by route type or MTFCC. Accordingly, call this a measure of **unique supplied road linework**, not public-road mileage: the input contains multiple road classes and the geometry alone does not establish public access or ownership. If the intended metric is instead the sum of source records (where coincident records count separately), report the alternative **24,109.57 km (14,980.99 mi)** and label it explicitly as a source-feature sum; it is 4.63% higher than the recommended unique-linework measure.

## Independent estimates and reconciliation

| Method | Length (km) | Length (mi) | Interpretation |
|---|---:|---:|---|
| County-clipped source-feature sum, projected | 24,109.57 | 14,980.99 | Direct county clip; each record retained, including coincident duplicates |
| County-clipped source-feature sum, geodesic | 24,117.52 | 14,985.93 | Ellipsoidal check on the same clipped records |
| County-clipped unique linework union, projected | **23,043.49** | **14,318.56** | Recommended countywide physical linework estimate |
| County-clipped unique linework union, geodesic | 23,051.08 | 14,323.28 | Independent length calculation / projection check |
| Sum of raw source-record × tract intersections | 26,152.38 | 16,250.34 | Overcounts coincident source records and shared tract-boundary roads |
| Sum of raw unique-linework × tract intersections | 24,800.49 | 15,410.31 | Removes duplicate linework, but shared tract-boundary roads still count in both tracts |
| Sum of boundary-deduplicated tract allocations | **23,043.49** | **14,318.56** | Recommended tract-account total; reconciles to countywide union |

The source-feature tract overlay is **2,042.81 km (8.47%)** above the direct county-clipped feature sum. The principal causes are not a county-length calculation error: coincident records are retained in that overlay, and a line lying on a shared tract boundary is intersected into both adjacent tract polygons. After dissolving coincident road linework, the raw tract overlay is still **1,757.00 km (7.62%)** above the countywide union because of boundary double counting. The tract allocation resolves that issue and reconciles to the countywide unique-linework total (the rounded CSV sum differs by less than 0.01 m).

The source feature sum is **1,066.08 km** greater than the union measure. There are 411 groups of exact, nonzero duplicate clipped geometries; their repeat-record contribution is about **262.45 km**. The balance of the union reduction also includes partial/coincident line overlaps. The union therefore supports a unique-footprint measure, but cannot distinguish a duplicate record from two legitimately separate routes represented by exactly coincident geometry. Retain and report the source-feature-sum alternative where record accounting or source lineage is important.

## Data and processing

- Inputs: `roads_wa.gpkg`, `counties.geojson`, and `tracts_wa.gpkg` from the supplied input directory. The county feature was selected by `GEOID = 53033` (King County); tracts by `GEOID` beginning `53033`.
- Road selection: `county_geoid = 53033`; all road records/classes included. **66,653** source records were selected. Each geometry was clipped to the county polygon; **66,138** retained positive in-county length and 515 had zero length after clipping. The un-clipped tagged-record sum is 24,385.87 km; county clipping reduces the feature sum by 276.30 km, confirming that the county attribute alone is not a substitute for clipping.
- Projection: input geometries are EPSG:4326; lengths and overlays were computed after projection to **EPSG:32610**, with meters converted to km and international miles (1 mi = 1.609344 km). Geodesic checks use the WGS 84 ellipsoid on the transformed clipped geometry.
- Countywide feature estimate: sum lengths of individual road records after intersection with the county boundary.
- Recommended countywide estimate: topological union of all county-clipped road geometries, then measure its length. This removes fully and partially coincident portions from the geometric total.
- Tract accounting: intersect county-clipped source records with the 495 King County tract polygons for the raw record-based comparison. For the recommended account, intersect unioned linework with tract polygons. A line portion shared by tracts is assigned once, by sorted GEOID (the lowest GEOID wins). For tiny overlay gaps, residual linework is assigned to the nearest tract so the tract accounts close to the county total. Four linework components had tract-coverage gaps; the largest was 44.92 m. One King County tract has zero road length in the supplied roads.

## Deliverables and fields

- `tract_road_accounts.csv`: one row per King County tract. `source_feature_count_intersecting` counts source records with positive-length intersection (a road can count in multiple tracts). `source_feature_intersection_km` is the raw feature-record overlay, retaining coincident records and boundary duplication. `unique_linework_raw_overlay_km` dissolves coincident road geometry but still allows boundary duplication. `boundary_deduplicated_km` is the recommended tract value; `boundary_deduplicated_miles` is the same measure in miles. `boundary_and_gap_adjustment_km` is the difference between the final and raw unique-linework intersection for that tract.
- `length_reconciliation.csv`: countywide and tract-aggregate methods, lengths in km and mi, variance from the recommended countywide measure, and an explanation of each method.

## Validation

- All 495 King County tract GEOIDs are present once in the tract accounts; no other county tracts were included.
- County-clipped source-feature lengths and unique union lengths are positive and finite. Direct, geodesic and tract-overlay calculations use linear units in a suitable local projected CRS; the geodesic comparison shows the projection choice changes the unique-linework total by about 0.033%.
- The recommended allocated tract sum equals the projected countywide union length before CSV rounding; the six-decimal-km account values close within 0.01 m.
- Material discrepancies are quantified rather than silently blended: boundary duplication, coincident source records, and county-boundary clipping are separately described above and represented as distinct rows in the reconciliation file.
'''
(w/'validation.md').write_text(text)
print('wrote',str(w/'validation.md'),'bytes', (w/'validation.md').stat().st_size)
