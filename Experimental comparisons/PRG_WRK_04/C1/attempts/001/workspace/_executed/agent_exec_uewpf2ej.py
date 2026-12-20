import os, rasterio, numpy as np, geopandas as gpd
from pathlib import Path
root=os.environ['AGENT_DATA_DIR']
with rasterio.open(Path(root)/'landcover_pa.tif') as s:
 counts=np.zeros(256,dtype=np.int64)
 for _,w in s.block_windows(1):
  a=s.read(1,window=w)
  counts += np.bincount(a.ravel(),minlength=256)
 print('raster positive values',[(int(i),int(counts[i])) for i in np.where(counts)[0]])
g=gpd.read_file(Path(root)/'counties.geojson')
print(g.drop(columns='geometry').to_string(index=False))
print('target records',g[g.NAME.isin(['Centre','Allegheny'])][['GEOID','NAME','STATEFP','COUNTYFP','CENSUSAREA']].to_string(index=False))
print('bounds',g.total_bounds)
