import os,sys,pandas as pd, geopandas as gpd,numpy as np
from esda import Moran
from libpysal.weights import Queen,KNN
p=os.environ['AGENT_WORKSPACE']; d=pd.read_csv(p+'/results.csv',dtype={'GEOID':str}); t=d[d.record_type=='tract']; s=d[d.record_type=='global_test']; print('rows',len(d),'tracts',len(t),'tests',len(s),'leading IDs',open(p+'/results.csv').readline().strip(),open(p+'/results.csv').readlines()[1].strip()[:100]); print('rates',t.developed_share.min(),t.developed_share.median(),t.developed_share.max(),'pixel totals',t.developed_pixels.sum(),t.valid_pixels.sum());
g=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/tracts_az.gpkg');g=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].sort_values('GEOID').reset_index(drop=True); y=t.sort_values('GEOID').developed_share.to_numpy();
for cls in (Queen,KNN):
 ww=cls.from_dataframe(g,ids=list(range(len(g)))) if cls is Queen else cls.from_dataframe(g,k=4,ids=list(range(len(g))))
 print(cls.__name__,Moran(y,ww,permutations=0).I)
print(s[['weight','moran_I','expected_I','permutation_sd','p_two_sided','perm_q025','perm_q975','islands','neighbor_links','undirected_pairs']].to_string(index=False))
