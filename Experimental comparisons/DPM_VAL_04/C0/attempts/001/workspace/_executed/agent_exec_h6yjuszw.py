import os, subprocess
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run(['python',w+'/analysis.py'],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr[:1000]);
import pandas as pd
x=pd.read_csv(w+'/results.csv'); print(x.tail(3).to_string(index=False)); print('counts',x.record_type.value_counts().to_dict())