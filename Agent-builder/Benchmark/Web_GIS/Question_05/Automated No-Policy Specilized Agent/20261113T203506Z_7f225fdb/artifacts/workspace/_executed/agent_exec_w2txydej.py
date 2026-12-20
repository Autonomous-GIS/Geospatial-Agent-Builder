import os,json,pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE']);p=W/'skill_task_state.json';s=json.loads(p.read_text());s['completed_operations'].append('Adjusted Brooklyn extent to include the complete NTA and school bounding extents with a small margin; rechecked coverage.')
s['validation_gates']['brooklyn_extent_coverage']='passed after adjusting the map extent to [-74.0425, 40.5689, -73.8330, 40.7395] (EPSG:4326)'
p.write_text(json.dumps(s,indent=2));q=json.loads((W/'qa_report.json').read_text());print(q['checks']);print('bundle exists', (W/'nyc_explorer_bundle.zip').exists())