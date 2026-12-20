from pathlib import Path
import os,json
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'analysis.py';s=p.read_text()
s=s.replace("add('source_counties_records', len(counties), 'records', 'Input counties.geojson rows; metadata/vintage not supplied in input documentation.')", "add('source_counties_records', len(counties), 'records', 'Input counties.geojson rows; collection name is pilot_counties_five_states; authority/effective date not stated.')\nadd('counties_geojson_collection_name', 'pilot_counties_five_states', 'metadata', 'GeoJSON FeatureCollection name field.')\nadd('tracts_gpkg_last_change', '2026-10-09T16:59:25.436Z', 'timestamp', 'gpkg_contents last_change; file/table timestamp, not independently established as the tract geography effective date.')")
p.write_text(s)
# note revisions
p=ws/'decision_note.md'; n=p.read_text()
n=n.replace('The inputs provide no vintage/authority metadata, so verify county source and effective date before treating this footprint as an official current boundary.', 'The county GeoJSON identifies its collection as `pilot_counties_five_states`; the GeoPackage records `gpkg_contents.last_change=2026-10-09T16:59:25.436Z`, which is a file/table timestamp, not an established tract effective date. Authority and effective vintage remain unknown, so verify them before treating the footprint as an official current boundary.')
p.write_text(n)
# Update state to reflect actual discovered metadata and output expected row count
p=ws/'skill_task_state.json';j=json.loads(p.read_text())
j['inputs'][0]['provenance']='GeoJSON FeatureCollection name pilot_counties_five_states; authority/effective vintage not supplied.'
j['inputs'][1]['provenance']='GeoPackage gpkg_contents.last_change=2026-10-09T16:59:25.436Z; this is not evidence by itself of geography effective date or authority.'
j['completed_operations'].append('Inspected GeoPackage metadata and GeoJSON collection name; distinguished last-change timestamp from effective vintage.')
j['validation_gates']['csv_summary_rows']=21
j['unresolved_assumptions']=['Input authority and legal/effective date are undocumented; GPKG last_change is a file/table timestamp only.','Census tract area coverage is geometric, not demographic allocation or legal succession.','No independent reference boundary or reviewed gold-standard comparison provided.']
p.write_text(json.dumps(j,indent=2)+'\n')
print('note words',len(n.split()))