import os,pandas as pd,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'map_data.csv')
print('path',w,'rows',len(d),'unique',d.GEOID.nunique(),'missing',d.isna().sum().sum())
for c in ['raw_total_rank_low_to_high','unique_per_capita_rank_low_to_high','unique_density_rank_low_to_high']:
 print(c,d[c].min(),d[c].max(),d[c].nunique())
for f in ['original_map.png','revised_map.png','map_data.csv','decision_note.md','analysis.py','skill_task_state.json']:
 print(f,(w/f).stat().st_size)
