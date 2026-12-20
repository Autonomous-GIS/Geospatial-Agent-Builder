import os,pandas as pd
p=os.environ['AGENT_WORKSPACE']; v=pd.read_csv(os.path.join(p,'validation.csv'))
print(v[v.status=='FAIL'].to_string(index=False))