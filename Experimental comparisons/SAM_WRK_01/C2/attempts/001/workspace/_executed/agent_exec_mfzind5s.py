import os, rasterio, numpy as np, geopandas as gpd, pandas as pd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']);
with rasterio.open(root/'landcover_pa.tif') as r:
 h=np.zeros(256,dtype=np.int64)
 for _,w in r.block_windows(1):
  x=r.read(1,window=w,masked=True)
  vals,c=np.unique(x.compressed(),return_counts=True); h[vals]+=c
 print('codes/counts',[(i,int(n)) for i,n in enumerate(h) if n])
g=gpd.read_file(root/'tracts_pa.gpkg'); print('county counts',g.groupby('COUNTYFP').size().to_dict()); c=g[g.COUNTYFP=='027']; print(c[['GEOID','NAME','ALAND','AWATER']].head().to_string(index=False)); print('Centre n',len(c),'bounds',c.total_bounds)
a=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':'string'}); print('acs Centre',a[a.county==27].shape, a[a.county==27][['GEOID','NAME','poverty_universe_est','below_poverty_est']].head().to_string(index=False)); print('tract geo dtype',g.GEOID.dtype, 'samples',g.GEOID.head().tolist())