import os,pathlib, json, pandas as pd, geopandas as gpd, subprocess,sys
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['analysis.py','test_analysis.py','decision_note.md']:
 p=W/fn; print('\n---',fn,p.stat().st_size); print(p.read_text()[:12000])
print('\nSTATE',json.loads((W/'skill_task_state.json').read_text()))
