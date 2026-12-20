import os, pandas as pd, geopandas as gpd, json, hashlib
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
for name in ['validated_facilities.gpkg','validation.csv','decision_note.md','analysis.py']:
 p=ws/name; print(name, p.exists(), p.stat().st_size if p.exists() else None)
rep=pd.read_csv(ws/'validation.csv'); print('\nchecks',rep[['check','status','count','denominator']].to_dict('records'))
g=gpd.read_file(ws/'validated_facilities.gpkg',layer='validated_facilities')
print('\nlayer',len(g),g.crs,'bounds',g.total_bounds,'fields',list(g.columns))
print('ids',g.hospital_id.tolist())
print('\nwords',len((ws/'decision_note.md').read_text().split()))
print('state exists', (ws/'skill_task_state.json').exists())