from pathlib import Path
import os,json
w=Path(os.environ['AGENT_WORKSPACE'])
text='''# Coconino County mapped road infrastructure by census tract — review

## Decision and interpretation

The primary measure is **mapped road-feature centerline length per tract land area** (km of line per km² land), a descriptive concentration measure. The second representation is **total mapped line length per tract** (km), describing mapped inventory rather than concentration. These produce sharply different rankings: density and total length have a Spearman rank correlation of approximately **−0.739** across the 39 tracts. Of the eight tracts in the top density quintile, six are in the bottom total-length quintile, one in the second, and one in the third. All eight tracts in the top total-length quintile are in the bottom two density quintiles. Thus compact tracts appear concentrated when land-area-normalized, while large tracts dominate the absolute-length view. This is descriptive, not evidence of access, use, traffic, safety, or cause.

## Deliverables

- `coconino_road_map.png` — paired choropleths, one for each representation.
- `tract_road_values.csv` — one row per Coconino tract with land area, total clipped line length, density, count of assigned unique line geometries, and separate quintile ranks.
- `map_review.md` — this methods, interpretation, and validation note.

## Inputs and measure

Inputs were the user-supplied `tracts_az.gpkg` (`tracts` layer; 1,765 Arizona tracts) and `roads_az.gpkg` (`roads` layer; 480,810 Arizona road records). Both declare EPSG:4326. No source date/vintage or fuller data documentation was supplied. Tracts were filtered to Arizona state FIPS 04 / Coconino County FIPS 005 (**39 tracts**); road records were filtered to `county_geoid='04005'` (**50,625 records**). The measure includes records whose `MTFCC` starts `S1`, except `S1820` (four records excluded): **50,621 source records**, with codes S1100, S1200, S1400, S1500, S1630, S1640, S1710, S1730, S1740, S1750, and S1780 present.

Before measuring length, exact coincident geometries were checked using normalized geometry WKB. There were **350 groups** of exact duplicate line geometry (720 records in those groups); all duplicate copies shared the same MTFCC as their group, though IDs/names differed. One copy per exact geometry was retained, removing 370 extra records and **573.690 km** of duplicated line length. The resulting **50,251 unique line geometries** are the measured inventory. This is a deliberate geometry-based deduplication assumption: if those duplicate records represented separately intended facilities despite identical geometry, their separate inventory is not represented. The selected feature types also include walkway, vehicular-trail, private-road, and parking/service-related classes; this is not a verified public/drivable-road-only network.

For length operations, roads and tracts were transformed from EPSG:4326 to **EPSG:26912**. Each unique line geometry was intersected with tract polygons; clipped pieces were aggregated by tract GEOID. The denominator is supplied Census `ALAND` in m² converted to km² (land area, excluding water):

`road_length_km_per_land_km2 = road_length_km / (ALAND / 1,000,000)`.

Density ranges from **0.161 to 14.325 km/km² land** (median **2.618**); total length ranges from **7.459 to 7,124.265 km** (median **75.118**). The map uses separate equal-count quintiles per panel (8, 8, 7, 8, 8 tracts). The observed ranges are:

| Quintile | Density (km line/km² land) | Total line length (km) |
|---|---:|---:|
| Q1 | 0.161–1.030 | 7.459–38.893 |
| Q2 | 1.037–1.729 | 39.373–69.402 |
| Q3 | 1.862–4.412 | 70.525–87.913 |
| Q4 | 6.141–7.738 | 88.416–2,049.077 |
| Q5 | 7.757–14.325 | 2,535.631–7,124.265 |

Colors show rank within a panel, not equivalent numerical values across panels. The top total-length quintile is broad because totals are highly skewed; it was not compressed or reclassified to hide that distribution.

## Spatial boundary and length reconciliation

A line exactly on a tract boundary can intersect both adjacent polygons. Before resolving those shared line portions, the intersection overlay summed **45,010.706 km**, while the deduplicated source geometries total **44,239.052 km**. The **771.654 km** excess was shared-boundary duplication. For each line geometry, tract pieces were ordered by GEOID and shared portions assigned only to the first GEOID; duplicate copies were differenced away. This deterministic tie-break is an accounting rule, not evidence that a boundary road functionally belongs to one tract. Final tract totals sum to **44,239.052 km**, agreeing with the deduplicated source line length within floating-point precision.

## How the second representation changes the reading

The density panel highlights compact tracts (especially the southern/central cluster); it answers “how much mapped line geometry per unit land?” The total-length panel makes extensive, large-area tracts appear dominant because they contain many kilometers of mapped lines despite low length per km². For example, six of the eight highest-density tracts are in the lowest total-length quintile; conversely all eight highest-total tracts fall in the two lowest density quintiles. This is expected because the measures answer different questions, not a map error. Total length suits an inventory/workload question; density suits a land-area concentration question. Neither is an access measure.

## Classification, visual review, and validation

Both panels use five quantiles, the same geography, tract outlines, and a sequential blue ramp, with separate unit-bearing legends. The final PNG was visually inspected at rendered size: all 39 tracts and the county extent are visible; boundaries and separate legends are legible; the figure is not clipped. No tract has zero or missing assigned density in this selected coverage.

- The selected county subset has 39 unique tract GEOIDs; all occur once in the CSV. Denominators are positive.
- Included road `LINEARID` values are unique before geometry deduplication; the 50,251 retained geometries are distinct under normalized WKB. County subset geometries inspected were non-empty and valid.
- Spatially allocated total length conserves the deduplicated source sum; shared-boundary duplication was explicitly removed and quantified.
- The exported CSV was reopened and checked for all 39 IDs; density recomputation agrees within **5.7×10⁻⁷** due to six-decimal CSV rounding. Final PNG is 2,995 × 1,914 pixels and was visually inspected.

## Limitations

The source vintage is unknown, so no reference year or time comparison can be claimed. Line length counts centerline geometry, not lane-kilometers, roadway condition, traffic volume, vehicle-kilometers, network connectivity, direction, use, population exposure, or reachable destinations. Exact-geometry deduplication assumes coincident copies are duplicate mapped geometry, despite distinct IDs/names. Land-area density is sensitive to tract boundaries and small land areas (modifiable areal unit problem). No population, exposure, road function/condition, traffic, or topology validation was provided. A high density does not establish high accessibility, demand, usage, safety, or service quality.

## Processing record

Inputs were read-only; outputs were written to the workspace. Processing used GeoPandas 1.2.0, Shapely 2.2.0, pandas 2.3.3, and Matplotlib 3.11.2. County filters, feature-code filter, geometry deduplication, projected length calculation, aggregation unit, denominator, boundary tie-break, and quantile classification are specified above.
'''
(w/'map_review.md').write_text(text)
sp=w/'skill_task_state.json'; state=json.loads(sp.read_text())
state['definitions']['primary_measure']='Unique mapped road-feature centerline geometry length (km) per Census ALAND (km²), km line/km² land.'
state['definitions']['comparison_measure']='Total unique clipped mapped line geometry length per tract (km).'
state['method']='Filter Coconino features and MTFCC S1 except S1820; remove exact duplicate normalized line geometries (retain one per geometry); project to EPSG:26912; intersect with 39 tract polygons; uniquely allocate boundary-coincident portions to lexicographically first GEOID; sum line lengths; divide by ALAND km². Compare separate within-panel tract quintiles.'
state['completed_operations'] += ['Audited exact duplicate line geometries: 350 duplicate groups, 370 extra records; kept one geometry per normalized WKB group (all copies within a group share MTFCC). Recomputed outputs and maps from deduplicated geometries.']
state['validation_gates']['source_geometry_duplicate_audit']='passed with explicit exact-geometry deduplication: 50,621 selected records -> 50,251 unique geometries; duplicate excess 573.690 km removed; class-code consistency verified within duplicate groups.'
state['validation_gates']['spatial_intersection_and_length_conservation']='passed after exact-geometry deduplication and boundary assignment: source 44,239.052325 km; allocated tract sum equal within floating-point tolerance; boundary duplicate length removed 771.654 km.'
state['validation_gates']['rate_recalculation_and_distribution']='passed on final deduplicated data: 39 unique tracts; positive denominator and measure; CSV density recomputation within 5.7e-7; density/total rank correlation approximately -0.739; quintile cross-tab reviewed.'
state['unresolved_assumptions']=['Input vintage and detailed road-layer data contract are not supplied.','Exact coincident geometry records with distinct IDs/names are treated as duplicate centerline geometry; if they denote separate facilities, retained totals undercount that interpretation.','Selected S1 feature classes include walkway, private, vehicular-trail, and parking/service-related records; not a confirmed drivable/public road inventory.','Shared boundary line attribution uses lexical GEOID tie-break; totals are conserved, but ownership is arbitrary.']
state['next_action']='Deliver final deduplicated map, CSV, and review note, with duplicate-geometry and boundary allocation policies disclosed.'
sp.write_text(json.dumps(state,indent=2))
print('updated review/state')