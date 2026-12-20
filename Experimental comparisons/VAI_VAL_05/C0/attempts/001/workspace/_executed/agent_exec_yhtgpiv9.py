import os, geopandas as gpd, pandas as pd, rasterio, numpy as np
D=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(D,'tracts_wa.gpkg'))
print(g.shape,g.crs,g.columns.tolist()); print(g.head(2).to_string())
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r:
 print('raster',r.crs,r.bounds,r.res,r.width,r.height,r.nodata,r.count)
 print('tags',r.tags()); a=r.read(1); print('vals',list(zip(*np.unique(a,return_counts=True)))[:100])
