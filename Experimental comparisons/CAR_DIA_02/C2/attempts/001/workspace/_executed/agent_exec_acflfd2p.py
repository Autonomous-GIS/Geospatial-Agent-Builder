from pathlib import Path
import os, json
work=Path(os.environ['AGENT_WORKSPACE'])
review='''# Coconino County mapped road infrastructure by census tract — review

## Decision and interpretation

The primary measure is **mapped road-feature centerline length per tract land area** (km of line per km² land), a descriptive concentration measure. The second representation is **total mapped line length per tract** (km), which describes mapped inventory rather than concentration. They lead to sharply different rankings: the density and total-length values have a Spearman rank correlation of **−0.717** across the 39 tracts. Of the eight tracts in the top density quintile, six fall in the bottom total-length quintile, one in the second, and one in the third; all eight tracts in the top total-length quintile are in the bottom two density quintiles. Thus compact, small tracts look concentrated when land-area-normalized, while large rural tracts dominate the absolute-length view. The map is descriptive and does not establish access, use, traffic, safety, or cause.

## Deliverables

- `coconino_road_map.png` — paired choropleths, one for each representation.
- `tract_road_values.csv` — one row per Coconino tract with land area, total clipped line length, density, assigned source-feature count, and separate quintile ranks.
- `map_review.md` — this methods, interpretation, and validation note.

## Data and measure

Inputs were the user-supplied `tracts_az.gpkg` (`tracts` layer; 1,765 Arizona tracts) and `roads_az.gpkg` (`roads` layer; 480,810 Arizona road records). The inputs identify EPSG:4326, but provide no source date/vintage or fuller data documentation. Tracts were filtered to Arizona state FIPS 04 / Coconino County FIPS 005 (**39 tracts**); road records were filtered to `county_geoid='04005'` (**50,625 records**). The measure includes the **50,621** road records whose `MTFCC` starts `S1`, except `S1820` (four records excluded). Included codes present are S1100, S1200, S1400, S1500, S1630, S1640, S1710, S1730, S1740, S1750, and S1780. This follows the supplied road-layer classification, not an independently verified definition of public/drivable road; it includes, for example, mapped walkway, vehicular-trail, private-road, and parking/service-related classes.

For each tract, clipped line lengths were summed and converted to km. The density denominator is the supplied Census `ALAND` in m² converted to km² (land area, not total tract polygon area including water):

`road_length_km_per_land_km2 = road_length_km / (ALAND / 1,000,000)`.

Observed density ranges from **0.161 to 14.954 km/km² land** (median **2.721**); total length ranges from **7.459 to 7,245.542 km** (median **77.330**). Density and total-length classes in the figure are separately computed equal-count quintiles (8, 8, 7, 8, 8 tracts). Their colors indicate rank within a panel; the color in one panel is not numerically comparable with the same color in the other. Values are visibly skewed, particularly total length, so the broad top total-length quintile range is retained and reported rather than hidden by a different encoding.

## Spatial method and boundary policy

Roads and tracts were transformed from EPSG:4326 to **EPSG:26912** for county-scale length operations. Each road feature was intersected with tract polygons; the resulting pieces were aggregated to GEOID. A source road lying on a shared tract boundary can intersect both polygons and otherwise have its length counted twice. The initial overlay summed **45,655.674 km**, compared with **44,812.743 km** of source line length. The **842.931 km** excess (about **1.88%**) was boundary duplication, not additional roads. For each source line, intersected pieces were ordered by GEOID and shared portions assigned only to the first GEOID; other copies were differenced away. This deterministic tie-break conserves total source length: final tract totals sum to **44,812.743 km** (floating-point difference below 0.000001 km). This allocation is an accounting rule, not evidence that a boundary road belongs functionally to one tract.

## What the alternative changes

The density panel highlights small, compact tracts (especially the southern/central cluster); it answers “how much mapped line geometry per unit land?” The total-length panel instead makes extensive, large-area tracts appear dominant: they can contain many kilometers of roads while having relatively low line density. This is expected because the two measures use different denominators, not a contradiction or cartographic artifact. For example, six of the eight highest-density tracts are in the lowest total-length quintile, while all eight tracts in the highest total-length quintile are in the lowest two density quintiles. A planner considering overall mapped network inventory might prefer totals; a question about spatial concentration per land area favors density. Neither alone is a measure of road access or service.

## Classification and map review

Each panel uses five quantiles with its own observed value ranges. The sequential blue ramp represents increasing within-panel rank; both panels retain the same geography and tract outlines. The final PNG was inspected at rendered size: all 39 tracts and the full county extent are visible, boundaries and separate unit-bearing legends are legible, and the image is not clipped. There are no missing or zero density values in the included set. The separate scales are explicitly noted on the map to avoid implying cross-panel numerical equivalence.

## Validation and limitations

- Filtered tract GEOIDs are unique, all 39 appear once in the CSV, and every tract has a positive land denominator and positive assigned road length.
- Road `LINEARID` is unique among the included source records; geometries were non-empty and valid in the inspected county subset. Aggregate clipped length reconciles to source line length after the stated boundary allocation.
- CSV was reopened and checked: IDs match the 39 tract features; recomputed density agrees with stored density to within **5.7×10⁻⁷** (six-decimal CSV rounding). The map image is 2,995 × 1,914 pixels and was visually inspected after final export.
- Input vintages are unavailable, so the map cannot be assigned a reference year or compared as a time series. Road-feature length counts centerline geometry, not lane-kilometers, road quality, vehicle-kilometers, traffic volume, network connectivity, direction, use, population exposure, or reachable destinations. The included feature classes are broader than a verified drivable-road inventory.
- Land-area density is sensitive to tract boundaries and very small tract land areas (modifiable areal unit problem). No population, exposure, traffic, road function/condition, or network-topology validation was supplied. Do not interpret a high density as high accessibility, demand, usage, safety, or service quality.

## Processing record

Input files were read-only and outputs written to the workspace. Processing used GeoPandas 1.2.0, Shapely 2.2.0, pandas 2.3.3, and Matplotlib 3.11.2. Projection, county filters, feature-code filter, aggregation unit, denominator, boundary tie-break, and quantile classification are specified above for auditability.
'''
(work/'map_review.md').write_text(review)
state_path=work/'skill_task_state.json'; state=json.loads(state_path.read_text())
state['verified_evidence_artifacts']=['coconino_road_map.png','tract_road_values.csv','map_review.md']
state['completed_operations'] += ['Projected to EPSG:26912; intersected 50,621 selected road records with 39 tracts; uniquely allocated coincident boundary pieces by lexicographically first GEOID.','Computed total clipped line length and land-area density; compared ranks and rendered separate quintile choropleths.','Reconciled 44,812.743 km total source length against tract aggregate after boundary de-duplication; reopened and validated CSV; visually inspected final PNG.']
state['validation_gates']={'spatial_intersection_and_length_conservation':'passed: source line total 44,812.742788 km; allocated tract total same within floating-point tolerance; boundary duplication removed 842.931 km.','rate_recalculation_and_distribution':'passed: 39 unique tracts; all positive ALAND and measure; CSV density recalculation max absolute difference 5.7e-7 due 6-decimal output; metrics and quintiles tabulated.','map_visual_review':'passed: final 2,995 x 1,914 PNG visually inspected; all tracts/extent/legends visible and complete.','csv_review':'passed: reopened CSV; all 39 unique tract GEOIDs and expected schema.','interpretation':'completed with limitations on unknown vintage, mapped feature semantics, non-access meaning, MAUP.'}
state['unresolved_assumptions']=['Input source vintage and detailed road-layer data contract are not supplied.','Selected measure includes S1 feature classes such as walkway, private road, and parking/service-related lines; it is a mapped feature-length inventory rather than confirmed public/drivable network.','Shared boundary line attribution uses lexical GEOID tie-break; totals are conserved, but ownership is arbitrary.']
state['next_action']='Deliver requested PNG, tract CSV, and map review markdown; task complete subject to stated caveats.'
state_path.write_text(json.dumps(state,indent=2))
print('written',[(p.name,p.stat().st_size) for p in [work/'map_review.md',work/'skill_task_state.json']])