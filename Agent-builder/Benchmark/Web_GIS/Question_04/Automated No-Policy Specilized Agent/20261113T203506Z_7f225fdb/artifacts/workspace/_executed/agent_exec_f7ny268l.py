import os,json,hashlib
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']);D=Path(os.environ['AGENT_DATA_DIR'])
statep=W/'skill_task_state.json'; st=json.load(open(statep)); st['verified_evidence'] += ['Corrected GeoJSON has 120 unique ATS Point features; coordinates agree with Longitude/Latitude attributes to within 1e-8 degrees.','Explorer embeds exactly the corrected feature array and contains no external URL references.','Attempted browser preview but the available Firefox launcher requires an unavailable snap; interactive runtime behavior remains un-smoke-tested.']
st['validation_gates']['explorer_embedded_data_matches_geojson']=True
st['validation_gates']['browser_runtime_smoke_test']='not performed; Firefox launcher requires an unavailable snap and no browser automation library is installed'
st['validation_gates'].pop('external_runtime_dependencies',None)
st['validation_gates']['no_external_url_references']=True
st['next_action']='Browser smoke test remains a user-side validation; data reconciliation and static artifact checks are complete.'
statep.write_text(json.dumps(st,indent=2)+'\n')
mp=W/'reconciliation_manifest.json'; m=json.load(open(mp)); m['input_sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [D/'web_service_features.geojson',D/'web_map_features.geojson',D/'web_map_config.json']}; m['runtime_validation']='Corrected data and embedded feature array statically cross-checked; browser interaction smoke test not run (Firefox launcher unavailable).'; mp.write_text(json.dumps(m,indent=2)+'\n')
print('state/manifest updated')