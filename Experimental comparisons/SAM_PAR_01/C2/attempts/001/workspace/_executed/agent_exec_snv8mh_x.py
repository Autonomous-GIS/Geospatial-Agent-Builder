import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'skill_task_state.json'; s=json.loads(p.read_text()); s['verified_artifacts']={'csv':'miami_access_sensitivity.csv','methods':'methods.md','task_record':'skill_task_state.json'}; s['validation_gates']['methods_file_exists']= (ws/'methods.md').is_file(); s['validation_gates']['csv_file_exists']= (ws/'miami_access_sensitivity.csv').is_file(); p.write_text(json.dumps(s,indent=2));
import pandas as pd
x=pd.read_csv(ws/'miami_access_sensitivity.csv')
print('deliverables',[(f,(ws/f).stat().st_size) for f in ['miami_access_sensitivity.csv','methods.md','skill_task_state.json']]);print('rows/cols',x.shape,'unique tract ids',x.GEOID.nunique(),'coverage counts',int(x.within_5mi.sum()),int(x.within_10mi.sum()))