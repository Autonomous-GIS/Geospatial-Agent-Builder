import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(os.path.join(D,'hospitals.csv'))
print('hospital rows',len(h),'states',h.state.value_counts().head().to_dict(),'status',h.status.value_counts(dropna=False).to_dict())
print('PA',len(h[h.state.eq('PA')]),h[h.state.eq('PA')].status.value_counts(dropna=False).to_dict())
a=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print('acs rows',len(a),'counties',a.county.unique()[:10], 'Centre row count',len(a[a.county.eq('027')]))
g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'), layer='tracts')
print('tracts',len(g),'Centre',len(g[(g.STATEFP=='42')&(g.COUNTYFP=='027')]),'geoids dup',g.GEOID.duplicated().sum())
print('PA hospital coords valid',h[h.state.eq('PA')][['latitude','longitude']].describe().to_string())
print('Centre ACS sample',a[a.county.eq('027')][['NAME','GEOID','total_population_est']].head().to_string(index=False))