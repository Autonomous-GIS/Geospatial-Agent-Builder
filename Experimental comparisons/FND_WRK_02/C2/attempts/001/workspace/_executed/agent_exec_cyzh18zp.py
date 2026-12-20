import os, geopandas as gpd,pandas as pd,rasterio,numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'tracts_pa.gpkg'); print(g[(g.STATEFP=='42') & (g.COUNTYFP=='027')].shape); print(g[(g.STATEFP=='42') & (g.COUNTYFP=='027')][['GEOID','NAME','ALAND','AWATER']].head().to_string(index=False));
d=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':str}); print('acs county matches',d[d.GEOID.str.startswith('42027')].shape); print(d[d.GEOID.str.startswith('42027')][['NAME','poverty_universe_est','below_poverty_est','GEOID']].head().to_string(index=False));
print('IDs leading zeros?',g.GEOID.dtype,d.GEOID.dtype)
with rasterio.open(D/'landcover_pa.tif') as r:
 print('raster epsg',r.crs.to_epsg(), 'block',r.block_shapes)
