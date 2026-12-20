import rasterio, json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_pa.tif')
with rasterio.open(p) as s:
 print('raster',s.crs,s.bounds,s.width,s.height,s.count,s.dtypes,s.nodata,s.res)
 print('tags',s.tags())
 print('band tags',s.tags(1))
 print('overview',s.overviews(1))
g=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
with open(g) as f: d=json.load(f)
print('geo',d.get('crs'),len(d['features']))
print(d['features'][0]['properties']); print(d['features'][0]['geometry']['type'])
for x in d['features']:
 props=x['properties']
 if 'Centre' in str(props):print('centre',props, x['geometry']['type'])