import os,json,pandas as pd
root=os.environ['AGENT_DATA_DIR']; geo=json.load(open(os.path.join(root,'counties.geojson'))); df=pd.read_csv(os.path.join(root,'county_population.csv'),dtype={'GEOID':str})
print(geo['crs']); print(df.state_name.value_counts());
print(df[df.state_name=='Pennsylvania'].head(30).to_string(index=False));
print('geo state counts',pd.Series([f['properties']['STATEFP'] for f in geo['features']]).value_counts().to_dict());
print('pa geo sample',[f['properties'] for f in geo['features'] if f['properties']['STATEFP']=='42'][:4]);
import importlib.util
for lib in ['geopandas','shapely','matplotlib','mapclassify','numpy'] : print(lib, bool(importlib.util.find_spec(lib)))