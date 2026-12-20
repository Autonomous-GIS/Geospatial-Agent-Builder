import os, importlib.util
for m in ['geopandas','shapely','pyogrio','fiona','pandas','pyproj']:
 print(m, importlib.util.find_spec(m) is not None)
import fiona
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_az.gpkg')
print(fiona.listlayers(p))
for l in fiona.listlayers(p):
 with fiona.open(p,layer=l) as s: print(l,len(s),s.schema,s.crs,s.bounds)
