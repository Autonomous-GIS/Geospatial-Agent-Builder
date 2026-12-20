import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR'])
t=gpd.read_file(b/'tracts_tx.gpkg',layer='tracts',columns=['GEOID','geometry'])
t['GEOID']=t.GEOID.astype(str)
print('tracts n',len(t),'dup',t.GEOID.duplicated().sum(),'travis',t.GEOID.str.startswith('48453').sum(),'crs',t.crs)
a=pd.read_csv(b/'acs_tx.csv',dtype={'GEOID':str})
print('ACS Travis duplicate',a[a.GEOID.str.startswith('48453')].GEOID.duplicated().sum())
tr=a[a.GEOID.str.startswith('48453')]
print('nulls',tr[['total_population_est','poverty_universe_est','below_poverty_est']].isna().sum().to_dict(),'bad denom',((tr.poverty_universe_est<=0)| (tr.below_poverty_est>tr.poverty_universe_est)).sum())
h=pd.read_csv(b/'hospitals.csv')
h=h[(h.state=='TX')&(h.status=='OPEN')]
print('open TX',len(h),'missing coords',h[['latitude','longitude']].isna().any(axis=1).sum(),'duplicate id',h.hospital_id.duplicated().sum())
print(h[h.hospital_id.duplicated(keep=False)][['hospital_id','name','county','latitude','longitude','status']].head(10).to_string(index=False))
