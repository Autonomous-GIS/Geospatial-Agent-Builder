import geopandas as gpd,pandas as pd,numpy as np,os
from libpysal.weights import Queen
from esda import Moran
root=os.environ['AGENT_DATA_DIR']; acs=pd.read_csv(root+'/acs_wa.csv',dtype={'GEOID':str}); g=gpd.read_file(root+'/tracts_wa.gpkg')
a=g[g.GEOID.str.startswith('53033')].copy().merge(acs[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',validate='one_to_one').reset_index(drop=True)
y=(a.below_poverty_est/a.poverty_universe_est).to_numpy(float)
w=Queen.from_dataframe(a,silence_warnings=True,use_index=False); w.transform='R'
print('y',np.isfinite(y).all(),np.std(y),np.mean(y),np.unique(y).size, 'w',w.n,w.s0,w.transform)
print('neighbors self?',sum(i in w.neighbors[i] for i in w.neighbors),'min',min(w.cardinalities.values()))
print('weights nan',np.isnan(np.concatenate([np.array(x) for x in w.weights.values()])).sum())
print('weighted values', np.asarray(w.sparse @ (y-y.mean())).min(),np.asarray(w.sparse @ (y-y.mean())).max())
print('manual', (len(y)/w.s0)*sum((y-y.mean())*(w.sparse@(y-y.mean())))/(sum((y-y.mean())**2)))
np.random.seed(3); m=Moran(y,w,permutations=99); print(vars(m))