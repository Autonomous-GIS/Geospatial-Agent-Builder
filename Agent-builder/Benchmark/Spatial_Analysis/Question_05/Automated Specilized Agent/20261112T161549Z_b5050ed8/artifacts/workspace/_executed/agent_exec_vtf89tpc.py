import os, json, warnings
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np
from libpysal.weights import Queen, Rook
from esda.moran import Moran, Moran_Local
from statsmodels.stats.multitest import multipletests
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
parts=[gpd.read_file(f) for f in sorted(root.glob('nta_population_*.gpkg'))]
allg=pd.concat(parts,ignore_index=True); allg=gpd.GeoDataFrame(allg,geometry='geometry',crs=parts[0].crs)
valid=allg[allg.age65_share_pct.notna()].copy().reset_index(drop=True)
print('CRS',valid.crs,'total',len(allg),'valid',len(valid),'missing',len(allg)-len(valid),'boroughs',allg.boroname.value_counts().to_dict())
print('valid share range/mean/median',valid.age65_share_pct.min(),valid.age65_share_pct.mean(),valid.age65_share_pct.median(),valid.age65_share_pct.max())

def weights(g, cls):
 w=cls.from_dataframe(g, silence_warnings=True)
 w.transform='r'
 return w

def stat(g, cls, name):
 w=weights(g,cls); y=g.age65_share_pct.to_numpy()
 np.random.seed(6192026)
 mo=Moran(y,w,permutations=9999,two_tailed=True)
 # Local Moran with repeatable seed
 lm=Moran_Local(y,w,permutations=9999,seed=6192026,n_jobs=1)
 # quadrant 1 HH in esda
 hh=np.where((lm.q==1)&(lm.p_sim<.05))[0]
 fdr=multipletests(lm.p_sim,method='fdr_bh')[0]
 hh_fdr=np.where((lm.q==1)&fdr)[0]
 return {'name':name,'n':len(g),'I':float(mo.I),'EI':float(mo.EI),'z_norm':float(mo.z_norm),'p_norm':float(mo.p_norm),'p_sim':float(mo.p_sim),'permutations':9999,'components':int(w.n_components),'islands':list(w.islands),'neighbors_mean':float(np.mean(list(w.cardinalities.values()))),'HH_nominal':[str(g.iloc[i].ntaname) for i in hh], 'HH_nominal_n':len(hh),'HH_fdr':[str(g.iloc[i].ntaname) for i in hh_fdr], 'HH_fdr_n':len(hh_fdr),'local_q_p05_n':int((lm.p_sim<.05).sum())}, (w,mo,lm,fdr)
results={}
for borough,g in [('BrooklynQueens pooled',valid),('Brooklyn',valid[valid.boroname=='Brooklyn'].reset_index(drop=True)),('Queens',valid[valid.boroname=='Queens'].reset_index(drop=True))]:
 r,_=stat(g,Queen,borough); results[borough]=r
# sensitivity pooled rook
rrook,_=stat(valid,Rook,'Pooled rook'); results['Pooled rook']=rrook
print(json.dumps(results,indent=2))
# concise data counts by borough incl missing
print('by borough',allg.groupby('boroname').agg(n=('nta2020','size'),valid=('age65_share_pct','count'),weighted_share=('age65_count_estimate','sum')).to_dict('index'))
