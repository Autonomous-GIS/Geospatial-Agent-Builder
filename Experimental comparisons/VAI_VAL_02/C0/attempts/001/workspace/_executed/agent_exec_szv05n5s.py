import os, pandas as pd, geopandas as gpd, numpy as np
from libpysal.weights import Queen, KNN
D=os.environ['AGENT_DATA_DIR']; acs=pd.read_csv(os.path.join(D,'acs_tx.csv'),dtype={'GEOID':str}); geo=gpd.read_file(os.path.join(D,'tracts_tx.gpkg'),dtype={'GEOID':str})
# dtype arg maybe geopandas ignores? 
tx=geo[(geo.STATEFP.astype(str).str.zfill(2)=='48') & (geo.COUNTYFP.astype(str).str.zfill(3)=='453')].copy()
a=acs[acs.GEOID.str.startswith('48453')].copy()
print(tx.GEOID.dtype,a.GEOID.dtype, len(tx),len(a),len(set(tx.GEOID)&set(a.GEOID)))
print(a[['poverty_universe_est','below_poverty_est']].isna().sum(), (a.poverty_universe_est<=0).sum(), (a.below_poverty_est>a.poverty_universe_est).sum())
q=Queen.from_dataframe(tx, ids=tx.GEOID.tolist())
print('queen islands',len(q.islands),'components',len(q.component_labels), 'neighbors', min(map(len,q.neighbors.values())),max(map(len,q.neighbors.values())))
