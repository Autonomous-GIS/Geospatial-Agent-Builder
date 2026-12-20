import os, numpy as np, pandas as pd, geopandas as gpd
from pathlib import Path
from libpysal.weights import Queen,KNN
from esda import Moran,Moran_Local
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import cdist
from statsmodels.stats.multitest import multipletests
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
acs=pd.read_csv(base/'acs_tx.csv',dtype={'GEOID':'string'})
geo=gpd.read_file(base/'tracts_tx.gpkg',where="COUNTYFP = '453'"); geo.GEOID=geo.GEOID.astype('string')
assert geo.GEOID.is_unique and acs.GEOID.is_unique and len(geo)==290
m=geo.merge(acs[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',how='left',validate='one_to_one',indicator=True)
assert (m._merge=='both').all()
excluded=m.loc[m.poverty_universe_est<=0,['GEOID','poverty_universe_est','below_poverty_est']]
m=m.loc[m.poverty_universe_est>0].copy(); m['poverty_rate']=m.below_poverty_est/m.poverty_universe_est
assert len(m)==289 and np.isfinite(m.poverty_rate).all() and m.poverty_rate.between(0,1).all()
mp=m.to_crs('EPSG:26914')
wq=Queen.from_dataframe(mp,ids=mp.GEOID.tolist()); wq.transform='r'
cent=mp.copy(); cent.geometry=mp.geometry.centroid
wk=KNN.from_dataframe(cent,ids=cent.GEOID.tolist(),k=4); wk.symmetrize(inplace=True); wk.transform='r'
assert wq.n==wk.n==len(m) and set(wq.id_order)==set(m.GEOID)==set(wk.id_order)
def diag(w):
 mat=w.sparse; nc,_=connected_components(mat,directed=False,return_labels=True); deg=np.array([len(w.neighbors[i]) for i in w.id_order]);
 return {'n':w.n,'islands':list(w.islands),'components':int(nc),'degrees':[int(deg.min()),float(np.median(deg)),int(deg.max())],'symmetric':bool((mat!=mat.T).nnz==0)}
print('excluded',excluded.to_dict('records')); print('CRS',mp.crs,'queen',diag(wq),'knn',diag(wk))
xy=np.column_stack([cent.geometry.x,cent.geometry.y]); d=cdist(xy,xy); ix={gid:i for i,gid in enumerate(cent.GEOID)}
edged=[]
for a in wk.id_order:
 for b in wk.neighbors[a]:
  if ix[a]<ix[b]: edged.append(d[ix[a],ix[b]])
print('KNN sym union edges',len(edged),'distance quantiles m',np.percentile(edged,[0,25,50,75,95,100]).round(1).tolist())
y=m.set_index('GEOID').loc[wq.id_order,'poverty_rate'].to_numpy()
alltabs={};summary={}
for name,w,seed in [('queen',wq,711),('knn4_union',wk,712)]:
 np.random.seed(seed); gm=Moran(y,w,transformation='r',permutations=9999,two_tailed=True)
 lm=Moran_Local(y,w,transformation='r',permutations=9999,geoda_quads=False,n_jobs=1,keep_simulations=False,seed=seed)
 sig=multipletests(lm.p_sim,alpha=.05,method='fdr_bh')[0]; gids=w.id_order
 tab=pd.DataFrame({'GEOID':gids,'local_I':lm.Is,'local_p_perm':lm.p_sim,'quadrant':lm.q,'fdr_05':sig})
 tab['cluster_type']=np.select([tab.quadrant.eq(1),tab.quadrant.eq(2),tab.quadrant.eq(3),tab.quadrant.eq(4)],['HH','LH','LL','HL'],default='?')
 tab['local_result']=np.where(tab.fdr_05,tab.cluster_type,'Not significant')
 alltabs[name]=tab; summary[name]={'moran_I':float(gm.I),'p_permutation':float(gm.p_sim),'expected_I':float(gm.EI),'p_normal':float(gm.p_norm),'n_FDR':int(sig.sum()),'fdr_by_quadrant':tab.loc[sig,'cluster_type'].value_counts().to_dict(),'n_raw_p_lt_05':int((tab.local_p_perm<.05).sum())}
 print(name,summary[name])
