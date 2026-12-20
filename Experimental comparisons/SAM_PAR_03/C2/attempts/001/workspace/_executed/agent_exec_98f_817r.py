import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Pinal County hospital proximity comparison

## Result
For 95 Arizona census tracts in Pinal County, 33 tract locations have at least one recorded OPEN hospital within 5 km, versus 56 within 10 km. Across tract rows, counts sum to 37 at 5 km and 71 at 10 km (+34 tract–hospital incidences; facilities near multiple tract locations are counted more than once). **23 tracts change from zero at 5 km to positive at 10 km**: 20 have one hospital and 3 have two within 10 km. Another 39 remain at zero within 10 km; 31 tracts have any increase in count.

## Method and interpretation
Each tract location is its supplied Census internal point (`INTPTLAT`/`INTPTLON`), not its polygon centroid. For each point, the analysis counts unique hospital IDs with status exactly `OPEN` at inclusive WGS84 ellipsoidal geodesic distances ≤5,000 m and ≤10,000 m. It uses every OPEN record in the supplied multi-state inventory, including out-of-county providers; none outside Arizona is within 10 km of a Pinal tract location. Hospital latitude/longitude are treated as WGS84 because the CSV does not specify a datum. Results describe geometric proximity, not road travel/access time, service eligibility, capacity, quality, or realized access.

## Data and limits
Inputs: `tracts_az.gpkg` (layer `tracts`) and `hospitals.csv`. The tract layer yields 95 unique Pinal GEOIDs. The hospital inventory has 1,604 OPEN rows with unique IDs and coordinates across multiple states; the closest non-Arizona OPEN record is about 392 km from a Pinal tract location. The provided files do not establish an observation/vintage date, so OPEN status and inventory completeness are only as recorded in those inputs. The WGS84 datum assumption and use of tract internal points are limitations.

See `results.csv` for one row per tract, counts, change flag, and counted hospital IDs; run `analysis.py` to reproduce it.
'''
(w/'decision_note.md').write_text(note)
state=json.loads((w/'skill_task_state.json').read_text())
state['definitions']['destinations']='All unique hospital_id rows with status exactly OPEN in the supplied multi-state hospitals.csv; all states and outside-county sites included, using geographic distance rather than a county-only filter.'
state['definitions']['indicator']='Number of unique OPEN hospital points at inclusive WGS84 ellipsoidal geodesic distance <= 5,000 m and <= 10,000 m from each tract internal point. Counts are per tract; summed counts repeat hospitals across tract locations.'
state['definitions']['crs']='Tract polygons are EPSG:4326. Tract INTPT coordinates and hospital latitude/longitude treated as WGS84; geodesic inverse distances computed with pyproj.Geod(ellps=WGS84), returned in metres. Hospital CSV does not explicitly declare coordinate datum.'
state['inputs'][1]['units']='Latitude/longitude degrees; status category; multi-state inventory; coordinate datum not specified in file, treated as WGS84.'
state['verified_evidence'].update({'open_hospital_rows':1604,'unique_open_hospital_ids':1604,'hospital_state_values':['AZ','FL','PA','TX','WA'],'nearest_non_AZ_open_hospital_to_Pinal_tract_point_m':391964.6873340904,'per_tract_output_independently_recomputed':True})
state['completed_operations']=["Audited layer schema, CRS, extents and required fields, including multistate hospital inventory and missing date/datum metadata.","Filtered Pinal County by Arizona state/county FIPS and hospitals by exact OPEN status; kept the full supplied provider inventory.","Used supplied tract internal points and computed all-pairs WGS84 ellipsoidal geodesic distances, treating hospital lat/lon as WGS84.","Wrote per-tract counts, count difference, transition flag and hospital ID lists.","Ran synthetic inclusive-boundary/tie/zero-distance/no-match checks and reconciled output cardinality and count summaries.","Independently recomputed all per-tract geodesic counts; exact match. Nearest non-Arizona OPEN record is 391.965 km away, so no non-Arizona record falls within 10 km."]
state['unresolved_assumptions']=["Hospital OPEN status and inventory completeness are only as provided; no input vintage date established.","No hospital-type/service eligibility was given, so all exact-OPEN records are included.","Hospital latitude/longitude datum is unspecified and is treated as WGS84.","Tract internal points are representative locations, not resident-weighted; geodesic proximity is not travel time."]
state['validation_gates']['independent_per_tract_recalculation']=True
state['validation_gates']['multi_state_inventory_correctly_handled']=True
state['validation_gates']['coordinate_datum_assumption_disclosed']=True
state['next_action']='Deliver requested artifacts with conditional interpretation limited to the supplied inventory and coordinate assumptions.'
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len(note.split()))