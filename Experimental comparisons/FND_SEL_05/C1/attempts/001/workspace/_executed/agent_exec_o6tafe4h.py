import os,pandas as pd,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(D,'hospitals.csv'),low_memory=False)
print('shape',h.shape,'state',h.state.value_counts(dropna=False).to_dict())
k=h[(h.state=='WA') & (h.county_fips.astype('Int64')==53033)]
print('king rows',len(k)); print('status',k.status.value_counts(dropna=False).to_dict()); print('types',k.type.value_counts(dropna=False).to_dict()); print('beds',k.beds.describe().to_dict(),'missing',k.beds.isna().sum()); print(k[['hospital_id','name','county','county_fips','latitude','longitude','beds','type','status']].to_string(index=False))
t=gpd.read_file(os.path.join(D,'tracts_wa.gpkg')); print('tract shape',t.shape,'CRS',t.crs,'states',t.STATEFP.value_counts().to_dict(),'counties',t[t.COUNTYFP=='033'].shape)
a=pd.read_csv(os.path.join(D,'acs_wa.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str}); print('acs',a.shape,'duplicates',a.GEOID.duplicated().sum(),'pop missing',a.total_population_est.isna().sum())
print('King ACS',a[a.GEOID.str.startswith('53033')].shape, 'tract samples',a[a.GEOID.str.startswith('53033')][['GEOID','total_population_est']].head().to_dict('records'))
print('join geoid example', t.loc[t.COUNTYFP=='033','GEOID'].head().tolist())