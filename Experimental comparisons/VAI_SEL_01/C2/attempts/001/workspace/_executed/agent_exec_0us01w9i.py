import os, pandas as pd, geopandas as gpd, numpy as np, json
from pathlib import Path
from scipy.spatial.distance import cdist
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); t=gpd.read_file(D/'tracts_az.gpkg'); h=pd.read_csv(D/'hospitals.csv'); pop=pd.read_csv(D/'county_population.csv')
mar=t[(t.STATEFP.astype(str).str.zfill(2)=='04')&(t.COUNTYFP.astype(str).str.zfill(3)=='013')].copy().reset_index(drop=True)
mp=mar.to_crs(26912); pts=mp.geometry.centroid
ha=h[(h['state']=='AZ')&(h['status']=='OPEN')].copy()
hg=gpd.GeoDataFrame(ha,geometry=gpd.points_from_xy(ha.longitude,ha.latitude),crs=4326).to_crs(26912)
acute=hg[hg['type'].isin(['GENERAL ACUTE CARE','CRITICAL ACCESS'])].copy()
print('acute sites',len(acute),acute['type'].value_counts().to_dict())
xy=np.column_stack([pts.x,pts.y]); hxy=np.column_stack([hg.geometry.x,hg.geometry.y]); ax=np.column_stack([acute.geometry.x,acute.geometry.y])
d=cdist(xy,hxy)/1000; da=cdist(xy,ax)/1000
print('nearest any km quantiles',np.quantile(d.min(axis=1),[0,.25,.5,.75,.9,.95,1]))
print('nearest acute km quantiles',np.quantile(da.min(axis=1),[0,.25,.5,.75,.9,.95,1]))
print('counts at 10 any quantiles',np.quantile((d<=10).sum(axis=1),[0,.25,.5,.75,.9,1]))
print('counts at 10 acute quantiles',np.quantile((da<=10).sum(axis=1),[0,.25,.5,.75,.9,1]))
print('county population row',pop[(pop.state_fips==4)&(pop.county_fips==13)].to_dict('records'))
