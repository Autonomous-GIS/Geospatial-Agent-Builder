import os,json,csv
p=os.environ['AGENT_DATA_DIR']
for f in os.listdir(p):
 path=os.path.join(p,f); print(f,os.path.getsize(path))
 if f.endswith('geojson'):
  with open(path) as x: d=json.load(x)
  print(d.keys(), len(d.get('features',[])))
  print(d['features'][0].keys(), d['features'][0]['properties'])
 else:
  with open(path) as x:
   for i in range(4): print(x.readline().strip())
import importlib.util
for lib in ['geopandas','shapely','matplotlib','pandas','numpy','mapclassify','pyproj']:
 print(lib, bool(importlib.util.find_spec(lib)))