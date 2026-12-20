import pandas as pd, json, os, importlib.util
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(p,'hospitals.csv'))
print(h.shape, h.dtypes.to_dict())
print(h.status.value_counts(dropna=False).to_dict())
print(h.state.value_counts(dropna=False).head(20).to_dict())
print(h[h.county_fips.astype(str).str.contains('4019', na=False)].shape)
print(h[h.state.eq('AZ')].county.value_counts().head(20).to_dict())
print(h[['latitude','longitude']].describe().to_string())
print('libs', {x: bool(importlib.util.find_spec(x)) for x in ['geopandas','shapely','pyproj','pandas']})
with open(os.path.join(p,'counties.geojson')) as f: x=json.load(f)
for ft in x['features']:
 if ft['properties'].get('GEOID') in ['04019','4019']:
  print('PIMA',ft['properties'])