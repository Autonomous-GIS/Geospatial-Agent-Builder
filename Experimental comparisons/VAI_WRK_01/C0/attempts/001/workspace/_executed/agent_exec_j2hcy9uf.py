import os,pandas as pd, geopandas as gpd
r=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(r+'/hospitals.csv');
print(h.shape, h.state.value_counts().head()); tx=h[h.state.eq('TX')]; print('TX',tx.shape,'county top',tx.county.value_counts().head(10)); t=tx[tx.county.str.contains('Travis',case=False,na=False)]; print('travis rows',len(t)); print(t.to_string(index=False)[:10000]);
a=pd.read_csv(r+'/acs_tx.csv'); print('ACS travis',a[a.county.astype(str).str.zfill(3).eq('453')].shape); print(a[a.GEOID.astype(str).str.startswith('48453')].head())
p=pd.read_csv(r+'/county_population.csv'); print(p[p.GEOID.astype(str).str.zfill(5).eq('48453')].to_string(index=False))