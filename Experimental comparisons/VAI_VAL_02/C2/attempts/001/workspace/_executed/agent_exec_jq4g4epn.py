import os, warnings, json, time
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from libpysal.weights import Queen, KNN
from esda import Moran, Moran_Local
from scipy.sparse.csgraph import connected_components
from statsmodels.stats.multitest import multipletests

base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
# Load/filter and align by stable GEOID.
acs=pd.read_csv(base/'acs_tx.csv',dtype={'GEOID':'string'})
geo=gpd.read_file(base/'tracts_tx.gpkg',where="COUNTYFP = '453'")
geo['GEOID']=geo['GEOID'].astype('string')
assert geo['GEOID'].is_unique and acs['GEOID'].is_unique
assert len(geo)==290
m=geo.merge(acs[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',how='left',validate='one_to_one',indicator=True)
print('join',m['_merge'].value_counts().to_dict())
assert (m['_merge']=='both').all()
m=m.drop(columns='_merge')
assert (m.poverty_universe_est>0).all()
m['poverty_rate']=m.below_poverty_est/m.poverty_universe_est
assert m.poverty_rate.between(0,1).all() and np.isfinite(m.poverty_rate).all()
# Uniform local projected CRS for centroid metric.
mp=m.to_crs('EPSG:26914')
# Queen graph from county-only tract boundaries.
wq=Queen.from_dataframe(mp,ids=mp.GEOID.tolist())
wq.transform='r'
# Symmetrized union 4-nearest centroids, in meters.
cent=mp.copy(); cent.geometry=mp.geometry.centroid
wk=KNN.from_dataframe(cent,ids=cent.GEOID.tolist(),k=4)
wk.symmetrize(inplace=True); wk.transform='r'
assert set(wq.id_order)==set(mp.GEOID) and set(wk.id_order)==set(mp.GEOID)

def diag(w):
    mat=w.sparse
    nc, lab=connected_components(mat,directed=False,return_labels=True)
    deg=np.array([len(w.neighbors[i]) for i in w.id_order])
    return {'n':w.n,'islands':list(w.islands),'components':int(nc),'degrees':{'min':int(deg.min()),'median':float(np.median(deg)),'max':int(deg.max())},'sym':bool((mat!=mat.T).nnz==0)}
print('crs',mp.crs,'graph queen',diag(wq),'knn',diag(wk))
# representative centroid distance distribution of KNN edges (directed original nearest relation implicitly included; report all union graph edges)
from scipy.spatial.distance import cdist
xy=np.column_stack([cent.geometry.x,cent.geometry.y]); d=cdist(xy,xy)
knnd=[]
ix={gid:i for i,gid in enumerate(cent.GEOID)}
for a in wk.id_order:
 for b in wk.neighbors[a]:
  if ix[a]<ix[b]: knnd.append(d[ix[a],ix[b]])
print('knn edge distances m',np.percentile(knnd,[0,25,50,75,95,100]).round(1).tolist())

# Moran analysis with reproducible RNG seed, same outcome and transformation.
y=m.set_index('GEOID').loc[wq.id_order,'poverty_rate'].to_numpy()
results={}; local_objs={}
for name,w,seed in [('queen',wq,711),('knn4_union',wk,712)]:
    np.random.seed(seed)
    gm=Moran(y,w,transformation='r',permutations=9999,two_tailed=True)
    lm=Moran_Local(y,w,transformation='r',permutations=9999,geoda_quads=False,n_jobs=1,keep_simulations=False,seed=seed)
    sig=multipletests(lm.p_sim,alpha=0.05,method='fdr_bh')[0]
    gids=w.id_order
    tab=pd.DataFrame({'GEOID':gids,'local_I':lm.Is,'local_p_perm':lm.p_sim,'quadrant':lm.q,'fdr_05':sig})
    tab['cluster_type']=np.select([tab.quadrant.eq(1),tab.quadrant.eq(2),tab.quadrant.eq(3),tab.quadrant.eq(4)],['HH','LH','LL','HL'],default='?')
    tab['local_result']=np.where(tab.fdr_05,tab.cluster_type,'Not significant')
    results[name]=tab
    local_objs[name]=(gm,lm)
    print(name,'global I',gm.I,'p_sim',gm.p_sim,'EI',gm.EI,'z_norm',gm.z_norm,'p_norm',gm.p_norm)
    print('local sig counts',tab.loc[tab.fdr_05,'cluster_type'].value_counts().to_dict(),'raw p<.05',(tab.local_p_perm<.05).sum(),'FDR',sig.sum())
print('fitted')