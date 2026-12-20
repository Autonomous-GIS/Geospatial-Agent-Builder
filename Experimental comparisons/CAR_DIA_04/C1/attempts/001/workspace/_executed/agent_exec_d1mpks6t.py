from pathlib import Path
import os,pandas as pd
w=Path(os.environ['AGENT_WORKSPACE'])
for f in ['map.png','map_data.csv','decision_note.md','analysis.py']:
 p=w/f; print(f,p.stat().st_size)
note=(w/'decision_note.md').read_text(); print('word count',len(note.split()));print(note)
d=pd.read_csv(w/'map_data.csv');print(d.shape,d.columns.tolist()); print('flagged',d.classification_changed_by_rounding.fillna(False).sum(),'missing rates',d.poverty_rate_pct.isna().sum())