import geopandas as gpd, pandas as pd, numpy as np, os, warnings
from libpysal.weights import Rook, Queen
from esda.moran import Moran
base=os.environ['AGENT_DATA_DIR']; gs=[]
for b in ['brooklyn','queens']:
 x=gpd.read_file(os.path.join(base,f'nta_population_{b}.gpkg')); x['borough']=b; gs.append(x)
g=pd.concat(gs,ignore_index=True)
for label,df in [('Brooklyn',g[g.borough=='brooklyn']),('Queens',g[g.borough=='queens']),('Combined',g)]:
 df=df[df.age65_share_pct.notna()&(df.total_population_estimate>=100)].copy().reset_index(drop=True)
 for typ,cls in [('Rook',Rook),('Queen',Queen)]:
  with warnings.catch_warnings(record=True) as ws:
   w=cls.from_dataframe(df,use_index=False)
  w.transform='R'
  mi=Moran(df.age65_share_pct.to_numpy(),w,permutations=9999, two_tailed=True)
  print(label,typ,'N',len(df),'islands',len(w.islands),'I',round(mi.I,4),'p',mi.p_sim,'components warning',len(ws))