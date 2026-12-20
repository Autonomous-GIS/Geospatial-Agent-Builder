import os,pandas as pd, geopandas as gpd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(r/'hospitals.csv',low_memory=False)
print('hosp count',len(h),'states',h.state.nunique(),h.state.value_counts().head().to_dict(),'status',h.status.value_counts(dropna=False).to_dict())
print('type counts FL',h[h.state=='FL'].type.value_counts(dropna=False).to_dict())
print('county FL Miami',h[(h.state=='FL') & (h.county_fips.astype(str).str.replace('.0','',regex=False).str.zfill(5)=='12086')][['hospital_id','name','county','county_fips','latitude','longitude','beds','type','status','source']].to_string(index=False))
print('FL county_fips samples',h[h.state=='FL'].county_fips.head().tolist(),h[h.state=='FL'].county.value_counts().head(12).to_dict())
a=pd.read_csv(r/'acs_fl.csv',dtype={'GEOID':str})
print('acs rows',len(a),'GEOID sample',a.GEOID.head().tolist(),'county counts',a.county.value_counts().head())
print('Miami acs',a[a.GEOID.str.startswith('12086')].shape, a[a.GEOID.str.startswith('12086')][['NAME','total_population_est','GEOID']].head().to_string(index=False))
