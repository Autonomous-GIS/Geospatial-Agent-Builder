import json, pandas as pd
from pathlib import Path
ws=Path('.')
r=json.loads((ws/'older_resident_spatial_analysis.json').read_text())
t=json.loads((ws/'skill_task_state.json').read_text())
c=pd.read_csv(ws/'local_moran_results.csv')
print({'analysis_rows':len(r['analyses']),'valid_n':r['analyses'][0]['n'],'csv_rows':len(c),'csv_groups':c.analysis.nunique(),'task_status':t['next_action'],'files':[p.name for p in [ws/'older_resident_spatial_analysis.json',ws/'local_moran_results.csv',ws/'skill_task_state.json']]})