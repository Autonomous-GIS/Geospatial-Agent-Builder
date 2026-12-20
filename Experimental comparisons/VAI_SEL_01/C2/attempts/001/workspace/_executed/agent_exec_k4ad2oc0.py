import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from scipy.spatial.distance import cdist
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(exist_ok=True)
t=gpd.read_file(D/'tracts_az.gpkg'); counties=gpd.read_file(D/'counties.geojson'); h=pd.read_csv(D/'hospitals.csv'); pop=pd.read_csv(D/'county_population.csv')
mar=t[(t.STATEFP.astype(str).str.zfill(2)=='04')&(t.COUNTYFP.astype(str).str.zfill(3)=='013')].copy()
print('tracts',len(mar),'unique GEOID',mar.GEOID.nunique(),'valid',mar.geometry.is_valid.all(),'empty',mar.geometry.is_empty.sum())
print('hosp id unique',h.hospital_id.nunique(),'rows',len(h),'AZ',((h.state=='AZ')).sum(),'AZ statuses',h[h.state=='AZ'].status.value_counts().to_dict())
ha=h[(h.state=='AZ')&(h.status=='OPEN')].copy()
print('AZ open types',ha.type.value_counts().to_dict(),'coords range',ha.longitude.min(),ha.longitude.max(),ha.latitude.min(),ha.latitude.max())
# Projected UTM 12N, centroid-based origin locations
marp=mar.to_crs(26912)
centroids=marp.geometry.centroid
hp=gpd.GeoDataFrame(ha,geometry=gpd.points_from_xy(ha.longitude,ha.latitude),crs=4326).to_crs(26912)
acute=hp[hp.type.isin(['GENERAL ACUTE CARE','CRITICAL ACCESS'])]
print('open AZ sites',len(hp),'acute',len(acute),'Maricopa-recorded',h[(h.state=='AZ')&(h.county_fips==4013)].shape[0])
