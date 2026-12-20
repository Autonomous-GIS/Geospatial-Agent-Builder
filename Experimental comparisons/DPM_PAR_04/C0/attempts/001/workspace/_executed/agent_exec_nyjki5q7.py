import os, pandas as pd, json
p=os.environ['AGENT_DATA_DIR']
for f in os.listdir(p):
 q=os.path.join(p,f); print(f,os.path.getsize(q))
 if f.endswith('.csv'):
  df=pd.read_csv(q,nrows=5); print(df.columns.tolist()); print(df.to_string(index=False))
 else:
  with open(q) as x: print(x.read(1200))