import os, json, pandas as pd
root=os.environ['AGENT_DATA_DIR']
for f in os.listdir(root):
 p=os.path.join(root,f); print(f,os.path.getsize(p))
 if f.endswith('.csv'):
  d=pd.read_csv(p); print(d.shape,d.dtypes); print(d.head()); print(d.describe(include='all').to_string())
 else:
  with open(p) as x: data=json.load(x)
  print(data.keys(),len(data.get('features',[]))); print(data['features'][0].keys()); print(data['features'][0]['properties'])