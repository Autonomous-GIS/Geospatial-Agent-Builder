import geopandas as gpd, pandas as pd, numpy as np, os, time, importlib.metadata as md
from libpysal.weights import Queen, Rook
from esda import Moran, Moran_Local
from statsmodels.stats.multitest import multipletests
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(root+'/acs_wa.csv',dtype={'GEOID':str})
g=gpd.read_file(root+'/tracts_wa.gpkg')
king=g[g.GEOID.str.startswith('53033')].copy()
a=king.merge(acs[['GEOID','poverty_universe_est','below_poverty_est','total_population_est']],on='GEOID',how='inner',validate='one_to_one').reset_index(drop=True)
a['poverty_rate']=a.below_poverty_est/a.poverty_universe_est
print('rows',len(a),'range',a.poverty_rate.min(),a.poverty_rate.max(),'mean',a.poverty_rate.mean(),'weighted',a.below_poverty_est.sum()/a.poverty_universe_est.sum())
y=a.poverty_rate.to_numpy(float)
for cls in [Queen,Rook]:
 t=time.time(); w=cls.from_dataframe(a, silence_warnings=True); w.transform='R'
 print(cls.__name__, 'n',w.n,'islands',w.islands,'components',w.n_components,'degree min median max',min(w.cardinalities.values()),np.median(list(w.cardinalities.values())),max(w.cardinalities.values()), 'buildsec',time.time()-t)
 t=time.time(); m=Moran(y,w, permutations=9999, seed=20250308)
 print('global',m.I,m.EI,m.p_sim,m.z_sim,'sec',time.time()-t)
 if cls is Queen:
  t=time.time(); lm=Moran_Local(y,w, permutations=9999, seed=20250308, n_jobs=1)
  print('local sec',time.time()-t,'I sample',lm.Is[:5],'p',lm.p_sim[:5], 'q',lm.q[:10])
  print('quadrant',np.unique(lm.q,return_counts=True))
  print('package',md.version('esda'),md.version('libpysal'))
