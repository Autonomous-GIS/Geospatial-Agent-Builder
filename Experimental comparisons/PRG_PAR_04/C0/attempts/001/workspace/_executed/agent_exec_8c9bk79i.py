import rasterio, json, os
p=os.environ['AGENT_DATA_DIR']
with rasterio.open(os.path.join(p,'elevation_pa.tif')) as ds:
 print(ds.crs,ds.bounds,ds.res,ds.width,ds.height,ds.nodata,ds.dtypes)
with open(os.path.join(p,'counties.geojson')) as f: g=json.load(f)
print(g.keys(),len(g['features']))
for ft in g['features'][:2]: print(ft['properties'],ft['geometry']['type'])