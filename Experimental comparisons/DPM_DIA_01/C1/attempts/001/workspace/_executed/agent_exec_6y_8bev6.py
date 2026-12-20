import geopandas as gpd, os, pandas as pd, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg'); r=gpd.read_file(p)
k=r[r.county_geoid=='53033'].copy()
print('King n',len(k)); print(k[['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']].describe(include='all').to_string())
for col in ['MTFCC','RTTYP','FULLNAME']:
 print('\n',col,k[col].value_counts(dropna=False).to_string())
print('linear duplicates rows',k.LINEARID.duplicated(False).sum(),'IDs',k.LINEARID[k.LINEARID.duplicated(False)].nunique())
d=k[k.LINEARID.duplicated(False)].sort_values('LINEARID')
print(d.head(20).drop(columns='geometry').to_string(index=False))
print('geom',k.geom_type.value_counts(dropna=False),'null',k.geometry.isna().sum(),'empty',k.geometry.is_empty.sum(),'valid',k.geometry.is_valid.sum())
print('bounds',k.total_bounds)
