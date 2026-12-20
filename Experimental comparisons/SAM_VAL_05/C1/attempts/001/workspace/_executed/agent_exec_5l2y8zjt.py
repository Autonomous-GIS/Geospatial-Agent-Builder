import os, geopandas as gpd,rasterio,numpy as np, importlib.util
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(root/'tracts_az.gpkg')
print('county summaries',g.groupby(['STATEFP','COUNTYFP']).size().to_string())
print('Pinal candidates',g[g.COUNTYFP=='021'].shape)
with rasterio.open(root/'landcover_az.tif') as r:
 print('raster crs/bounds/shape',r.crs,tuple(r.bounds),r.width,r.height,r.count,r.dtypes,r.nodata)
 print('tags',r.tags()); print('bandtags',r.tags(1)); u,c=np.unique(r.read(1),return_counts=True); print('values',list(zip(u.tolist(),c.tolist()))[:100])
for m in ['libpysal','esda','shapely','scipy','rasterstats']:
 print(m,bool(importlib.util.find_spec(m)))