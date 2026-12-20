import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']);f=w/'skill_task_state.json';s=json.loads(f.read_text());s['verified_evidence']['within-county exact-geometry unique total km']=264074.8209;s['verified_evidence']['exact duplicate excess km']=12600.5611;s['verified_evidence']['exact duplicate excess percent']=4.5543;f.write_text(json.dumps(s,indent=2))
# final checks
import pandas as pd
x=pd.read_csv(w/'map_data.csv')
print('files',[(n,(w/n).stat().st_size) for n in ['original_map.png','revised_map.png','map_data.csv','decision_note.md','analysis.py']])
print('county rows/unique/missing',len(x),x.GEOID.nunique(),int(x.isna().sum().sum()))
print('note words',len((w/'decision_note.md').read_text().split()))
print('updated validation',x.loc[x.NAME.isin(['King','Garfield','Columbia','Jefferson']),['NAME','unique_km_per_1000_population','unique_km_per_100_land_km2','raw_total_rank_low_to_high','unique_per_capita_rank_low_to_high']].round(2).to_dict('records'))
