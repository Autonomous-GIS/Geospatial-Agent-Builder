import os
from pathlib import Path
import rasterio, fiona
D=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(D/'landcover_az.tif') as r:
 print('raster',r.width,r.height,r.count,r.dtypes,r.crs,r.transform,r.bounds,'nodata',r.nodata,'blocks',r.block_shapes,'tiled',r.is_tiled,'tags',r.tags())
 print('colorinterp',r.colorinterp,'maskflags',r.mask_flag_enums)
print('layers',fiona.listlayers(D/'tracts_az.gpkg'))
for l in fiona.listlayers(D/'tracts_az.gpkg'):
 with fiona.open(D/'tracts_az.gpkg',layer=l) as v:
  print(l,len(v),v.schema,v.crs, v.bounds)
  for f in list(v)[:2]: print(dict(f['properties']))
