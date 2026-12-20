import os,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
print('artifacts',[(p.name,p.stat().st_size) for p in [w/'map.png',w/'map_data.csv',w/'decision_note.md',w/'analysis.py']])
d=pd.read_csv(w/'map_data.csv'); print('rows',len(d),'features',d.feature_type.value_counts().to_dict());print('road counts',d[d.feature_type=='road'].category_code.value_counts().to_dict());print('hospitals',d[d.feature_type=='hospital'][['hospital_id','status','facility_type','latitude','longitude']].to_dict('records')); print('note words',len((w/'decision_note.md').read_text().split()))
