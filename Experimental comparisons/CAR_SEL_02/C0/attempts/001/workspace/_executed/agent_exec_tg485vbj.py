import os,pandas as pd,json
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f); print('\n',f,os.path.getsize(p))
 if f.endswith('.csv'):
  df=pd.read_csv(p); print(df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False))
 else:
  with open(p) as x: j=json.load(x)
  print(j.keys(),len(j.get('features',[]))); print(j['features'][0].keys()); print(j['features'][0]['properties'])