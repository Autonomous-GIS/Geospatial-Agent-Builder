import importlib.util
for m in ['geopandas','shapely','pyproj','fiona','pandas']:
 print(m, bool(importlib.util.find_spec(m)))
import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p)); fl=[x for x in d['features'] if x['properties'].get('STATEFP')=='12']
print('Florida count',len(fl)); print([x['properties']['NAME'] for x in fl[:5]])
print('geom types', {x['geometry']['type'] for x in fl})