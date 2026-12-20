import os, pathlib, geopandas as gpd, pandas as pd, fiona
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); roads=D/'roads_wa.gpkg'; counties=gpd.read_file(D/'counties.geojson')
print('WA counties',len(counties[counties.STATEFP=='53']),counties[counties.STATEFP=='53'][['GEOID','NAME']].sort_values('GEOID').head().to_string(index=False))
with fiona.open(roads,layer='roads') as src:
 print('bounds',src.bounds,'driver',src.driver)
# use geopandas filter based on state code
r=gpd.read_file(roads,layer='roads',where="state_code = 'WA'",engine='fiona')
print('WA rows',len(r),'CRS',r.crs,'geom null/empty',r.geometry.isna().sum(),r.geometry.is_empty.sum())
print('types',r.geom_type.value_counts().to_dict())
print('fields unique', {c:r[c].nunique(dropna=False) for c in r.columns if c!='geometry'})
print('county geoid stats',r.county_geoid.value_counts(dropna=False).head(8).to_dict())
print('rttyp',r.RTTYP.value_counts(dropna=False).to_dict())
print('mtfcc',r.MTFCC.value_counts(dropna=False).to_dict())
print('line ids dup',r.LINEARID.duplicated().sum(),'duplicates all attrs',r.drop(columns='geometry').duplicated().sum())
print('invalid?', (~r.geometry.is_valid).sum(), 'length zero', (r.geometry.length==0).sum())
print('WA feature bounds',r.total_bounds)
