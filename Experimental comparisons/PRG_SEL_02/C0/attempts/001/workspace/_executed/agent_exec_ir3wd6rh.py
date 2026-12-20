import rasterio, fiona, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
r=base/'landcover_az.tif'
with rasterio.open(r) as ds:
 print('raster',ds.width,ds.height,ds.count,ds.crs,ds.transform,ds.res,ds.nodata,ds.dtypes,ds.bounds)
 print('block',ds.block_shapes)
 print('tags',ds.tags())
 print('band tags',ds.tags(1))
 print('stats',ds.statistics(1))
g=base/'tracts_az.gpkg'
print('layers',fiona.listlayers(g))
for layer in fiona.listlayers(g):
 with fiona.open(g,layer=layer) as c:
  print(layer,len(c),c.schema,c.crs,c.bounds)
  for i,x in enumerate(c):
   if i<2: print(dict(x['properties']))
