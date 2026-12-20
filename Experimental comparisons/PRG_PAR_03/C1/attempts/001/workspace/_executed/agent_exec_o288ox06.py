import os, pandas as pd, json
root=os.environ['AGENT_DATA_DIR']
p=os.path.join(root,'hospitals.csv')
df=pd.read_csv(p,nrows=5)
print('size',os.path.getsize(p),'columns',list(df.columns),'sample\n',df.to_string())
print('geojson bytes',os.path.getsize(os.path.join(root,'counties.geojson')))
with open(os.path.join(root,'counties.geojson')) as f:
 x=json.load(f)
print(x.keys(), x.get('crs'),len(x.get('features',[])))
for ft in x['features'][:2]: print(ft['properties'],ft['geometry']['type'])