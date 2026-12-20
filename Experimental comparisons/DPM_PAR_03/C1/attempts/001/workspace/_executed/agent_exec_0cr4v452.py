import os,pandas as pd,geopandas as gpd
r=os.environ['AGENT_DATA_DIR'];a=pd.read_csv(os.path.join(r,'acs_az.csv'),dtype='string');g=gpd.read_file(os.path.join(r,'tracts_az.gpkg'))
print('tract geography total',len(g),'acs rows',len(a));print('ACS geoid vs all geo missing',len(set(a.GEOID)-set(g.GEOID)),'geo without ACS',len(set(g.GEOID)-set(a.GEOID)))
print('dups geo',g.GEOID.duplicated().sum()); print('null acs columns',a.isna().sum().to_dict())
print('pinal missing vals',a[a.county=='021'].isna().sum().to_dict())