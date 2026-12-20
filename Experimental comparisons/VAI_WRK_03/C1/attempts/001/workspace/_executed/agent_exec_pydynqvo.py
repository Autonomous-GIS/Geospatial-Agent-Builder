import pandas as pd, json, os
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f); print('\n',f,os.path.getsize(p))
 if f.endswith('.csv'):
  df=pd.read_csv(p); print(df.shape,df.dtypes.to_dict()); print(df.head(8).to_string(index=False)); print(df.isna().sum().to_dict())
 else:
  with open(p) as x: j=json.load(x)
  print(j.keys(),len(j.get('features',[])))
  if j.get('features'): print(j['features'][0])