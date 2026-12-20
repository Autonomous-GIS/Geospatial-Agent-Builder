import rasterio, os, json, fiona
from collections import Counter
root=os.environ['AGENT_DATA_DIR']
p=os.path.join(root,'landcover_pa.tif')
with rasterio.open(p) as ds:
 print('raster',ds.crs,ds.transform,ds.width,ds.height,ds.bounds,ds.count,ds.dtypes,ds.nodata,ds.res)
 print('tags',ds.tags()); print('bandtags',ds.tags(1)); print('maskflags',ds.mask_flag_enums)
 print('blocks',ds.block_shapes)
 with rasterio.open(p) as d:
  vals=Counter()
  for _,w in d.block_windows(1):
   a=d.read(1,window=w,masked=True)
   vals.update(a.compressed().tolist())
 print('hist',vals)
g=os.path.join(root,'tracts_pa.gpkg')
print('layers',fiona.listlayers(g))
for lyr in fiona.listlayers(g):
 with fiona.open(g,layer=lyr) as s:
  print('layer',lyr,'crs',s.crs,'bounds',s.bounds,'schema',s.schema,'n',len(s))
  print('first',next(iter(s))['properties'])
c=os.path.join(root,'counties.geojson')
with fiona.open(c) as s:
 print('county CRS',s.crs,'bounds',s.bounds,'schema',s.schema,'n',len(s))
 for f in s:
  pr=dict(f['properties'])
  if 'Centre' in str(pr): print('Centre',pr, f['geometry']['type'])