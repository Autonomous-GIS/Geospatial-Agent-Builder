import os, geopandas as gpd, pandas as pd
b=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(b+'/tracts_az.gpkg',layer='tracts',engine='pyogrio'); r=gpd.read_file(b+'/roads_az.gpkg',layer='roads',engine='pyogrio')
mt=t[(t.STATEFP=='04')&(t.COUNTYFP=='013')].copy()
print('tract count',len(mt),'geoid unique',mt.GEOID.nunique(),'bounds',mt.total_bounds)
print('county geoid counts local',r.county_geoid.value_counts().head(10).to_dict(),'04013 rows',(r.county_geoid=='04013').sum())
# all features spatially intersect maricopa bbox then precise intersects
bbox=mt.total_bounds
rr=r.cx[bbox[0]:bbox[2],bbox[1]:bbox[3]]
print('bbox roads',len(rr),'county geoid',rr.county_geoid.value_counts().head(10).to_dict())
print('ids dup full',r.LINEARID.duplicated().sum(),'local duplicate ids',(rr.LINEARID.duplicated().sum()))
print('MTFCC',rr.MTFCC.value_counts().head(30).to_dict())
print('RTTYP',rr.RTTYP.value_counts(dropna=False).to_dict())
print('tract ids sample',mt.GEOID.head().tolist())
