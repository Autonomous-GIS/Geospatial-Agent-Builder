import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=json.load(open(p)); print(g.keys(),len(g.get('features',[])))
for f in g['features'][:2]: print(f['properties'],f['geometry']['type'])
import importlib.util
for n in ['geopandas','shapely','fiona','pyogrio'] : print(n, bool(importlib.util.find_spec(n)))