import rasterio, os, numpy as np, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_pa.tif')
with rasterio.open(p) as r:
 print('tags',r.tags()); print('bandtags',r.tags(1));
 counts={}
 for _,w in r.block_windows(1):
  a=r.read(1,window=w)
  u,c=np.unique(a,return_counts=True)
  for x,n in zip(u,c):counts[int(x)]=counts.get(int(x),0)+int(n)
 print('value counts',sorted(counts.items()))
acs=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv'),dtype={'GEOID':str,'county':str})
print('acs county sample',acs.county.unique()[:5], 'total',len(acs))
c=acs[acs.county.str.zfill(3)=='027']
print(c.shape, c[['NAME','GEOID','poverty_universe_est','below_poverty_est']].to_string(index=False))