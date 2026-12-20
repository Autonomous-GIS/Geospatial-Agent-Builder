import os,pandas as pd,geopandas as gpd,numpy as np
from pathlib import Path
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
D=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(D/'tracts_az.gpkg'); h=pd.read_csv(D/'hospitals.csv'); W=Path(os.environ['AGENT_WORKSPACE']); out=pd.read_csv(W/'maricopa_indicator_comparison.csv',dtype={'GEOID':str})
mar=t[(t.STATEFP.astype(str).str.zfill(2)=='04')&(t.COUNTYFP.astype(str).str.zfill(3)=='013')].copy(); mar['GEOID']=mar.GEOID.astype(str).str.zfill(11); mp=mar.to_crs(26912)
pts=gpd.GeoDataFrame(mar,geometry=gpd.points_from_xy(pd.to_numeric(mar.INTPTLON),pd.to_numeric(mar.INTPTLAT)),crs=4326).to_crs(26912)
acute=h[(h.state=='AZ')&(h.status=='OPEN')&h.type.isin(['GENERAL ACUTE CARE','CRITICAL ACCESS'])]
hp=gpd.GeoDataFrame(acute,geometry=gpd.points_from_xy(acute.longitude,acute.latitude),crs=4326).to_crs(26912)
cent=mp.geometry.centroid
Dcent=cdist(np.c_[cent.x,cent.y],np.c_[hp.geometry.x,hp.geometry.y]).min(axis=1)/1000
Dinternal=cdist(np.c_[pts.geometry.x,pts.geometry.y],np.c_[hp.geometry.x,hp.geometry.y]).min(axis=1)/1000
print('centroid/internal rho aligned',spearmanr(Dcent,Dinternal).statistic,'max diff km',np.max(np.abs(Dcent-Dinternal)))
print('AZ open beds missing',int(h[(h.state=='AZ')&(h.status=='OPEN')].beds.isna().sum()),'of',int(((h.state=='AZ')&(h.status=='OPEN')).sum()),'staff missing',int(h[(h.state=='AZ')&(h.status=='OPEN')].staff.isna().sum()))
print('county all within 100km2',int((gpd.GeoSeries(mp.geometry.area/1e6)>100).sum()))
print('tract geometry CRS',t.crs,'county matches',len(t[t.GEOID.astype(str).str.zfill(11).str.startswith('04013')]))
print('top-decile by suggested metric and no count within 10:',int(out.head(101).open_general_acute_or_critical_sites_10km.eq(0).sum()))
