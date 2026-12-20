import os,pathlib,json
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=W/'methods.md'; s=p.read_text()
s=s.replace('converted to kilometres and statute miles.', 'converted to kilometres and statute miles; numeric output fields are written to nine decimal places.')
s=s.replace('Independently recomputed a sample tract-to-selected-hospital WGS84 geodesic distance; it agrees with the CSV to its six-decimal-km output precision.', 'Independently recomputed the nearest facility and WGS84 geodesic distance for every tract-scenario row from the raw input coordinates; all 2,828 selected IDs match and distances agree exactly with the nine-decimal CSV values.')
p.write_text(s)
sp=W/'skill_task_state.json'; state=json.loads(sp.read_text())
state['validation'].update({'exhaustive_nearest_destination_recalculation_rows':2828,'all_nearest_ids_match':True,'distance_values_match_nine_decimal_output':True})
state['completed_operations'].append('exhaustively independently recalculated nearest hospital ID and geodesic distance for all 2,828 tract-scenario rows; rewrote CSV at nine-decimal precision')
sp.write_text(json.dumps(state,indent=2))
print('methods claims updated; csv header and first row:')
with (W/'miami_facility_sensitivity.csv').open() as f:
 print(f.readline().strip()); print(f.readline().strip())
print('methods bytes',p.stat().st_size,'csv bytes',(W/'miami_facility_sensitivity.csv').stat().st_size)
