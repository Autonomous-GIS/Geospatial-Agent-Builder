import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Pinal County hospital proximity comparison

## Result
For 95 Arizona census tracts in Pinal County, 33 tract locations have at least one recorded OPEN hospital within 5 km, versus 56 within 10 km. Across tract rows, counts sum to 37 at 5 km and 71 at 10 km (+34 tract–hospital incidences; facilities serving multiple tract locations are counted more than once). **23 tracts change from zero at 5 km to positive at 10 km**: 20 have one hospital and 3 have two within 10 km. Another 39 tracts remain at zero within 10 km; 31 tracts have any increase in count.

## Method and interpretation
Each tract location is its supplied Census internal point (`INTPTLAT`/`INTPTLON`), not its polygon centroid. For each point, the analysis counts unique hospital IDs with status exactly `OPEN` at inclusive straight-line distances ≤5,000 m and ≤10,000 m. All OPEN records in the statewide hospital file are eligible, including facilities outside Pinal County; no facility-type restriction was specified. Coordinates were transformed from EPSG:4326 to EPSG:26912 (UTM zone 12N) before planar distance calculation. Results are geometric proximity, not road travel/access time, service eligibility, capacity, quality, or realized access.

## Data and limits
Inputs: `tracts_az.gpkg` (layer `tracts`) and `hospitals.csv`. The inventory contains 1,604 OPEN records with unique IDs and coordinates; the tract layer yields 95 unique Pinal GEOIDs. The provided files do not establish an observation/vintage date, so OPEN status and facility completeness are only as recorded in those inputs. A WGS84 geodesic check of 72 tract–hospital pairs within 10.1 km found maximum projected/geodesic difference of 3.71 m and no change in either 5 km or 10 km threshold classification. Hospital inventory omissions and tract internal-point representation remain limitations.

See `results.csv` for one row per tract, counts, change flag, and counted hospital IDs; run `analysis.py` to reproduce it.
'''
(w/'decision_note.md').write_text(note)
state={
 "objective":"Compare counts of recorded OPEN hospitals within 5 km and 10 km of Pinal County, Arizona tract locations; identify zero-to-positive changes.",
 "definitions":{
  "origins":"95 Arizona Pinal County census tracts (STATEFP 04, COUNTYFP 021), represented by Census INTPTLAT/INTPTLON interior points.",
  "destinations":"Unique hospital_id rows with status exactly OPEN from supplied statewide hospitals.csv; no type restriction; cross-county sites included.",
  "indicator":"Number of unique OPEN hospital points at inclusive planar Euclidean distance <= 5,000 m and <= 10,000 m from each tract internal point. Counts are per tract; summed counts can repeat facilities across tracts.",
  "crs":"EPSG:4326 source coordinates reprojected to EPSG:26912 (UTM zone 12N); metres."
 },
 "inputs":[
  {"path":"input/tracts_az.gpkg, layer tracts","provenance":"Assigned local input","date":"No vintage established from provided metadata","units":"Geometry degrees in EPSG:4326; INTPTLAT/LON degrees"},
  {"path":"input/hospitals.csv","provenance":"Assigned local input; includes source field","date":"No observation date established from provided metadata","units":"Latitude/longitude degrees; status category"}
 ],
 "verified_evidence":{"tract_count":95,"unique_tract_geoids":95,"open_hospital_rows":1604,"unique_open_hospital_ids":1604,"all_open_coordinates_valid":True,"pinal_geometry_valid":True,"outputs":["Workspace/results.csv","Workspace/decision_note.md","Workspace/analysis.py"]},
 "completed_operations":["Audited layer schema, CRS, extents and required fields.","Filtered Pinal County by Arizona state/county FIPS and hospitals by exact OPEN status.","Used supplied tract internal points; projected points and computed all-pairs planar distances.","Wrote per-tract counts, count difference, transition flag and hospital ID lists.","Ran synthetic inclusive-boundary/tie/zero-distance/no-match checks and reconciled output cardinality and count summaries.","Compared projected and WGS84 geodesic distances for 72 pairs within 10.1 km; max absolute difference 3.71 m and no threshold classification changes at either radius."],
 "results":{"tracts":95,"tracts_with_count_positive_5km":33,"tracts_with_count_positive_10km":56,"tract_level_incidence_sum_5km":37,"tract_level_incidence_sum_10km":71,"tracts_zero_to_positive":23,"transition_to_count_1":20,"transition_to_count_2":3,"tracts_still_zero_at_10km":39,"tracts_with_any_count_increase":31},
 "unresolved_assumptions":["Hospital OPEN status and inventory completeness are only as provided; no input vintage date established.","No hospital-type/service eligibility was given, so all exact-OPEN records are included.","Tract interior points are a representative location, not resident-weighted locations; Euclidean proximity is not travel time."],
 "validation_gates":{"unique_output_per_tract":True,"nested_counts":True,"inclusive_boundary_toy_check":True,"zero_to_positive_flag_reconciled":True,"unavailable_facility_date_not_invented":True},
 "next_action":"Deliver requested three artifacts; analysis complete subject to stated data and metric limitations."
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len(note.split()),'files',[(p.name,p.stat().st_size) for p in [w/'results.csv',w/'decision_note.md',w/'analysis.py',w/'skill_task_state.json']])