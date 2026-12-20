import os, pandas as pd, json, hashlib, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
print('files',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.is_file() and p.name in {'threshold_check.csv','decision_note.md','analysis.py','skill_task_state.json'}])
print((ws/'decision_note.md').read_text())
d=pd.read_csv(ws/'threshold_check.csv',dtype={'GEOID':'string','nearest_open_pa_hospital_id':'string'})
print('sample output',d.head(2).to_string(index=False))
print('changed summary',d[d.classification_change.eq('lost_with_5km')].agg({'population_est':'sum','population_reclassified':'sum'}).to_dict())
print('source metadata cols',pd.read_csv(inp/'hospitals.csv',nrows=0).columns.tolist(),pd.read_csv(inp/'acs_pa.csv',nrows=0).columns.tolist())
print('note word count',len((ws/'decision_note.md').read_text().split()))
