import os, geopandas as gpd, pandas as pd, numpy as np
root=os.environ['AGENT_DATA_DIR']
tracts=gpd.read_file(root+'/tracts_pa.gpkg')
roads=gpd.read_file(root+'/roads_pa.gpkg')
acs=pd.read_csv(root+'/acs_pa.csv',dtype={'state':str,'county':str,'tract':str,'GEOID':str})
print('rows',len(tracts),len(roads),len(acs))
print('tract counties',tracts.COUNTYFP.value_counts().head(5).to_dict())
print('road attributes values',roads[['RTTYP','MTFCC']].value_counts(dropna=False).head(12).to_string())
print('roads county geoid incl Centre',roads.county_geoid.astype(str).str.contains('42027').sum(), roads.county_geoid.value_counts().head(5).to_dict())
print('acs counties Centre',acs[(acs.state=='42')&(acs.county=='027')].shape, acs.dtypes.to_dict())
print('tracts Centre',tracts[(tracts.STATEFP=='42')&(tracts.COUNTYFP=='027')].shape)
print('unique geoid tract',tracts.GEOID.nunique(), 'road ids',roads.LINEARID.nunique(), 'duplicate geoms?', roads.geometry.duplicated().sum())
print('geopandas available')