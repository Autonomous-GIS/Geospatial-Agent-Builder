import os, numpy as np, pandas as pd, geopandas as gpd, rasterio
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str});
print('acs rows',len(a),'unique GEOID',a.GEOID.nunique(),'state/county examples',a.groupby(['state','county']).size().head())
print('Centre ACS',a[(a.state=='42')&(a.county=='027')].shape); print(a[(a.state=='42')&(a.county=='027')].head(3).to_string(index=False));
with rasterio.open(root/'landcover_pa.tif') as r:
 x=r.read(1); vals,c=np.unique(x,return_counts=True); print('raster vals',dict(zip(vals.tolist(),c.tolist()))); print('bounds');
g=gpd.read_file(root/'tracts_pa.gpkg'); print('centre geometry',g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].shape, g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].GEOID.nunique()); print(g[(g.STATEFP=='42')&(g.COUNTYFP=='027')][['GEOID','NAME','ALAND','AWATER']].head().to_string(index=False))
