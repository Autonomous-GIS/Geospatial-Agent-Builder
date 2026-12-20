import os,pandas as pd,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
a=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print(a[a.GEOID.str.startswith('42027')][['NAME','GEOID','total_population_est']].to_string(index=False))
print('county pop',a[a.GEOID.str.startswith('42027')].total_population_est.sum())
h=pd.read_csv(os.path.join(D,'hospitals.csv'))
print('status',h.status.value_counts(dropna=False).to_dict()); print('type',h.type.value_counts(dropna=False).head(20).to_dict())
print('PA open',h[(h.state=='PA')&(h.status=='OPEN')].shape)
