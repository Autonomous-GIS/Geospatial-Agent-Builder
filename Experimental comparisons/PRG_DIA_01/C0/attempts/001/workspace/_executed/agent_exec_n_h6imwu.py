import importlib.util
for x in ['geopandas','fiona','shapely','pyogrio','pandas','pyproj']:
 print(x, bool(importlib.util.find_spec(x)))
import fiona, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_az.gpkg')
print(fiona.listlayers(p))
for layer in fiona.listlayers(p):
 with fiona.open(p,layer=layer) as s:
  print(layer,len(s),s.schema,s.crs, next(iter(s))['properties'])