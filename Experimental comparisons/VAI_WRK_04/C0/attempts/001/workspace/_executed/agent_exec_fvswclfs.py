import os, rasterio, fiona
D=os.environ['AGENT_DATA_DIR']
with rasterio.open(D+'/landcover_pa.tif') as r:
 print('raster',r.count,r.crs,r.bounds,r.width,r.height,r.res,r.nodata,r.dtypes)
 print('tags',r.tags())
 print('band tags',r.tags(1))
 print('overview',r.overviews(1))
print('tract layers',fiona.listlayers(D+'/tracts_pa.gpkg'))
for l in fiona.listlayers(D+'/tracts_pa.gpkg'):
 with fiona.open(D+'/tracts_pa.gpkg',layer=l) as s:
  print(l,len(s),s.schema,s.crs, next(iter(s))['properties'])
with fiona.open(D+'/counties.geojson') as s:
 print('county',len(s),s.schema,s.crs)
 for f in s:
  p=dict(f['properties'])
  if 'Centre' in str(p):print(p)
