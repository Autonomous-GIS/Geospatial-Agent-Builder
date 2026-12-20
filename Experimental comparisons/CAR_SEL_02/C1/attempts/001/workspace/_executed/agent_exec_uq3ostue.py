import pandas as pd, json, os
D=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p); print('\n',f,df.shape,df.dtypes.to_dict()); print(df.head(4).to_string(index=False)); print(df.isna().sum().to_dict())
with open(os.path.join(D,'counties.geojson')) as f: g=json.load(f)
print('\ngeo features',len(g['features'])); print(g['features'][0].keys());print(g['features'][0]['properties']); print(g['features'][0]['geometry']['type'])
import importlib.util
for m in ['geopandas','shapely','matplotlib','pyproj']:
 print(m, bool(importlib.util.find_spec(m)))