import geopandas as gpd, os, pandas as pd, numpy as np
b=os.environ['AGENT_DATA_DIR']
t=gpd.read_file(os.path.join(b,'tracts_az.gpkg'),layer='tracts',engine='pyogrio')
r=gpd.read_file(os.path.join(b,'roads_az.gpkg'),layer='roads',engine='pyogrio')
for name,x in [('tracts',t),('roads',r)]:
 print('\n',name,'n',len(x),'crs',x.crs,'bounds',x.total_bounds,'cols',list(x.columns))
 print(x.dtypes.to_string()); print('geomtypes',x.geom_type.value_counts(dropna=False).to_dict(),'null',x.geometry.isna().sum(),'empty',x.geometry.is_empty.sum(),'valid',x.geometry.is_valid.sum())
 print('sample',x.drop(columns='geometry').head(3).to_dict('records'))
 print('nulls',x.isna().sum().to_dict())
