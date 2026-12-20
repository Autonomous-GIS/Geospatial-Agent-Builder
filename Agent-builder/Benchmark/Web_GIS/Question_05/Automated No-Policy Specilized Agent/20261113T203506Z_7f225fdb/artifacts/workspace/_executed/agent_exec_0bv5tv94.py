import os,zipfile,json,pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
files=['index.html','parks.geojson','schools.geojson','neighborhoods.geojson','README.md','qa_report.json']
with zipfile.ZipFile(W/'nyc_explorer_bundle.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in files:z.write(W/f,arcname=f)
state=json.loads((W/'skill_task_state.json').read_text());state['artifacts'].append('nyc_explorer_bundle.zip');state['completed_operations'].append('Packaged app and QA documentation as nyc_explorer_bundle.zip.')
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('bundle bytes',(W/'nyc_explorer_bundle.zip').stat().st_size)
print('files',[(f,(W/f).stat().st_size) for f in files+['nyc_explorer_bundle.zip']])