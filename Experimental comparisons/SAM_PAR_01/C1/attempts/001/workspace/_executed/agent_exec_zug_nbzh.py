import os,pandas as pd,geopandas as gpd
r=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(os.path.join(r,'hospitals.csv'))
a=pd.read_csv(os.path.join(r,'acs_fl.csv'),dtype={'GEOID':str,'state':str,'county':str})
t=gpd.read_file(os.path.join(r,'tracts_fl.gpkg'),dtype={'GEOID':str})
print('ACS shape',a.shape,'FL county codes',a[a.county.astype(str).str.zfill(3)=='086'].shape)
print('hospital Florida',h[h.state.eq('FL')].shape,'county matches',h[(h.state.eq('FL'))&(h.county_fips==12086)].shape)
print(h[(h.state.eq('FL'))&(h.county_fips==12086)].groupby(['status','type']).size().to_string())
print(h[(h.state.eq('FL'))&(h.county_fips==12086)][['hospital_id','name','county','latitude','longitude','type','status']].to_string(index=False))
print('tract county subset',t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].shape)
print('ACS sample matching',a[(a.state==12)&(a.county==86)].shape, a[(a.state==12)&(a.county==86)][['GEOID','total_population_est']].head())
print('geoid dtypes', t.GEOID.dtype, a.GEOID.dtype)