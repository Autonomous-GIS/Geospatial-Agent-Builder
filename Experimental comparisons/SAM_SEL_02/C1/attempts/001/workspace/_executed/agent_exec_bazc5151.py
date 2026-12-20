import os, geopandas as gpd, pandas as pd
r=os.environ['AGENT_DATA_DIR']
roads=gpd.read_file(r+'/roads_pa.gpkg'); tr=gpd.read_file(r+'/tracts_pa.gpkg')
c=tr[(tr.STATEFP=='42')&(tr.COUNTYFP=='027')]
print(c[['GEOID','ALAND','AWATER']].sort_values('GEOID').to_string(index=False))
print('road count county field',sum(roads.county_geoid=='42027'))
rr=roads[roads.county_geoid.astype(str)=='42027']
print('county road types',rr.MTFCC.value_counts().to_dict())
print('dupe geometries in county roads',rr.geometry.duplicated().sum())
d=rr[rr.geometry.duplicated(keep=False)].copy()
print(d[['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid']].head(16).to_string(index=False))
print('unique duplicate groups',d.geometry.apply(lambda g:g.wkb).nunique(), 'n',len(d))