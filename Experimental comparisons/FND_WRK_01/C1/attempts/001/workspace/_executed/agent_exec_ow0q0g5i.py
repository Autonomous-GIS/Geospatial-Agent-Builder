import os,pandas as pd,json
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f); print(f,os.path.getsize(p))
 if f.endswith('.csv'):
  df=pd.read_csv(p,nrows=8); print(df.to_string()); print('cols',df.columns.tolist())
 else:
  with open(p) as x: obj=json.load(x)
  print('geo keys',obj.keys(),'features',len(obj.get('features',[])))
  for ft in obj.get('features',[])[:2]: print(ft.get('properties'),ft.get('geometry',{}).get('type'))