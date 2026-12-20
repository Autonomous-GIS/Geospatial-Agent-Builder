import os, json, rasterio, geopandas as gpd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(base/'landcover_pa.tif') as s:
 print('raster',s.count,s.width,s.height,s.dtypes,s.crs,s.transform,s.nodata,s.block_shapes,s.mask_flag_enums)
 print('bounds',s.bounds,'tags',s.tags(),'bandtags',s.tags(1),'colormap',end=' ')
 try: print(s.colormap(1))
 except Exception as e: print(type(e).__name__,str(e)[:200])
 print('mask valid', (s.read_masks(1)>0).sum())
 import numpy as np
 a=s.read(1,masked=True)
 print('values',np.unique(a.compressed(),return_counts=True))
g=gpd.read_file(base/'counties.geojson')
print('vector crs',g.crs,'n',len(g),'columns',g.columns.tolist())
print(g.head(3).to_string())
print('names', [c for c in g.columns if 'cent' in c.lower() or 'name' in c.lower()])