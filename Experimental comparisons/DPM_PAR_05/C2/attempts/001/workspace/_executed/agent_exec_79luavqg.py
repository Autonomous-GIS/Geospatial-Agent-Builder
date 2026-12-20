import pandas as pd, json, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(p/'hospitals.csv', nrows=5)
print('columns',df.columns.tolist()); print(df.to_string(index=False))
with open(p/'counties.geojson') as f: gj=json.load(f)
print('geojson',gj.keys(),len(gj['features']))
print('properties',gj['features'][0]['properties'])
print('geom',gj['features'][0]['geometry']['type'], 'bbox',gj['features'][0]['geometry']['coordinates'][0][0][:2])