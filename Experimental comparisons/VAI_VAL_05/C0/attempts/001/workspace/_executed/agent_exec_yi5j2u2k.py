import os, pandas as pd, json
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f); print('\n',f,os.path.getsize(p))
 if f.endswith('.csv'):
  df=pd.read_csv(p,nrows=5); print(df.columns.tolist()); print(df.to_string(index=False)[:2000])
