import os, pandas as pd, json
p=os.environ['AGENT_DATA_DIR']; f=os.path.join(p,'hospitals.csv')
df=pd.read_csv(f); print(df.shape); print(df.columns.tolist()); print(df.head(8).to_string()); print(df.dtypes.to_string()); print('nulls',df.isna().sum().to_dict())
with open(os.path.join(p,'counties.geojson')) as x: g=json.load(x)
print('geo',g.keys(),len(g.get('features',[]))); print(g['features'][0].get('properties')); print(g['features'][0]['geometry']['type'])