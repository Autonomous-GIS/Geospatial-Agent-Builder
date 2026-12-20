import rasterio, json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_az.tif')
with rasterio.open(p) as ds:
 print(ds.profile); print('bounds',ds.bounds,'crs',ds.crs,'nodata',ds.nodata,'dtype',ds.dtypes)
 print('tags',ds.tags())
 print('band tags',ds.tags(1))
 gj=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
 print('geojson type',gj['type'],'features',len(gj['features']))
 for f in gj['features']:
  prop=f['properties']
  if 'Coconino' in str(prop): print(prop)
