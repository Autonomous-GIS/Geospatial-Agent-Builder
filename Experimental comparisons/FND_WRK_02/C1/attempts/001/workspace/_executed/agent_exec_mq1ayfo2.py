import os, numpy as np, pandas as pd, geopandas as gpd, rasterio
from pathlib import Path
from collections import Counter
p=Path(os.environ['AGENT_DATA_DIR'])
acs=pd.read_csv(p/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print(acs.shape, acs[acs.county=='027'][['GEOID','NAME','poverty_universe_est','below_poverty_est']].shape)
print(acs[acs.county=='027'][['GEOID','NAME','poverty_universe_est','below_poverty_est']].head().to_string(index=False))
with rasterio.open(p/'landcover_pa.tif') as ds:
 vals,cnts=np.unique(ds.read(1),return_counts=True)
 print('vals',list(zip(vals.tolist(),cnts.tolist())))
g=gpd.read_file(p/'tracts_pa.gpkg')
print(g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].shape)
print(g[(g.STATEFP=='42')&(g.COUNTYFP=='027')][['GEOID','NAMELSAD','ALAND','AWATER']].head().to_string(index=False))
print('merge coverage', len(set(acs.GEOID)&set(g.GEOID)), 'centre csv',len(acs[acs.county=='027']))