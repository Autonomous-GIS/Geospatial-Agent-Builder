import json, os
p=os.environ['AGENT_DATA_DIR']
g=json.load(open(p+'/counties.geojson'))
print(g.keys(), len(g['features']))
for f in g['features'][:3]: print(f['properties'])
try:
 import rasterio
 with rasterio.open(p+'/elevation_wa.tif') as ds:
  print(ds.profile)
  print(ds.bounds, ds.crs, ds.nodata)
except Exception as e: print(type(e),e)