import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: Travis County OPEN hospitals

`results.csv` contains 27 unique hospital records marked `OPEN` with source attributes `state=TX` and `county=Travis` (out of 28 TX/Travis records; one is marked `CLOSED`). This is a recorded-status/recorded-county selection—not a claim that the source status is current or independently verified. Records are counted by unique `hospital_id`, once each.

The function in `analysis.py` locates Travis County by GEOID `48453`, tests spatial coverage with the supplied county polygon, and computes distance to its boundary after transforming coordinates to UTM 14N (EPSG:32614; metres). The CSV retains all selected records and includes `inside_travis_geometry`, `boundary_distance_m`, and inclusive review flags: distance `<= 0 m` and `<= 10 m`. A flag means proximity to the boundary, not county ownership; `inside_travis_geometry` separately uses boundary-inclusive `covers`.

Results: all 27 selected points are covered by the polygon. Neither threshold flags any record (0 at 0 m; 0 at 10 m); the nearest point is about 3,733.1 m from the boundary. Thus the 10 m sensitivity comparison changes no flags in this dataset.

Assumptions/limits: the hospital latitude/longitude columns are interpreted as WGS84 and the county geometry's declared CRS (CRS84/4326) is trusted. Input dates, boundary vintage/authority, and positional accuracy are not supplied, so this is a geometric screening, not a legal boundary or current operating-status determination. No geometry repairs or record deduplication were applied. The script includes basic boundary-semantics fixture assertions and rejects missing CRS, invalid Travis geometry, or duplicate selected IDs.
'''
(w/'decision_note.md').write_text(note)
state={
 'objective':'Identify hospital records whose recorded status is OPEN and recorded county/state are Travis/TX; compare proximity review flags against supplied Travis County geometry at 0 m and 10 m.',
 'definitions':{'population':'Hospital rows with state TX, county Travis, status OPEN (case/outer-whitespace normalized).','count_unit':'Unique hospital_id; selected hospital IDs must be non-null and unique.','boundary_review_flag':'Inclusive planar distance from point to Travis polygon boundary <= threshold (0 m or 10 m). Not county membership.','membership_diagnostic':'County polygon covers point, so outer boundary counts as covered.'},
 'method':'Reusable GeoPandas/Pandas function reads inputs, selects by recorded attributes, constructs WGS84 points, transforms points and GEOID 48453 county geometry to EPSG:32614 and directly computes covers and boundary distance. No attribute spatial join needed; no repairs.',
 'inputs':[{'path':'input/hospitals.csv','rows':1703,'fields':'14 columns; hospital_id, state, county, latitude, longitude, status','crs':'coordinates treated as WGS84 per lon/lat columns; no source date/provenance metadata supplied'}, {'path':'input/counties.geojson','features':442,'crs':'declared OGC CRS84 (equivalent geographic WGS84 for these coordinates)','target':'GEOID 48453, Travis County; valid Polygon'}],
 'verified_evidence':{'tx_travis_rows':28,'recorded_open_rows':27,'recorded_closed_rows':1,'selected_ids_unique':True,'selected_coords_missing':0,'selected_points_covered':27,'boundary_flags_0m':0,'boundary_flags_10m':0,'minimum_boundary_distance_m':3733.08594952377},
 'artifacts':['analysis.py','results.csv','decision_note.md'],
 'completed_operations':['Inspected schemas and CRS metadata.','Validated target county geometry type/validity.','Executed reusable function and wrote 27-row CSV.','Ran tiny known fixture for interior, exact boundary, near/outside threshold behavior.','Confirmed all selected records inside county polygon and reconciled status totals.'],
 'assumptions_unresolved':['Hospital coordinates are WGS84; input hospital file does not declare a CRS.','Boundary source vintage/authority and source data dates are unavailable.','Positional accuracy and whether recorded status is current are unknown.'],
 'validation_gates':{'CRS_nonnull_and_aligned':'pass after transforming to EPSG:32614','unique_selected_ids':'pass','geometry_checks':'target county valid/nonempty Polygon; no repair','boundary_fixture':'pass','cardinality':'27 inputs -> 27 output records; zero unmatched spatial coverage and zero multiple assignment by single target county','flag_reconciliation':'0 flags at 0 m, 0 at 10 m; minimum distance 3733.08595 m'},
 'next_action':'Deliver artifacts; no unresolved computational gate.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len(note.split()),'artifacts',[(x.name,x.stat().st_size) for x in w.iterdir() if x.name in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']])