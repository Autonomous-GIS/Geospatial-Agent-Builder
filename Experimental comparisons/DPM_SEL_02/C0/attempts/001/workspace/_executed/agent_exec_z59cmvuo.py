import geopandas as gpd,pandas as pd,os
root=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(root,'tracts_wa.gpkg'))
a=pd.read_csv(os.path.join(root,'acs_wa.csv'),dtype={'state':'string','county':'string','tract':'string','GEOID':'string'})
print('geo',len(g),'county codes',g.COUNTYFP.value_counts().to_dict(),'state',g.STATEFP.value_counts().to_dict(),'unique geoid',g.GEOID.nunique())
print('acs',len(a),'county',a.county.value_counts().head(10).to_dict(),'state',a.state.value_counts().to_dict(),'dup GEOID',a.GEOID.duplicated().sum(),'nulls',a.isna().sum().to_dict())
print('King rows',len(a[(a.state=='53') & (a.county.str.zfill(3)=='033')]))
print('geo King',len(g[(g.STATEFP=='53')&(g.COUNTYFP=='033')]))
print('geo samples',g[(g.COUNTYFP=='033')].GEOID.head(4).tolist())
print('acs samples',a[(a.county.str.zfill(3)=='033')].GEOID.head(4).tolist())
