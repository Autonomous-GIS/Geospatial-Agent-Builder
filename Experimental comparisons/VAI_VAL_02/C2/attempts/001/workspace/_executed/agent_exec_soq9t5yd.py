import os, numpy as np, pandas as pd, geopandas as gpd, json
from pathlib import Path
from libpysal.weights import Queen,KNN, W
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
wq=Queen.from_dataframe(mp,ids=mp.GEOID.tolist())
# Check adjacency before row standardization; contiguity matrices are symmetric even when row-standardized weights are not.
qbin=wq.sparse.copy(); assert (qbin!=qbin.T).nnz==0
wq.transform='r'
cent=mp.copy(); cent.geometry=mp.geometry.centroid
wk=KNN.from_dataframe(cent,ids=cent.GEOID.tolist(),k=4); wk.symmetrize(inplace=True)
kbin=wk.sparse.copy(); assert (kbin!=kbin.T).nnz==0
wk.transform='r'
assert wq.n==wk.n==len(m) and set(wq.id_order)==set(m.GEOID)==set(wk.id_order)
y=m.set_index('GEOID').loc[wq.id_order,'poverty_rate'].to_numpy()
# Synthetic orientation sanity check: adjacent high values at one end and low values at other.
ws=W({0:[1],1:[0,2],2:[1,3],3:[2]},silence_warnings=True); ws.transform='r'
ls=Moran_Local(np.array([10.,10.,0.,0.]),ws,permutations=99,seed=17,n_jobs=1,keep_simulations=False)
assert ls.q[0]==1 and ls.q[3]==3, f'synthetic quadrant check failed: {ls.q}'

fits={}; summary={}; tabs={}
for name,w,seed in [('queen',wq,711),('knn4_union',wk,712)]:
    np.random.seed(seed)
    gm=Moran(y,w,transformation='r',permutations=9999,two_tailed=True)
    lm=Moran_Local(y,w,transformation='r',permutations=9999,geoda_quads=False,n_jobs=1,keep_simulations=False,seed=seed)
    reject,padj,_,_=multipletests(lm.p_sim,alpha=.05,method='fdr_bh')
    ids=w.id_order
    t=pd.DataFrame({'GEOID':ids,'local_I':lm.Is,'local_p_perm':lm.p_sim,'quadrant_code':lm.q,'p_fdr_bh':padj,'fdr_05':reject})
    t['quadrant']=t.quadrant_code.map({1:'HH',2:'LH',3:'LL',4:'HL'})
    t['local_result']=np.where(t.fdr_05,t.quadrant,'Not significant')
    tabs[name]=t.set_index('GEOID')
    mat=w.sparse; comp,_=connected_components(mat,directed=False,return_labels=True)
    deg=np.array([len(w.neighbors[i]) for i in w.id_order])
    summary[name]={'global_I':float(gm.I),'global_p_perm':float(gm.p_sim),'global_EI':float(gm.EI),'global_z_norm':float(gm.z_norm),'global_p_norm':float(gm.p_norm),'local_fdr_significant':int(reject.sum()),'local_fdr_by_type':t.loc[reject,'quadrant'].value_counts().to_dict(),'local_raw_p_lt_05':int((lm.p_sim<.05).sum()),'graph':{'nodes':w.n,'edges_undirected':int(w.sparse.nnz//2),'isolates':len(w.islands),'components':int(comp),'degree_min_median_max':[int(deg.min()),float(np.median(deg)),int(deg.max())],'topology_symmetric':True,'row_standardized_weights_symmetric':bool((w.sparse!=w.sparse.T).nnz==0)}}
print('synthetic quadrants',ls.q,'summary',json.dumps(summary,indent=2))
# Distances among edges in symmetric 4-NN union.
xy=np.column_stack([cent.geometry.x,cent.geometry.y]); dist=cdist(xy,xy); ix={gid:i for i,gid in enumerate(cent.GEOID)}
edges=[]
for a in wk.id_order:
 for b in wk.neighbors[a]:
  if ix[a]<ix[b]: edges.append(dist[ix[a],ix[b]])
print('kNN union edge distance quantiles m',np.percentile(edges,[0,25,50,75,95,100]).round(1).tolist(), 'edges',len(edges))

# Result comparison aligned by stable GEOID.
q=tabs['queen']; k=tabs['knn4_union']
for model,t in tabs.items():
 t['result_'+model]=t['local_result']
wide=m.set_index('GEOID')[['NAME','poverty_universe_est','below_poverty_est','poverty_rate']].join(q[['local_I','local_p_perm','p_fdr_bh','quadrant','local_result']].add_prefix('queen_')).join(k[['local_I','local_p_perm','p_fdr_bh','quadrant','local_result']].add_prefix('knn4_'))
wide['significant_both']=wide.queen_local_result.ne('Not significant') & wide.knn4_local_result.ne('Not significant')
wide['same_significant_type_both']=wide.significant_both & wide.queen_quadrant.eq(wide.knn4_quadrant)
wide['significant_either']=wide.queen_local_result.ne('Not significant') | wide.knn4_local_result.ne('Not significant')
wide['stable_type_both_graphs']=np.where(wide.queen_quadrant.eq(wide.knn4_quadrant),wide.queen_quadrant,'Different/varies')
wide['stable_significant_same_type_both']=wide.same_significant_type_both
print('overlap both sig',int(wide.significant_both.sum()),'same sig type',int(wide.same_significant_type_both.sum()),'either',int(wide.significant_either.sum()))
print('cross quadrant significant both')
print(pd.crosstab(wide.loc[wide.significant_both,'queen_quadrant'],wide.loc[wide.significant_both,'knn4_quadrant']).to_string())
print('cross sig results')
print(pd.crosstab(wide.queen_local_result,wide.knn4_local_result).to_string())
print('stable significant by types',wide.loc[wide.same_significant_type_both,'queen_quadrant'].value_counts().to_dict())
print('specific stable',wide.loc[wide.same_significant_type_both,['NAME','poverty_rate','queen_local_result','knn4_local_result']].sort_values('poverty_rate').head(15).to_string())
# geometry checks and poverty rate descriptive stats
print('geometry invalid',int((~mp.geometry.is_valid).sum()),'empty',int(mp.geometry.is_empty.sum()),'poverty summary',m.poverty_rate.describe(percentiles=[.25,.5,.75]).to_dict())
