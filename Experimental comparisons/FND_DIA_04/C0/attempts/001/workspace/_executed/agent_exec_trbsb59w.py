import rasterio, os, json
for f in ['elevation_tx.tif','landcover_tx.tif']:
 p=os.path.join(os.environ['AGENT_DATA_DIR'],f)
 with rasterio.open(p) as ds:
  print(f, ds.width, ds.height, ds.count, ds.crs, ds.transform, ds.res, ds.nodata, ds.dtypes)
  print('bounds',ds.bounds,'tags',ds.tags())
  print('band tags',ds.tags(1))
with open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')) as f: d=json.load(f)
print('county features',len(d['features']))
print(d['features'][0]['properties'])