import geopandas as gpd,os
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg')
print('linearid duplicated rows',r.LINEARID.duplicated().sum(),'null IDs',r.LINEARID.isna().sum())
print('MTFCC',r.MTFCC.value_counts().head(15).to_dict()); print('RTTYP',r.RTTYP.value_counts().to_dict())
print('county assigned counts min max',r.groupby('county_geoid').size().min(),r.groupby('county_geoid').size().max())