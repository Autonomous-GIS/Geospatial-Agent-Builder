import os,json
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note — Harris County OPEN hospitals

**Population and unit.** The map shows 80 source hospital records with `status=OPEN`, filtered to Texas county FIPS 48201 (Harris County). Each point is one source `hospital_id`, not a count of unique organizations. The assigned CSV has no date, coordinate-method/accuracy metadata, or stated CRS for its latitude/longitude fields; coordinates are treated as lon/lat (EPSG:4326) for mapping. The boundary is the supplied Harris County feature (GEOID 48201; CRS84). All 80 plotted coordinates fall within that boundary. The map is of recorded status, not a real-time operating-status check.

**Co-location and display.** None of the 80 OPEN records has an exactly identical latitude/longitude pair. Thus the input does not establish any exact shared mapped locations. To account for close facilities that can visually merge at county scale, the map highlights seven connected proximity groups (15 records total): records are linked when projected straight-line separation is at most 250 m in EPSG:26915. This threshold is a cartographic aid, not evidence of a shared address; connected-component membership can be transitive. Every dot remains at its reported coordinate—no jitter, rounding, or point aggregation. The zoom and directory expose nearby groups; CSV rows preserve individual records and include exact-coordinate and proximity-group IDs/counts. Group IDs link to the source `hospital_id` values.

**Limitations.** The source `name` field for these Texas records is generic (“Texas”), so the map uses hospital IDs rather than inventing facility names. The 250 m cutoff and the groups it yields are scale-dependent. Coordinate precision does not establish positional accuracy, and no independent geocoding or current-status verification was available. Do not interpret the map as a complete census, service-area map, risk surface, or evidence of a shared physical site.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
# update task record with validation/artifact status
p=os.path.join(w,'skill_task_state.json'); state=json.load(open(p))
state['verified_evidence'].update({'all_80_open_points_within_harris_boundary':True,'output_rows':80,'unique_open_hospital_ids':80,'exact_coordinate_group_max_n':1,'nearby_group_sizes':{'G01':2,'G02':3,'G03':2,'G04':2,'G05':2,'G06':2,'G07':2},'decision_note_word_count':len(note.split())})
state['verified_evidence']['artifact_paths']=['map.png','map_data.csv','decision_note.md','analysis.py']
state['completed_operations'] += ['Rendered and visually inspected final PNG at delivery size; updated layout to separate county map, central zoom, and facility-ID group directory.','Validated all 80 output rows against eligible records; all lie within supplied county polygon; unique IDs and 80 unique exact coordinate groups.']
state['validation_gates'] += ['Visual review confirmed the overview, zoom, group directory, and legend are unclipped and group summaries remain distinguishable from true facility points.']
state['next_action']='Deliver four requested artifacts; note that proximity groups are cartographic rather than confirmed common addresses.'
open(p,'w').write(json.dumps(state,indent=2))
print('note words',len(note.split()))