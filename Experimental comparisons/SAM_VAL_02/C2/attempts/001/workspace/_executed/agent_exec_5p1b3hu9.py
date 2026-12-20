import os,pathlib,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
text='''# Representative-tract-location sensitivity: nearest-hospital proximity

## Result

The choice of representative location usually made little difference to the estimated straight-line distance, but there are meaningful tract-level exceptions. Across **1,009 Maricopa County tracts**, the median spread between the longest and shortest of the four estimates was **0.12 km** (90th percentile **0.72 km**); **67 tracts** had a spread over 1 km and **9** over 5 km. The largest spread was **11.67 km** (GEOID **04013940700**). The nearest facility was the same across all four point methods for 947 tracts; at least one alternative method selected a different nearest listed facility in **62 tracts (6.1%)**.

Using the area centroid as the comparison baseline:

| Alternative location | Median absolute distance change | 90th pct. absolute change | Maximum absolute change | Nearest-facility identity changed vs centroid |
|---|---:|---:|---:|---:|
| Point on surface (`interior`) | 0.020 km | 0.268 km | 5.861 km | 18 / 1,009 (1.8%) |
| Census internal point (`census_internal`) | 0.000 km | 0.173 km | 7.152 km | 18 / 1,009 (1.8%) |
| MIC pole (`mic_pole`) | 0.039 km | 0.483 km | 9.203 km | 40 / 1,009 (4.0%) |

The median absolute change is 0.000 km for Census internal points at the reported precision; this does not mean every tract has identical locations or distances. The median absolute change for point-on-surface is about 20 m. Signed average changes were small: -0.007 km for point-on-surface, +0.007 km for Census internal points, and -0.024 km for MIC poles relative to centroids. These countywide averages conceal the tract-level tails.

## Methods and scope

- Selected tracts from `tracts_az.gpkg` by `STATEFP=04`, `COUNTYFP=013`; joined by tract `GEOID`.
- For each tract compared: (1) polygon area centroid; (2) Shapely point-on-surface; (3) the input `INTPTLAT`/`INTPTLON` Census internal point; and (4) pole of inaccessibility, taking the center of Shapely's maximum-inscribed-circle result with a **10 m** search tolerance. One point was retained per tract.
- Projected tracts and facility coordinates to **EPSG:26912 (UTM 12N)** and measured planar Euclidean point-to-point distance to the nearest listed facility. Distances in the CSV are in km and miles. This is straight-line proximity, not driving distance, travel time, network access, or evidence that a facility offers a needed service.
- The comparison used one fixed facility inventory for every tract location: all **1,604** records marked `OPEN` with coordinates in the supplied nationwide `hospitals.csv`. Facility types were not filtered; the input includes general acute, children's, critical-access, long-term-care, psychiatric, rehabilitation, military, special, and other categories. All selected nearest facilities happened to be in Arizona, but the input did not state an as-of date and current status/completeness could not be independently verified. The supplied data contain **69 OPEN Maricopa County facilities**; restricting the search to the county was avoided so a county boundary would not exclude a potentially nearer facility.

## Interpretation and limits

For a typical tract, changing the geometric location did not materially alter distance and usually did not change the closest listed site. However, distances can be sensitive in individual tracts: the location-to-location rule can shift a selected point enough to add or subtract several kilometres, particularly for larger/irregular tract shapes. The largest distance range in this run did **not** change the nearest facility, illustrating that distance sensitivity and facility-identity sensitivity are distinct outcomes.

The centroid answers a geometric area-center question and need not fall inside the tract. It lay outside its tract for one input feature (**04013816502**); this is not treated as a centroid-calculation error. The point-on-surface and Census internal points, and the MIC centers, were covered by their corresponding tract polygons in validation. MIC is a shape-clearance/label-anchor construction, not a population or access center. Neither an interior point nor the Census internal point is evidence of where residents live. The input provided tract boundaries and no population surface, roads, entrances, service-specific facility data, or resident distribution, so no estimate here should be described as representative of residents or road-accessible hospital travel.

The supplied hospital inventory's undated `OPEN` status and broad facility classification are consequential limits: results are proximity to listed, classified sites, not necessarily to an operational general acute-care emergency department. For an acute-care or service-access question, filter sites by a defensible service definition and, for travel estimates, use a road network and appropriate facility access points; then rerun all point methods against the same revised facility set.

## Artifact

`tract_distance_sensitivity.csv` has one row per tract, all four point coordinates (longitude/latitude), distance in km and miles, nearest hospital ID/name/type/state/county for each point, signed and absolute distance deltas versus centroid for each alternative, nearest-hospital-change flags, and the within-tract max-minus-min distance range. Distances are written to six decimal places; calculations used unrounded projected coordinates.
'''
(ws/'interpretation.md').write_text(text)
# update inspectable work record
state=json.loads((ws/'skill_task_state.json').read_text())
state['verified_evidence']=[
 {"observation":"1,765 tract features in EPSG:4326; selected 1,009 unique Maricopa County tracts (STATEFP=04, COUNTYFP=013), Polygon geometries valid and nonempty.","source":"tracts_az.gpkg layer tracts"},
 {"observation":"1,604 OPEN hospital rows with valid coordinates; input has no as-of date. 69 OPEN records in Maricopa County; all nearest matches for all tested tract points were in Arizona.","source":"hospitals.csv"},
 {"observation":"All four location algorithms returned one point per tract. Point-on-surface, Census internal point and MIC pole were covered by matching polygon; centroid covered for 1,008/1,009; outside centroid GEOID 04013816502.","source":"computed from local tract geometry; EPSG:26912; MIC tolerance 10 m"},
 {"observation":"Nearest distance searches completed for all 1,009 rows using the fixed 1,604-site inventory; output reloaded and checked for row count, unique/matching GEOIDs, missing values; sample nearest site IDs and distances independently checked by direct distances.","source":"tract_distance_sensitivity.csv"}
]
state['completed_operations']=["Filtered tract dataset to Maricopa County; projected geometries and hospital coordinates to EPSG:26912.","Computed centroid, point-on-surface, source Census internal point, and MIC center at 10m tolerance.","Queried exact Euclidean nearest hospital for each method and calculated per-tract deltas, facility identity changes and method distance envelopes.","Wrote and validated tract_distance_sensitivity.csv and interpretation.md."]
state['unresolved_assumptions'] += ["EPSG:26912 is a local projected metric suitable for this regional comparison; planar distances are not geodesic or network distances.","MIC pole is a geometric label-clearance alternative only and not asserted to be a substantively preferred proximity origin."]
state['validation_gates'] += ["Output CSV row count, GEOID uniqueness/set alignment and no missing values passed.","Independent direct-distance checks on sampled tracts confirmed selected site IDs and distance agreement within 3 m after CSV coordinate round-trip."]
state['next_action']='Completed; deliver artifacts and disclose that semantic/population and network accessibility were not modeled.'
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('wrote interpretation, outputs',[(f.name,f.stat().st_size) for f in [ws/'tract_distance_sensitivity.csv',ws/'interpretation.md',ws/'skill_task_state.json']])