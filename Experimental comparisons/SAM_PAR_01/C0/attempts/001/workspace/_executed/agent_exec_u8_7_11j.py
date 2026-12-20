import os,pandas as pd,geopandas as gpd
base=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(base+'/hospitals.csv'); t=gpd.read_file(base+'/tracts_fl.gpkg'); a=pd.read_csv(base+'/acs_fl.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print('Hospital FL counties counts',h[h.state.eq('FL')].county.value_counts().head(12).to_dict())
x=h[(h.state=='FL') & (h.county.str.contains('Miami',case=False,na=False))];print('Miami hospitals',len(x));print(x[['hospital_id','name','county','county_fips','latitude','longitude','beds','type','status']].to_string(index=False))
print('tract counties',t[t.COUNTYFP=='086'].shape, t[t.COUNTYFP=='086'].GEOID.head().tolist());print('ACS county 086',a[(a.state=='12')&(a.county=='086')].shape,a[(a.state=='12')&(a.county=='086')].GEOID.head().tolist())
print('hospital FL counties and fips matching county 086', h[h.county_fips.astype(str).str.endswith('086') & (h.state=='FL')].shape)
print(h[h.state=='FL'].county_fips.astype(str).value_counts().head())
