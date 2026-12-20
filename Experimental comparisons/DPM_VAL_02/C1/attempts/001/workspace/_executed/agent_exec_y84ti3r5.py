import pandas as pd, json, os
D=os.environ['AGENT_DATA_DIR']
pd.set_option('display.max_columns',30)
h=pd.read_csv(os.path.join(D,'hospitals.csv'))
print(h.shape); print(h.dtypes); print(h.head(8).to_string())
with open(os.path.join(D,'counties.geojson')) as f: gj=json.load(f)
print('geojson',gj.keys(), len(gj.get('features',[])))
print('crs',gj.get('crs')); print('props',gj['features'][0]['properties']); print('geom',gj['features'][0]['geometry']['type'])