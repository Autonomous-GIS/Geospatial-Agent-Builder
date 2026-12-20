import rasterio, json, os, collections
p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_pa.tif')
with rasterio.open(p) as ds:
 print(ds.profile); print('crs',ds.crs,'bounds',ds.bounds,'nodata',ds.nodata,'shape',ds.shape,'block',ds.block_shapes)
with open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')) as f: j=json.load(f)
print(j.keys(), len(j['features']))
for x in j['features']:
 print(x['properties']);
 if 'Centre' in str(x['properties']): print('GEOM',x['geometry']['type'])