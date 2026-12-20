import os,pandas as pd, geopandas as gpd, numpy as np
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv'); t=gpd.read_file(p+'/tracts_fl.gpkg')
mi_t=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].copy()
mi_h=h[(h.state=='FL')&(h.county=='Miami-Dade')].copy()
print('tracts',len(mi_t),'hospital rows',len(mi_h),'distinct ids',mi_h.hospital_id.nunique())
print('types/status',mi_h.groupby(['status','type'],dropna=False).size().to_string())
print('missing coords',mi_h[['latitude','longitude']].isna().any(axis=1).sum(),'dupe coords',mi_h.duplicated(['latitude','longitude']).sum(),'dupe id',mi_h.hospital_id.duplicated().sum())
print(mi_t[['GEOID','INTPTLAT','INTPTLON']].head().to_string(index=False))