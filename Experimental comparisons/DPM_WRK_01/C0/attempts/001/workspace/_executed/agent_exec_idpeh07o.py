import os, pandas as pd, json
p=os.environ['AGENT_DATA_DIR']
for f in os.listdir(p):
 path=os.path.join(p,f)
 print('\n',f, os.path.getsize(path))
 if f.endswith('.csv'):
  d=pd.read_csv(path); print(d.shape, list(d.columns)); print(d.head(3).to_string(index=False))
 else:
  x=json.load(open(path)); print(type(x),len(x.get('features',[]))); print(x['features'][0].keys()); print(x['features'][0]['properties'])