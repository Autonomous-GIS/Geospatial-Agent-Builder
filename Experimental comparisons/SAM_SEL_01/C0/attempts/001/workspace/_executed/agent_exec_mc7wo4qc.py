import geopandas as gpd,pandas as pd,numpy as np,os,warnings
from libpysal.weights import Queen,Rook
from scipy import sparse
from statsmodels.stats.multitest import multipletests
from esda.moran import Moran_Local
G=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_wa.gpkg')); G['GEOID']=G.GEOID.astype(str); K=G[G.COUNTYFP=='033'].copy()
A=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv'),dtype={'GEOID':str})
K=K.merge(A[['GEOID','poverty_universe_est','below_poverty_est','total_population_est','median_household_income_usd_est']],on='GEOID')
K['poverty_rate']=K.below_poverty_est/K.poverty_universe_est
D=K[K.poverty_universe_est>0].copy().reset_index(drop=True)
D['poverty_rate']=D.below_poverty_est/D.poverty_universe_est
for cls in (Queen,Rook):
 w=cls.from_dataframe(D,ids='GEOID'); w.transform='r'
 y=D.poverty_rate.to_numpy(); z=y-y.mean(); n=len(y); S0=sum(sum(v) for v in w.weights.values())
 W=w.sparse.tocsr()
 obs=n/S0*(z @ (W@z))/(z@z)
 rng=np.random.default_rng(7312025); B=9999
 sims=np.empty(B)
 for b in range(B):
  zp=rng.permutation(z)
  sims[b]=n/S0*(zp @ (W@zp))/(zp@zp)
 p_up=(1+(sims>=obs).sum())/(B+1)
 expected=-1/(n-1)
 p_two=(1+(np.abs(sims-expected)>=abs(obs-expected)).sum())/(B+1)
 print(cls.__name__, 'n',n,'I',obs,'meanperm',sims.mean(),'expected',expected,'p_up',p_up,'p_two',p_two,'z_sim',(obs-sims.mean())/sims.std(ddof=1),'perm sd',sims.std(ddof=1),'edges',sum(map(len,w.neighbors.values()))//2)
 if cls is Queen:
  queen=w; sims_q=sims; Iq=obs; pqu=p_up; pqt=p_two
# local Moran
with warnings.catch_warnings():
 warnings.simplefilter('ignore')
 lm=Moran_Local(D.poverty_rate.to_numpy(),queen,transformation='r',permutations=9999,seed=4207,n_jobs=1)
print('local fields p_sim range, q_counts',lm.p_sim.min(),lm.p_sim.max(),np.unique(lm.q,return_counts=True))
qvals=multipletests(lm.p_sim,method='fdr_bh')[1]
print('local q signif',sum(qvals<.05),'local p<.05',sum(lm.p_sim<.05))
print('global avg median range',D.poverty_rate.mean(),D.poverty_rate.median(),D.poverty_rate.min(),D.poverty_rate.max())