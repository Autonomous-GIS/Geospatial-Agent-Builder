import os,pandas as pd,geopandas as gpd,numpy as np
from pathlib import Path
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); t=gpd.read_file(D/'tracts_az.gpkg'); h=pd.read_csv(D/'hospitals.csv'); t=t[(t.STATEFP.astype(str).str.zfill(2)=='04')&(t.COUNTYFP.astype(str).str.zfill(3)=='013')].copy(); t['GEOID']=t.GEOID.astype(str).str.zfill(11); t['INTPTLAT']=pd.to_numeric(t.INTPTLAT);t['INTPTLON']=pd.to_numeric(t.INTPTLON)
# derive internal point coordinates in projected CRS
ip=gpd.GeoDataFrame(t,geometry=gpd.points_from_xy(t.INTPTLON,t.INTPTLAT),crs=4326).to_crs(26912)
hh=h[(h.state=='AZ')&(h.status=='OPEN')&h.type.isin(['GENERAL ACUTE CARE','CRITICAL ACCESS'])]
hp=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(26912)
cent=t.to_crs(26912).geometry.centroid
Dint=cdist(np.c_[ip.geometry.x,ip.geometry.y],np.c_[hp.geometry.x,hp.geometry.y])/1000
Dcent=cdist(np.c_[cent.x,cent.y],np.c_[hp.geometry.x,hp.geometry.y])/1000
print('int pts valid',sum(a.covers(b) for a,b in zip(t.to_crs(26912).geometry,ip.geometry)),'of',len(t))
print('centroid vs internal rho',spearmanr(Dcent.min(axis=1),Dint.min(axis=1)).statistic)
print('top centroid',list(t.iloc[np.argsort(Dcent.min(axis=1))[-10:][::-1]].GEOID))
print('top internal',list(t.iloc[np.argsort(Dint.min(axis=1))[-10:][::-1]].GEOID))
print('top10 overlap',len(set(t.iloc[np.argsort(Dcent.min(axis=1))[-101:]].GEOID)&set(t.iloc[np.argsort(Dint.min(axis=1))[-101:]].GEOID)))
print('max internal km',Dint.min(axis=1).max(),'quantiles',np.quantile(Dint.min(axis=1),[0,.5,.9,.95,.99,1]))
