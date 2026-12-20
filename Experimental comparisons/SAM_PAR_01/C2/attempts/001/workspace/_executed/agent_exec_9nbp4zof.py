import os,pandas as pd,geopandas as gpd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv',low_memory=False); a=pd.read_csv(r/'acs_fl.csv',dtype={'GEOID':str}); t=gpd.read_file(r/'tracts_fl.gpkg')
mi=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')]
print('Miami tracts',len(mi),'GEOID dtype',mi.GEOID.dtype,'bounds',mi.total_bounds)
print('ACS matching',a[a.GEOID.str.startswith('12086')].shape,'distinct',a[a.GEOID.str.startswith('12086')].GEOID.nunique())
print('Miami pop null/nonpos',a[a.GEOID.str.startswith('12086')].total_population_est.isna().sum(),(a[a.GEOID.str.startswith('12086')].total_population_est<=0).sum(),'sum',a[a.GEOID.str.startswith('12086')].total_population_est.sum())
fl=h[h.state.eq('FL')].copy(); fl['fips']=pd.to_numeric(fl.county_fips,errors='coerce').astype('Int64')
mi_h=fl[fl.fips.eq(12086)]; acute=fl[(fl.status=='OPEN')&(fl.type=='GENERAL ACUTE CARE')]
print('FL hospital rows',len(fl),'missing coords',fl[['latitude','longitude']].isna().any(axis=1).sum(),'coord ranges',fl.latitude.min(),fl.latitude.max(),fl.longitude.min(),fl.longitude.max())
print('Miami all rows',len(mi_h),'status/type\n',mi_h.groupby(['status','type'],dropna=False).size().to_string())
print('Open acute FL rows',len(acute),'id unique',acute.hospital_id.nunique(),'dupe ids',acute.hospital_id.duplicated().sum(),'dupe names',acute.name.duplicated().sum())
print('Open acute Miami',len(acute[acute.fips.eq(12086)]))
# coordinate collisions / close duplicates
acute['key']=acute.latitude.round(6).astype(str)+'|'+acute.longitude.round(6).astype(str)
print('acute coincident groups',acute.groupby('key').size().gt(1).sum(),'rows in coord dup',acute.key.duplicated(keep=False).sum())
print('ACS duplicate geoid',a.GEOID.duplicated().sum(),'missing pop across mi',a[a.GEOID.str.startswith('12086')].total_population_est.isna().sum())
print('sources acute fl',acute.source.value_counts().to_dict())
