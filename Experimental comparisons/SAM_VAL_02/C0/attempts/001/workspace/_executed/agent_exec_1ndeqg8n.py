import geopandas as gpd, pandas as pd, numpy as np, os
from scipy.spatial import cKDTree
from pyproj import Geod
from shapely.geometry import Point
base=os.environ['AGENT_DATA_DIR']; tr=gpd.read_file(os.path.join(base,'tracts_az.gpkg'))
h=pd.read_csv(os.path.join(base,'hospitals.csv'))
tract=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='013')].copy()
print('tracts',len(tract),'unique',tract.GEOID.nunique(),'bounds',tract.total_bounds)
print('h statuses',h.status.value_counts().to_dict(),'county fips',h.county_fips.nunique(),'open total',sum(h.status.str.upper()=='OPEN'))
print('open counties',h[h.status.str.upper()=='OPEN'].county.value_counts().head().to_dict())
# Count facilities by types in county
print('open maricopa',len(h[(h.status.str.upper()=='OPEN')&(h.county_fips==4013)]), h[(h.status.str.upper()=='OPEN')&(h.county_fips==4013)].type.value_counts().to_dict())