import os, pandas as pd, geopandas as gpd, numpy as np
from libpysal.weights import Queen, KNN
from esda import Moran
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(os.path.join(D,'acs_tx.csv'),dtype={'GEOID':str})
geo=gpd.read_file(os.path.join(D,'tracts_tx.gpkg'))
geo['GEOID']=geo.GEOID.astype(str)
tx=geo[(geo.STATEFP.astype(str).str.zfill(2)=='48') & (geo.COUNTYFP.astype(str).str.zfill(3)=='453')].copy()
a=acs[acs.GEOID.str.startswith('48453')].copy()
d=tx.merge(a[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',how='left',validate='one_to_one')
print('missing joined',d.poverty_universe_est.isna().sum(),'zero denom', (d.poverty_universe_est<=0).sum())
d=d[(d.poverty_universe_est>0)&d.below_poverty_est.notna()].copy()
d['poverty_rate']=d.below_poverty_est/d.poverty_universe_est
# queen based polygon boundary touching, re-index after valid rate removal
ids=d.GEOID.tolist()
wq=Queen.from_dataframe(d,ids=ids); wq.transform='R'
# KNN using projected centroids
proj=d.to_crs('EPSG:26914'); cent=proj.geometry.centroid
coords=np.column_stack((cent.x,cent.y))
wk=KNN.from_array(coords,k=8,ids=ids); wk.transform='R'
y=d.set_index('GEOID').loc[ids,'poverty_rate'].to_numpy()
rows=[]
for name,w in [('queen_contiguity',wq),('8_nearest_centroids',wk)]:
 np.random.seed(202501)
 m=Moran(y,w,transformation='r',permutations=9999,two_tailed=False)
 # one-sided positive spatial association, add-one correction
 p=(int(np.sum(m.sim>=m.I))+1)/(len(m.sim)+1)
 rows.append(dict(neighbor_definition=name,n_tracts=len(y),poverty_rate_measure='below_poverty_est / poverty_universe_est',weights='row-standardized',morans_I=m.I,null_expected_I=m.EI,permutation_upper_tail_p=p,permutations=9999,queen_islands=(len(wq.islands) if name=='queen_contiguity' else '')))
 print(name,'I',m.I,'EI',m.EI,'pupper',p,'p_sim',m.p_sim,'zrand',m.z_rand,'isolates',len(w.islands))
print('summary rates',d.poverty_rate.describe().to_dict(),'mean unweighted',d.poverty_rate.mean(),'population weighted', d.below_poverty_est.sum()/d.poverty_universe_est.sum())
