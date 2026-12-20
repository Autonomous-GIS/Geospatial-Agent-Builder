import os,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'areas.geojson')
d=json.load(open(p))
print('crs',d.get('crs'))
for f in d['features']:
 print(f['properties']['area_id'],f['geometry']['coordinates'])
import importlib.util
for x in ['matplotlib','shapely','geopandas','pandas']:
 print(x, bool(importlib.util.find_spec(x)))