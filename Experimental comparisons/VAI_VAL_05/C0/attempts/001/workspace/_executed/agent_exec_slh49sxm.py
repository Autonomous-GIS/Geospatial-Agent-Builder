import os, geopandas as gpd, pandas as pd, rasterio, numpy as np
D=os.environ['AGENT_DATA_DIR']; f=os.path.join(D,'tracts_wa.gpkg'); g=gpd.read_file(f)
print('columns and types',g.dtypes.to_dict()); print('unique states counties',g[['STATEFP','COUNTYFP']].drop_duplicates().shape, g[g.COUNTYFP.astype(str).str.zfill(3)=='033'].shape)
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r:
 a=r.read(1); uv,c=np.unique(a,return_counts=True)
 print('raster',r.crs,str(r.bounds),r.res,r.nodata,r.width,r.height)
 print('uv',list(zip(uv.tolist(),c.tolist())))
 print('tags',r.tags())
