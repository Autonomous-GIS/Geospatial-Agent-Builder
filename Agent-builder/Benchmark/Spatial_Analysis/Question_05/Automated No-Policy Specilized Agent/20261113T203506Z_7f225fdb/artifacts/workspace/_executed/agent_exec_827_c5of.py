import geopandas as gpd, pandas as pd, numpy as np, os, warnings
from libpysal.weights import Queen
from esda.moran import Moran, Moran_Local
from scipy.stats import false_discovery_control
base=os.environ['AGENT_DATA_DIR']
allg=[]
for b in ['brooklyn','queens']:
 g=gpd.read_file(os.path.join(base,f'nta_population_{b}.gpkg'))
 g['borough']=b.title(); allg.append(g)
allg=pd.concat(allg,ignore_index=True)
def run(df,label):
 df=df[df.age65_share_pct.notna() & (df.total_population_estimate>=100)].copy().reset_index(drop=True)
 w=Queen.from_dataframe(df, use_index=False)
 w.transform='R'
 y=df.age65_share_pct.to_numpy()
 mi=Moran(y,w,permutations=9999, two_tailed=True)
 loc=Moran_Local(y,w,permutations=9999, seed=1729, geoda_quads=True)
 q=false_discovery_control(loc.p_sim, method='bh')
 # GeoDa quadrants: 1 HH, 2 LH, 3 LL, 4 HL
 hh=(loc.q==1)&(loc.Is>0)
 sig=loc.p_sim<.05
 fdr=(q<.05)
 print(label, 'n',len(df),'islands',len(w.islands),'components',len(w.component_labels) if hasattr(w,'component_labels') else 'na','mean',round(y.mean(),3),'SD',round(y.std(ddof=1),3),'MoranI',round(mi.I,4),'EI',round(mi.EI,4),'z_norm',round(mi.z_norm,3),'p_norm',round(mi.p_norm,5),'p_perm',round(mi.p_sim,5))
 print('local HH nominal',int((hh&sig).sum()),'HH FDR',int((hh&fdr).sum()), 'all FDR local',int(fdr.sum()),'HH names FDR',df.loc[hh&fdr,'ntaname'].tolist())
 print('range',df.age65_share_pct.min(),df.age65_share_pct.max())
 return df,w,mi,loc,q
for b in ['Brooklyn','Queens']:
 run(allg[allg.borough==b],b)
run(allg,'Combined Brooklyn+Queens')