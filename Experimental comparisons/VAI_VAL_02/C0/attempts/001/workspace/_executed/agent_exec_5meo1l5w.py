import os, pandas as pd, geopandas as gpd, importlib.util
D=os.environ['AGENT_DATA_DIR']; acs=pd.read_csv(os.path.join(D,'acs_tx.csv'),dtype={'GEOID':str}); geo=gpd.read_file(os.path.join(D,'tracts_tx.gpkg'))
print('acs',acs.shape,'geo',geo.shape)
print(acs[acs.county==453].shape, acs[acs.county==453][['GEOID','NAME','poverty_universe_est','below_poverty_est']].head())
tx=geo[(geo.STATEFP=='48') & (geo.COUNTYFP=='453')]
print('tracts',len(tx),tx.GEOID.dtype,tx.GEOID.head().tolist()); print('libs',[(x,bool(importlib.util.find_spec(x))) for x in ['libpysal','esda','scipy','shapely']])