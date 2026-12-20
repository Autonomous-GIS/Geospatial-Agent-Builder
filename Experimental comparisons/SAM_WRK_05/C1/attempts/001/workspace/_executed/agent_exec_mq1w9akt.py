import geopandas as gpd,pandas as pd,numpy as np,pathlib,os
from scipy.spatial import cKDTree
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(D/'tracts_az.gpkg'); ac=pd.read_csv(D/'acs_az.csv'); h=pd.read_csv(D/'hospitals.csv')
p=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='021')].copy(); p['GEOID']=p.GEOID.astype(str)
a=ac[(ac.state==4)&(ac.county==21)].copy();a['GEOID']=a.GEOID.astype('int64').astype(str).str.zfill(11)
p=p.merge(a[['GEOID','total_population_est','poverty_universe_est','below_poverty_est']],on='GEOID'); p['poverty_rate']=p.below_poverty_est/p.poverty_universe_est.replace(0,np.nan)
hp=h[(h.state=='AZ')&(h.status=='OPEN')].copy(); hg=gpd.GeoDataFrame(hp,geometry=gpd.points_from_xy(hp.longitude,hp.latitude),crs='EPSG:4326').to_crs('EPSG:26912'); pp=p.to_crs('EPSG:26912'); rp=pp.geometry.representative_point(); tree=cKDTree(np.c_[hg.geometry.x,hg.geometry.y]); d,ix=tree.query(np.c_[rp.x,rp.y]); p['d_km']=d/1000;p['hospital']=hp.iloc[ix].reset_index(drop=True).name.values;p['near_name']=hp.iloc[ix].reset_index(drop=True).county.values
sel=(p.poverty_rate>=p.poverty_rate.quantile(.75))&(p.d_km>=p.d_km.quantile(.75))
print(p.loc[sel,['GEOID','NAMELSAD','NAME','total_population_est','poverty_universe_est','below_poverty_est','poverty_rate','d_km','INTPTLAT','INTPTLON','hospital']].sort_values('GEOID').to_string(index=False))
