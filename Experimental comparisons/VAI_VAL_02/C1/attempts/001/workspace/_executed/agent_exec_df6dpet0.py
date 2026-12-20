import os, geopandas as gpd, pandas as pd, numpy as np, time
from pathlib import Path
from libpysal.weights import Queen, KNN
from esda import Moran, Moran_Local
from statsmodels.stats.multitest import multipletests
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
acs=pd.read_csv(root/'acs_tx.csv',dtype={'GEOID':str})
g=gpd.read_file(root/'tracts_tx.gpkg',layer='tracts'); g['GEOID']=g.GEOID.astype(str)
x=g[(g.STATEFP.astype(str).str.zfill(2)=='48')&(g.COUNTYFP.astype(str).str.zfill(3)=='453')].merge(acs[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',how='left',validate='one_to_one').sort_values('GEOID').reset_index(drop=True)
x['poverty_rate']=x.below_poverty_est/x.poverty_universe_est
excluded=x.loc[~np.isfinite(x.poverty_rate),'GEOID'].tolist()
x=x[np.isfinite(x.poverty_rate)].copy().reset_index(drop=True)
y=x.poverty_rate.to_numpy(float); n=len(x)
wq=Queen.from_dataframe(x,use_index=False); wq.transform='r'
projected=x.to_crs(x.estimate_utm_crs()); coords=np.column_stack([projected.geometry.centroid.x,projected.geometry.centroid.y])
wk=KNN.from_array(coords,k=6); wk.transform='r'
quad_names={1:'high-high',2:'low-high',3:'low-low',4:'high-low'}
results=[]; summary=[]
for name,w,seed in [('queen_contiguity',wq,20250301),('knn6_centroid',wk,20250302)]:
 t=time.time()
 gm=Moran(y,w,permutations=9999,seed=seed)
 lm=Moran_Local(y,w,permutations=9999,seed=seed+100,keep_simulations=False)
 p=np.asarray(lm.p_sim,dtype=float)
 reject,padj,_,_=multipletests(p,alpha=.05,method='fdr_bh')
 q=np.asarray(lm.q,dtype=int)
 labels=[]
 for i in range(n):
  labels.append(quad_names.get(q[i],'unknown') if reject[i] else 'not_significant')
 # local output per tract
 for i,row in x.iterrows():
  results.append({'GEOID':row.GEOID,'tract_name':row.NAMELSAD,'poverty_universe_est':int(row.poverty_universe_est),'below_poverty_est':int(row.below_poverty_est),'poverty_rate':float(y[i]),'poverty_rate_pct':float(y[i]*100),'neighbor_definition':name,'neighbor_count':len(w.neighbors[i]),'local_moran_i':float(lm.Is[i]),'local_quadrant':quad_names.get(int(q[i]),'unknown'),'local_pseudo_p':float(p[i]),'local_p_fdr_bh':float(padj[i]),'local_cluster_fdr_05':labels[i],'global_moran_i':float(gm.I),'global_pseudo_p':float(gm.p_sim),'global_permutations':9999,'local_permutations':9999})
 hh=set(x.loc[(q==1)&reject,'GEOID'])
 sigcounts={k:labels.count(k) for k in ['high-high','low-low','high-low','low-high','not_significant']}
 summary.append({'definition':name,'global_I':gm.I,'global_p':gm.p_sim,'highhigh':len(hh),'sigcounts':sigcounts,'hh_set':hh,'elapsed':time.time()-t})
 print(name,'I',gm.I,'p',gm.p_sim,'sigcounts',sigcounts,'elapsed',round(time.time()-t,1))
# robust overlap
A,B=summary[0]['hh_set'],summary[1]['hh_set']; union=A|B; inter=A&B
print('HH overlap',len(inter),len(A),len(B),'jaccard',len(inter)/len(union) if union else None,'queen-only',sorted(A-B),'knn-only',sorted(B-A))
# save CSV
csv=out/'travis_clustering_robustness.csv'
pd.DataFrame(results).to_csv(csv,index=False,float_format='%.8g')
print('wrote',csv,csv.stat().st_size,'excluded',excluded)
