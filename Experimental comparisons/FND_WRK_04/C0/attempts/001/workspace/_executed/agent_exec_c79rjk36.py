import os,pandas as pd
p=os.environ['AGENT_DATA_DIR']
for f in os.listdir(p):
 path=os.path.join(p,f); print(f,os.path.getsize(path))
 if f.endswith('.csv'):
  df=pd.read_csv(path,nrows=5); print(df.columns.tolist()); print(df.to_string(index=False))
