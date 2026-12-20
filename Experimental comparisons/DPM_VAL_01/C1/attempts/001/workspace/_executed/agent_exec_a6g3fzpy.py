import os,json,pandas as pd
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'acs_integrity_report.csv'; q=W/'audit_summary.json'
r=pd.read_csv(p); s=json.loads(q.read_text())
print('CSV shape',r.shape,'columns',r.columns.tolist(),'unique IDs',r.check_id.nunique(),'all required',{'check_id','category','severity','status','description','affected_count','expected_condition','observed_condition','method','limitations','recommended_action'}.issubset(r.columns))
print('JSON parse',s['results']['acs_rows'],s['results']['matched_geoids'],s['results']['income_missing'],s['results']['income_missing_with_positive_population'])
print('files',[(x.name,x.stat().st_size) for x in [p,q]])
