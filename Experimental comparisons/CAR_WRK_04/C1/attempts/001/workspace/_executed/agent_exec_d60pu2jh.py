import os,pandas as pd,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); a=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str}); h=pd.read_csv(os.path.join(D,'hospitals.csv'))
c=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')]
print('county features',len(c),'geoids',c.GEOID.nunique()); print('acs',a.shape,'state county rows',len(a[(a.state==42)&(a.county==27)]),'keys matching',len(set(c.GEOID)&set(a.GEOID.astype(str))))
print('hospital status/state',h.status.value_counts(dropna=False).to_dict()); print('PA open',len(h[(h.state=='PA')&(h.status=='OPEN')]))
print(h[(h.state=='PA')&(h.status=='OPEN')][['name','county','latitude','longitude','type']].head(30).to_string(index=False))
