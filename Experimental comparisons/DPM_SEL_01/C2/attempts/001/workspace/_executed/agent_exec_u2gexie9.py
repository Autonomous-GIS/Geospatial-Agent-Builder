import os, pathlib, pandas as pd, json
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(p/'hospitals.csv', nrows=8)
print(df.columns.tolist()); print(df.dtypes.to_string()); print(df.to_string(index=False, max_cols=30))
print('CSV bytes', (p/'hospitals.csv').stat().st_size)
with open(p/'counties.geojson') as f: g=json.load(f)
print('geojson top keys',g.keys(),'crs',g.get('crs')); print('features',len(g.get('features',[])))
for ft in g['features'][:2]: print(ft.get('properties'),ft['geometry']['type'], str(ft['geometry'])[:220])