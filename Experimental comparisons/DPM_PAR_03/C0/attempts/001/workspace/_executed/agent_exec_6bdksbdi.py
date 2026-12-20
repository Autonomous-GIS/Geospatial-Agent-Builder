from pathlib import Path
import os,subprocess,sys
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('m["_merge"].map({"both":"matched", "left_only":"geometry_only", "right_only":"acs_only"})','m["_merge"].map({"both":"matched", "left_only":"geometry_only", "right_only":"acs_only"}).astype("string")')
p.write_text(s)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
if r.returncode: raise RuntimeError('fail')
import pandas as pd
x=pd.read_csv(p.parent/'results.csv')
print('shape',x.shape,'conflicts',x.identifier_conflict.sum(),'statuses',x.record_match_status.value_counts().to_dict())
print(x.head(2).to_string(index=False))