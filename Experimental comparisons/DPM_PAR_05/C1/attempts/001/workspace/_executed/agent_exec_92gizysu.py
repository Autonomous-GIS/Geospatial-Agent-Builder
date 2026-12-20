from pathlib import Path
import os, pandas as pd, geopandas as gpd, json
w=Path(os.environ['AGENT_WORKSPACE'])
note=(w/'decision_note.md').read_text(); print(note); print('WORDS',len(note.split()))
a=pd.read_csv(w/'audit.csv'); print('audit rows/types',len(a),a.row_type.value_counts().to_dict()); print(a[a.row_type=='summary'][['scenario','metric','value']].to_string(index=False))
g=gpd.read_file(w/'facilities.gpkg',layer='open_hospitals'); print('gdf',len(g),g.crs,'null beds',g.beds.isna().sum(),'cols',g.columns.tolist())
print('files',[(p.name,p.stat().st_size) for p in w.iterdir() if p.name in ['analysis.py','facilities.gpkg','audit.csv','decision_note.md','skill_task_state.json']])
