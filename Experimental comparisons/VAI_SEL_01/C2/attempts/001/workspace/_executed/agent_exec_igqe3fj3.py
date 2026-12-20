import os, json, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(exist_ok=True,parents=True)
t=gpd.read_file(D/'tracts_az.gpkg'); h=pd.read_csv(D/'hospitals.csv'); pop=pd.read_csv(D/'county_population.csv')
mar=t[(t.STATEFP.astype(str).str.zfill(2)=='04')&(t.COUNTYFP.astype(str).str.zfill(3)=='013')].copy().reset_index(drop=True)
mar['GEOID']=mar.GEOID.astype(str).str.zfill(11); mar['INTPTLAT']=pd.to_numeric(mar.INTPTLAT);mar['INTPTLON']=pd.to_numeric(mar.INTPTLON)
orig=gpd.GeoDataFrame(mar,geometry=gpd.points_from_xy(mar.INTPTLON,mar.INTPTLAT),crs='EPSG:4326').to_crs('EPSG:26912')
marp=mar.to_crs('EPSG:26912'); area=marp.geometry.area/1e6
assert all(poly.covers(p) for poly,p in zip(marp.geometry,orig.geometry))
az=h[(h.state.astype(str).str.upper()=='AZ')&(h.status.astype(str).str.upper()=='OPEN')].copy()
azg=gpd.GeoDataFrame(az,geometry=gpd.points_from_xy(az.longitude,az.latitude),crs=4326).to_crs(26912)
acute=azg[azg['type'].isin(['GENERAL ACUTE CARE','CRITICAL ACCESS'])].copy()
xy=np.c_[orig.geometry.x,orig.geometry.y]
def dist(g): return cdist(xy,np.c_[g.geometry.x.to_numpy(),g.geometry.y.to_numpy()])/1000
Da=dist(azg); Dg=dist(acute)
ia=Da.argmin(axis=1); ig=Dg.argmin(axis=1)
out=pd.DataFrame({'GEOID':mar.GEOID,'NAMELSAD':mar.NAMELSAD,'tract_land_area_sqkm':area.to_numpy()})
out['nearest_open_hospital_any_km']=Da.min(axis=1)
out['nearest_open_hospital_any_id']=azg.iloc[ia].hospital_id.to_numpy()
out['nearest_open_hospital_any_type']=azg.iloc[ia]['type'].to_numpy()
out['nearest_open_hospital_any_county']=azg.iloc[ia].county.to_numpy()
out['open_hospital_sites_10km_any']=(Da<=10).sum(axis=1)
out['open_hospital_sites_20km_any']=(Da<=20).sum(axis=1)
out['nearest_open_general_acute_or_critical_km']=Dg.min(axis=1)
out['nearest_open_general_acute_or_critical_id']=acute.iloc[ig].hospital_id.to_numpy()
out['nearest_open_general_acute_or_critical_type']=acute.iloc[ig]['type'].to_numpy()
out['nearest_open_general_acute_or_critical_county']=acute.iloc[ig].county.to_numpy()
out['open_general_acute_or_critical_sites_10km']=(Dg<=10).sum(axis=1)
out['open_general_acute_or_critical_sites_20km']=(Dg<=20).sum(axis=1)
# Priority ranks: rank 1 = greater review priority; tied values share minimum rank.
out['review_rank_nearest_open_acute_or_critical_km']=out.nearest_open_general_acute_or_critical_km.rank(ascending=False,method='min').astype(int)
out['review_rank_nearest_open_any_km']=out.nearest_open_hospital_any_km.rank(ascending=False,method='min').astype(int)
out['review_rank_fewest_acute_or_critical_sites_10km']=out.open_general_acute_or_critical_sites_10km.rank(ascending=True,method='min').astype(int)
out['review_rank_fewest_open_hospital_sites_10km']=out.open_hospital_sites_10km_any.rank(ascending=True,method='min').astype(int)
out['large_tract_over_100_sqkm']=out.tract_land_area_sqkm.gt(100)
out['origin_point']='Census INTPTLAT/INTPTLON internal point'
out=out.sort_values(['review_rank_nearest_open_acute_or_critical_km','GEOID']).reset_index(drop=True)
out.to_csv(W/'maricopa_indicator_comparison.csv',index=False,float_format='%.4f')
# QA stats
sel=lambda c: np.quantile(out[c],[0,.25,.5,.75,.9,.95,.99,1]).round(2).tolist()
k=int(np.ceil(.1*len(out)))
rank_near=out.nearest_open_general_acute_or_critical_km
rank_any=out.nearest_open_hospital_any_km
r=spearmanr(rank_near,rank_any).statistic
r_count=spearmanr(rank_near,out.open_general_acute_or_critical_sites_10km).statistic
Top=set(out.nlargest(k,'nearest_open_general_acute_or_critical_km').GEOID); Top_any=set(out.nlargest(k,'nearest_open_hospital_any_km').GEOID)
# read original output comparator centroid sensitivity is informational only
cent=marp.geometry.centroid
Dc=cdist(np.c_[cent.x,cent.y],np.c_[acute.geometry.x,acute.geometry.y])/1000
rho_c=spearmanr(Dc.min(axis=1),rank_near).statistic
print('inventory AZ sites',len(azg),'acute/critical',len(acute),'AZ all statuses',int((h.state=='AZ').sum()),'closed AZ',int(((h.state=='AZ')&(h.status=='CLOSED')).sum()),'Maricopa records',int(((h.state=='AZ')&(h.county_fips==4013)).sum()),'Maricopa open',int(((h.state=='AZ')&(h.county_fips==4013)&(h.status=='OPEN')).sum()))
print('tracts',len(out),'geoids unique',out.GEOID.nunique(),'IDs unique',h.hospital_id.nunique(),'origins point-in-polygon',all(poly.covers(p) for poly,p in zip(marp.geometry,orig.geometry)))
print('distance quantiles acute',sel('nearest_open_general_acute_or_critical_km'))
print('counts 10km acute',sel('open_general_acute_or_critical_sites_10km'),'counts20',sel('open_general_acute_or_critical_sites_20km'))
print('zero within10 acute',int((out.open_general_acute_or_critical_sites_10km==0).sum()),'zero within20',int((out.open_general_acute_or_critical_sites_20km==0).sum()),'nearest >=20',int((rank_near>=20).sum()))
print('area sqkm quantiles',sel('tract_land_area_sqkm'),'tracts >100sqkm',int(out.large_tract_over_100_sqkm.sum()))
print('correlation any acute',round(r,3),'acute distance vs acute count10',round(r_count,3),'top decile overlap any vs acute',len(Top&Top_any),'/',k,'centroid sensitivity rho',round(rho_c,4))
print('county pop',pop[(pop.state_fips==4)&(pop.county_fips==13)].population_2024.iloc[0])
print('top priority',out.head(10)[['GEOID','nearest_open_general_acute_or_critical_km','open_general_acute_or_critical_sites_10km','tract_land_area_sqkm','nearest_open_general_acute_or_critical_county']].to_dict('records'))
print('all no null',out.isna().sum().to_dict())
