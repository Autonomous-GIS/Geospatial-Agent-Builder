import geopandas as gpd, pandas as pd, numpy as np, os, time
from libpysal.weights import Queen,Rook
from esda import Moran,Moran_Local
root=os.environ['AGENT_DATA_DIR']; acs=pd.read_csv(root+'/acs_wa.csv',dtype={'GEOID':str}); g=gpd.read_file(root+'/tracts_wa.gpkg')
a=g[g.GEOID.str.startswith('53033')].copy().merge(acs[['GEOID','poverty_universe_est','below_poverty_est','total_population_est']],on='GEOID',validate='one_to_one').reset_index(drop=True)
y=(a.below_poverty_est/a.poverty_universe_est).to_numpy(float)
for cls in [Queen,Rook]:
 w=cls.from_dataframe(a, silence_warnings=True,use_index=False); w.transform='R'
 print(cls.__name__,w.n,w.islands,w.n_components, min(w.cardinalities.values()),np.median(list(w.cardinalities.values())),max(w.cardinalities.values()))
 if cls is Queen:
  t=time.time(); np.random.seed(20250308); m=Moran(y,w,permutations=9999); print('global Queen',m.I,m.EI,m.p_sim,m.z_sim,time.time()-t)
  t=time.time(); lm=Moran_Local(y,w,permutations=9999,seed=20250308,n_jobs=1,keep_simulations=True); print('local secs',time.time()-t)
  print('local stats sample',lm.Is[:5],lm.p_sim[:5],lm.q[:5]); print('quads',np.unique(lm.q,return_counts=True))
 else:
  t=time.time(); np.random.seed(20250308); mr=Moran(y,w,permutations=9999); print('global Rook',mr.I,mr.EI,mr.p_sim,mr.z_sim,time.time()-t)
