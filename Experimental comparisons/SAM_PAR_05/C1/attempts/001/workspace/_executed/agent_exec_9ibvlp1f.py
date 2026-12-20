import os,pandas as pd,geopandas as gpd
ws=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
x=pd.read_csv(os.path.join(ws,'tract_measures.csv'))
a=pd.read_csv(os.path.join(D,'acs_wa.csv'),dtype={'GEOID':'string'})
print('missing poverty tract rows:')
print(a[a.GEOID.astype(str).str.zfill(11).isin(set())].head())
t=gpd.read_file(os.path.join(D,'tracts_wa.gpkg'),layer='tracts')
k=t[(t.STATEFP=='53')&(t.COUNTYFP=='033')]
print('tract n',len(k),'geoid head',k.GEOID.head().tolist())
# identify missing acs key quickly
acs=pd.read_csv(os.path.join(D,'acs_wa.csv'),dtype={'GEOID':'string'}); acs['GEOID']=acs.GEOID.str.zfill(11)
kg=k.GEOID.astype(str).str.zfill(11).tolist(); print('no ACS',set(kg)-set(acs.GEOID)); print('acs duplicates',acs.GEOID.duplicated().sum())
