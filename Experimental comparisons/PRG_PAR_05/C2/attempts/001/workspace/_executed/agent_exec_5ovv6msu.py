from pathlib import Path
import os, rasterio, fiona
root=Path(os.environ['AGENT_DATA_DIR'])
r=root/'landcover_wa.tif'
with rasterio.open(r) as ds:
 print('raster',ds.crs,ds.bounds,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.transform,ds.res,ds.block_shapes,ds.compression)
 print('tags',ds.tags()); print('band tags',ds.tags(1)); print('cmap size',len(ds.colormap(1)) if ds.count else None)
g=root/'tracts_wa.gpkg'
print('layers',fiona.listlayers(g))
for lyr in fiona.listlayers(g):
 with fiona.open(g,layer=lyr) as s:
  print(lyr,len(s),s.crs,s.schema,s.bounds)
  print('first props',next(iter(s))['properties'])