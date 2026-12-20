# King County road-length inventory — validation and method

## Recommended reporting measure

Report **23,853.3 km (14,821.7 mi)** as the countywide road-centerline total. This is the sum of features clipped to the supplied King County boundary, with the recommended core scope defined as TIGER MTFCC **S1100, S1200, S1400, S1630, S1640, S1730, and S1740**. It includes primary/secondary/local roads, ramps, service drives, alleys, and private roads. Count both mapped carriageways where supplied; the value is feature-record centerline length, not unique named-route mileage, pavement length, lane mileage, or traveled route distance.

The definition excludes vehicular trails (S1500), internal roads (S1750), parking-lot roads (S1780), walkways/stairs (S1710/S1720), and bike paths (S1820) from the headline. These remain separately available in `tract_road_accounts.csv` as code-specific columns and grouped ancillary totals. The choice avoids mixing pedestrian/bicycle paths and parking circulation into a road mileage measure; if the intended inventory is every mapped transportation line, use the broader totals as a separate measure and label it clearly.

## Inputs and processing

- Inputs: `roads_wa.gpkg` (`roads` layer), `counties.geojson` (King County GEOID 53033), and `tracts_wa.gpkg` (`tracts` layer; STATEFP 53, COUNTYFP 033). The files do not provide an explicit vintage in the attributes inspected.
- CRS: all source layers declare EPSG:4326. Geometries were transformed—not relabeled—to **EPSG:32610 (WGS 84 / UTM zone 10N)** for planar measurement, intersection, and tract assignment. UTM zone 10 is appropriate for this compact King County study area. Lengths are converted from metres to kilometres and international miles (1 mi = 1,609.344 m).
- Spatial county selection: all Washington line features in the selected MTFCC scope were intersected with the supplied King County polygon before measuring. This includes any road geometry crossing the county boundary only to the extent inside King County.
- Duplicate treatment: exact repeats of both `LINEARID` and clipped geometry were counted once (same feature duplicated in the source, notably county-tagged copies). Exact coincident geometry with different LINEARIDs was **not** dissolved or removed because distinct road records/names may share a centerline. Thus the result is a deduplicated feature-record sum, not unique geometric coverage.
- Tract aggregation: each clipped core road was intersected with King County tract polygons. Positive-length portions on shared tract boundaries are assigned once, deterministically to the intersecting tract with the lexicographically smallest GEOID. No polygon-area weighting was used.

## Reconciliation results

- County spatial estimate: **23,853.292 km (14,821.749 mi)** across 65,446 clipped core-road features.
- Sum of strict tract allocations: **23,779.595 km (14,775.955 mi)** across 495 tracts, 73.697 km (0.309%) below the county estimate.
- County road length outside the union of supplied tract polygons: **73.697 km (45.793 mi)**. This accounts for the tract/county discrepancy; it is left unassigned rather than guessed into a tract. County total = tract sum + unassigned remainder to within 0.000000 m.
- The supplied tract union covers 98.355% of the county polygon area, confirming a boundary/coverage mismatch. Tract-derived aggregate should therefore not be substituted for countywide total without retaining the unassigned remainder.
- County-geoid-tagged full-feature estimate: **24,053.997 km**, +0.841% relative to recommended. After boundary clipping, county-tagged roads total **23,779.653 km** (-0.309%). The full-feature excess reflects portions outside the boundary; the remaining clipped-tag difference reflects county-code assignment/coverage versus a geometric boundary selection. Prefer the latter spatially clipped measure.
- Independent WGS84 ellipsoidal length: **23,861.153 km**, +0.033% from the UTM planar result. This small difference supports using the planar method for this local area.
- Broad all-selected-linework total is **24,183.464 km (15,026.908 mi)**, 1.384% over the recommended core measure. It adds 94.097 km of vehicular ancillary categories and 236.075 km of walkway/stair/bike-path categories.

## QA and limitations

- Washington roads layer: 374,761 records; selected MTFCC scope: 374,761 records; geometry types in source: `{'LineString': 374761}`; null geometries: 0; empty geometries: 0. The supplied roads layer contained no non-line geometries in this run; all selected clipped records had positive length.
- Exact geometry overlaps were inspected: 416 clipped-core geometry groups (845 records) contain identical linework and add 265.483 km beyond a geometric union. Since most overlap groups have different LINEARIDs (often distinct names), they were retained under the record-sum definition; a physical-coverage metric would need adjudication, not blind dissolve.
- MTFCC length totals in the recommended county estimate (km): S1100 682.604, S1200 1,057.340, S1400 21,500.367, S1630 406.427, S1640 6.058, S1730 17.027, S1740 183.468.
- Feature lengths were measured as centerline geometry. Source positional accuracy, completeness, temporal vintage, private-road completeness, and whether overlapping features represent duplicate real-world roads cannot be established from the supplied files alone.
- Output precision is shown to three decimals in this report for reconciliation; CSVs store six decimal places for repeatable calculations, but that does not imply source-data accuracy at that scale.
