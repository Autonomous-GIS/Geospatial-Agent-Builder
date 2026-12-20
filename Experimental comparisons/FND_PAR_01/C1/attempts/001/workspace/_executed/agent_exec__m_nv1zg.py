import pandas as pd, geopandas as gpd, os
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_tx.gpkg',layer='roads',where="county_geoid='48453'")
r['wkb']=r.geometry.to_wkb(); d=r[r.duplicated('wkb',keep=False)].sort_values('wkb')
print(d.shape); print(d[['LINEARID','FULLNAME','RTTYP','MTFCC']].head(20).to_string(index=False));print('dup groups',d.groupby('wkb').size().value_counts().to_dict()); print('dupe overlap class counts',d.MTFCC.value_counts(dropna=False).to_dict())