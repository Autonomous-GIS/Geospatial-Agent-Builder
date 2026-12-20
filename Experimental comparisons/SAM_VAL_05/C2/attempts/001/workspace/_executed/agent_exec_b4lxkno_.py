import os,sys, numpy as np, geopandas as gpd
sys.path.insert(0,os.environ['AGENT_WORKSPACE']); import analysis
from libpysal.weights import Queen
from esda import Moran
g=analysis.pixel_shares(os.environ['AGENT_DATA_DIR'])
print(g[['GEOID','developed_share']].head(10).to_string(index=False))
w1=Queen.from_dataframe(g.set_index('GEOID',drop=False),ids=list(range(len(g)))); w2=Queen.from_dataframe(g,ids=list(range(len(g))))
for w in [w1,w2]:
 w.transform='R'; print(w.id_order[:10],Moran(g.developed_share.to_numpy(),w,permutations=99).I, 'neighbors0',w.neighbors[0])
 print('ours',analysis.global_moran(g.developed_share.to_numpy(),w,99,202506)['moran_I'])
