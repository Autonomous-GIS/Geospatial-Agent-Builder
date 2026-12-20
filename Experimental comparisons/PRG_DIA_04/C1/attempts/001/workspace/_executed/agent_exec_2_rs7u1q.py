import os,pandas as pd,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'))
a=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':'string'}); h=pd.read_csv(os.path.join(D,'hospitals.csv'))
print('tract Centre',t.loc[(t.STATEFP.astype(str).str.zfill(2)=='42')&(t.COUNTYFP.astype(str).str.zfill(3)=='027')].shape)
print('ACS centre rows',a[(a.state==42)&(a.county==27)].shape, a.dtypes.to_dict())
print('ACS GEOID dup',a.GEOID.duplicated().sum(), 'tract GEOID dup',t.GEOID.duplicated().sum())
print('PA hospital status/count',h[(h.state=='PA')].shape,h[(h.state=='PA')].status.value_counts(dropna=False).to_dict())
print(h[(h.state=='PA')&(h.county.str.lower()=='centre')].to_string(index=False))
print('county labels',t[(t.STATEFP=='42')&(t.COUNTYFP=='027')][['GEOID','NAME','INTPTLAT','INTPTLON']].to_string(index=False))
