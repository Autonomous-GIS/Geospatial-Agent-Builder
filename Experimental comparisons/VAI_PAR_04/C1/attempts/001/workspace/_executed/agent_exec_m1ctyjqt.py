import rasterio, geopandas as gpd, os, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(D/'landcover_az.tif') as s:
 print('raster',s.crs,s.width,s.height,s.count,s.dtypes,s.nodata,s.transform, s.bounds, s.res)
 print('tags',s.tags()); print('bandtags',s.tags(1))
 a=s.read(1); vals,c=np.unique(a,return_counts=True);print('values/counts',list(zip(vals.tolist(),c.tolist())))
g=gpd.read_file(D/'counties.geojson')
print('county fields',g.columns.tolist(), 'crs',g.crs,'count',len(g))
print(g.head(2).to_string())
print('Coconino',g[g.astype(str).apply(lambda col: col.str.contains('Coconino',case=False,na=False)).any(axis=1)].to_string())