import os, json, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(exist_ok=True,parents=True)
t=gpd.read_file(D/'tracts_az.gpkg'); h=pd.read_csv(D/'hospitals.csv'); pop=pd.read_csv(D/'county_population.csv')
# Filter study tracts using Census state/county FIPS; preserve stable GEOID string.
mar=t[(t.STATEFP.astype(str).str.zfill(2)=='04')&(t.COUNTYFP.astype(str).str.zfill(3)=='013')].copy().reset_index(drop=True)
mar['GEOID']=mar.GEOID.astype(str).str.zfill(11)
# Use projected UTM 12N (meters) for the local study region.
marp=mar.to_crs('EPSG:26912'); cent=marp.geometry.centroid
# Full Arizona open provider inventory to include cross-county sites; not limited to Maricopa.
az=h[(h['state'].astype(str).str.upper()=='AZ')&(h['status'].astype(str).str.upper()=='OPEN')].copy()
az['hospital_id']=az['hospital_id'].astype(int)
azg=gpd.GeoDataFrame(az,geometry=gpd.points_from_xy(az.longitude,az.latitude),crs='EPSG:4326').to_crs('EPSG:26912')
acute=azg[azg['type'].isin(['GENERAL ACUTE CARE','CRITICAL ACCESS'])].copy()
xy=np.c_[cent.x.to_numpy(),cent.y.to_numpy()]
def matrix(g): return cdist(xy,np.c_[g.geometry.x.to_numpy(),g.geometry.y.to_numpy()])/1000
Dany=matrix(azg); Dacute=matrix(acute)
idx_any=Dany.argmin(axis=1); idx_acute=Dacute.argmin(axis=1)
out=pd.DataFrame({'GEOID':mar['GEOID'],'NAMELSAD':mar['NAMELSAD']})
out['nearest_open_hospital_any_km']=Dany.min(axis=1)
out['nearest_open_hospital_any_id']=azg.iloc[idx_any]['hospital_id'].to_numpy()
out['nearest_open_hospital_any_type']=azg.iloc[idx_any]['type'].to_numpy()
out['nearest_open_hospital_any_county']=azg.iloc[idx_any]['county'].to_numpy()
out['open_hospital_sites_10km_any']=(Dany<=10).sum(axis=1)
out['open_hospital_sites_20km_any']=(Dany<=20).sum(axis=1)
out['nearest_open_general_acute_or_critical_km']=Dacute.min(axis=1)
out['nearest_open_general_acute_or_critical_id']=acute.iloc[idx_acute]['hospital_id'].to_numpy()
out['nearest_open_general_acute_or_critical_type']=acute.iloc[idx_acute]['type'].to_numpy()
out['nearest_open_general_acute_or_critical_county']=acute.iloc[idx_acute]['county'].to_numpy()
out['open_general_acute_or_critical_sites_10km']=(Dacute<=10).sum(axis=1)
out['open_general_acute_or_critical_sites_20km']=(Dacute<=20).sum(axis=1)
# Rank 1 denotes greater need for closer review under each candidate's monotonic screening logic.
out['review_rank_nearest_open_acute_or_critical_km']=out['nearest_open_general_acute_or_critical_km'].rank(ascending=False,method='min').astype(int)
out['review_rank_nearest_open_any_km']=out['nearest_open_hospital_any_km'].rank(ascending=False,method='min').astype(int)
out['review_rank_fewest_acute_or_critical_sites_10km']=out['open_general_acute_or_critical_sites_10km'].rank(ascending=True,method='min').astype(int)
out['review_rank_fewest_open_hospital_sites_10km']=out['open_hospital_sites_10km_any'].rank(ascending=True,method='min').astype(int)
out['centroid_inside_tract']=np.array([geom.covers(pt) for geom,pt in zip(marp.geometry,cent)])
rep=marp.geometry.representative_point()
out['centroid_to_representative_point_km']=np.hypot(cent.x-rep.x,cent.y-rep.y)/1000
# sort by recommended review priority
out=out.sort_values(['review_rank_nearest_open_acute_or_critical_km','GEOID']).reset_index(drop=True)
path=W/'maricopa_indicator_comparison.csv'; out.to_csv(path,index=False,float_format='%.4f')
# Quantified validation and decision evidence
r_any=spearmanr(out['nearest_open_hospital_any_km'],out['nearest_open_general_acute_or_critical_km']).statistic
r_count=spearmanr(out['nearest_open_general_acute_or_critical_km'],out['open_general_acute_or_critical_sites_10km']).statistic
k=max(1,int(np.ceil(.1*len(out))))
topA=set(out.nlargest(k,'nearest_open_general_acute_or_critical_km').GEOID)
topAny=set(out.nlargest(k,'nearest_open_hospital_any_km').GEOID)
repD=cdist(np.c_[rep.x.to_numpy(),rep.y.to_numpy()],np.c_[acute.geometry.x.to_numpy(),acute.geometry.y.to_numpy()])/1000
spearman_rep=spearmanr(Dacute.min(axis=1),repD.min(axis=1)).statistic
print('outputs',len(out),'csv',path)
print('acute nearest km quantiles',np.quantile(out.nearest_open_general_acute_or_critical_km,[0,.5,.9,.95,.99,1]).round(2).tolist())
print('acute count10 quantiles',np.quantile(out.open_general_acute_or_critical_sites_10km,[0,.25,.5,.75,.9,1]).tolist())
print('nearest_any vs acute rho',round(r_any,3),'nearest vs count10 rho',round(r_count,3),'top decile overlap',len(topA&topAny),'of',k,'rep-point rho',round(spearman_rep,4))
print('centroids outside',int((~out.centroid_inside_tract).sum()),'rep dist max km',round(out.centroid_to_representative_point_km.max(),3))
print('acute no site <=10 count',int((out.open_general_acute_or_critical_sites_10km==0).sum()),'>=20km',int((out.nearest_open_general_acute_or_critical_km>=20).sum()))
print('top priority tracts')
print(out.nlargest(10,'nearest_open_general_acute_or_critical_km')[['GEOID','NAMELSAD','nearest_open_general_acute_or_critical_km','nearest_open_general_acute_or_critical_id','nearest_open_general_acute_or_critical_county','open_general_acute_or_critical_sites_10km']].to_string(index=False))
