import os,pandas as pd,geopandas as gpd,numpy as np
b=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(b+'/hospitals.csv'); ac=pd.read_csv(b+'/acs_wa.csv',dtype={'GEOID':str}); tr=gpd.read_file(b+'/tracts_wa.gpkg')
print('Hospitals',len(h),'states',h.state.value_counts().head().to_dict(),'status',h.status.value_counts(dropna=False).to_dict())
wa=h[h.state.eq('WA')]; print('WA',len(wa),'status',wa.status.value_counts(dropna=False).to_dict()); print('wa king',len(wa[wa.county.str.upper().eq('KING')]),wa[wa.county.str.upper().eq('KING')].status.value_counts(dropna=False).to_dict());
print('WA open bed missing',wa[wa.status.eq('OPEN')].beds.isna().mean(), 'N open',sum(wa.status.eq('OPEN')))
print('King tracts',len(tr[tr.COUNTYFP.astype(str).str.zfill(3).eq('033')]), 'ACS King',ac[(ac.state.astype(str).str.zfill(2)=='53')&(ac.county.astype(str).str.zfill(3)=='033')].shape)
print('GEOID types',tr.GEOID.dtype,ac.GEOID.dtype)
print('WA coords invalid',wa.latitude.isna().sum(),wa.longitude.isna().sum()); print(wa[wa.status.eq('OPEN')].groupby('county').size().sort_values(ascending=False).head(10))
