# Reconstruct local summaries from deterministic computation, and output candidate IDs
import geopandas as gpd,pandas as pd,numpy as np,os,warnings
from libpysal.weights import Queen
from esda.moran import Moran_Local
from statsmodels.stats.multitest import multipletests
G=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_wa.gpkg'));G['GEOID']=G.GEOID.astype(str)
A=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv'),dtype={'GEOID':str})
K=G[G.COUNTYFP=='033'].merge(A,on='GEOID',suffixes=('_geo','_acs'))
D=K[K.poverty_universe_est>0].copy().sort_values('GEOID').reset_index(drop=True)
D['rate']=D.below_poverty_est/D.poverty_universe_est
with warnings.catch_warnings():
 warnings.simplefilter('ignore'); w=Queen.from_dataframe(D,ids='GEOID'); w.transform='r'
with warnings.catch_warnings():
 warnings.simplefilter('ignore'); lm=Moran_Local(D.rate.to_numpy(),w,transformation='r',permutations=9999,seed=4207,n_jobs=1)
qadj=multipletests(lm.p_sim,method='fdr_bh')[1]
# quadrant labels and counts
labels={1:'high-high',2:'low-high',3:'low-low',4:'high-low'}
from collections import Counter
sig=np.where(qadj<.05)[0]
print('FDR sig by category',Counter(labels[int(lm.q[i])] for i in sig))
for i in sig:
 print(D.iloc[i].GEOID,D.iloc[i].NAME_geo,round(D.iloc[i].rate*100,2),labels[int(lm.q[i])],round(float(lm.Is[i]),4),float(lm.p_sim[i]),float(qadj[i]))
print('sum rates',D.below_poverty_est.sum(),D.poverty_universe_est.sum(),D.below_poverty_est.sum()/D.poverty_universe_est.sum())
print('min max',D.loc[D.rate.idxmin(),['GEOID','rate']].to_dict(),D.loc[D.rate.idxmax(),['GEOID','rate']].to_dict())
print('bounds invalid',(D.below_poverty_est>D.poverty_universe_est).sum())
