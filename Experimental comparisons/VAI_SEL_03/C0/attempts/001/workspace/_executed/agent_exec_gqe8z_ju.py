import geopandas as gpd, pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg'); g=gpd.read_file(p)
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
print('tract n',len(g),'counties',g.groupby(['STATEFP','COUNTYFP']).size().sort_values(ascending=False).head(10).to_dict())
print('AZ Maricopa',((g.STATEFP=='04')&(g.COUNTYFP=='013')).sum())
print('hospital states/status',h.groupby(['state','status']).size().to_string())
print('AZ open',((h.state=='AZ')&(h.status=='OPEN')).sum(), 'open Maricopa',((h.county_fips==4013)&(h.status=='OPEN')).sum())