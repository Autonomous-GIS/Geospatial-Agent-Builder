import os,json,csv,hashlib
W=os.environ['AGENT_WORKSPACE']; st=json.load(open(os.path.join(W,'skill_task_state.json')))
st['completed_operations'].append('final rerun after adding DEM SHA-256 and software-version provenance to map_data.csv; artifact generation successful')
st['verified_evidence']['source_sha256']='525f93d28023a24505d471ffb890e482679552d0d95939f07e309751e7fbd7f3'
st['verified_evidence']['software_versions']='rasterio 1.4.4; GDAL 3.12.3; geopandas 1.2.0; numpy 2.4.6; pyproj 3.7.2; matplotlib 3.11.2'
st['next_action']='Deliver map, CSV, decision note, and analysis script; accurately scope all conclusions as descriptive because source vertical semantics and independent references are unavailable.'
json.dump(st,open(os.path.join(W,'skill_task_state.json'),'w'),indent=2)
# final presence/size verification
for f in ['map.png','map_data.csv','decision_note.md','analysis.py']:
 p=os.path.join(W,f); print(f,os.path.getsize(p))
print('note words',len(open(os.path.join(W,'decision_note.md')).read().split()))