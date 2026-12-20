import rasterio, os, json, importlib.util
p=os.path.join(os.environ['AGENT_DATA_DIR'],'elevation_az.tif')
with rasterio.open(p) as s:
 print(s.profile); print('bounds',s.bounds,'crs',s.crs,'res',s.res,'nodata',s.nodata)
 print('tags',s.tags());print('band tags',s.tags(1)); print('overview',s.overviews(1))
v=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
with open(v) as f: g=json.load(f)
print(g.keys(),len(g['features']))
for x in g['features'][:3]: print(x['properties'])
print([x['properties'] for x in g['features'] if 'Pima' in str(x['properties'])])
for x in ['geopandas','shapely','pyproj','matplotlib','scipy','rasterio']: print(x, bool(importlib.util.find_spec(x)))