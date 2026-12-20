import geopandas as gpd,pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg'); g=gpd.read_file(p)
print(len(g),g[['STATEFP','COUNTYFP']].drop_duplicates().to_string(index=False))
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
print('hospital rows',len(h),'statuses',h.status.value_counts(dropna=False).to_dict(),'counties',h.county.value_counts().head(15).to_dict())
print('fips unique',h.county_fips.value_counts().head(10).to_dict())
print(h[(h.county_fips.astype(str).str.replace('.0','',regex=False).str.zfill(4)=='4013')].status.value_counts(dropna=False))
print('coords bounds tract',g.total_bounds)
