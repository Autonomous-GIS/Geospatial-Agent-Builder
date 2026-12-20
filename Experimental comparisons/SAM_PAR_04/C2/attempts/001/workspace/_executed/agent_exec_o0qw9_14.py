import os,pathlib, geopandas as gpd, pandas as pd, numpy as np
from shapely.geometry import box
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
# read county-specific lines
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads',where="county_geoid = '42027'")
print('county rows',len(r),'crs',r.crs,'geom',r.geom_type.value_counts().to_dict())
print(r[['LINEARID','FULLNAME','RTTYP','MTFCC']].head(15).to_string(index=False))
print('mtfcc',r.MTFCC.value_counts(dropna=False).to_dict())
print('rttyp',r.RTTYP.value_counts(dropna=False).to_dict())
print('nulls',r[['LINEARID','FULLNAME','RTTYP','MTFCC']].isna().sum().to_dict())
print('ids duplicate',r.LINEARID.duplicated().sum(),'geoms duplicate',r.geometry.to_wkb().duplicated().sum())
