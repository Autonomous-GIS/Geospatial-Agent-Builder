import rasterio, os, json
b=os.environ['AGENT_DATA_DIR']
for f in ['elevation_tx.tif','landcover_tx.tif']:
 p=os.path.join(b,f)
 with rasterio.open(p) as ds:
  print(f, ds.width, ds.height, ds.count, ds.crs, ds.transform, ds.bounds, ds.dtypes, ds.nodata, ds.res, ds.tags(), ds.tags(1))
with open(os.path.join(b,'counties.geojson')) as f: j=json.load(f)
print('geo',len(j['features']),j['features'][0].keys(),j['features'][0]['properties'])