import geopandas as gpd, pandas as pd, numpy as np, os, time
from libpysal.weights import Queen,Rook
from esda import Moran,Moran_Local
from statsmodels.stats.multitest import multipletests
root=os.environ['AGENT_DATA_DIR']; acs=pd.read_csv(root+'/acs_wa.csv',dtype={'GEOID':str}); g=gpd.read_file(root+'/tracts_wa.gpkg')
allk=g[g.GEOID.str.startswith('53033')].copy().merge(acs[['GEOID','poverty_universe_est','below_poverty_est','total_population_est','NAME']],on='GEOID',validate='one_to_one')
a=allk.loc[allk.poverty_universe_est.gt(0)].copy().reset_index(drop=True)
a['poverty_rate']=a.below_poverty_est/a.poverty_universe_est
y=a.poverty_rate.to_numpy(float)
for cls in [Queen,Rook]:
 w=cls.from_dataframe(a,silence_warnings=True,use_index=False); w.transform='R'
 print(cls.__name__,'n',w.n,'islands',w.islands,'components',w.n_components,'neighbors',min(w.cardinalities.values()),np.median(list(w.cardinalities.values())),max(w.cardinalities.values()))
 np.random.seed(20250308); m=Moran(y,w,permutations=9999)
 print('global',m.I,m.EI,m.p_sim,m.z_sim, 'sim tails',np.percentile(m.sim,[2.5,50,97.5]))
 if cls is Queen:
  lm=Moran_Local(y,w,permutations=9999,seed=20250308,n_jobs=1,keep_simulations=True)
  lag=np.asarray(w.sparse @ ((y-y.mean())/y.std(ddof=0))).flatten()
  z=(y-y.mean())/y.std(ddof=0)
  quad=np.where(z>=0,np.where(lag>=0,'high-high','high-low'),np.where(lag>=0,'low-high','low-low'))
  reject,padj,_,_=multipletests(lm.p_sim,alpha=0.05,method='fdr_bh')
  print('local p raw<.05',sum(lm.p_sim<.05),'BH',sum(reject))
  for q in ['high-high','low-low','high-low','low-high']:
   print(q,'all',sum(quad==q),'sig raw',sum((quad==q)&(lm.p_sim<.05)),'sig BH',sum((quad==q)&reject))
  print('local I range',np.nanmin(lm.Is),np.nanmax(lm.Is),'p range',lm.p_sim.min(),lm.p_sim.max())
