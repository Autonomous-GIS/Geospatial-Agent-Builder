import os,pathlib,json,geopandas as gpd,pandas as pd, numpy as np, hashlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['maricopa_roads_by_tract.gpkg','tract_road_inventory.csv','preparation_notes.md','prepare_maricopa_roads.py','skill_task_state.json']:
 p=w/f; print(f, p.exists(), p.stat().st_size if p.exists() else None)
state=json.loads((w/'skill_task_state.json').read_text()); print('status',state.get('status'),'gates',state.get('validation_gates'))
print('input files',[(p.name,p.stat().st_size) for p in d.iterdir() if p.is_file()])
