import os, pandas as pd, geopandas as gpd, numpy as np
from libpysal.weights import Queen
from esda.moran import Moran
base=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(base+'/acs_pa.csv',dtype={'GEOID':str}); g=gpd.read_file(base+'/tracts_pa.gpkg'); x=d[d.county.eq(27)].copy(); x['GEOID']=x.GEOID.astype(str); x=x.merge(g[['GEOID','geometry']],on='GEOID',validate='one_to_one'); x['rate']=x.below_poverty_est/x.poverty_universe_est; x=x.replace([np.inf,-np.inf],np.nan); v=x[x.rate.notna()].copy().reset_index(drop=True); w=Queen.from_dataframe(v, use_index=False); print('n',len(v),'neighbors',w.n,'islands',w.islands,'components',w.n_components,'minmax',min(map(len,w.neighbors.values())),max(map(len,w.neighbors.values()))); print('data rates',v.rate.describe().to_dict()); m=Moran(v.rate.values,w,permutations=99999,seed=24681357); print(m.I,m.EI,m.p_sim,m.z_sim, np.std(m.sim),m.VI_rand, m.p_norm, m.z_norm)
# exact requested one-sided upper tail from esda simulation
print('upper', (np.sum(m.sim>=m.I)+1)/(len(m.sim)+1), 'lower', (np.sum(m.sim<=m.I)+1)/(len(m.sim)+1))
# local results inspect