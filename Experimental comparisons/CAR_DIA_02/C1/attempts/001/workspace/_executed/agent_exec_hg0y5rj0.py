import geopandas as gpd, pandas as pd, os
p=os.environ['AGENT_DATA_DIR']
t=gpd.read_file(os.path.join(p,'tracts_az.gpkg'),layer='tracts')
r=gpd.read_file(os.path.join(p,'roads_az.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
ct=t[(t.STATEFP=='04')&(t.COUNTYFP=='005')]
cr=r[r.county_geoid=='04005']
print('county tracts',len(ct),'roads',len(cr),'tract CRS',ct.crs,'road CRS',cr.crs)
print('tracts fields',ct[['GEOID','NAME','ALAND','AWATER']].head().to_string(index=False))
print('road types',cr.MTFCC.value_counts(dropna=False).head(20).to_dict())
print('RTTYP',cr.RTTYP.value_counts(dropna=False).to_dict())
print('road bounds',cr.total_bounds,'tract bounds',ct.total_bounds)
print('null/empty roads',cr.geometry.isna().sum(),cr.geometry.is_empty.sum())
print('county codes',cr.county_geoid.value_counts().head())